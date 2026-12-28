#!/usr/bin/env python3
"""falas_originais_iguais.py - P286: nenhuma fala original do Icewind Dale mudou nas conversas que o univo_vidente toca. Só lê (sexta rodada, 28/12/2026).

  python3 falas_originais_iguais.py JOGO BASE [--lingua pt_BR]

JOGO é a cópia com os mods; BASE é o jogo sem eles (o base_sem_mods.py serve, mas ele aponta para o MESMO dialog.tlk da cópia: aí só a troca de número
de texto aparece, não a troca de palavras dentro do .tlk; com uma BASE de dialog.tlk próprio, as duas aparecem).
Conversas lidas: dhjollde.dlg, dseer.dlg e as que têm fala nas áreas id1006 (a taverna) e id2109 (a casa do Hjollder): a conversa de cada ator
que está no .ARE da BASE (a do ator, ou a da ficha dele) e uma id1006.dlg ou id2109.dlg, se existir. O .dlg, o .are, o .cre e o dialog.tlk são
lidos pelo formato (override na frente do .bif, pelo historia_intacta.Jogo), sem o WeiDU.

Regra: estado ou resposta ORIGINAL (os da BASE, no mesmo número de estado) que aponta para outro texto, ou cujo texto mudou no dialog.tlk, reprova;
o mesmo vale para a página do diário de uma resposta. Estado ou resposta acrescentados passam. Mudança só de gatilho (do estado ou da resposta) vai na
lista de exceções e só passa se estiver em EXCECOES, com o motivo; ação ou destino trocados numa resposta original seguem a mesma regra (o pedido não
fala deles: tratei como o gatilho, para o PC decidir). Resposta original que sumiu reprova.
Saída 0 = certo; 1 = reprovado, dizendo arquivo, estado e resposta; 2 = sem prova (falta arquivo ou dialog.tlk, conversa vazia, nada lido).

Escrito pelo Duet; lido e rodado no PC em 28/12 (_prova-1980 contra ela mesma: 287 estados e 725 respostas lidos). Falta a cópia com o mod do Luth. Os números de EXCECOES saem do hjollder.d do pacote de 28/12:
conferir no PC contra o jogo montado.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from historia_intacta import NENHUM, Jogo, dlg, frases, nome8, tlk  # noqa: E402

CONVERSAS = ("DHJOLLDE.DLG", "DSEER.DLG")
AREAS = ("ID1006", "ID2109")
# (conversa, estado, resposta): motivo. resposta = número da resposta na BASE, "*" = todas do estado, "estado" = o gatilho do próprio estado
EXCECOES = {
    ("DHJOLLDE.DLG", 25, "*"): "univo_vidente/dlg/hjollder.d:3 (ADD_TRANS_TRIGGER): depois da vitória, com a guerra do Hjollder pendente, as respostas "
                              "originais do estado 25 dão lugar às do mod; sem a vitória nada muda (P284). Conferir no PC: o 25 é do original de 86 estados",
}


def conversas_das_areas(base, areas=AREAS):
    """{conversa: de onde veio} das áreas; e a lista do que não deu para ler (sem prova)"""
    achou, falta = {}, []
    for area in areas:
        if base.dado(f"{area}.DLG"):
            achou.setdefault(f"{area}.DLG", f"{area}.dlg")
        d = base.dado(f"{area}.ARE")
        if not d or d[:4] != b"AREA":
            falta.append(f"{area}.ARE não existe ou não é área na BASE")
            continue
        o, n = struct.unpack_from("<I", d, 0x54)[0], struct.unpack_from("<H", d, 0x58)[0]
        for i in range(n):
            a = d[o + 272 * i:o + 272 * (i + 1)]
            quem = a[:32].split(b"\0")[0].decode("latin-1")
            conversa = nome8(a[0x48:0x50])
            if conversa in ("", "NONE"):
                ficha, (de, tam) = nome8(a[0x80:0x88]), struct.unpack_from("<II", a, 0x88)
                c = base.dado(f"{ficha}.CRE") if ficha else d[de:de + tam] if tam else None
                if not c or c[:8] != b"CRE V1.0" or len(c) < 0x2D4:
                    falta.append(f"{area}.ARE, ator {quem!r}: ficha {ficha or '(dentro da área)'} que não se lê")
                    continue
                conversa = nome8(c[0x2CC:0x2D4])
            if conversa not in ("", "NONE"):
                achou.setdefault(f"{conversa}.DLG", f"{area}.are, ator {quem!r}")
    return achou, falta


def comparar(nome, base, jogo, tb, tj, excecoes=None):
    """(falhas, exceções, contagem): falhas e exceções são frases que dizem onde; contagem = (estados, respostas) originais lidos"""
    excecoes = EXCECOES if excecoes is None else excecoes
    b, j = dlg(base or b""), dlg(jogo or b"")
    falhas, excs = [], []
    if not jogo:
        return [f"{nome}: a conversa original sumiu do JOGO"], [], (len(b), 0)
    if len(j) < len(b):
        falhas.append(f"{nome}: o JOGO tem {len(j)} estados, a BASE {len(b)}: estado original sumiu")

    def fala(t, n):
        return "" if n == NENHUM else repr(t[n].decode("utf-8", "replace")[:80]) if n < len(t) else "(não existe no dialog.tlk)"

    def texto(onde, n, que="texto"):
        if n != NENHUM and (n >= len(tj) or n >= len(tb) or tb[n] != tj[n]):
            falhas.append(f"{onde}: o {que} #{n} mudou no dialog.tlk ({fala(tb, n)} -> {fala(tj, n)})")

    def excecao(chave, onde, que, antes, agora):
        motivo = excecoes.get(chave) or excecoes.get((*chave[:2], "*")) if chave[2] != "estado" else excecoes.get(chave)
        if motivo:
            excs.append(f"{onde}: {que} ({antes!r} -> {agora!r}). Motivo: {motivo}")
        else:
            falhas.append(f"{onde}: {que} ({antes!r} -> {agora!r}) sem motivo em EXCECOES: pôr lá com o motivo, ou desfazer")

    respostas = 0
    for i, ((txb, cb, rb), (txj, cj, rj)) in enumerate(zip(b, j)):
        onde = f"{nome} estado {i}"
        if txb != txj:
            falhas.append(f"{onde}: aponta para outro texto (#{txb} {fala(tb, txb)} -> #{txj} {fala(tj, txj)})")
        else:
            texto(onde, txb)
        if frases(cb) != frases(cj):
            excecao((nome, i, "estado"), onde, "só o gatilho do estado mudou", cb, cj)
        sobra = list(rj)
        iguais = lambda x, y, *k: all((frases(x[c]) == frases(y[c])) if c in (2, 3) else x[c] == y[c] for c in k)  # noqa: E731
        par = [None] * len(rb)
        for k, r in enumerate(rb):  # primeiro as que ficaram como estavam
            x = next((x for x in sobra if iguais(r, x, 0, 1, 2, 3, 4, 5)), None)
            if x is not None:
                sobra.remove(x)
                par[k] = x
        for k, r in enumerate(rb):
            if par[k] is not None:
                continue
            aqui = f"{onde}, resposta {k}" + (f" {fala(tb, r[0])}" if r[0] != NENHUM else " (sem texto)")
            for campos, que in (((0, 1, 3, 4, 5), "só o gatilho da resposta mudou"), ((0, 1), "a ação ou o destino da resposta mudou")):
                x = next((x for x in sobra if iguais(r, x, *campos)), None) if len(campos) > 2 or r[0] != NENHUM else None
                if x is not None:
                    sobra.remove(x)
                    par[k] = x
                    antes, agora = (r[2], x[2]) if que.startswith("só") else (f"{r[3]} -> {r[4]} {r[5]}", f"{x[3]} -> {x[4]} {x[5]}")
                    excecao((nome, i, k), aqui, que, antes, agora)
                    break
            else:
                x = next((x for x in sobra if iguais(r, x, 3, 4, 5) and (x[0] == NENHUM) == (r[0] == NENHUM)), None)
                if x is not None:
                    sobra.remove(x)
                    par[k] = x
                    falhas.append(f"{aqui}: aponta para outro texto (#{r[0]} -> #{x[0]} {fala(tj, x[0])}; diário #{r[1]} -> #{x[1]})")
                else:
                    falhas.append(f"{aqui}: a resposta original sumiu ({r[2]!r} -> {r[4]} {r[5]})")
        for k, (r, x) in enumerate(zip(rb, par)):
            if x is not None and r[0] == x[0] and r[1] == x[1]:
                texto(f"{onde}, resposta {k}", r[0])
                texto(f"{onde}, resposta {k}", r[1], "diário")
        respostas += len(rb)
    return falhas, excs, (min(len(b), len(j)), respostas)


def provar(jogo_p, base_p, lingua="pt_BR", conversas=CONVERSAS, areas=AREAS, excecoes=None, diz=print):
    """0, 1 ou 2, dizendo tudo por diz()"""
    sem = []
    t = {}
    for quem, p in (("JOGO", jogo_p), ("BASE", base_p)):
        f = p / "lang" / lingua / "dialog.tlk"
        if not (p / "chitin.key").is_file() or not f.is_file():
            sem.append(f"{quem}: falta chitin.key ou lang/{lingua}/dialog.tlk em {p}")
            continue
        t[quem] = tlk(f)
    if sem:
        for x in sem:
            diz("SEM PROVA " + x)
        return 2
    jogo, base = Jogo(jogo_p), Jogo(base_p)
    lista = {c: "pedida" for c in conversas}
    das_areas, falta = conversas_das_areas(base, areas)
    for c, de in das_areas.items():
        lista.setdefault(c, de)
    sem += falta
    falhas, excs, lidos = [], [], [0, 0]
    for c, de in sorted(lista.items()):
        b = base.dado(c)
        if not dlg(b or b""):
            sem.append(f"{c} ({de}): não existe na BASE ou não tem estado nenhum")
            continue
        f, e, (n, r) = comparar(c, b, jogo.dado(c), t["BASE"], t["JOGO"], excecoes)
        falhas += f
        excs += e
        lidos[0] += n
        lidos[1] += r
        diz(f"{c} ({de}): {n} estados e {r} respostas originais; {'certo' if not f else f'{len(f)} problema(s)'}")
    for x in excs:
        diz("EXCEÇÃO " + x)
    for x in falhas:
        diz("REPROVADO " + x)
    for x in sem:
        diz("SEM PROVA " + x)
    if falhas:
        return 1
    if sem or not lidos[0]:
        if not lidos[0]:
            diz("SEM PROVA nenhum estado original lido")
        return 2
    diz(f"CERTO: {lidos[0]} estados e {lidos[1]} respostas originais com o mesmo texto; {len(excs)} exceção(ões) com motivo")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("base", type=Path)
    p.add_argument("--lingua", default="pt_BR")
    a = p.parse_args(argv)
    return provar(a.jogo.resolve(), a.base.resolve(), a.lingua)


if __name__ == "__main__":
    sys.exit(main())

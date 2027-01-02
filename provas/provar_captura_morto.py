#!/usr/bin/env python3
"""provar_captura_morto.py - P283 e P227, numa COPIA com o 1650: na captura (Dragonspear > BG2) o que a equipe tinha chega ao Passeio de Waukeen, de vivo, de morto e de convidado.

Seis na equipe, Minsc e Coran convidados. Na BD6100, onde a captura acontece, morrem o Coran e o UVT4 (um dos seis, a regua): no jogo quem morre larga tudo no chao. A captura e a do jogo
(bd_finale = 5). Depois: masmorra (AR0602), Passeio (AR0700, com a cena da saida pulada pelo console), salva, recarrega e salva de novo.
Tem de ser na BD6100: o bau invisivel K#ImportContainer, que recolhe as mochilas, so existe nela e na AR0602; em Candlekeep o roteiro nao acha onde guardar (28/12). E so o UVT4 leva nome de prova:
o roteiro deixa seguir viagem quem se chama None, como os criados do Rafael, e tira do mundo quem tem outro nome.
Com --consertado, o chao_da_captura.tph entra so durante a partida; sem ele a pilha some, e isso e so aviso. Com --instalado (o componente 2035 ja na copia) nada e trocado, e a pilha que sumir reprova.
Uso: python3 provar_captura_morto.py COPIA DESTINO [--consertado | --instalado] [--so-comparar]      ~5 min
Saida 0 = mortos iguais, mochilas dos vivos inteiras no Passeio, nada dobra nem some ao recarregar (com --consertado ou --instalado, as pilhas tambem); 1 = algo diferente; 2 = sem prova
"""
import argparse
import contextlib
import os
import re
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

import provar_ida_ao_vale as ida
import guarda_data as md
import roteiro_consertado as rc

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_captura_convidado as cap  # noqa: E402
import provar_passagem as pas  # noqa: E402

CONSERTO, DESTINO_CHAO, CAPTURA = Path(__file__).with_name("chao_da_captura.tph"), "AR0700", "BD6100"
REGUA = "UVT4"
MARCA = {"CORAN": cap.ITEM, REGUA: "AMUL25"}  # um item que so o dono larga ali
PARADAS = ("antes", "bg2", "passeio", "recarga")
PRESOS = {"MISC84"}  # o Bubu nao sai do Minsc: o item nao se larga
SUJO = "UVSUJO"  # gravada depois de salvar: se aparece no save final, a recarga nao aconteceu
montar = cap.v.montar


def fases():
    """[(ms de folga DEPOIS, so no mundo?, Lua)]: os convites sao os da prova da EET"""
    ev = cap.r.eval_
    vai = "game:SelectAll() uvC:MoveToArea('{}')".format
    salva = (7000, True, cap.p.OLHA + ev("SaveGame(1)"))
    return [*cap.fases()[:6],  # 1 a 6: nascem, entram, o Coran ganha o item
            (15000, True, vai(CAPTURA)), (3000, False, ev(f'SetGlobal("bd_finale","{CAPTURA}",9)')),  # 7 8: 9 = a emboscada nao anda sozinha
            (5000, True, "uvQuem('dois') " + " ".join(ev(f'Kill("{q}")') for q in MARCA)), salva,  # 9 10
            (70000, True, ev(f'SetGlobal("bd_finale","{CAPTURA}",5)')), (3000, False, "uvQuem('bg2')"), salva,  # 11 a 13
            (15000, True, vai(DESTINO_CHAO)), (15000, True, vai(DESTINO_CHAO)),  # 14 15: na conversa da Imoen o jogo ignora a primeira
            (12000, True, ev(f'SetGlobal("CutScene01","{DESTINO_CHAO}",5)')), salva,  # 16 17
            (14000, True, ev(f'SetGlobal("{SUJO}","GLOBAL",1)') + " loadScreen:LoadGame(uvNovo())"), salva, (1000, False, "uvLog('fim')")]  # 18 a 20


def lua():
    return (cap.r.MOTOR + cap.s.TIRA + "function uvNovo() return '000000001-(Abdel)-Gravação-Rápida-3' end\nuvP = {\n"
            + "".join(f"  {{{ms}, function() {cap.p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n")


def passos():
    def fase(i, como="log"):
        return f"{como}:UVREF.fase.{i}[.] "
    return (cap.v.ABRE + fase(6) * 2 + fase(7) * 2 + fase(8) * 2 + "foto:emboscada " + fase(10) + "espera:2 saves:antes,1 " + fase(11) + "espera:3 " + fase(12, "pula") + fase(13, "pula") + "espera:2 saves:bg2,2 foto:masmorra "
            + fase(15) * 3 + "espera:4 foto:andou " + fase(17) * 3 + "espera:3 foto:passeio saves:passeio,3 " + fase(18) + "espera:10 " + fase(19) * 2 + "espera:3 saves:recarga,4 foto:recarga").split()


def so_a_regua(base, equipe, marca=True):
    """o save-base com os criados sem nome de prova, menos o ultimo"""
    reg, ficha = equipe[4]
    ficha = bytearray(ficha)
    ficha[0x280:0x2A0] = REGUA.encode().ljust(32, b"\0")
    return montar(base, [*equipe[:4], (reg, bytes(ficha))], marca=False)


def que_se_larga(ov):
    """um item que cai no chao quando o dono morre: pode ser largado (4) e nao e amaldicoado (16). Sempre o mesmo, pela ordem do nome.
    01/01/2027: o primeiro da pasta era uma garra de metamorfose, que some com o dono, e a prova acusava falta da marca do Coran"""
    for x in sorted(ov.iterdir(), key=lambda x: x.name.lower()):
        if x.suffix.lower() == ".itm" and x.stat().st_size > 114:
            marca, = struct.unpack_from("<I", x.read_bytes(), 0x18)
            if marca & 4 and not marca & 16:
                return x
    sys.exit("SEM PROVA: nenhum item da copia se larga")


def jogar(copia, destino):
    ov = copia / "override"
    if not cap.convidados.serve(copia) or "uvConvAbreEscolha" not in (ov / "ui.menu").read_text(encoding="utf-8", errors="replace"):
        sys.exit("a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
    os.environ["UVABRIU_SO"] = str(cap.convidados.compilar())
    comum = que_se_larga(ov)
    item = ov / f"{cap.ITEM}.itm"
    cap.v.montar = so_a_regua
    try:
        item.write_bytes(comum.read_bytes())
        cap.p.jogar(argparse.Namespace(copia=copia, destino=destino, base=ida.BASE, equipe=ida.equipe()), lua(), passos(), 5)
    finally:
        cap.v.montar = montar
        item.unlink(missing_ok=True)


def convidado_vivo(save):
    """os itens do Minsc que anda com a equipe (o save tem outro, na area dele, neutro)"""
    g = cap.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x30)
    for q in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, q + 4)
        if cap.p.c.txt(g[co + 0x280:co + 0x2A0]).upper() == "MINSC" and g[co + 0x270] < 30:
            return Counter(i for i in pas.itens_cre(g[co:co + ct]) if i and i not in PRESOS)
    return Counter()


def mochilas(s):
    """{parada: save} -> {parada: o que a pas.ler le, e o convidado vivo antes}"""
    return {**{n: pas.ler(x) for n, x in s.items()}, "convidado": convidado_vivo(s["antes"]), "sujo": SUJO.encode() in cap.v.gam_de(s["recarga"]).read_bytes()}


def no(d, area):
    """[(recipiente, itens)] de uma area; a pilha do chao nao tem nome"""
    return {b: Counter(x) for (a, b), x in d["baus"].items() if a == area + ".ARE"}


def comparar_mochilas(m, consertado):
    a, p, r = m["antes"], m["passeio"], m["recarga"]
    if a["area"] != CAPTURA or p["area"] != DESTINO_CHAO or r["area"] != DESTINO_CHAO or m["sujo"]:
        return [f"SEM PROVA: a equipe devia ir de {CAPTURA} a {DESTINO_CHAO} e recarregar: {a['area']}, {p['area']}, {r['area']}, recarregou {not m['sujo']}"]
    if not a["itens"] or not m["convidado"]:
        return ["SEM PROVA: antes da captura a equipe e o Minsc deviam ter itens"]
    la, ruim = no(p, DESTINO_CHAO), []
    if falta := pas.perdidos(a, p, {DESTINO_CHAO}):
        ruim.append(f"da mochila dos vivos sumiu no Passeio: {dict(falta)}")
    if falta := a["itens"] + m["convidado"] - p["itens"] - sum(la.values(), Counter()):
        ruim.append(f"da equipe e do Minsc convidado, juntos, sumiu: {dict(falta)}")
    # as pilhas entram na conta junto das mochilas: item repetido nas duas nao pode contar uma vez so
    if consertado and (falta := no(a, CAPTURA).get("", Counter()) + a["itens"] + m["convidado"] - p["itens"] - sum(la.values(), Counter())):
        ruim.append(f"somando as pilhas do chao, faltam no Passeio: {dict(falta)}")
    if la != no(r, DESTINO_CHAO) or p["itens"] != r["itens"]:
        ruim.append(f"recarregar mudou o Passeio: {la} e {no(r, DESTINO_CHAO)}")
    return ruim


def ler(save):
    """{mortos: {nome: (dentro da equipe?, area, alianca, itens)}, chao: {area: copias do item da prova}}"""
    g = cap.v.gam_de(save).read_bytes()
    mortos, chao, k = {}, {}, 8
    for dentro, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, _ = struct.unpack_from("<II", g, q + 4)
            nome = cap.p.c.txt(g[co + 0x280:co + 0x2A0]).upper()
            if nome in MARCA and struct.unpack_from("<I", g, co + 0x20)[0] & 0x800:
                mortos[nome] = (dentro, cap.p.c.txt(g[q + 0x18:q + 0x20]).upper(), g[co + 0x270], struct.unpack_from("<I", g, co + 0x2C0)[0])
    b = next(x for x in save.iterdir() if x.name.lower() == "baldur.sav").read_bytes()
    while k < len(b):
        t, = struct.unpack_from("<I", b, k)
        nome = cap.p.c.txt(b[k + 4:k + 4 + t]).upper()
        _, c = struct.unpack_from("<II", b, k + 4 + t)
        k += 12 + t
        if nome.endswith(".ARE"):
            a = zlib.decompress(b[k:k + c])
            io, n = struct.unpack_from("<I", a, 0x78)[0], struct.unpack_from("<H", a, 0x76)[0]
            chao[nome[:-4]] = {"itens": n, **{q: sum(a[io + 20 * j:io + 20 * j + 8].split(b"\0")[0].upper() == i.encode() for j in range(n)) for q, i in MARCA.items()}}
        k += c
    return {"mortos": mortos, "chao": chao}


def pilhas(z):
    """o que ha de errado com as pilhas no save do Passeio (na masmorra elas ainda estao no bau dela): cada item de marca uma vez so, e no lugar certo"""
    onde = {q: {n: x[q] for n, x in z["chao"].items() if x[q]} for q in MARCA}
    return [f"a pilha de {q} devia estar uma vez em {DESTINO_CHAO}: {x or 'sumiu'}" for q, x in onde.items() if x != {DESTINO_CHAO: 1}]


@contextlib.contextmanager
def com_conserto(copia):
    bcs = next(x for x in (copia / "override").iterdir() if x.name.lower() == "k#telbgt.bcs")
    original = md.le(bcs)
    novo = rc.consertar(copia, CONSERTO, ["k#telbgt"])["k#telbgt"][0]
    if novo == original:
        raise SystemExit("o conserto nao mudou o K#TELBGT")
    try:
        bcs.write_bytes(novo)
        yield
    finally:
        md.devolve(bcs, original)


def comparar(a, z):
    if set(a["mortos"]) != set(MARCA) or any(x[3] for x in a["mortos"].values()) or not all(sum(x[q] for x in a["chao"].values()) for q in MARCA):
        return [f"SEM PROVA: antes os dois deviam estar mortos, sem nada, com as coisas no chao: {a}"]
    if not any(x.startswith("AR06") for x in z["chao"]):
        return [f"SEM PROVA: a passagem nao chegou ao BG2: {sorted(z['chao'])}"]
    ruim = []
    c, u = (z["mortos"].get(q) for q in MARCA)
    if not c or not u or (c[0], c[1], c[3]) != (u[0], u[1], u[3]):
        ruim.append(f"o convidado morto devia acabar como o morto da equipe (na equipe?, area, itens): {c} e {u}")
    fc, fu = (sum(x[q] for x in z["chao"].values()) > 0 for q in MARCA)
    if fc != fu:
        ruim.append(f"a pilha de um ficou e a do outro nao: convidado {fc}, equipe {fu}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--consertado", action="store_true")
    ap.add_argument("--instalado", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if o.consertado and o.instalado:
        ap.error("--consertado poe o conserto so na partida; --instalado cobra o que a copia ja tem: um ou outro")
    cobra = o.consertado or o.instalado
    if not o.so_comparar:
        with com_conserto(o.copia.resolve()) if o.consertado else contextlib.nullcontext():
            jogar(o.copia, o.destino)
    registro = o.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    print(*re.findall(r"(?:UVREF (?:dois|bg2|ERRO)|UVCONV).*", registro.read_text(encoding="utf-8", errors="replace")), sep="\n")
    s = {n: cap.v.ultimo(o.destino / "partida" / n) for n in PARADAS}
    if not all(s.values()):
        print(f"SEM PROVA: a partida nao gravou {[n for n, x in s.items() if not x]}")
        return 2
    a, z = ler(s["antes"]), ler(s["bg2"])
    print("---- mortos\nantes", a, "\nbg2", z)
    m = mochilas(s)
    print("---- mochilas\nMinsc", dict(m["convidado"]), "\nPasseio", {b: sum(x.values()) for b, x in no(m["passeio"], DESTINO_CHAO).items()})
    ruim = comparar(a, z) + (pilhas(ler(s["passeio"])) + pilhas(ler(s["recarga"])) if cobra else []) + comparar_mochilas(m, cobra)
    if not cobra and not any(sum(x[q] for x in z["chao"].values()) for q in MARCA):
        print("AVISO: as pilhas dos dois sumiram do chao na passagem")
    print(*ruim or ["mortos iguais, mochilas inteiras no Passeio, e recarregar nao muda nada"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))

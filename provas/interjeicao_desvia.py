#!/usr/bin/env python3
"""interjeicao_desvia.py - P82: o companheiro entra na conversa, repete as respostas do dono dela e uma delas vai para outro lugar (02/01/2027, so le o jogo)

O caso que motivou: Denaini (Icewind Dale 1). Com o Xan no grupo, quem fala e o XANJ 110, que repete as quatro respostas do estado 12 dela; "Eu ja fiz o que pede" encerra a conversa
em vez de ir ao agradecimento, com a missao ja marcada como paga: o premio se perde. Sem o Xan, certo.
Como acha: estado do dono com saida sem texto para outra conversa, e la respostas com o MESMO numero de texto. Cada resposta repetida tem de acabar no mesmo lugar, com as mesmas acoes e na mesma condicao.
Segue a cadeia de companheiros (o segundo entra depois do primeiro: NALIAJ 408 depois do YOSHJ 286) e soma o que as saidas sem texto ja fizeram no caminho.
  DESTINO  vai para outro estado, ou encerra onde o dono seguia
  ACOES    mesmo lugar, mas falta ou sobra acao (marca, diario, item)
  CONDICAO mesmo lugar e acoes, mas a resposta aparece em outra hora
Uso: python3 interjeicao_desvia.py JOGO [--json ARQ]     Saida 0 = nenhuma; 1 = achou; 2 = nada lido
Limite: diferenca nao e defeito por si: o mod pode mudar de proposito. Ler as duas conversas antes de consertar.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

FERRAMENTAS = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
TEXTO, CONDICAO, ACAO, FIM = 1, 2, 4, 8
SALTOS = 4   # companheiros em cadeia na mesma fala
MARCA_NOSSA = re.compile(r'("globaluva_[a-z]_)[^"]*')  # a marca de alinhamento do 2200 leva o nome da conversa: 80 das 88 diferencas da primeira rodada eram so isto


def pedaco(d, tabela, k):
    o, n = struct.unpack_from("<2I", d, tabela + 8 * k)
    return d[o:o + n].decode("latin-1")


def abrir(d):
    """[[(texto ou None, acoes, encerra, conversa, estado, condicao)]] de um .dlg, na ordem dos estados"""
    if d[:8] != b"DLG V1.0":
        return []
    ne, oe, nt, ot, _, _, oc, nc, oa, na = struct.unpack_from("<10I", d, 8)
    out = []
    for i in range(ne):
        _, t0, q, _ = struct.unpack_from("<4I", d, oe + 16 * i)
        saidas = []
        for k in range(t0, min(t0 + q, nt)):
            f, txt, _, c, a = struct.unpack_from("<5I", d, ot + 32 * k)
            r, est = struct.unpack_from("<8sI", d, ot + 32 * k + 20)
            x, y = (pedaco(d, tab, k) if f & tem and k < q_ else "" for tem, tab, k, q_ in ((ACAO, oa, a, na), (CONDICAO, oc, c, nc)))
            saidas.append((txt if f & TEXTO else None, acoes(x), bool(f & FIM), r.split(b"\0")[0].decode("latin-1").lower(), est, acoes(y)))
        out.append(saidas)
    return out


def acoes(texto):
    """as acoes em ordem, sem espaco nem comentario e em minusculas: 'SetGlobal("A","GLOBAL",1)' e o mesmo escrito de outro jeito"""
    return tuple(MARCA_NOSSA.sub(r"\1", y) for x in texto.splitlines() if (y := re.sub(r"\s+", "", x.split("//")[0]).lower()))


def destino(s):
    return "encerra" if s[2] else f"{s[3]} {s[4]}"


def entradas(conversas, dono, saidas, feito=(), vistos=()):
    """(conversa, estado, acoes ja feitas no caminho) de cada companheiro que toma a palavra a partir destas saidas, um depois do outro"""
    for s in saidas:
        if s[0] is not None or s[2] or s[3] == dono or (s[3], s[4]) in vistos or s[4] >= len(conversas.get(s[3], [])):
            continue
        yield s[3], s[4], (*feito, *s[1])
        if len(vistos) + 1 < SALTOS:
            yield from entradas(conversas, dono, conversas[s[3]][s[4]], (*feito, *s[1]), (*vistos, (s[3], s[4])))


def desvios(conversas):
    """[(tipo, dono, estado, quem entra, estado dele, texto, certo, achado)] de {nome: abrir()}"""
    out = set()
    for dono, estados in conversas.items():
        for i, saidas in enumerate(estados):
            certas = {}
            for s in saidas:
                if s[0] is not None:
                    certas.setdefault(s[0], []).append(s)
            for quem, j, feito in entradas(conversas, dono, saidas) if certas else ():
                for z in conversas[quem][j]:
                    iguais = certas.get(z[0], []) if z[0] is not None else []
                    if not iguais:
                        continue
                    # a marca que a saida sem texto poe para o companheiro nao repetir a fala e normal: so conta para o que faltaria
                    dif = [[f"falta {x}" for x in c[1] if x not in z[1] and x not in feito] + [f"sobra {x}" for x in z[1] if x not in c[1]] for c in iguais]
                    notas = [(destino(c) != destino(z), bool(d), sorted(c[5]) != sorted(z[5])) for c, d in zip(iguais, dif)]
                    k = min(range(len(iguais)), key=lambda n: notas[n])
                    if not any(notas[k]):
                        continue
                    c, d = iguais[k], dif[k]
                    if notas[k][2]:
                        d = d + [f"condicao la: {' '.join(c[5]) or 'nenhuma'}; aqui: {' '.join(z[5]) or 'nenhuma'}"]
                    out.add(("DESTINO" if notas[k][0] else "ACOES" if notas[k][1] else "CONDICAO", dono, i, quem, j, z[0], destino(c), destino(z), "; ".join(d)))
    return sorted(out, key=lambda x: (("DESTINO", "ACOES", "CONDICAO").index(x[0]), x))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    sys.path.insert(0, str(FERRAMENTAS))
    from lojas_itens import Leitor
    l = Leitor(a.jogo)
    conversas = {n.lower(): abrir(l.ler(n, "dlg")) for n in l.nomes("dlg")}
    conversas = {k: v for k, v in conversas.items() if v}
    z = desvios(conversas)
    print(f"{len(conversas)} conversas lidas; {sum(x[0] == 'DESTINO' for x in z)} respostas vao para outro lugar; {sum(x[0] == 'ACOES' for x in z)} com acoes diferentes; {sum(x[0] == 'CONDICAO' for x in z)} em outra condicao")
    for t, dono, i, quem, j, txt, certo, achado, dif in z:
        print(f"  {t}: {dono} {i}, resposta {txt}: {certo} | por {quem} {j}: {achado}" + (f" | {dif}" if dif else ""))
    if a.json:
        a.json.write_text(json.dumps(z, ensure_ascii=False, indent=1), encoding="utf-8")
    return 2 if not conversas else int(bool(z))


if __name__ == "__main__":
    sys.exit(main())

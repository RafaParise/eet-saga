#!/usr/bin/env python3
"""ler_fala.py - P82: le uma conversa do jogo no ponto pedido, para decidir se falta uma anotacao. So le (02/01/2027)

  python3 ler_fala.py JOGO CONVERSA FALA...    a fala, a condicao, cada resposta com condicao, acao, diario e destino, e quem leva a ela
  python3 ler_fala.py JOGO --sobra ARQUIVO     o mesmo para cada linha do `respostas_gemeas.py JOGO --todas --lista`, com a pagina do diario, a irma que a anota e o que vem adiante
Saida 0 = leu; 2 = uso errado ou conversa que nao existe.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import respostas_gemeas as g  # noqa: E402

TIPO = re.compile(r"^(\S+):(\d+)\.(\d+)\tfalta ([^\t]*)")


def curto(s, n):
    return " ".join(s.split())[:n]


def resposta(c, i, k, txt, n=150):
    r = c[i][2][k]
    return (f'{i}.{k} [{curto(r["cond"], 160)}] "{curto(txt(r["texto"]), n) if r["texto"] is not None else ""}" {{{curto(r["acao"], 330)}}}'
            f'{" D" + str(r["diario"]) if r["diario"] is not None else ""} -> {"FIM" if r["fim"] else r["dlg"] + " " + str(r["fala"])}')


def quem_leva(nome, c, fala):
    """as respostas desta conversa que vao para a fala"""
    return [(i, k) for i, (_, _, rs) in enumerate(c) for k, r in enumerate(rs) if not r["fim"] and (r["dlg"], r["fala"]) == (nome, fala)]


def adiante(abre, dlg, fala, diario, passos=7):
    """a fala mais perto, seguindo as respostas, que anota uma das paginas; None se nenhuma"""
    visto, fila = set(), [(dlg, fala, 0)]
    while fila:
        d, f, n = fila.pop(0)
        c = abre(d)
        if (d, f) in visto or n > passos or f >= len(c):
            continue
        visto.add((d, f))
        for r in c[f][2]:
            if {x[1] for x in g.marcas(r) if x[0] == "diario"} & diario:
                return d, f
            if not r["fim"]:
                fila.append((r["dlg"], r["fala"], n + 1))
    return None


def mostra(nome, c, fala, txt, sai):
    t, cond, rs = c[fala]
    sai(f'== {nome} {fala} [{curto(cond, 260)}] {curto(txt(t), 330)}')
    for k in range(len(rs)):
        sai("   " + resposta(c, fala, k, txt))
    sai("   vem de: " + "; ".join(f'{i}.{k}' for i, k in quem_leva(nome, c, fala)[:12]))


def sobra(linhas, abre, txt, sai):
    vista = None
    for m in filter(None, map(TIPO.match, linhas)):
        nome, i, k, falta = m[1], int(m[2]), int(m[3]), {int(x) for x in re.findall(r"diario (\d+)", m[4])}
        c = abre(nome)
        if (nome, falta) != vista:
            sai(f"\n### {nome}" + "".join(f"\n  PAGINA {n}: {curto(txt(n), 420)}" for n in sorted(falta)))
            irmas = [(a, b) for a, (_, _, rs) in enumerate(c) for b, r in enumerate(rs) if {x[1] for x in g.marcas(r) if x[0] == "diario"} & falta]
            for a, b in irmas[:3]:
                sai(f'  IRMA "{curto(txt(c[a][0]), 110)}" {resposta(c, a, b, txt, 70)}')
        vista = (nome, falta)
        sai(f'  - {m[1]}:{i} [{curto(c[i][1], 160)}] "{curto(txt(c[i][0]), 260)}"\n      {resposta(c, i, k, txt)}')
        for a, b in quem_leva(nome, c, i)[:3]:
            sai(f'      <- "{curto(txt(c[a][0]), 110)}" {resposta(c, a, b, txt, 90)}')
        r = c[i][2][k]
        if not r["fim"] and (q := adiante(abre, r["dlg"], r["fala"], falta)):
            sai(f"      ADIANTE: {q[0]} {q[1]} anota")


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) < 3:
        print(__doc__)
        return 2
    from lojas_itens import Leitor
    l, guardadas = Leitor(Path(a[0])), {}

    def abre(n):
        if n not in guardadas:
            guardadas[n] = g.conversa(l.ler(n, "dlg") or b"")
        return guardadas[n]
    if a[1] == "--sobra":
        sobra(Path(a[2]).read_text().splitlines(), abre, l.txt, print)
        return 0
    nome, c = a[1].lower(), abre(a[1].lower())
    if not c or any(int(f) >= len(c) for f in a[2:]):
        print(f"{nome}: a conversa nao existe ou nao tem essa fala ({len(c)} falas)")
        return 2
    for f in a[2:]:
        mostra(nome, c, int(f), l.txt, print)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""pericias_censo.py - P328: quem, no jogo inteiro, se esconde por roteiro, e com que Silencio e Esconder-se.
Com as duas pericias separadas, a criatura que so tinha uma preenchida (e vivia da media) passa a falhar sempre numa das duas horas.
Uso: python3 ferramentas/pericias_censo.py JOGO [--tsv SAIDA]     so le; saida 1 = ha quem se esconda com so uma das duas pericias"""
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

ROTEIROS = range(0x248, 0x270, 8)


def ficha(d):
    """(esconder, silencio, classe, niveis, roteiros) de um CRE V1.0"""
    return d[0x45], d[0x68], d[0x273], tuple(d[0x234:0x237]), [r for r in (res(d[o:o + 8]) for o in ROTEIROS) if r and r != "none"]


def usa(bcs, acao):
    return re.search(rb"AC\n%d(?=OB)" % acao, bcs) is not None


def grupo(sombras, silencio):
    return "nenhuma" if not sombras and not silencio else "so esconder" if not silencio else "so silencio" if not sombras else "as duas"


def levantar(l):
    ids = l.ler("action", "ids").decode("latin1")
    acao = int(re.search(r"(?m)^\s*(\d+)\s+Hide\(", ids).group(1))
    quem = {n for n in l.nomes("bcs") if usa(l.ler(n, "bcs"), acao)}
    out = []
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0" and len(d) >= 0x2D4:
            so, si, cl, ni, ro = ficha(d)
            usados = [r for r in ro if r in quem]
            if usados:
                out.append((n, so, si, cl, ni, usados))
    return acao, quem, out


def main():
    acao, quem, v = levantar(Leitor(Path(sys.argv[1]).expanduser()))
    c = collections.Counter(grupo(x[1], x[2]) for x in v)
    print(f"acao Hide = {acao}; {len(quem)} roteiros; {len(v)} criaturas: {dict(c)}")
    print("classes de quem tem so uma:", dict(collections.Counter(x[3] for x in v if grupo(x[1], x[2]).startswith("so"))))
    if "--tsv" in sys.argv:
        Path(sys.argv[sys.argv.index("--tsv") + 1]).write_text("".join(f"{n}\t{so}\t{si}\t{cl}\t{'/'.join(map(str, ni))}\t{' '.join(r)}\n" for n, so, si, cl, ni, r in v))
    return 1 if c["so esconder"] + c["so silencio"] else 0


if __name__ == "__main__":
    sys.exit(main())

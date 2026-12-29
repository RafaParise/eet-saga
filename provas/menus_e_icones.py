#!/usr/bin/env python3
"""menus_e_icones.py - os poderes nossos (uv*.spl) na barra do jogo: todo menu (efeito 214) tem tabela, toda opcao dele existe, tem nome e nao se repete, e todo botao tem desenho que existe. (univo-core, 29/12/2026)
Escolha de um feitico numa lista (Mystra, bardo, escultor): a opcao mexe no feitico do nome dela, e ele e do circulo e do tipo que o titulo do menu diz.
So leitura. Uso: python3 menus_e_icones.py COPIA     Saida 0 = tudo certo; 1 = ha defeito.
O desenho do botao e o da habilidade (com B no fim nas de fabrica: SPCL907B, nao SPCL907). Feitico que ninguem ve na barra (chamado por outro) so e cobrado se tem nome."""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

from eff_que_falta import efeitos

txt = lambda b: b.split(b"\0")[0].decode("latin1").upper()  # noqa: E731


def botao(b):
    """o desenho da primeira habilidade; None = o feitico nao tem habilidade"""
    h, n = struct.unpack_from("<IH", b, 0x64)
    return txt(b[h + 4:h + 12]) if n else None


def opcoes(tabela):
    return [x.split()[1].upper() for x in tabela.decode("latin1").split("\n")[3:] if len(x.split()) > 1]


def defeitos(nome, b, ler):
    """ler(nome, tipo) -> bytes, vazio se nao existe"""
    for r in dict.fromkeys(txt(e[20:28]) for _, e in efeitos(b) if e[:2] == b"\xd6\0"):
        ops = opcoes(ler(r, "2da"))
        if not ops:
            yield f"{nome}: menu {r} sem tabela ou vazio"
        for o in sorted({o for o in ops if ops.count(o) > 1}):
            yield f"{nome}: menu {r} repete {o}"
        for o in dict.fromkeys(ops):
            s = ler(o, "spl")
            if not s:
                yield f"{nome}: menu {r} oferece {o}, que nao existe"
            elif struct.unpack_from("<i", s, 8)[0] < 0:
                yield f"{nome}: menu {r} oferece {o}, sem nome"
            elif not botao(s) or not ler(botao(s), "bam"):
                yield f"{o}: botao sem desenho ({botao(s) or 'vazio'})"
    if struct.unpack_from("<i", b, 8)[0] >= 0 and botao(b) and not ler(botao(b), "bam"):
        yield f"{nome}: botao sem desenho ({botao(b)})"


def escolhas(nome, b, ler, texto):
    """um item por opcao que troca o proprio poder (172) por imunidade (206), estado (328) ou feitico novo (171): None = certa, senao o defeito"""
    s = lambda f: texto(struct.unpack_from("<i", f, 8)[0])  # noqa: E731
    titulo = s(b)
    circulo = re.search(r"(\d)º círculo", titulo)
    for r in dict.fromkeys(txt(e[20:28]) for _, e in efeitos(b) if e[:2] == b"\xd6\0"):
        for o in dict.fromkeys(opcoes(ler(r, "2da"))):
            f = ler(o, "spl")
            ef = [(struct.unpack_from("<H", e)[0], txt(e[20:28])) for _, e in efeitos(f)] if f else []
            if not o.startswith("UV") or 172 not in dict(ef):
                continue
            for a in dict.fromkeys(a for op, a in ef if op in (206, 328, 171) and a):
                m = ler(a, "spl")
                tipo, grau = (struct.unpack_from("<H", m, 0x1C)[0], struct.unpack_from("<I", m, 0x34)[0]) if m else (0, 0)
                if not m or s(m) != s(f):
                    yield f"{nome}: {o} diz {s(f)} e mexe em {a} ({s(m) if m else 'que nao existe'})"
                elif circulo and tipo in (1, 2) and grau != int(circulo[1]):
                    yield f"{nome}: {o}: {a} e do circulo {grau}, o menu diz {titulo}"
                elif tipo in (1, 2) and titulo.startswith(("Sacerdote,", "Mago,")[tipo - 1]):
                    yield f"{nome}: {o}: {a} nao e de {('sacerdote', 'mago')[tipo - 1]}"
                else:
                    yield None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    a = ap.parse_args(argv)
    sys.path.insert(0, os.environ.get("EET_FERRAMENTAS", str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas")))
    from lojas_itens import Leitor
    l, visto = Leitor(a.copia), {}

    def ler(n, t):
        if (n, t) not in visto:
            try:
                visto[n, t] = l.ler(n.lower(), t) or b""
            except Exception:
                visto[n, t] = b""
        return visto[n, t]
    nossos = sorted(p.stem.upper() for p in (a.copia / "override").iterdir() if p.suffix.lower() == ".spl" and p.stem.lower().startswith("uv"))
    ruins = list(dict.fromkeys(d for n in nossos if ler(n, "spl")[:4] == b"SPL " for d in defeitos(n, ler(n, "spl"), ler)))
    feitas = [d for n in nossos if ler(n, "spl")[:4] == b"SPL " for d in escolhas(n, ler(n, "spl"), ler, l.txt)]
    ruins += [d for d in feitas if d]
    print(*ruins, sep="\n")
    print(len(nossos), "feiticos nossos;", len(feitas), "escolhas de feitico conferidas;", len(ruins), "defeitos")
    return bool(ruins) or not nossos


if __name__ == "__main__":
    sys.exit(main())

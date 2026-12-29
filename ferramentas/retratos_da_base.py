#!/usr/bin/env python3
"""retratos_da_base.py - devolve o rosto que o WeiDU tira quando a montagem repoe os componentes de baixo (leva de 29/12/2026: 959 personagens sem retrato).

  python3 retratos_da_base.py COPIA --base JOGO              so mostra
  python3 retratos_da_base.py COPIA --base JOGO --aplicar    grava nas fichas de uma copia _prova-*
O retrato foi posto pelo retratos.py numa montagem anterior, e reaplicar aquele programa devolve ficha velha. Aqui so se copia o campo do retrato (16 bytes em 0x34) da ficha de mesmo nome da BASE (a versao instalada),
e so quando o da copia nao tem imagem e o da base tem, na propria copia. Ficha com outro rosto que existe fica como esta e aparece na lista. Rodar duas vezes nao muda nada.
Conferir depois: retratos.py COPIA --conferir e campos_fichas.py COPIA --conferir saem 0. Saida 0 = nada por fazer, ou feito; 1 = ha o que aplicar.
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

CAMPO = slice(0x34, 0x44)


def nomes(b):
    return [b[o:o + 8].split(b"\0")[0].decode("latin1").lower() for o in (0x34, 0x3C)]


def plano(copia, base, imagens):
    """([(ficha, campo novo)], [(ficha, rosto da copia, rosto da base)]) de {nome: bytes} de cada lado e o conjunto das imagens da copia"""
    def tem(b):
        return any(n not in ("", "none", "blank") and n + s in imagens for n in nomes(b) for s in ("", "s", "m", "l"))
    troca, outro = [], []
    for n, c in copia.items():
        b = base.get(n)
        if not b or b[:8] != c[:8] or b[CAMPO] == c[CAMPO] or not tem(b):
            continue
        if tem(c):
            outro.append((n, nomes(c)[0], nomes(b)[0]))
        else:
            troca.append((n, b[CAMPO]))
    return troca, outro


def fichas(jogo):
    return {x.name.lower(): x for x in (Path(jogo) / "override").iterdir() if x.suffix.lower() == ".cre"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--aplicar", action="store_true")
    o = ap.parse_args(argv)
    c, b = fichas(o.copia), fichas(o.base)
    leitor = Leitor(o.copia)
    imagens = {n.lower() for n in leitor.nomes("bmp")}
    if (o.copia / "portraits").is_dir():
        imagens |= {x.stem.lower() for x in (o.copia / "portraits").iterdir()}
    troca, outro = plano({n: x.read_bytes() for n, x in c.items()}, {n: x.read_bytes() for n, x in b.items() if n in c}, imagens)
    print(f"{len(c)} fichas; {len(troca)} sem rosto que a base tem; {len(outro)} com outro rosto, que ficam {outro[:6]}")
    if not o.aplicar:
        return int(bool(troca))
    if not o.copia.resolve().name.startswith("_prova-"):
        sys.exit("so grava numa copia _prova-*")
    for n, campo in troca:
        f = c[n]
        d = bytearray(f.read_bytes())
        d[CAMPO] = campo
        novo = f.with_name(f.name + ".uvnovo")  # arquivo novo e troca de nome: a copia pode dividir o arquivo com outra
        novo.write_bytes(d)
        os.replace(novo, f)
    print(f"{len(troca)} gravadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""base_sem_mods.py - P87: monta, por atalhos, o jogo como era ANTES dos mods, para o historia_intacta.py comparar com a versao final. Nao abre nem muda o jogo.

  python3 ferramentas/base_sem_mods.py COPIA DESTINO [--manter EEFIXPACK EET]

COPIA e um jogo EET com mods; DESTINO nao pode existir. Arquivo que um mod tocou volta a guarda do primeiro que o tocou; sem guarda (novo, ou veio do .bif) fica de fora do override,
e o historia_intacta le o do .bif. O dialog.tlk e o da COPIA. Saida 0 = pronto; 2 = uso errado.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from historia_intacta import componentes, curto  # noqa: E402


def montar(copia, destino, manter):
    destino.mkdir(parents=True)
    for p in copia.iterdir():
        if p.name.lower() in ("chitin.key", "data", "lang", "dialog.tlk", "movies", "music"):
            os.symlink(p, destino / p.name)
    linhas = (copia / "WeiDU.log").read_bytes().decode("utf-8", "replace").splitlines()
    fica = [x for x in linhas if (m := re.match(r"~([^~]+)~", x)) and curto(m[1]) in manter]
    (destino / "WeiDU.log").write_text("\n".join(fica) + "\n", encoding="utf-8")
    (destino / "override").mkdir()
    primeira = {}
    for _, _, tocados in componentes(destino, copia)[0]:  # na ordem de instalacao
        for f, guarda in tocados.items():
            primeira.setdefault(f, guarda)
    n = [0, 0]
    for p in (copia / "override").iterdir():
        if p.name.upper() not in primeira:
            os.symlink(p, destino / "override" / p.name)
            n[0] += 1
    for f, guarda in primeira.items():
        if guarda and guarda.is_file():
            os.symlink(guarda, destino / "override" / f.lower())
            n[1] += 1
    return n[0], n[1], len(primeira) - n[1]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("copia", type=Path)
    p.add_argument("destino", type=Path)
    p.add_argument("--manter", nargs="+", default=["eefixpack", "eet"])
    a = p.parse_args(argv)
    if a.destino.exists() or not (a.copia / "WeiDU.log").is_file():
        p.error("DESTINO ja existe, ou COPIA nao tem WeiDU.log")
    print("iguais %d, devolvidos pela guarda %d, fora (novos ou do .bif) %d" % montar(a.copia.resolve(), a.destino, [x.lower() for x in a.manter]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

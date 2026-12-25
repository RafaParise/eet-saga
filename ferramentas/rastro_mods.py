#!/usr/bin/env python3
"""rastro_mods.py - qual mod trocou qual regra de um recurso? Lê as cópias de antes que o WeiDU guarda (só lê; 24/12/2026)

Cada componente guarda em .../backup/N/ o arquivo como estava ANTES dele (MAPPINGS.N) e lista o que criou (UNINSTALL.N).
Em ordem de instalação (WeiDU.log) isso refaz a história: original -> depois do mod A -> ... -> final.
  rastro_mods.py JOGO RECURSO.EXT [...]     uma linha por componente que tocou o arquivo
"""
import re
import sys
from collections import defaultdict
from pathlib import Path


def ordem(log):
    """[(pasta do mod, componente, nome)] na ordem do WeiDU.log"""
    return [(m[1].split("/")[0].lower(), int(m[2]), m[3].strip()) for m in
            re.finditer(r"^~([^~]+)~\s+#\d+\s+#(\d+)\s*(?://\s*(.*))?$", log.replace("\\", "/"), re.M)]


def pastas(jogo):
    """{(mod, componente): pasta da cópia de antes}"""
    out = {}
    for p in list(jogo.glob("*/backup/*")) + list(jogo.glob("weidu_external/backup/*/*")) + list(jogo.glob("weidu_external/*/backup/*")):
        if p.is_dir() and p.name.isdigit():
            mod = p.parent.name if p.parent.name != "backup" else p.parent.parent.name
            out[(mod.lower(), int(p.name))] = p
    return out


class Historia:
    def __init__(self, jogo):
        jogo = Path(jogo)
        self.passos, self.sem_copia = [], []
        dirs = pastas(jogo)
        for mod, comp, nome in ordem((jogo / "WeiDU.log").read_text(errors="replace")):
            d = dirs.get((mod, comp))
            if d is None:
                self.sem_copia.append((mod, comp))
                continue
            self.passos.append((mod, comp, nome, d))
        self.toques = defaultdict(list)
        for i, (_, comp, _, d) in enumerate(self.passos):
            antes = {x.name.lower(): x for x in d.iterdir() if x.is_file()}
            vistos = set()
            for lista in (f"MAPPINGS.{comp}", f"UNINSTALL.{comp}"):
                f = d / lista
                if f.is_file():
                    for m in re.finditer(r"override[/\\]([^\s\"/\\]+?\.\w{2,3})(?=TB#|\s|$)", f.read_text(errors="replace"), re.I):
                        vistos.add(m[1].lower())
            for n in vistos | set(antes):
                self.toques[n].append((i, antes.get(n)))

    def versoes(self, nome, original, final):
        """[(passo ou None, bytes)]: o original e o arquivo depois de cada componente que o tocou"""
        t = self.toques.get(nome.lower(), [])
        out = [(None, original)]
        for k, (i, _) in enumerate(t):
            prox = t[k + 1][1] if k + 1 < len(t) else None
            out.append((i, final if k + 1 == len(t) else prox.read_bytes() if prox else None))
        return out

    def rotulo(self, i):
        m, c, n, _ = self.passos[i]
        return f"{m} {c}: {n}"


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    h = Historia(sys.argv[1])
    for r in sys.argv[2:]:
        print(f"== {r}")
        for i, copia in h.toques.get(r.lower(), []):
            print("  ", h.rotulo(i), "| cópia de antes:", copia or "não havia no override")

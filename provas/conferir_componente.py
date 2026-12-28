#!/usr/bin/env python3
"""conferir_componente.py - o que um componente do univo_eet gravou é igual em duas cópias? Só lê (univo-core, 28/12/2026; pedido da EET para o 970)

Uso: python3 conferir_componente.py COPIA BASE [NUMERO]      NUMERO: o componente (970)
Compara, byte a byte, cada arquivo do override que o UNINSTALL do componente cita, nas duas. Nome e descrição de magia e item são números do dialog.tlk:
se só eles mudam, compara o texto. Componente posterior também mexe nesses arquivos: vale com as duas cópias prontas.
Saída 0 = iguais; 1 = diferença, dizendo qual; 2 = componente que não está numa delas.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(1, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from historia_intacta import tlk  # noqa: E402

TEXTOS = {".spl": (8, 12, 0x50, 0x54), ".itm": (8, 12, 0x50, 0x54)}


def lista(copia, n):
    f = copia / f"univo_eet/backup/{n}/UNINSTALL.{n}"
    if not f.is_file():
        return None
    nomes = (x.strip().replace("\\", "/").lower() for x in f.read_text(encoding="utf-8", errors="replace").splitlines())
    return {x.split("/", 1)[1] for x in nomes if x.startswith("override/")}


def solto(copia):
    return {p.name.lower(): p for p in (copia / "override").iterdir()}


def diferenca(a, b, ext, ta, tb):
    """'' = iguais; senão, o que difere"""
    if ext not in TEXTOS and a == b:
        return ""
    if ext not in TEXTOS or len(a) != len(b):
        return f"{len(a)} e {len(b)} bytes"
    x, y = bytearray(a), bytearray(b)
    for o in TEXTOS[ext]:
        i, j = (struct.unpack_from("<I", z, o)[0] for z in (a, b))
        if (ta[i] if i < len(ta) else None) != (tb[j] if j < len(tb) else None):
            return f"o texto em {o:#x} mudou (#{i} e #{j})"
        x[o:o + 4] = y[o:o + 4] = b"\0" * 4
    return "" if x == y else "conteúdo: " + ", ".join(hex(i) for i in range(len(x)) if x[i] != y[i])[:60]


def comparar(copia, base, n):
    la, lb = lista(copia, n), lista(base, n)
    if not la or not lb:
        print(f"SEM PROVA: o {n} não está em {copia.name if not la else base.name}")
        return 2
    a, b, ruim = solto(copia), solto(base), []
    ta, tb = (tlk(c / "lang/pt_BR/dialog.tlk") for c in (copia, base))
    for x in sorted(la | lb):
        if (x in a) != (x in b):
            ruim.append(f"{x}: só em {copia.name if x in a else base.name}")
        elif x in a and (d := diferenca(a[x].read_bytes(), b[x].read_bytes(), Path(x).suffix, ta, tb)):
            ruim.append(f"{x}: {d}")
    print(*ruim[:40], f"{n}: {len(la | lb)} arquivos, {len(ruim)} diferentes", sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    sys.exit(comparar(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3] if len(sys.argv) == 4 else "970"))

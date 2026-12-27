#!/usr/bin/env python3
"""provar_dragonspear_convidados.py - P227 e P283, numa COPIA com o 1650: na abertura do Siege of Dragonspear os dois convidados vao com a equipe?

Seis na equipe, mais o Minsc (vivo) e o Coran (morto logo antes, com um item so dele). Roda a cena do proprio jogo (BDSODTRN), que leva as seis vagas ao palacio (BD0103).
Uso: python3 provar_dragonspear_convidados.py COPIA DESTINO [--so-comparar]      ~3 min
Saida 0 = os dois estao no palacio, convidados, uma vez so, o Minsc vivo, o Coran morto e com o item; 1 = nao; 2 = sem prova
"""
import argparse
import os
import struct
import sys
from pathlib import Path

import provar_captura_morto as cm
import provar_ida_ao_vale as ida

cap = cm.cap
ev, FAMILIAR, CHEGA = cap.r.eval_, 3, "BD0103"


def fases():
    fs = cm.fases()
    i = next(i for i, x in enumerate(fs) if "K#TELBGT" in x[2])
    return [*fs[:i], (55000, True, ev("StartCutSceneMode()") + " " + ev('StartCutScene("BDSODTRN")')), *fs[i + 1:]]


def ler(save):
    """{equipe: {vaga: area}, MINSC e CORAN: [(area, alianca, morto?, tem o item?)] so dos convidados}; o original de cada um, na area dele, nao conta"""
    g = cap.v.gam_de(save).read_bytes()
    s = {"equipe": {}, "MINSC": [], "CORAN": []}
    for desloc in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, q + 4)
            b, area = g[co:co + ct], cap.p.c.txt(g[q + 0x18:q + 0x20]).upper()
            nome = cap.p.c.txt(b[0x280:0x2A0]).upper()
            if desloc == 0x20:
                s["equipe"][struct.unpack_from("<H", g, q + 2)[0]] = area
            elif nome in ("MINSC", "CORAN") and (b[0x270] == FAMILIAR or cap.ITEM.encode() in b):
                s[nome].append((area, b[0x270], bool(struct.unpack_from("<I", b, 0x20)[0] & 0x800), cap.ITEM.encode() in b))
    return s


def comparar(antes, depois):
    if len(antes["equipe"]) != 6 or [x[1:] for x in antes["MINSC"]] != [(FAMILIAR, False, False)] or [x[1:] for x in antes["CORAN"]] != [(FAMILIAR, True, True)]:
        return [f"SEM PROVA: antes deviam ser 6, o Minsc vivo e o Coran morto, convidados: {antes}"]
    if depois["equipe"].get(0) != CHEGA:
        return [f"SEM PROVA: a cena nao levou o protagonista a {CHEGA}: {depois['equipe']}"]
    ruim = []
    if set(depois["equipe"].values()) != {CHEGA} or len(depois["equipe"]) != 6:
        ruim.append(f"a equipe devia estar inteira em {CHEGA}: {depois['equipe']}")
    for q, certo in (("MINSC", (CHEGA, FAMILIAR, False, False)), ("CORAN", (CHEGA, FAMILIAR, True, True))):
        if depois[q] != [certo]:
            ruim.append(f"{q} devia chegar uma vez so (area, convidado, morto?, item?) {certo}: {depois[q]}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        ov = a.copia / "override"
        if not cap.convidados.serve(a.copia) or "uvConvAbreEscolha" not in (ov / "ui.menu").read_text(encoding="utf-8", errors="replace"):
            print("SEM PROVA: a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
            return 2
        os.environ["UVABRIU_SO"] = str(cap.convidados.compilar())
        a.base, a.equipe = ida.BASE, ida.equipe()
        cap.fases = fases  # lua() e passos() da EET leem dali
        item = ov / f"{cap.ITEM}.itm"
        try:
            item.write_bytes(next(x for x in ov.iterdir() if x.suffix.lower() == ".itm" and x.stat().st_size > 114).read_bytes())
            cap.p.jogar(a, cap.lua(), cap.passos(), 5)
        finally:
            item.unlink(missing_ok=True)
    s = [cap.v.ultimo(a.destino / "partida" / n) for n in cap.PARADAS]
    if not all(s):
        print("SEM PROVA: a partida nao gravou os dois saves")
        return 2
    antes, depois = map(ler, s)
    print("antes", antes, "\ndepois", depois)
    ruim = comparar(antes, depois)
    print(*ruim or [f"os dois convidados chegam a {CHEGA} com a equipe: o vivo vivo, o morto morto e com o que levava"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())

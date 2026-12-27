#!/usr/bin/env python3
"""provar_captura_morto.py - P283, numa COPIA com o 1650: o convidado que morreu antes da captura (Dragonspear > BG2) sai como os outros e nao perde o que levava.

E a provar_captura_convidado.py da EET com o Coran, 8o da equipe, morto logo antes do roteiro da passagem (K#TELBGT). A regua e a dela: o morto acaba como quem estava numa vaga.
Uso: python3 provar_captura_morto.py COPIA DESTINO [--so-comparar]      ~2 min
Saida 0 = isso; 1 = algo diferente; 2 = sem prova (ou ele nao estava morto antes)
"""
import struct
import sys
from pathlib import Path

import provar_ida_ao_vale as ida

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_captura_convidado as cap  # noqa: E402

originais = cap.fases


def fases():
    """a mesma partida, com a morte junto da ultima ordem antes do save"""
    fs = originais()
    i = next(i for i, x in enumerate(fs) if "uvQuem('dois')" in x[2])
    return [*fs[:i], (5000, True, fs[i][2] + " " + cap.r.eval_('Kill("CORAN")')), *fs[i + 1:]]


def morto(save, item=cap.ITEM):
    """quem leva o item da prova esta morto? None se ninguem o leva"""
    g = cap.v.gam_de(save).read_bytes()
    for desloc in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, q + 4)
            if item.encode() in g[co:co + ct]:
                return bool(struct.unpack_from("<I", g, co + 0x20)[0] & 0x800)
    return None


def main(argv):
    if len([x for x in argv if not x.startswith("-")]) != 2:
        print(__doc__)
        return 2
    cap.fases = fases
    destino = Path([x for x in argv if not x.startswith("-")][1])
    s = cap.main([*argv, "--base", str(ida.BASE), "--equipe", str(ida.equipe())])
    antes = cap.v.ultimo(destino / "partida/antes")
    estado = {n: morto(x) if x else None for n, x in (("antes", antes), ("bg2", cap.v.ultimo(destino / "partida/bg2")))}
    print("o Coran da prova, morto?", estado)
    if not estado["antes"]:
        print("SEM PROVA: ele devia estar morto, com o item, antes da captura")
        return 2
    return s


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

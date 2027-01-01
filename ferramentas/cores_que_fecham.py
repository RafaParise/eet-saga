#!/usr/bin/env python3
"""cores_que_fecham.py - efeito de cor com lugar ou gradiente que o motor nao tem fecha o jogo (IESDP, opcodes 7, 8, 9, 50, 51 e 52; 01/01/2027)

Le todo item, magia, efeito e ficha do jogo (override e compactados) e so le. Lugares que existem: 0-6 corpo, 0x10-0x16 arma, 0x20-0x26 escudo, 0x30-0x36 elmo, 0xFF tudo.
Gradiente (opcode 7): tem de caber na MPAL256 (um por linha da figura); com um RANDCOLR, o numero de 200 em diante sorteia.
Uso: python3 ferramentas/cores_que_fecham.py JOGO [--original PASTA]...   (~1 min)   com --original, o que ja era assim la sai contado a parte
Saida 0 = nenhum nosso; 1 = ha.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

COR = {7, 8, 9, 50, 51, 52}
LUGARES = {b + i for b in (0, 0x10, 0x20, 0x30) for i in range(7)} | {0xFF}


def efeitos(d, tipo):
    """[(opcode, parametro 1, parametro 2)] do arquivo"""
    if tipo == "eff":
        return [struct.unpack_from("<I", d, 0x10) + struct.unpack_from("<II", d, 0x1C)] if d[:4] == b"EFF " and len(d) >= 0x24 else []
    if tipo == "cre":
        if d[:8] != b"CRE V1.0" or len(d) < 0x2CC:
            return []
        o, n = struct.unpack_from("<II", d, 0x2C4)
        if d[0x33]:
            return [struct.unpack_from("<I", d, p + 8) + struct.unpack_from("<II", d, p + 0x14) for p in range(o, o + 264 * n, 264) if p + 264 <= len(d)]
        return [struct.unpack_from("<H", d, p) + struct.unpack_from("<II", d, p + 4) for p in range(o, o + 48 * n, 48) if p + 48 <= len(d)]
    if d[:4] not in (b"ITM ", b"SPL ") or len(d) < 0x72:
        return []
    o = struct.unpack_from("<I", d, 0x6A)[0]
    return [struct.unpack_from("<H", d, p) + struct.unpack_from("<II", d, p + 4) for p in range(o, len(d) - 47, 48)]


def ruins(lista, gradientes):
    """os efeitos de cor que o motor nao aguenta"""
    return [(op, a, b) for op, a, b in lista if op in COR and ((b & 0xFF) not in LUGARES or (op == 7 and not 0 <= a < gradientes))]


def varrer(copia):
    l = Leitor(copia)
    bmp = l.ler("mpal256", "bmp")
    g = 256 if not bmp else min(256, abs(struct.unpack_from("<i", bmp, 0x16)[0]))
    vistos, achados = 0, {}
    for t in ("itm", "spl", "eff", "cre"):
        for n in l.nomes(t):
            e = efeitos(l.ler(n, t) or b"", t)
            vistos += sum(x[0] in COR for x in e)
            if r := ruins(e, g):
                achados[n.lower(), t] = r
    return g, vistos, achados


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--original", type=Path, action="append", default=[])
    a = ap.parse_args(argv)
    g, vistos, achados = varrer(a.jogo)
    velhos = [varrer(o)[2] for o in a.original]
    nossos = {k: v for k, v in achados.items() if not any(x.get(k) == v for x in velhos)}
    for (n, t), v in sorted(nossos.items()):
        print(f"{n}.{t}: " + "; ".join(f"opcode {op}, cor {c}, lugar {b & 0xFF:#x}" for op, c, b in dict.fromkeys(v)))
    print(f"{g} gradientes; {vistos} efeitos de cor lidos; {len(achados)} arquivo(s) com cor que o motor nao tem; {len(achados) - len(nossos)} igual(is) no original")
    return int(bool(nossos))


if __name__ == "__main__":
    sys.exit(main())

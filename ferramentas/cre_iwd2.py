#!/usr/bin/env python3
"""cre_iwd2.py - le a criatura do Icewind Dale 2 (CRE V2.2) e a da saga (CRE V1.0) com os mesmos nomes de campo. So le.

Posicoes: IESDP, cre_v2.2 e cre_v1. Uso: python3 ferramentas/cre_iwd2.py JOGO [--iwd2 PASTA] 00sdog 00sorc ...
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# nome: (formato, posicao)
V22 = {"nome": ("i", 8), "xp": ("I", 0x14), "vida": ("H", 0x26), "anim": ("I", 0x28), "ca": ("h", 0x46), "ca_esm": ("h", 0x48), "ca_mis": ("h", 0x4a), "ca_per": ("h", 0x4c),
       "ca_cor": ("h", 0x4e), "bba": ("B", 0x50), "ataques": ("B", 0x51), "fort": ("B", 0x52), "refl": ("B", 0x53), "vont": ("B", 0x54), "r_fogo": ("b", 0x55), "r_frio": ("b", 0x56),
       "r_elet": ("b", 0x57), "r_acid": ("b", 0x58), "r_magia": ("b", 0x59), "r_corte": ("b", 0x5c), "r_esmaga": ("b", 0x5d), "r_perfura": ("b", 0x5e), "r_missil": ("b", 0x5f),
       "nivel": ("B", 0x8a), "for": ("B", 0x266), "int": ("B", 0x267), "sab": ("B", 0x268), "des": ("B", 0x269), "con": ("B", 0x26a), "car": ("B", 0x26b),
       "geral": ("B", 0x385), "raca": ("B", 0x386), "classe": ("B", 0x387), "sexo": ("B", 0x389), "tend": ("B", 0x38f)}
V1 = {"nome": ("i", 8), "xp": ("I", 0x14), "vida": ("H", 0x26), "anim": ("I", 0x28), "ca": ("h", 0x46), "ca_esm": ("h", 0x4a), "ca_mis": ("h", 0x4c), "ca_per": ("h", 0x4e),
      "ca_cor": ("h", 0x50), "tac0": ("b", 0x52), "ataques": ("B", 0x53), "s_morte": ("B", 0x54), "s_varinha": ("B", 0x55), "s_poli": ("B", 0x56), "s_sopro": ("B", 0x57), "s_magia": ("B", 0x58),
      "r_fogo": ("b", 0x59), "r_frio": ("b", 0x5a), "r_elet": ("b", 0x5b), "r_acid": ("b", 0x5c), "r_magia": ("b", 0x5d), "r_corte": ("b", 0x60), "r_esmaga": ("b", 0x61),
      "r_perfura": ("b", 0x62), "r_missil": ("b", 0x63), "nivel": ("B", 0x234), "for": ("B", 0x238), "int": ("B", 0x23a), "sab": ("B", 0x23b), "des": ("B", 0x23c), "con": ("B", 0x23d),
      "car": ("B", 0x23e), "geral": ("B", 0x271), "raca": ("B", 0x272), "classe": ("B", 0x273), "sexo": ("B", 0x275), "tend": ("B", 0x27b)}
ATQ = {6: .5, 7: 1.5, 8: 2.5, 9: 3.5, 10: 4.5}


def _rec(b):
    return b.split(b"\0")[0].decode("latin-1").lower()


def ler(d):
    v2 = d[4:8] == b"V2.2"
    if not v2 and d[4:8] != b"V1.0":
        raise ValueError(f"criatura {d[:8]!r}")
    c = {k: struct.unpack_from("<" + f, d, o)[0] for k, (f, o) in (V22 if v2 else V1).items()}
    c["scripts"] = [_rec(d[o:o + 8]) for o in ((0x1ac, 0x1b4, 0x274, 0x27c, 0x284, 0x28c, 0x294) if v2 else (0x248, 0x250, 0x258, 0x260, 0x268))]
    io, ino, slot, eo, en = (*struct.unpack_from("<II", d, 0x616 + 0), struct.unpack_from("<I", d, 0x612)[0], *struct.unpack_from("<II", d, 0x61e)) if v2 else \
        (*struct.unpack_from("<II", d, 0x2bc), struct.unpack_from("<I", d, 0x2b8)[0], *struct.unpack_from("<II", d, 0x2c4))
    c["itens"] = [_rec(d[io + 20 * i:io + 20 * i + 8]) for i in range(ino)]
    n = min((len(d) - slot) // 2, 50 if v2 else 38)
    c["lugares"] = {k: c["itens"][x] for k in range(n) if 0 <= (x := struct.unpack_from("<h", d, slot + 2 * k)[0]) < ino}
    c["v2"], c["efeitos"] = v2, []
    tam, desl = (0x108, 8) if d[0x33] else (0x30, 0)
    for i in range(en):
        p = eo + tam * i
        if d[0x33]:
            op, _al, _pw, a, b = struct.unpack_from("<IIIii", d, p + 8)
            c["efeitos"].append((op, a, b, _rec(d[p + 0x28:p + 0x30])))
        else:
            op, _t, _p, a, b = struct.unpack_from("<HBBii", d, p)
            c["efeitos"].append((op, a, b, _rec(d[p + 0x14:p + 0x1c])))
    return c


def resumo(n, c, nomes=()):
    nome = nomes[c["nome"]] if 0 <= c["nome"] < len(nomes) else c["nome"]
    ca = "/".join(str(c["ca" + x]) for x in ("", "_esm", "_mis", "_per", "_cor"))
    forca = f"bba {c['bba']} salva {c['fort']}/{c['refl']}/{c['vont']}" if c["v2"] else f"tac0 {c['tac0']} salva {c['s_morte']}/{c['s_varinha']}/{c['s_poli']}/{c['s_sopro']}/{c['s_magia']}"
    res = " ".join(f"{k[2:]}{v}" for k, v in c.items() if k.startswith("r_") and v)
    return (f"{n} '{nome}' anim {c['anim']:#x} nv {c['nivel']} vida {c['vida']} xp {c['xp']} ca {ca} {forca} atq {ATQ.get(c['ataques'], c['ataques'])} "
            f"F{c['for']} D{c['des']} C{c['con']} I{c['int']} S{c['sab']} | {res} | {c['geral']}/{c['raca']}/{c['classe']}/{c['sexo']}/{c['tend']:#x} | "
            f"{','.join(f'{k}:{v}' for k, v in c['lugares'].items())} | {[x for x in c['scripts'] if x and x != 'none']} | {c['efeitos'][:9]}")


def main(argv=None):
    from eet_ptbr import ler_tlk
    from lojas_itens import Leitor
    from magias_iwd2 import PROJETO, JogoIwd2
    from origem_override import TIPOS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("nomes", nargs="+")
    ap.add_argument("--iwd2", type=Path, default=PROJETO / "Icewind Dale 2")
    a = ap.parse_args(argv)
    l, j = Leitor(a.jogo), JogoIwd2(a.iwd2)
    t2, t1 = ler_tlk(a.iwd2 / "dialog.tlk"), ler_tlk(a.jogo / "lang" / "en_US" / "dialog.tlk")
    for n in a.nomes:
        d, e = j.conteudo(n, TIPOS["cre"]), l.ler(n, "cre")
        print("IWD2 ", resumo(n, ler(d), t2) if d else f"{n}: nao ha")
        if e:
            print("SAGA ", resumo(n, ler(e), t1))


if __name__ == "__main__":
    main()

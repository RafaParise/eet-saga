#!/usr/bin/env python3
"""proibicoes_perdidas.py - P341: que item um kit usa na saga e nao usava no jogo comprado (so le)

A fusao dos jogos troca o arquivo do BG1 pelo de mesmo nome do BG2, e as proibicoes de kit que o arquivo do BG1 tinha se perdem. Compara item por item, pelo nome do arquivo, e so conta o que muda para alguem:
a classe do kit usa o item, o kit usa na saga e o ORIGINAL proibia. Tambem lista (--corpo) toda armadura e escudo que um kit proibido de armadura (o Kensai) ainda veste, venha de onde vier.
Uso: python3 ferramentas/proibicoes_perdidas.py ORIGINAL SAGA [--corpo]      saida 1 = ha proibicao perdida (ou, com --corpo, peca que o Kensai veste)
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import juiz_classes as jc  # noqa: E402
import medir_classes as mc  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

CORPO = {2: "armadura", 12: "escudo", 41: "escudo", 47: "escudo", 49: "escudo", 53: "escudo", **dict.fromkeys(range(60, 69), "armadura")}
KENSAI = 4
DECIDIDO = {"brac18": "a versao do BG2 comprado, que todos usam"}  # pergaminho (categoria 11): as escolas proibidas seguem o livro, no escolas_proibidas.tph


def serve(d):
    """item que se larga"""
    return d[:4] == b"ITM " and len(d) >= 0x72 and struct.unpack_from("<I", d, 0x18)[0] & 4


def perdidas(antes, agora, kits):
    """os kits que usam o item agora e nao usavam; kits = [(nome, bit da classe, mascara)]"""
    return [k for k, bit, m in kits if jc.usavel(agora, bit, m) and not jc.usavel(antes, bit, m)]


def de_dono(d):
    """so uma pessoa usa (efeito 319 pelo nome)"""
    o, (ini, n) = struct.unpack_from("<I", d, 0x6A)[0], struct.unpack_from("<HH", d, 0x6E)
    return any(struct.unpack_from("<H", d, p)[0] == 319 and struct.unpack_from("<I", d, p + 8)[0] in (10, 11) for p in range(o + 48 * ini, min(o + 48 * (ini + n), len(d) - 47), 48))


def da_armadura(d):
    """da classe de armadura (efeito 0 de vestir): a roupa que nao protege o Kensai pode"""
    o, (ini, n) = struct.unpack_from("<I", d, 0x6A)[0], struct.unpack_from("<HH", d, 0x6E)
    return any(struct.unpack_from("<H", d, p)[0] == 0 for p in range(o + 48 * ini, min(o + 48 * (ini + n), len(d) - 47), 48))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original", type=Path)
    ap.add_argument("saga", type=Path)
    ap.add_argument("--corpo", action="store_true")
    a = ap.parse_args(argv)
    x, y = Leitor(a.original), Leitor(a.saga)
    kits = [(r["ROWNAME"].upper(), jc.BIT[mc.PURAS[int(r["CLASS"])]], int(r["UNUSABLE"], 16)) for r in mc.ler_2da(y.ler("kitlist", "2da").decode("latin-1"))[1].values()
            if r.get("CLASS", "*").isdigit() and int(r["CLASS"]) in mc.PURAS and r["UNUSABLE"].startswith("0x")]
    nome = lambda d: (y.txt(struct.unpack_from("<i", d, 12)[0]) or y.txt(struct.unpack_from("<i", d, 8)[0]) or "").replace("\n", " ")  # noqa: E731
    n = 0
    for i in sorted(set(x.nomes("itm")) & set(y.nomes("itm"))):
        antes, agora = x.ler(i, "itm") or b"", y.ler(i, "itm") or b""
        if i not in DECIDIDO and serve(antes) and serve(agora) and struct.unpack_from("<H", agora, 0x1C)[0] != 11 and (k := perdidas(antes, agora, kits)):
            n += 1
            print(f"{i:9}{nome(agora)[:40]:41}{', '.join(k)}")
    print(f"{n} item(ns) com proibicao perdida")
    if a.corpo:
        v = [(i, CORPO[c], nome(d)) for i in sorted(y.nomes("itm")) if serve(d := y.ler(i, "itm") or b"") and (c := struct.unpack_from("<H", d, 0x1C)[0]) in CORPO and jc.usavel(d, jc.BIT["FIGHTER"], KENSAI)
             and da_armadura(d) and not de_dono(d) and nome(d)]
        for z in v:
            print(f"KENSAI veste {z[0]:9}{z[1]:9}{z[2]}")
        print(f"{len(v)} peca(s) que o Kensai veste")
        n += len(v)
    return int(bool(n))


if __name__ == "__main__":
    sys.exit(main())

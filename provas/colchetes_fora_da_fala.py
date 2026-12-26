#!/usr/bin/env python3
"""colchetes_fora_da_fala.py - P19: onde ha texto entre colchetes FORA da conversa (diario, item e livro, magia, tela de capitulo, tabela)? So le o jogo. (pc-linux, 25/12/2026)

O motor esconde "[...]" na conversa (provar_colchetes.py). Aqui se acha cada texto com colchete que chega a outra tela, para olhar em jogo os que existem.
Uso: python3 colchetes_fora_da_fala.py JOGO [--tudo]      saida 0 = nenhum; 1 = ha texto a olhar
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_talentos as t

SINAL = re.compile(r"(?<!\\)\[[^\[\]]{2,}\]")  # \[ e colchete de proposito
TIPOS = {"dlg": 0x3F3, "itm": 0x3ED, "spl": 0x3EE, "bcs": 0x3EF, "2da": 0x3F4, "ids": 0x3F0}


def acoes_diario(ids):
    """numeros das acoes que escrevem no diario, lidos do ACTION.IDS"""
    return {int(n, 0) for n, nome in re.findall(r"^\s*(\d+|0x[0-9a-fA-F]+)\s+(\w+)\(", ids, re.M) if "journal" in nome.lower() or "questdone" in nome.lower()}


def do_item(b):
    """textos que a janela do item mostra (nome e descricao, sem e com identificar); livro e item com descricao"""
    return [struct.unpack_from("<i", b, o)[0] for o in (0x08, 0x0C, 0x50, 0x54)] if len(b) >= 0x72 else []


def da_magia(b):
    return [struct.unpack_from("<i", b, o)[0] for o in (0x08, 0x50)] if len(b) >= 0x72 else []


def do_dialogo(b):
    """entradas de diario das respostas (marca 0x10)"""
    if b[:4] != b"DLG " or len(b) < 0x30:
        return []
    n, o = struct.unpack_from("<II", b, 0x10)
    return [struct.unpack_from("<i", b, i + 8)[0] for i in range(o, o + 32 * n, 32) if i + 32 <= len(b) and struct.unpack_from("<I", b, i)[0] & 0x10]


def do_roteiro(b, acoes):
    return [int(v) for a, v in re.findall(r"AC\s+(\d+)OB.*?OB\s+OB.*?OB\s+OB.*?OB\s+(-?\d+)", b.decode("latin-1"), re.S) if int(a) in acoes]


def da_tabela(b):
    return [int(v) for v in re.findall(r"(?<!\S)\d{4,6}(?!\S)", b.decode("latin-1"))]


def varrer(x):
    """{lugar: {numero do texto: [arquivos]}}"""
    t.mm.gm.TIPOS.update(TIPOS)
    ids = x.ler("action", "ids").decode("latin-1")
    acoes = acoes_diario(ids)
    com = {i for i, z in enumerate(x.tlk) if z and SINAL.search(z)}
    modos = {"item e livro": ("itm", do_item), "magia": ("spl", da_magia), "diario (conversa)": ("dlg", do_dialogo),
             "diario (roteiro)": ("bcs", lambda b: do_roteiro(b, acoes)), "tabela 2DA": ("2da", da_tabela)}
    out, lidos = {}, {}
    for lugar, (ext, f) in modos.items():
        d = out[lugar] = {}
        nomes = x.nomes(ext)
        refs = 0
        for n in nomes:
            for s in f(x.ler(n, ext)):
                refs += 1
                if s in com:
                    d.setdefault(s, []).append(n)
        lidos[lugar] = (len(nomes), refs)
    return com, out, lidos, acoes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--tudo", action="store_true")
    o = ap.parse_args(argv)
    x = t.mm.gm.Leitor(o.jogo.resolve())
    com, achado, lidos, acoes = varrer(x)
    print(f"{len(com)} textos com colchete no jogo; acoes de diario: {sorted(acoes)}")
    for lugar, d in achado.items():
        print(f"\n{lugar}: {lidos[lugar][0]} arquivos, {lidos[lugar][1]} textos lidos, {len(d)} com colchete")
        for s, onde in sorted(d.items())[: None if o.tudo else 15]:
            print(f"  {s} {'/'.join(sorted(set(onde))[:4])}: {' '.join(SINAL.findall(x.tlk[s]))[:140]}")
    return int(any(achado.values()))


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""descricoes_magias.py - P174 da EET (iwd2-descricoes): magia de mago ou clerigo com descricao errada que o jogador ALCANCA (parise-linux, 30/12/2026). So le.

Errada = vazia, sem ficha (Nivel, Alcance, Duracao...) ou ficha de magia com outro nome (artigo, preposicao e pontuacao nao contam).
Alcanca = SPWI ou SPPR de circulo (entra sozinha na lista), pergaminho que ensina (opcode 147), loja, tabela ou Lua que cita. A que esta no HIDESPL.2da e escondida: nao conta; o SPELDESC.2da cita todas: nao vale como caminho.
Le as magias da pasta override; as que so estao nos BIFs do jogo original ficam de fora.
As magias do Icewind Dale 2 quase todas chegam ao jogador com outro nome de arquivo: medir so as iw* da 0 sem provar nada.
Uso: python3 descricoes_magias.py COPIA [--todas]     saida 0 = nenhuma; 1 = ha; 2 = falta dado. --todas mostra tambem as que o jogador nao alcanca
"""
import argparse
import re
import struct
import sys
from pathlib import Path

from gerar_itens_iwd2 import ler_tlk

FICHA = re.compile(r"N[íi]vel|Alcance|Dura[çc][ãa]o|Tempo de Lan")


LISTA = re.compile(r"SPWI[1-9]\d\d|SPPR[1-7]\d\d")
NAO_E_CAMINHO = {"SPELDESC.2DA", "HIDESPL.2DA", "ITEM_USE.2DA"}  # a ultima cita item, e ha item com o mesmo nome de magia


def miolo(x):
    """as palavras que contam, em ordem: sem pontuacao nem palavra de uma ou duas letras"""
    return " " + " ".join(w for w in re.findall(r"\w+", x.lower()) if len(w) > 2) + " "


def defeito(nome, texto):
    if not texto.strip():
        return "vazia"
    if not FICHA.search(texto):
        return "sem ficha"
    return "" if miolo(nome) in miolo(texto[:200]) else "ficha com outro nome"


def magias(override, textos):
    """{resref: (nome, defeito)} das magias de mago (1) e clerigo (2)"""
    out = {}
    for p in sorted(override.iterdir()):
        if p.suffix.lower() != ".spl":
            continue
        b = p.read_bytes()
        if len(b) < 0x72 or struct.unpack_from("<H", b, 0x1C)[0] not in (1, 2):
            continue
        n, d = struct.unpack_from("<i", b, 8)[0], struct.unpack_from("<i", b, 0x50)[0]
        if 0 < n < len(textos):
            out[p.stem.upper()] = (textos[n], defeito(textos[n], textos[d] if 0 <= d < len(textos) else ""))
    return out


def ensina(b):
    """magias que o item ensina"""
    fe, = struct.unpack_from("<I", b, 0x6A)
    return {b[i + 20:i + 28].split(b"\0")[0].decode("latin1").upper() for i in range(fe, len(b) - 47, 48) if struct.unpack_from("<H", b, i)[0] == 147}


def servicos(b):
    """magias que o templo lanca (so elas: a loja tambem cita itens)"""
    o, n = struct.unpack_from("<II", b, 0x70)
    return {b[o + 12 * i:o + 12 * i + 8].split(b"\0")[0].decode("latin1").upper() for i in range(n)}


def alcancadas(override, nomes):
    """{resref: [arquivo por onde o jogador chega nela]}"""
    nomes = set(nomes)
    arqs = {p.name.upper(): p for p in sorted(override.iterdir())}
    palavras = lambda p: {w.decode("latin1").upper() for w in re.findall(rb"[\w#!%&-]+", p.read_bytes())}  # noqa: E731
    escondidas = palavras(arqs["HIDESPL.2DA"]) if "HIDESPL.2DA" in arqs else set()
    out = {n: ["lista de magias"] for n in nomes - escondidas if LISTA.fullmatch(n)}
    for nome, p in arqs.items():
        if nome in NAO_E_CAMINHO:
            continue
        e = p.suffix.lower()
        if e == ".itm" and p.stat().st_size >= 0x72:
            achou = ensina(p.read_bytes()) & nomes
        elif e == ".sto" and p.stat().st_size >= 0x78:
            achou = servicos(p.read_bytes()) & nomes
        elif e in (".2da", ".lua", ".menu"):
            achou = palavras(p) & nomes
        else:
            continue
        for n in achou - escondidas:
            out.setdefault(n, []).append(p.name)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--todas", action="store_true")
    a = ap.parse_args(argv)
    try:
        todas = magias(a.copia / "override", ler_tlk(a.copia / "lang/pt_BR/dialog.tlk"))
    except OSError as e:
        print(f"falta dado: {e}", file=sys.stderr)
        return 2
    if not todas:
        print("falta dado: nenhuma magia na copia", file=sys.stderr)
        return 2
    ruins = {k: v for k, v in todas.items() if v[1]}
    por = alcancadas(a.copia / "override", list(ruins))
    for k, (nome, d) in ruins.items():
        if k in por or a.todas:
            print(k, nome, d, por.get(k, ["o jogador nao alcanca"])[:4], sep=" | ")
    print(f"{len(todas)} magias, {len(ruins)} com descricao errada, {len(por)} que o jogador alcanca")
    return 1 if por else 0


if __name__ == "__main__":
    sys.exit(main())

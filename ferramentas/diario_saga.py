#!/usr/bin/env python3
"""diario_saga.py - P232: o que esta anotado (diario, notas de mapa, textos escritos pelo jogador) antes e depois de cada passagem. So le saves.

  python3 diario_saga.py contar SAVE                  o que ha num save
  python3 diario_saga.py comparar ANTES DEPOIS [...]  o que se perdeu de um para o outro, na ordem dada
  python3 diario_saga.py marcar SAVE DESTINO          copia do save com anotacoes de prova: uma de cada secao, texto do jogador no diario e no mapa

SAVE e a pasta com BALDUR.gam e BALDUR.SAV. Saida 0 = nada se perdeu; 1 = perdeu; 2 = nao da para dizer (antes sem nada anotado).

Onde o motor guarda (lido no executavel e em saves, 26/12/2026): diario no .gam, 12 bytes por anotacao (texto, hora, capitulo, lida por, secao, origem), quantidade em 0x4C e inicio em 0x50;
notas de mapa em cada .ARE do .SAV, 52 bytes (x, y, texto, origem, cor), inicio em 0xC4 e quantidade em 0xC8; texto do jogador no DEFAULT.TOH do .SAV, com numero a partir de 3000000.
"""
import argparse
import itertools
import shutil
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from provar_passagem import arquivo, ler_sav  # noqa: E402

DO_JOGADOR = 3000000
SECOES = {0: "do jogador", 1: "missao", 2: "concluida", 4: "historia"}
CABE = 20  # os textos do .TOH se contam a partir daqui


def ler_toh(b):
    """{numero: texto}"""
    n, o = struct.unpack_from("<II", b, 12)
    out = {}
    for i in range(n):
        ref, onde = struct.unpack_from("<II", b, o + 8 * i)
        onde += CABE
        out[ref] = b[onde:b.index(b"\0", onde)].decode("utf-8", "replace")
    return out


def fazer_toh(cab, textos):
    dados, idx, onde = b"", b"", 8 * len(textos)
    for ref, t in textos.items():
        idx += struct.pack("<II", ref, onde + len(dados))
        dados += t.encode("utf-8") + b"\0"
    return cab[:12] + struct.pack("<II", len(textos), CABE) + idx + dados


def fazer_sav(arquivos):
    out = b"SAV V1.0"
    for nome, b in arquivos.items():
        z, n = zlib.compress(b), nome.encode("latin1") + b"\0"
        out += struct.pack("<I", len(n)) + n + struct.pack("<II", len(b), len(z)) + z
    return out


def ler(pasta):
    """{diario: {numero: (secao, capitulo, texto do jogador ou None)}, mapa: {(area, x, y): (numero, cor, texto)}}"""
    g, s = arquivo(pasta, "baldur.gam").read_bytes(), ler_sav(arquivo(pasta, "baldur.sav").read_bytes())
    toh = ler_toh(s["DEFAULT.TOH"]) if len(s.get("DEFAULT.TOH", b"")) >= CABE else {}
    n, o = struct.unpack_from("<II", g, 0x4C)
    diario, mapa = {}, {}
    for i in range(n):
        ref, _hora, cap, _lida, secao, _de = struct.unpack_from("<IIBBBB", g, o + 12 * i)
        diario[ref] = (secao, cap, toh.get(ref))
    for nome, b in s.items():
        if nome.endswith(".ARE"):
            o, n = struct.unpack_from("<II", b, 0xC4)
            for i in range(n):
                x, y, ref, _de, cor = struct.unpack_from("<HHIHH", b, o + 52 * i)
                mapa[nome[:-4], x, y] = (ref, cor, toh.get(ref))
    return {"diario": diario, "mapa": mapa}


def total(s):
    meus = [t for *_, t in [*s["diario"].values(), *s["mapa"].values()] if t is not None]
    return {"diario": len(s["diario"]), "notas de mapa": len(s["mapa"]), "textos do jogador": len(meus)}


def comparar(a, b):
    """[o que se perdeu de `a` para `b`]. Missao que passa a concluida nao e perda, nem a historia que o jogo reescreve como missao (o capitao Hedron, 284474, 26/12); voltar de concluida para aberta e"""
    ruim = []
    for ref, (secao, cap, t) in a["diario"].items():
        quem = f"diario {ref} ({SECOES.get(secao, secao)}, capitulo {cap})"
        if ref not in b["diario"]:
            # o numero do texto do jogador pode mudar na passagem; o texto nao
            if t is None or t not in [y for *_, y in b["diario"].values()]:
                ruim.append(f"{quem} sumiu" + (f": {t[:60]!r}" if t else ""))
            continue
        nova, _, u = b["diario"][ref]
        if t is not None and u != t:
            ruim.append(f"{quem} perdeu o texto do jogador: {t[:60]!r}")
        if nova != secao and (secao, nova) not in ((1, 2), (4, 1)):
            ruim.append(f"{quem} mudou para {SECOES.get(nova, nova)}")
    for (area, x, y), (ref, cor, t) in a["mapa"].items():
        quem = f"mapa {area} ({x}, {y})"
        if (area, x, y) not in b["mapa"]:
            ruim.append(f"{quem} sumiu: {t[:60]!r}" if t else f"{quem} sumiu: texto {ref}")
            continue
        r2, c2, u = b["mapa"][area, x, y]
        if u != t or (t is None and r2 != ref):
            ruim.append(f"{quem} trocou de texto")
        elif c2 != cor:
            ruim.append(f"{quem} trocou de cor")
    return ruim


def marcar(pasta, destino, refs=(48392, 214157, 270641)):
    """copia de `pasta` com uma anotacao de cada secao, uma escrita e uma emendada pelo jogador, e uma nota dele em cada area guardada"""
    if destino.exists():
        sys.exit(f"{destino} ja existe")
    shutil.copytree(pasta, destino)
    fg, fs = arquivo(destino, "baldur.gam"), arquivo(destino, "baldur.sav")
    g, s = bytearray(fg.read_bytes()), ler_sav(fs.read_bytes())
    toh = s["DEFAULT.TOH"]
    textos = ler_toh(toh)
    livre = max([DO_JOGADOR, *textos]) + 1 if max(textos, default=0) < DO_JOGADOR * 2 else max([DO_JOGADOR, *(r for r in textos if DO_JOGADOR <= r < DO_JOGADOR * 2)]) + 1
    n, o = struct.unpack_from("<II", g, 0x4C)
    hora, cap, lida = struct.unpack_from("<IBB", g, o + 12 * (n - 1) + 4) if n else (0, 0, 255)
    ja = {struct.unpack_from("<I", g, o + 12 * i)[0] for i in range(n)}
    novas = [(r, sec) for r, sec in zip(refs, itertools.cycle((1, 2, 4))) if r not in ja]
    novas.append((livre, 0))
    textos[livre] = "UVPROVA nota do jogador no diario"
    if novas[0][0] in refs:
        textos[novas[0][0]] = "UVPROVA anotacao do jogo emendada pelo jogador"
    bloco = b"".join(struct.pack("<IIBBBB", r, hora, cap, lida, sec, 255) for r, sec in novas)
    fim = o + 12 * n
    g[fim:fim] = bloco
    struct.pack_into("<I", g, 0x4C, n + len(novas))
    for z in (0x20, 0x28, 0x30, 0x38, 0x48, 0x68, 0x6C, 0x78):  # as posicoes do cabecalho; 0xFFFFFFFF = nao ha
        v = struct.unpack_from("<I", g, z)[0]
        if fim <= v <= len(g):
            struct.pack_into("<I", g, z, v + len(bloco))
    for z in (0x20, 0x30):  # cada pessoa guarda a posicao absoluta da ficha dela
        onde, quantas = struct.unpack_from("<II", g, z)
        for k in range(quantas):
            v = struct.unpack_from("<I", g, onde + 352 * k + 4)[0]
            if fim <= v < len(g):
                struct.pack_into("<I", g, onde + 352 * k + 4, v + len(bloco))
    for k, nome in enumerate([x for x in s if x.endswith(".ARE")], 1):
        a = bytearray(s[nome])
        o, n = struct.unpack_from("<II", a, 0xC4)
        velhas = bytes(a[o:o + 52 * n])
        nota = bytearray(52)
        struct.pack_into("<HHIHH", nota, 0, 100 + k, 100, livre + k, 1, 3)
        textos[livre + k] = f"UVPROVA nota do jogador no mapa {nome[:-4]}"
        struct.pack_into("<II", a, 0xC4, len(a), n + 1)
        s[nome] = bytes(a) + velhas + bytes(nota)
    s["DEFAULT.TOH"] = fazer_toh(toh, textos)
    fg.write_bytes(g)
    fs.write_bytes(fazer_sav(s))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=("contar", "comparar", "marcar"))
    ap.add_argument("saves", type=Path, nargs="+")
    o = ap.parse_args(argv)
    if o.acao == "marcar":
        marcar(*o.saves)
        o.saves = o.saves[1:]
    lidos = [ler(p) for p in o.saves]
    for p, s in zip(o.saves, lidos):
        print(f"{p.parent.name}/{p.name}:", ", ".join(f"{n} {q}" for q, n in total(s).items()))
    if o.acao != "comparar":
        return 0
    if len(lidos) < 2 or not lidos[0]["diario"]:
        print("sem prova: falta o segundo save, ou o primeiro nao tem nada anotado")
        return 2
    perdas = 0
    for p, a, b in zip(o.saves[1:], lidos, lidos[1:]):
        for x in comparar(a, b):
            perdas += 1
            print(f"PERDA ate {p.parent.name}: {x}")
    print(f"{perdas} perda(s) em {len(lidos) - 1} passagem(ns)")
    return min(perdas, 1)


if __name__ == "__main__":
    sys.exit(main())

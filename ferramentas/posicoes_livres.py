#!/usr/bin/env python3
"""posicoes_livres.py - onde cabe gente parada numa area do jogo (so le, nunca escreve no jogo).

Pedido do Rafael de 22/12/2026: docs/PERSONAGENS-NA-ESTALAGEM.md.
Le o mapa de busca (AREAsr.bmp, 1 ponto = 16x12 do jogo), os atores da area e os de baldur.gam, passagens e baus. Cada posicao sugerida:
chao livre com folga em volta, ligada a entrada, longe de gente, bau e passagem, e que nao tranca o caminho de nada que se alcancava antes.
Uso: python3 ferramentas/posicoes_livres.py PASTA_DO_JOGO bg2301=5 bg2302=8 [--perto bg2302=700,600] [--json ARQ] [--mapa]
"""
import argparse
import collections
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

LX, LY = 16, 12
BLOQUEADO = {0, 8, 10, 12, 13}  # obstaculos, parede, agua funda, telhado
SAIDA = 14
ENTRE = 60        # distancia minima entre duas pessoas, em pontos do jogo
LONGE_BAU = 40
LONGE_PASSAGEM = 50


def ler_busca(b):
    """BMP de 4 ou 8 bits sem compressao -> linhas de cima para baixo com o indice da cor."""
    if b[:2] != b"BM":
        raise ValueError("mapa de busca sem assinatura BM")
    inicio = struct.unpack_from("<I", b, 10)[0]
    larg, alt, _, bits, comp = struct.unpack_from("<iiHHI", b, 18)
    if bits not in (4, 8) or comp:
        raise ValueError(f"mapa de busca de {bits} bits, compressao {comp}: nao sei ler")
    passo = (larg * bits + 31) // 32 * 4
    linhas = []
    for y in range(abs(alt)):
        l = b[inicio + passo * y:inicio + passo * (y + 1)]
        linhas.append([l[x] if bits == 8 else (l[x // 2] >> (0 if x % 2 else 4)) & 15 for x in range(larg)])
    return linhas if alt < 0 else linhas[::-1]


def ler_area(d):
    """pessoas, passagens (caixas), entradas e baus de um .are"""
    p, n = struct.unpack_from("<IH", d, 0x54)
    gente = [struct.unpack_from("<HH", d, p + 272 * i + 0x20) for i in range(n)]
    n, p = struct.unpack_from("<HI", d, 0x5A)
    caixas = [struct.unpack_from("<4H", d, p + 196 * i + 0x22) for i in range(n)
              if struct.unpack_from("<H", d, p + 196 * i + 0x20)[0] != 1]  # 1 = so texto
    p, n = struct.unpack_from("<II", d, 0x68)
    entradas = [struct.unpack_from("<HH", d, p + 104 * i + 32) for i in range(n)]
    p, n = struct.unpack_from("<IH", d, 0x70)
    baus = [struct.unpack_from("<HH", d, p + 192 * i + 32) for i in range(n)]
    return {"gente": gente, "caixas": caixas, "entradas": entradas, "baus": baus}


def gente_do_gam(g, area):
    p, n = struct.unpack_from("<II", g, 0x30)
    return [struct.unpack_from("<HH", g, p + 352 * i + 32) for i in range(n) if res(g[p + 352 * i + 24:p + 352 * i + 32]) == area]


def vizinhos(c):
    x, y = c
    return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))


def corpo(c):
    """casas que uma pessoa parada ocupa"""
    return {c, *vizinhos(c)}


def alcance(livre, inicio):
    vistos, fila = set(inicio), collections.deque(inicio)
    while fila:
        for v in vizinhos(fila.popleft()):
            if v in livre and v not in vistos:
                vistos.add(v)
                fila.append(v)
    return vistos


def centro(c):
    return c[0] * LX + LX // 2, c[1] * LY + LY // 2


def dist(a, b):
    """distancia na tela, com a vertical corrigida pela perspectiva (16x12)"""
    return ((a[0] - b[0]) ** 2 + ((a[1] - b[1]) * LX / LY) ** 2) ** 0.5


def fora_da_caixa(p, cx, folga):
    return not (cx[0] - folga <= p[0] <= cx[2] + folga and cx[1] - folga <= p[1] <= cx[3] + folga)


def candidatas(busca, area):
    """(casas onde da para parar, casas alcancadas da entrada, entradas)"""
    livre = {(x, y) for y, l in enumerate(busca) for x, v in enumerate(l) if v not in BLOQUEADO}
    if not area["entradas"]:
        raise ValueError("area sem entrada: nao da para saber o que se alcanca")
    ocupadas = set().union(*(corpo((x // LX, y // LY)) for x, y in area["gente"]))
    entradas = [min(livre, key=lambda c: dist(centro(c), e)) for e in area["entradas"]]
    base = alcance(livre - ocupadas | set(entradas), entradas[:1])
    cand = []
    for c in sorted(base):
        p = centro(c)
        folga = {(c[0] + i, c[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
        if (folga <= base and busca[c[1]][c[0]] != SAIDA
                and all(dist(p, g) >= ENTRE for g in area["gente"])
                and all(dist(p, b) >= LONGE_BAU for b in area["baus"])
                and all(dist(p, e) >= LONGE_PASSAGEM for e in area["entradas"])
                and all(fora_da_caixa(p, cx, 24) for cx in area["caixas"])):
            cand.append(c)
    return cand, base, entradas


def escolher(busca, area, quantos, perto=None):
    """(posicoes, candidatas): ate `quantos` pontos, juntos em volta do ponto mais aberto (ou de `perto`)."""
    cand, base, entradas = candidatas(busca, area)
    if not cand:
        return [], 0
    if perto is None:
        perto = centro(max(cand, key=lambda c: sum(dist(centro(c), centro(o)) < 150 for o in cand)))
    postos, tomadas = [], set()
    for c in sorted(cand, key=lambda c: dist(centro(c), perto)):
        if len(postos) == quantos:
            break
        if any(dist(centro(c), p) < ENTRE for p in postos):
            continue
        novas = tomadas | corpo(c)
        resto = base - novas
        if alcance(resto, entradas[:1]) != resto:  # alguem ficaria trancado
            continue
        tomadas = novas
        postos.append(centro(c))
    return postos, len(cand)


def desenhar(busca, area, postos):
    marcas = {}
    for letra, pontos in (("e", area["entradas"]), ("b", area["baus"]), ("o", area["gente"])):
        marcas.update({(x // LX, y // LY): letra for x, y in pontos})
    marcas.update({(x // LX, y // LY): "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i % 26] for i, (x, y) in enumerate(postos)})
    return "\n".join("".join(marcas.get((x, y), "#" if v in BLOQUEADO else ".") for x, v in enumerate(l)).rstrip()
                     for y, l in enumerate(busca))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("areas", nargs="+", metavar="AREA=QUANTOS")
    ap.add_argument("--perto", action="append", default=[], metavar="AREA=X,Y")
    ap.add_argument("--json")
    ap.add_argument("--mapa", action="store_true", help="desenha a sala em texto")
    a = ap.parse_args(argv)
    perto = {k.lower(): tuple(map(int, v.split(","))) for k, v in (p.split("=") for p in a.perto)}
    l = Leitor(a.pasta)
    gam, saida, falta = l.ler("baldur", "gam"), {}, 0
    for pedido in a.areas:
        nome, _, q = pedido.lower().partition("=")
        q = int(q or 1)
        are, bmp = l.ler(nome, "are"), l.ler(nome + "sr", "bmp")
        if not are or not bmp:
            print(f"{nome}: area ou mapa de busca nao encontrado")
            falta += 1
            continue
        area = ler_area(are)
        area["gente"] += gente_do_gam(gam, nome)
        busca = ler_busca(bmp)
        postos, n = escolher(busca, area, q, perto.get(nome))
        saida[nome] = postos
        falta += len(postos) < q
        print(f"{nome}: {len(postos)} de {q} (candidatas {n}): " + " ".join(f"{x},{y}" for x, y in postos))
        if a.mapa:
            print(desenhar(busca, area, postos))
    if a.json:
        Path(a.json).write_text(json.dumps(saida, indent=1), encoding="utf-8")
    return 1 if falta else 0


if __name__ == "__main__":
    sys.exit(main())

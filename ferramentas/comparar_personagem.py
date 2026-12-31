#!/usr/bin/env python3
"""comparar_personagem.py - segue cada personagem CRIADO pelos saves e mostra o que mudou nele (so le, nunca escreve).

Pedido do Rafael de 22/12/2026: docs/EQUIPE-CRIADA.md (status quebrado depois de dispensar, salvar, recarregar e chamar de volta).
Uso: python3 ferramentas/comparar_personagem.py PASTA_DE_SAVES [--nome TRECHO]
"""
import argparse
import collections
import os
import re
import struct
import sys
from pathlib import Path


def txt(b):
    return b.split(b"\0")[0].decode("latin-1")


def prontas(c, mo, mn):
    """as magias prontas; de mago e sacerdote, cada uma conta no maximo as vagas do nivel: o que passa e sobra velha do save, que o motor limpa sozinho
    (27/12: 4 conhecidas x 6 vagas, 28 no save-base e 24 na volta do Vale, e a prova acusava perda)"""
    todas = [txt(c[mo + 12 * i:mo + 12 * i + 8]).upper() for i in range(mn)]
    o, n = struct.unpack_from("<II", c, 0x2A8)
    for i in range(n):
        _nivel, _base, vagas, tipo, ini, q = struct.unpack_from("<HHHHII", c, o + 16 * i)
        if tipo in (0, 1) and vagas:
            conta = collections.Counter()
            for k in range(ini, min(ini + q, mn)):
                conta[todas[k]] += 1
                if conta[todas[k]] > vagas:
                    todas[k] = None
    return collections.Counter(x for x in todas if x)


def ler_cre(c):
    """vida, niveis, atributos, magias/especiais que se sabem e que estao memorizadas, efeitos gravados"""
    if c[:8] != b"CRE V1.0":
        raise ValueError("ficha que nao e CRE V1.0")
    v2 = c[0x33]
    ko, kn = struct.unpack_from("<II", c, 0x2A0)
    mo, mn = struct.unpack_from("<II", c, 0x2B0)
    eo, en = struct.unpack_from("<II", c, 0x2C4)
    sabe = collections.Counter(txt(c[ko + 12 * i:ko + 12 * i + 8]).upper() for i in range(kn))
    memo = prontas(c, mo, mn)
    efeitos, passageiros = collections.Counter(), collections.Counter()
    for i in range(en):
        p = eo + i * (264 if v2 else 48)
        op, par1 = (struct.unpack_from("<I", c, p + 8)[0], struct.unpack_from("<i", c, p + 0x14)[0]) if v2 else \
            (struct.unpack_from("<H", c, p)[0], struct.unpack_from("<i", c, p + 4)[0])
        modo = struct.unpack_from("<H", c, p + 0x1C)[0] if v2 else c[p + 0xC]
        # 187 e variavel local; so 1, 2 e 9 (permanente, enquanto equipado, permanente ate na morte) mudam a ficha para sempre
        (efeitos if modo in (1, 2, 9) and op != 187 else passageiros)[(op, par1, txt(c[p + (0x8C if v2 else 0x14):p + (0x94 if v2 else 0x1C)]).upper())] += 1
    vida, maxima = struct.unpack_from("<HH", c, 0x24)
    return {"interno": txt(c[0x280:0x2A0]), "xp": struct.unpack_from("<I", c, 0x18)[0], "vida": vida, "vida max": maxima,
            "niveis": tuple(c[0x234:0x237]), "atributos": tuple(c[0x238:0x23F]), "sabe": sabe, "memo": memo, "efeitos": efeitos, "passageiros": passageiros}


def ler_gam(g):
    """[(nome, na equipe?, ficha)] so de quem tem nome proprio no save (os criados; recrutavel usa o nome do jogo)"""
    out = []
    for dentro, off in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, off)
        for i in range(n):
            b = g[o + 352 * i:o + 352 * (i + 1)]
            co, ct = struct.unpack_from("<II", b, 4)
            nome = txt(b[0xC0:0xE0])
            if nome and ct:
                out.append((nome, dentro, ler_cre(g[co:co + ct])))
    return out


def diferencas(a, b):
    """o que mudou da ficha a para a b"""
    out = [f"{k} {a[k]} -> {b[k]}" for k in ("vida max", "niveis", "atributos") if a[k] != b[k]]
    for k in ("sabe", "memo", "efeitos"):
        mais, menos = b[k] - a[k], a[k] - b[k]
        if mais or menos:
            out.append(f"{k}: +{dict(mais)} -{dict(menos)}")
    return out


PERDA_DO_TERRENO = re.compile(r"UV(RN|FE|ST|BM)\d\dB")  # poderes_do_livro.terreno(): fora da mata o patrulheiro se esconde pela metade; o efeito entra e sai com o lugar


def sem_terreno(x):
    """a ficha sem a metade da furtividade que o patrulheiro perde fora da mata: comparar uma rua com uma masmorra acusava mudanca que e regra (P334, 30/12)"""
    return {**x, "efeitos": collections.Counter({k: n for k, n in x["efeitos"].items() if not (k[0] in (59, 275) and k[1] in (50, -10, -7) and PERDA_DO_TERRENO.fullmatch(k[2]))})}


PODER_DE_KIT = ("UVK", "UVG")  # poderes e magias de dominio dos kits do IWD2 (componentes 970 e 980)


def sem_poder_novo(a, b):
    """b sem os poderes de kit que a ficha a nunca teve: o jogo os entrega ao importar ou ao carregar numa instalacao que os tem"""
    return {**b, **{k: collections.Counter({m: n for m, n in b[k].items() if m in a[k] or not m.startswith(PODER_DE_KIT)}) for k in ("sabe", "memo")}}


def so_fonte_nova(a, b):
    """True se a unica mudanca sao efeitos de magias que a ficha nunca teve: a tabela da classe DESTA instalacao entrando pela 1a vez, nao repeticao"""
    b = sem_poder_novo(a, b)
    antes = {r for _, _, r in a["efeitos"]}
    x, y = ({**d, "efeitos": collections.Counter({k: n for k, n in d["efeitos"].items() if k[2] in antes})} for d in (a, b))
    return not diferencas(x, y)


def quebrado(a, b):
    """especial (SPCL/SPIN) que aumentou sem subir de nivel: a tabela do kit foi aplicada de novo. {especial: quantos a mais}"""
    if a["niveis"] != b["niveis"]:
        return {}
    return {k: n for k, n in (b["memo"] - a["memo"]).items() if k.startswith(("SPCL", "SPIN"))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--nome", default="")
    a = ap.parse_args(argv)
    linha = collections.defaultdict(list)
    for g in sorted(Path(r) / x for r, _, arqs in os.walk(Path(a.pasta).expanduser()) for x in arqs if x.lower() == "baldur.gam"):
        d = g.parent
        if d.is_dir():
            for nome, dentro, f in ler_gam(g.read_bytes()):
                if a.nome.lower() in nome.lower():
                    linha[nome].append((f["xp"], d.name, dentro, f))
    for nome, fs in sorted(linha.items()):
        fs.sort(key=lambda x: (x[0], x[1]))  # XP so sobe: e a ordem do jogo
        print(f"\n## {nome} (nome interno {fs[0][3]['interno']!r})")
        antes = None
        for xp, save, dentro, f in fs:
            print(f"- {save}: {'equipe' if dentro else 'FORA'}, xp {xp}, vida {f['vida']}/{f['vida max']}")
            if antes and quebrado(antes, f):
                print("     QUEBRADO: especiais a mais sem subir de nivel:", quebrado(antes, f))
            for x in diferencas(antes, f) if antes else []:
                print("    ", x[:400])
            antes = f
    return 0 if linha else 1


if __name__ == "__main__":
    sys.exit(main())

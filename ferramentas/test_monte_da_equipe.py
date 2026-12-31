"""Testes do monte_da_equipe.py (P381): cada falta que ele promete achar, provada com um caso errado."""
import struct

import monte_da_equipe as m
from test_objetos_das_biografias import Jogo


def item(cat, pericia=0, pilha=1, tiro=False):
    d = bytearray(0x72 + 0x38)
    struct.pack_into("<H", d, 0x1C, cat)
    struct.pack_into("<H", d, 0x38, pilha)
    d[0x31] = pericia
    struct.pack_into("<IH", d, 0x64, 0x72, bool(pericia))
    struct.pack_into("<I", d, 0x6A, 0x72 + 0x38)
    d[0x72] = 4 if tiro else 1
    return bytes(d)


JOGO = Jogo(funda=item(18, 107, tiro=True), martelo=item(21, 97), elmo=item(7), botas=item(4), braco=item(6), placas=item(2), bull01=item(14, pilha=80), bdhamm03=item(21, 97, 40))
GENTE = {"OGBERSER": (2, 7, 0, {107: 1, 97: 2, 112: 2}, 19)}
ITENS = {k: {"dono": "OGBERSER", "base": k} for k in ("funda", "martelo", "elmo", "botas", "braco")}


def faltas(itens=ITENS, muda=lambda x: x):
    return " | ".join(m.faltas(JOGO, itens, GENTE, muda(m.montar(JOGO, itens, GENTE))))


def test_o_monte_certo_passa_com_as_pilhas_cheias():
    assert faltas() == ""
    assert [x[:2] for x in m.montar(JOGO, ITENS, GENTE)][-2:] == [("bull01", 80), ("bdhamm03", 40)]


def test_cada_falta_e_vista():
    assert "sem arma propria para a pericia 107" in faltas({k: v for k, v in ITENS.items() if k != "funda"})
    assert "sem capacete" in faltas({k: v for k, v in ITENS.items() if k != "elmo"})
    assert "armadura" in faltas({**ITENS, "placas": {"dono": "OGBERSER", "base": "placas"}})
    assert "pilha de 5, cheia sao 80" in faltas(muda=lambda x: [(k, 5 if k == "bull01" else c, n) for k, c, n in x])
    assert "0 pilha(s) de bull01" in faltas(muda=lambda x: [y for y in x if y[0] != "bull01"])
    assert "sem os martelos" in faltas(muda=lambda x: x[:-1])
    assert "falta no monte" in faltas(muda=lambda x: x[1:])
    assert "repetido" in faltas(muda=lambda x: x + x[:1])
    assert "placas: fora da lista" in faltas(muda=lambda x: x + [("placas", 0, "OGBERSER")])

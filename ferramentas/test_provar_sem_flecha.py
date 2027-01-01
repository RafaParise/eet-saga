"""provar_sem_flecha.py: so o controle que bate faz da falta de dano um defeito (01/01/2027)"""
import struct

import pytest

import provar_sem_flecha as m


def v(hob, hobc, kob, kobc):
    return {"hob": hob, "hobc": hobc, "kob": kob, "kobc": kobc}


def test_saidas():
    cheio = v(1000, 1000, 1000, 1000)
    assert m.julgar(cheio, v(950, 940, 960, 970))[0] == 0
    assert m.julgar(cheio, v(1000, 940, 960, 970))[0] == 1
    assert m.julgar(cheio, v(1000, 1000, 960, 970))[0] == 2  # o controle tambem nao bateu: a cena falhou
    assert m.julgar(cheio, v(1000, 940, 960, None))[0] == 2
    assert m.julgar(cheio, v(950, 940, None, 970))[0] == 2
    assert m.julgar(cheio, v(994, 914, 960, 970))[0] == 1  # 01/01, rodada 8: 6 contra 86 e a ultima flecha, nao luta


def ficha(itens):
    b = bytearray(0x2D4)
    b[0x53] = 0
    struct.pack_into("<II", b, 0x2BC, 0x2D4, len(itens))
    for i, n in itens:
        b += i.encode().ljust(8, b"\0") + struct.pack("<HHHHI", 0, n, 0, 0, 0)
    return bytes(b)


def test_uma_flecha_e_o_controle():
    b = m.atirador(ficha([("BOW05", 0), ("AROW01", 20)]), "uvqhobc", 1)
    assert b[0x53] == 1 and struct.unpack_from("<H", b, 0x2D4 + 20 + 10)[0] == 1 and struct.unpack_from("<H", b, 0x2D4 + 10)[0] == 0
    assert m.atirador(ficha([("AROW01", 20)]), "uvqhob", None)[0x53] == 0
    with pytest.raises(ValueError):
        m.atirador(ficha([("BOW05", 0)]), "uvqhob", None)


def test_dois_saves_e_ordem_de_bater():
    f = [x for _, x in m.fases()]
    assert sum("SaveGame" in x for x in f) == 2 and sum("Attack" in x for x in f) == 2

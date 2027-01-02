"""provar_adormecidos.py sem abrir o jogo: a leitura da ficha, da area e o veredito"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
a = pytest.importorskip("provar_adormecidos", exc_type=ImportError)


def ficha(estado=0, escondido=None):
    f = bytearray(0x2D4)
    struct.pack_into("<I", f, 0x20, estado)
    if escondido is not None:
        struct.pack_into("<II", f, 0x2C4, len(f), 2)
        for op, nome, v in ((187, b"OUTRA", 7), (187, b"IwIHidden", escondido)):
            z = bytearray(264)
            struct.pack_into("<I", z, 8, op)
            struct.pack_into("<i", z, 0x14, v)
            z[0xA0:0xA0 + len(nome)] = nome
            f += z
    return bytes(f)


def test_conta_quem_esta_de_pe_e_quem_ainda_dorme():
    c = [("DELFAC", ficha()), ("DELFAC", ficha(0x800)), ("DELFPR", ficha()), ("DELFACZ", ficha(0, 1)), ("DELFCLZ", ficha(0, 0)), ("DELFACZ", ficha(0x800, 1)), ("OUTRO", ficha())]
    assert a.contar(c) == (2, 2, 1)


def test_le_a_marca_da_area():
    are = bytearray(0x100) + bytearray(168)
    struct.pack_into("<II", are, 0x88, 0x100, 2)
    are[0x100:0x103], are[0x154:0x154 + 14] = b"ABC", b"AREA_GROUP_VAR"
    struct.pack_into("<i", are, 0x154 + 0x28, 2)
    assert a.da_area(bytes(are), "area_group_var") == 2 and a.da_area(bytes(are), "nada") == 0


@pytest.mark.parametrize("caso,antes,depois,marca,quer", [
    ("golpe", (9, 6, 6), (8, 6, 0), 2, "ok"), ("golpe", (9, 6, 6), (9, 6, 6), 0, "SEM PROVA"), ("magia", (9, 6, 6), (0, 6, 6), 0, "DEFEITO"), ("magia", (9, 6, 6), (0, 6, 6), 2, "ok"),
    ("rajada", (9, 6, 6), (1, 6, 6), 0, "SEM PROVA"), ("rajada", (9, 6, 6), (0, 0, 0), 2, "ok"), ("magia", (9, 6, 0), (0, 6, 6), 0, "SEM PROVA"), ("magia", (0, 0, 0), (0, 0, 0), 0, "SEM PROVA")])
def test_veredito(caso, antes, depois, marca, quer):
    assert a.julgar(caso, antes, depois, marca)[0] == quer


def test_cada_caso_grava_antes_e_depois():
    for c in a.CASOS:
        t = " ".join(x for _, x in a.fases(c))
        assert t.count("SaveGame(1)") == 2 and t.index("ID5203") < t.index("SaveGame")
    assert " ".join(x for _, x in a.fases("rajada")).count("Kill(") == 9 and "Kill(" not in " ".join(x for _, x in a.fases("magia"))

"""conversas_pericia.py: a pericia volta como alternativa e a resposta de fracasso some para quem a tem (P90)"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conversas_pericia as c  # noqa: E402

V = 'NextTriggerObject(LastTalkedToBy)\nGlobal{}("UVP{}","LOCALS",{})\n'


@pytest.mark.parametrize("velho, novo, quer", [
    ("CheckSkillGT(Protagonist, 5, Diplomacy)", "CheckStatGT(LastTalkedToBy,14,CHR)\n", "OR(2)\nCheckStatGT(LastTalkedToBy,14,CHR)\n" + V.format("GT", "04", 5)),
    ("CheckSkillLT(Protagonist, 6, Diplomacy)", "CheckStatLT(LastTalkedToBy,15,CHR)\n", "CheckStatLT(LastTalkedToBy,15,CHR)\n" + V.format("LT", "04", 6)),
    ("!CheckSkillGT(Protagonist, 5, Bluff)", "!CheckStatGT(LastTalkedToBy,14,CHR)\n", "!CheckStatGT(LastTalkedToBy,14,CHR)\n" + V.format("LT", "02", 6)),
    ("CheckSkillGT(Protagonist, 7, Alchemy)", 'OR(2)\nCheckStatGT(LastTalkedToBy,16,INT)\nCheckStatGT(LastTalkedToBy,45,LORE)\nGlobal("A","GLOBAL",1)\n',
     "OR(3)\nCheckStatGT(LastTalkedToBy,16,INT)\nCheckStatGT(LastTalkedToBy,45,LORE)\n" + V.format("GT", "00", 7) + 'Global("A","GLOBAL",1)\n'),
    ("CheckSkillLT(Protagonist,1,Bluff) CheckSkillLT(Protagonist,1,Diplomacy)", "CheckStatLT(LastTalkedToBy,15,CHR)\n", "CheckStatLT(LastTalkedToBy,15,CHR)\n" + V.format("LT", "02", 1) + V.format("LT", "04", 1)),
    ("CheckSkillGT(Protagonist, -6, Bluff) CheckSkillLT(Protagonist, 4, Bluff)", "CheckStatLT(LastTalkedToBy,15,CHR)\n", "CheckStatLT(LastTalkedToBy,15,CHR)\n" + V.format("LT", "02", 4)),
    ("CheckSkillGT(Protagonist, 5, Wilderness_Lore)", 'OR(2)\nClass(LastTalkedToBy,RANGER_ALL)\nGlobal("S","GLOBAL",1)\n', 'OR(3)\nClass(LastTalkedToBy,RANGER_ALL)\nGlobal("S","GLOBAL",1)\n' + V.format("GT", 15, 5)),
])
def test_cada_desenho(velho, novo, quer):
    assert c.conserta(novo, c.testes(velho)) == quer
    assert c.conserta(quer, c.testes(velho)) == quer  # rodar de novo nao soma


def test_sem_termo_nao_inventa():
    assert c.conserta('Global("A","GLOBAL",1)\n', [(4, "GT", 0)]) is None


def test_remendo_so_troca_o_gatilho_pedido():
    b = bytearray(0x34)
    b[:8] = b"DLG V1.0"
    a = [b"True()", b"False()"]
    struct.pack_into("<II", b, 8 + 24, 0x34, 2)
    corpo = 0x34 + 16
    for x in a:
        b += struct.pack("<II", corpo, len(x))
        corpo += len(x)
    b += b"".join(a)
    n = c.remendar(bytes(b), {1: "OR(2)\n"})
    assert [n[p:p + t] for p, t in struct.iter_unpack("<II", n[0x34:0x44])] == [b"True()", b"OR(2)\n"] and n[0x44:len(b)] == b[0x44:]

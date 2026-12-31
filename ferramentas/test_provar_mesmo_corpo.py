"""test_provar_mesmo_corpo.py - a conta e a montagem da prova do 2650, sem abrir o jogo"""
import struct

import mesmo_corpo as mc
import provar_mesmo_corpo as pm


def test_todo_corpo_novo_tem_regua_e_pista():
    andam = {c for casos in pm.PARTIDAS.values() for _, c in casos}
    assert set(pm.REGUA) == set(mc.NOVOS.values()) and set(pm.REGUA) | set(pm.REGUA.values()) == andam


def test_julgar():
    t = {"A": {"homem": 4200, 0xE24B: 5400, 0x7F6B: 5500, 0x7F6C: 4200}, "B": {"homem": 4200, 0xE261: 4700}}
    r = dict(zip(pm.REGUA, (ok for ok, _ in pm.julgar(t))))
    assert r[0x7F6B] is True and r[0x7F6C] is False and r[0x7F6E] is None and r[0x7F6D] is None


def test_ini_e_andarilho():
    cab = "// x\n[general]\nanimation_type={}\nmove_scale={}\nellipse={}\npersonal_space={}\n[{}]\nresref={}\n"
    novo = pm.ini_novo(cab.format("7000", 10, 32, 5, "monster", "MEAE"), cab.format("e000", 7, 36, 3, "monster_icewind", "MELE"))
    assert novo == cab.format("7000", 7, 36, 3, "monster", "MEAE")
    b = pm.andarilho(bytes(range(256)) * 4, 0x7F6B, "uvpas01")
    assert struct.unpack_from("<I", b, 0x28)[0] == 0x7F6B and b[0x270] == 128 and not any(b[0x248:0x270]) and b[0x2BC:0x2C4] == bytes(range(0xBC, 0xC4))

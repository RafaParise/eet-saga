"""provar_kuldahar.py: o golpe que ele monta e o que conclui de cada save, sem abrir o jogo"""
import re
import struct

import provar_kuldahar as k

CHEIO = {"6001_Fight": 2, **k.CONTAS}


def test_julgar():
    assert k.julgar(CHEIO)[0] is True and k.julgar({})[0] is None
    certo, linhas = k.julgar({**CHEIO, "6001_Fight": 1, "6001_BGrp2_Dead": 9})
    assert certo is False and "6001_BGrp2_Dead 9 de 10" in linhas


def test_golpe():
    for j, (op, tipo) in k.JEITOS.items():
        g = k.golpe(j)
        assert struct.unpack_from("<HB", g["uvgolpe.spl"], 0x72 + 40) == (177, 5) and struct.unpack_from("<ii", g["uvgolpe.spl"], 0x72 + 44) == (255, 2)
        assert struct.unpack_from("<I", g["uvgolpe.eff"], 0x10)[0] == op and struct.unpack_from("<ii", g["uvgolpe.eff"], 0x1C) == (0, tipo)


def test_nenhuma_espera_passa_de_40_s():
    espera, trecho = set(re.findall(r"UVREF\.(\w+)", k.PASSOS)), 0
    for t, x in k.fases()[3:]:
        trecho += t
        if (m := re.search(r"uvLog\('(\w+)", x)) and m[1] in espera:
            assert trecho < 40000, (m[1], trecho)
            trecho = 0

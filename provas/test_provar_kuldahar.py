"""provar_kuldahar.py: o golpe que ele monta e o que conclui de cada save, sem abrir o jogo"""
import re
import struct

import provar_kuldahar as k

CHEIO = {"6001_Fight": 2, **k.CONTAS, "de pe": 0, "presos": 0}


def test_julgar():
    assert k.julgar(CHEIO)[0] is True and k.julgar({})[0] is None
    certo, linhas = k.julgar({**CHEIO, "6001_Fight": 1, "6001_BGrp2_Dead": 9})
    assert certo is False and "6001_BGrp2_Dead 9 de 10" in linhas


def test_golpe():
    for j, (op, tipo) in k.JEITOS.items():
        g = k.golpe(j)
        assert k.golpe(j + k.C) == g and struct.unpack_from("<HB", g["uvpreso.spl"], 0x72 + 40) == (177, 2) and struct.unpack_from("<I", g["uvpreso.eff"], 0x10)[0] == 146 and b"SPWI910" in g["uvpreso.eff"]
        assert struct.unpack_from("<HB", g["uvgolpe.spl"], 0x72 + 40) == (177, 5) and struct.unpack_from("<ii", g["uvgolpe.spl"], 0x72 + 44) == (255, 2)
        assert struct.unpack_from("<I", g["uvgolpe.eff"], 0x10)[0] == op and struct.unpack_from("<ii", g["uvgolpe.eff"], 0x1C) == (20 * (op == 146), tipo) and (b"SPWI910" in g["uvgolpe.eff"]) == (op == 146)


def test_nenhuma_espera_passa_de_40_s():
    espera, trecho = set(re.findall(r"UVREF\.(\w+)", k.PASSOS)), 0
    for t, x in k.fases("misto")[3:]:
        trecho += t
        if (m := re.search(r"uvLog\('(\w+)", x)) and m[1] in espera:
            assert trecho < 40000, (m[1], trecho)
            trecho = 0


def test_gente_de_pe_e_falta_de_prova_e_nao_defeito():
    assert k.julgar({**CHEIO, "6001_Fight": 1, "de pe": 49})[0] is None
    assert k.julgar({**CHEIO, "6001_Fight": 1, "de pe": 0})[0] is False


def area(*gente):
    """uma area com esta gente: (lado, estado, magia que levou ou None)"""
    are, fim = bytearray(0x100), b""
    for lado, estado, op in gente:
        c = bytearray(0x2D4)
        c[:4], c[0x270], c[0x33] = b"CRE ", lado, 1
        struct.pack_into("<I", c, 0x20, estado)
        struct.pack_into("<II", c, 0x2C4, 0x2D4, int(op is not None))
        if op is not None:
            c += op.ljust(264, b"\0")
        fim += bytes(c).ljust(0x400, b"\0")
    struct.pack_into("<IH", are, 0x54, 0x100, len(gente))
    for i in range(len(gente)):
        a = bytearray(272)
        struct.pack_into("<II", a, 0x88, 0x100 + 272 * len(gente) + 0x400 * i, 0x400)
        are += a
    return bytes(are) + fim


def test_de_pe():
    assert k.de_pe(b"") is None
    assert k.de_pe(area((255, 0, None), (255, 0x800, None), (255, 0x80, None), (128, 0, None), (255, 0, b"UVGOLPE"), (255, 0, b"uvpreso"), (255, 0, b"spwi304"))) == 2


def test_neutro():
    c = k.neutro(bytes(0x2D4))
    assert c[0x270] == 128 and c[0x280:0x289] == b"uvneutro\0" and any("uvneutro" in x for _, x in k.fases("neutro")) and not any("uvneutro" in x for _, x in k.fases("misto-consertado"))


def test_misto_sem_preso_nao_prova_e_conta_em_dobro_e_erro():
    assert k.julgar(CHEIO, "misto")[0] is None and k.julgar({**CHEIO, "presos": 1}, "misto-consertado")[0] is None and k.julgar({**CHEIO, "6001_Fight": 1, "presos": 1, "Orogs6001T10_Dead": 7}, "misto")[0] is False and k.julgar({**CHEIO, "presos": 2}, "misto-consertado")[0] is True
    assert k.julgar({**CHEIO, "Orogs6001T10_Dead": 16})[0] is False
    assert k.presos(area((255, 0, None), (255, 0x800, None))) == 0 == k.presos(b"")

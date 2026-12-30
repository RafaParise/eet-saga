"""as duas provas em partida da 5a leva: o julgamento aprova o certo, reprova o defeito e nao chama de defeito o que nao foi provado (sem o jogo; P175 e P178)"""
import struct

import provar_raio_das_armadilhas as r
import provar_volta_do_matador as m

ESQ, DIR = r.CX - r.FORA, r.CX + r.FORA


def vidas(*v):
    return [(x, ESQ if i % 2 == 0 else DIR, r.CY) for i, x in enumerate(v)]


def test_raio_fere_em_todas():
    assert [ok for ok, _ in r.julgar(vidas(400, 388, 358, 342))] == [True] * 3


def test_raio_que_nao_fere_reprova():
    assert [ok for ok, _ in r.julgar(vidas(400, 400, 400, 400))] == [False] * 3
    assert [ok for ok, _ in r.julgar(vidas(400, 388, 388, 342))] == [True, False, True]


def test_sem_atravessar_ou_sem_save_e_falta_de_prova():
    v = vidas(400, 388, 358, 342)
    v[1] = (388, ESQ, r.CY)  # ficou do mesmo lado
    assert [ok for ok, _ in r.julgar(v)][0] is None
    assert [ok for ok, _ in r.julgar(vidas(400, 388))] == [None]


def test_a_area_ganha_so_uma_armadilha():
    def area(regioes, cantos):
        b = bytearray(0x11C)
        struct.pack_into("<HI", b, 0x5A, len(regioes), len(b))
        b += b"".join(regioes)
        struct.pack_into("<IH", b, 0x7C, len(b), len(cantos) // 4)
        return bytes(b + cantos)
    def regiao(roteiro):  # noqa: E301
        x = bytearray(196)
        x[0x7C:0x84] = roteiro.ljust(8, b"\0")
        return bytes(x)
    velha = regiao(b"outro")
    d = r.com_armadilha(area([velha], b"\1\0\2\0"), area([velha, regiao(b"GTLB")], b""))
    o, n = struct.unpack_from("<I", d, 0x5C)[0], struct.unpack_from("<H", d, 0x5A)[0]
    assert n == 2 and d[o:o + 196] == velha and d[o + 196:o + 202] == b"uvraio" and d[o + 196 + 0x7C:o + 196 + 0x80] == b"GTLB"
    vo, vn = struct.unpack_from("<IH", d, 0x7C)
    assert vn == 5 and d[vo:vo + 4] == b"\1\0\2\0" and len(d) == vo + 4 * vn
    assert struct.unpack_from("<I", d, o + 196 + 0x60)[0] & 0x8  # rearma: as tres passadas valem


def test_matador():
    assert [ok for ok, _ in m.julgar(["vale matador 2.", "vale humano 0."])] == [True, True]
    assert [ok for ok, _ in m.julgar(["vale matador 2.", "vale humano 2."])] == [True, False]
    assert [ok for ok, _ in m.julgar(["vale matador 2."])] == [True, None]

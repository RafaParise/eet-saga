import struct

import provar_dardo_halfling as d

LOG = "".join(f"UVREF MEDE {i} |{n}|Base: 20|\n" for i, n in enumerate((19, 20, 20, 19, 20)))


def test_certo_e_sem_o_conserto():
    assert [ok for ok, _ in d.julgar(d.ler(LOG))] == [True, True, True]
    assert [ok for ok, _ in d.julgar(d.ler(LOG.replace("MEDE 0 |19", "MEDE 0 |20")))] == [False, True, True]


def test_ganhar_para_todos_reprova():
    assert [ok for ok, _ in d.julgar(d.ler(LOG.replace("MEDE 2 |20", "MEDE 2 |19")))] == [True, False, True]


def test_sem_medida_nao_passa():
    assert {ok for ok, _ in d.julgar({})} == {None}


def test_ficha_so_muda_raca_e_arma():
    molde = bytearray(0x2D4 + 80)
    struct.pack_into("<I", molde, 0x2B8, 0x2D4)
    h, e = (d.ficha(molde, z, d.DARDO) for z in (d.HALFLING, d.ELFO))
    assert [i for i in range(len(h)) if h[i] != e[i]] == [0x272]
    assert struct.unpack_from("<H", h, 0x2D4 + 18)[0] == 0 and h[len(molde):len(molde) + 6] == b"DART01"

import struct

import gerar_ocultos as g
import magias_novas as mn


def ops(fs):
    return [struct.unpack_from("<H", e)[0] for f in fs for e in f[5]]


def test_drow_so_muda_a_aparencia_e_tudo_acaba_junto():
    fs = g.drow([])
    duram = [e for e in fs[0][5] if struct.unpack_from("<H", e)[0] in (7, 177)]
    assert len(duram) == 4 and all(e[12] == 0 and struct.unpack_from("<i", e, 14)[0] == g.DIAS5 for e in duram)
    assert not set(ops(fs)) - {7, 141, 174, 177, 215}


def test_nevoa_volta_aos_3d8_do_original():
    e = g.gm.efeito(mn.dano(1, 1, 8), 9, "")
    f = g.nevoa([(1, 4, 40, 1, 410, [e])])[0][5][0]
    assert struct.unpack_from("<ii", f, 0x1C) == (3, 8) and len(f) == 48 and f[:0x1C] == e[:0x1C]


def test_vaca_acerta_so_o_alvo_e_a_queda_e_enfeite():
    es = [g.gm.efeito(mn.e(152), 2, ""), g.gm.efeito(mn.dano(0, 3, 10, 3), 2, "")]
    f, = fs = g.vaca([(1, 1, 60, 1, 189, es)])
    assert f[4] == 1 and ops(fs) == [146, 12]
    assert f[5][1][12] == 4 and struct.unpack_from("<i", f[5][1], 14)[0] == 1 and struct.unpack_from("<ii", f[5][1], 0x1C) == (3, 10)
    b = g.refeita(g.gm.spl(1, 2, 2, "x", [(1, 1, 60, 1, 189, es)]), fs)
    assert g.formas(b)[0][4] == 1 and ops(g.formas(b)) == [146, 12]


def test_formas_limpa_o_lixo_do_recurso_e_guarda_o_que_vale():
    sujo = bytearray(g.gm.efeito(mn.e(189, 1, dur=12), 2, ""))
    sujo[0x14:0x1C] = b"\0\0rb\0\0w\0"
    b = g.gm.spl(1, 8, 2, "x", [(1, 5, 1, 4, 1, [bytes(sujo), g.gm.efeito(mn.e(177, 1, 7, dur=9, res="udman"), 2, "")])])
    (minimo, alvo, alc, vel, proj, efs), = g.formas(b)
    assert (minimo, alvo, alc, vel, proj) == (1, 5, 1, 4, 1)
    assert efs[0][0x14:0x1C] == bytes(8) and efs[1][0x14:0x19] == b"udman"


def test_textos_completos_e_sem_numero_repetido():
    assert len({m["de"] for m in g.O}) == len(g.O) == 8 and len(g.O) + len(g.PRONTOS) == 11
    for m in g.O:
        assert all(m[k] for k in ("pt", "alcance", "dur", "area", "salva", "texto")) and "~" not in m["texto"]


def test_ferir_e_a_do_icewind_dale_1():
    f, = fs = g.ferir([])
    assert f[:5] == (1, 1, 1, 9, 1)  # uma criatura, toque, velocidade 9
    d = [e for e in f[5] if struct.unpack_from("<H", e)[0] == 12]
    assert [struct.unpack_from("<i", e, 4)[0] for e in d] == [1, 2, 3, 4] and all(struct.unpack_from("<i", e, 8)[0] == 0x400001 for e in d)
    assert [(e[0x13], e[0x12]) for e in d] == [(0, 25), (26, 50), (51, 75), (76, 100)]  # 1d4: os quatro cobrem 0 a 100 sem se cruzar
    assert all(struct.unpack_from("<i", e, 0x24)[0] == 1 for e in f[5] if struct.unpack_from("<H", e)[0] != 324)
    assert {struct.unpack_from("<i", e, 4)[0] for e in f[5] if struct.unpack_from("<H", e)[0] == 324} == {0, 121, 139, 145, 147, 156, 157, 158, 159, 169}
    assert ops(fs).index(12) > ops(fs).index(324)


def test_livro_le_as_sabidas_e_as_memorizadas():
    d = bytearray(0x300)
    struct.pack_into("<II", d, 0x2A0, 0x2D4, 1)
    struct.pack_into("<II", d, 0x2B0, 0x2E0, 1)
    d[0x2D4:0x2DC], d[0x2E0:0x2E8] = b"SPPR608\0", b"SPPR101\0"
    assert g.livro(bytes(d)) == {"sppr608", "sppr101"}

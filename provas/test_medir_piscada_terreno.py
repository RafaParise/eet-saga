"""a piscada do terreno predileto (P334), sem jogo"""
import struct

import medir_piscada_terreno as m


def test_o_prazo_so_muda_no_que_tem_prazo():
    cab = bytearray(0x72 + 40)
    struct.pack_into("<IH", cab, 0x64, 0x72, 1)
    struct.pack_into("<IHH", cab, 0x6A, 0x72 + 40, 0, 0)
    b = bytes(cab) + m.f.efeito(321, res="UVFE07D", modo=1) + m.f.efeito(275, 10, modo=0, dur=7)
    n = m.com_prazo(b, 9)
    dura = lambda z, k: struct.unpack_from("<i", z, 0x72 + 40 + 48 * k + 14)[0]  # noqa: E731
    assert (dura(n, 0), dura(n, 1)) == (0, 9)
    assert len(n) == len(b) and m.com_prazo(b, 7) == b


def test_quedas_junta_as_leituras_seguidas():
    bom, ruim = (95, 100), (85, 90)
    lidas = [(200 * k, 12 * k, ruim if k in (3, 4, 9) else bom) for k in range(12)]
    assert m.quedas(lidas, bom) == [(600, 400, 24, [ruim]), (1800, 200, 12, [ruim])]
    assert m.quedas(lidas[:5], bom) == [(600, 200, 12, [ruim])]  # acabou no meio da queda: ate a ultima leitura
    assert m.quedas([], bom) == []


def test_certo_e_leitura_do_log():
    assert m.certo("FERALAN", 8) == (95, 100) and m.certo("FERALAN", 18) == (105, 110) and m.certo("STALKER", 8) == (115, 120)
    assert m.ler_log(["pt 0 95 100 5000 80.", "x", "pt 1 85 90 5200 92."]) == [(0, 0, (95, 100)), (200, 12, (85, 90))]


def test_julga():
    boas = [(200 * k, 12 * k, (95, 100)) for k in range(m.LEITURAS)]
    assert m.julgar(boas, (95, 100)) == 0
    assert m.julgar(boas[:10], (95, 100)) == 2
    assert m.julgar([*boas[:-3], (boas[-3][0], 0, (85, 90)), *boas[-2:]], (95, 100)) == 1


def test_andando_troca_de_area_e_conta_desde_a_chegada():
    fs = m.fases(lambda x: x, "FERALAN", 18, {"escolha1": "UVFE08"}, True)
    vai = [c for _, c in fs if "uvLog('vai " in c]
    assert len(vai) == (m.LEITURAS - 1) // m.POR_VISITA and "BG0110" in vai[0] and "BG5201" in vai[1] and "BG0700" in vai[3]
    assert not [c for _, c in m.fases(lambda x: x, "FERALAN", 18, {"escolha1": "UVFE08"}) if "uvLog('vai " in c]
    ch = m.ler_chegadas(["pt 0 105 110 5000 80.", "vai BG0110 6000.", "vai BG5201 20000."])
    assert ch == [(1000, "BG0110"), (15000, "BG5201")]
    assert m.depois_de_chegar(9000, ch) == (8.0, "BG0110") and m.depois_de_chegar(500, ch) is None


def test_nivel_8_so_anda_na_cidade():
    assert {a for a, _ in m.VOLTA[8]} == {m.p.RUA[0], m.p.CASA[0]}

import struct

import provar_tempo_parado as t

BOM = "UVREF cedo {}\nUVREF agiu em 3\nUVREF fim\n"


def test_controle_que_falha_nao_vira_resultado():
    assert t.julgar("so", BOM.format(1), {})[0]          # o tempo nao parou
    assert t.julgar("sem", BOM.format(0), {})[0]         # nem sem o feitico andou
    assert t.julgar("so", "UVREF cedo 0\n", {})[0]       # a partida nao acabou
    assert t.julgar("so", BOM.format(0), None)[0]        # nao gravou


def test_quem_voltou_a_agir_passa_e_quem_nao_voltou_reprova():
    assert t.julgar("so", BOM.format(0), {}) == (False, []) and t.julgar("sem", BOM.format(1), {}) == (False, [])
    sem, ruim = t.julgar("morre", "UVREF cedo 0\nUVREF nao agiu\nUVREF fim\n", {})
    assert not sem and "nao cumpriu" in ruim[0]


def test_efeito_vencido_na_ficha_reprova():
    assert t.julgar("so", BOM.format(0), {("SPPR950", 328): 1}) == (False, ["SPPR950 efeito 328 vencido na ficha de 1"])


def test_so_lanca_quem_deve_e_o_que_acontece_vem_com_o_tempo_parado():
    for caso, (lanca, meio) in t.CASOS.items():
        fs = [x for _, x in t.fases(caso)]
        texto = "\n".join(fs)
        assert (t.PARA in texto) == lanca
        cedo = next(i for i, x in enumerate(fs) if "'cedo '" in x)
        assert [x for x in fs[cedo + 1:] if "Kill" in x or "AdvanceTime" in x or "RestParty" in x or t.PARA in x] == [t.pe.SOLTA + x for _, x in meio]


def test_a_ordem_nao_e_das_que_valem_com_o_tempo_parado():
    assert "SetGlobal" not in t.AGE and "ReallyForce" not in t.AGE and f'ForceSpellRES("{t.ORDEM}",Myself)' in t.AGE


def test_o_feitico_da_ordem_so_poe_a_variavel():
    oh = 0x72
    modelo = bytearray(oh + 40 + 48 * 3)
    struct.pack_into("<IHI", modelo, 0x64, oh, 1, oh + 40)
    b = t.feitico_da_ordem(bytes(modelo))
    assert len(b) == oh + 40 + 48 and struct.unpack_from("<IHI", b, 0x64) == (oh, 1, oh + 40)
    assert struct.unpack_from("<HH", b, oh + 0x1E) == (1, 0) and struct.unpack_from("<H", b, oh + 0x12)[0] == 0
    ef = b[oh + 40:]
    assert struct.unpack_from("<H", ef)[0] == 265 and ef[4:8] == b"\1\0\0\0" and ef[20:28].rstrip(b"\0") == b"UVAGIU"


def test_os_casos_de_dois_descansos_mudam_uma_coisa_so():
    base, mais, alheio, pressa = (t.fases(c) for c in ("dorme-duas", "duas-5min", "duas-alheio", "duas-pressa"))
    assert len(mais) - len(base) == 11
    assert [i for i, (a, b) in enumerate(zip(base, alheio)) if a != b] == [next(i for i, x in enumerate(alheio) if "UVA000" in x[1])]
    assert [x for x in pressa if "SPWI305" in x[1]] and not [x for x in pressa if "SPWI524" in x[1]]


def test_o_controle_das_duas_noites_so_tira_o_feitico():
    a, b = t.fases("duas-alheio"), t.fases("duas-sem")
    assert [x for x, _ in a] == [x for x, _ in b]
    assert "SPWI524" in str(a) and "SPWI524" not in str(b) and "SPPR950" not in str(b)
    assert [i for i, (x, y) in enumerate(zip(a, b)) if x != y] == [1, 2]

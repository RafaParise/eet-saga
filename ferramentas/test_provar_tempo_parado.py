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
        assert [x for x in fs[cedo + 1:] if "Kill" in x or "AdvanceTime" in x or t.PARA in x] == [t.pe.SOLTA + x for _, x in meio]


def test_a_ordem_vai_direta_sem_espera_no_meio():
    assert "SmallWait" not in t.AGE and t.AGE.index("ClearActions") < t.AGE.index("SetGlobal")

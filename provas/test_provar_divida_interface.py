"""provar_divida_interface: a leitura do log, sem abrir o jogo"""
import provar_divida_interface as m

VOLTA = "Name=UVVOLTOU1,m_nValue=1\nName=UVQGIRO,m_nValue=1015\nUVREF vivo\nName=UVQGIRO,m_nValue=1030\n"


def test_sem_divida_e_a_vista_passa():
    assert m.comparar("UVREF divida 1 true\n" + VOLTA + "UVREF divida 0 false\n", 1) == []


def test_divida_que_sobra_reprova():
    assert "sobrou divida" in m.comparar(VOLTA + "UVREF divida 1 false\n", 1)[0]


def test_interface_que_some_reprova():
    some = VOLTA + "UVREF divida 0 true\nName=UVQGIRO,m_nValue=1600\n"
    assert any("sumiu" in x for x in m.comparar(some, 1))


def test_sem_volta_ou_sem_conta_nao_prova():
    assert m.comparar("UVREF divida 0 false", 1)[0].startswith("SEM PROVA")
    assert m.comparar(VOLTA, 1)[0].startswith("SEM PROVA")


def test_a_medida_entra_antes_da_lista_de_fases():
    t = m.lua(m.ida.vi.ROTAS[False], recruta="volta", convidados=False, familiares=False)
    assert t.index("uvConvDivida") < t.rindex("uvP = {") and t.count("uvTickSemDivida = uvTick") == 1

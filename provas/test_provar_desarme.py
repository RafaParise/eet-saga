"""provar_desarme: a magia de prova e o que a comparação cobra"""
import struct

import provar_desarme as d


def quadro(**muda):
    todas = [*d.SEM, *d.ROTEIRO, *d.COM]
    s = {"antes": {"xp": {0: 10}, "armada": dict.fromkeys(todas, 1)}}
    s["sem"] = {"xp": {0: 10}, "armada": s["antes"]["armada"] | dict.fromkeys(d.ROTEIRO, 0)}
    s["com"] = {"xp": {0: 30}, "armada": s["sem"]["armada"] | dict.fromkeys(d.COM, 0)}
    s["repete"] = {"xp": {0: 37}, "armada": s["com"]["armada"] | dict.fromkeys(d.SEM, 0)}
    for onde, x in muda.items():
        s[onde] = {k: v | x.get(k, {}) for k, v in s[onde].items()}
    return s


def test_tudo_certo():
    assert d.comparar(quadro()) == []


def test_cada_cobranca_reprova_sozinha():
    for muda, pista in (({"sem": {"armada": {"Container 10": 0}}}, "sem perícia"), ({"sem": {"armada": {"webtrap2": 1}}}, "roteiro"), ({"com": {"armada": {"Door008": 1}}}, "não a desarmou"),
                        ({"repete": {"xp": {0: 50}}}, "de novo"), ({"repete": {"armada": {"Container 10": 1}}}, "controle")):
        ruim = d.comparar(quadro(**muda))
        assert len(ruim) == 1 and pista in ruim[0], (muda, ruim)


def test_desarmar_sem_experiencia_reprova():
    assert any("não deu" in x for x in d.comparar(quadro(com={"xp": {0: 10}}, repete={"xp": {0: 10}})))


def test_a_primeira_etapa_cria_o_console_antes_de_viajar():
    assert d.fases()[0][2].index("uvA(") < d.fases()[0][2].index("uvC:")


def test_sem_armadilha_no_comeco_e_sem_prova():
    assert d.comparar(quadro(antes={"armada": {"webtrap1": 0}}))[0].startswith("SEM PROVA")


def test_a_magia_so_da_a_pericia():
    m = d.magia()
    assert m[:8] == b"SPL V1  " and struct.unpack_from("<HBBii", m, 0x9A) == (91, 1, 0, 100, 0) and len(m) == 0x9A + 0x30

"""o que a provar_trono.py aceita como ganho do jogo: a Mudanca para Matador do 2140, uma vez so"""
import provar_trono as t


def passa(x, heroi="Abdel"):
    return t.ganho(x, heroi)


def test_mudanca_para_matador_uma_vez():
    assert passa("Abdel: sabe: +{'SPIN822': 1} -{}") and passa("Rafael Parise: memo: +{'SPIN822': 1} -{}", "Rafael Parise")


def test_duas_perdida_ou_outra_magia_reprovam():
    for x in ("Abdel: sabe: +{'SPIN822': 2} -{}", "Abdel: sabe: +{} -{'SPIN822': 1}", "Abdel: sabe: +{'SPIN822': 1} -{'SPIN101': 1}", "Abdel: memo: +{'SPWI101': 1} -{}"):
        assert not passa(x), x


def test_companheiro_com_a_forma_do_matador_reprova():
    assert not passa("Kivan: sabe: +{'SPIN822': 1} -{}")
    assert passa("Kivan: xp 1000 -> 2500000")

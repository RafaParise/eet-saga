"""O roteiro de quem entrou como convidado so roda com o roteiro automatico ligado: a prova o liga antes de pedir."""
import provar_convite_tela as c


def test_liga_o_roteiro_automatico_antes_de_cobrar():
    fases = [x for _, _, x in c.fases()]
    i = next(i for i, x in enumerate(fases) if "uvcond" in x)
    assert "ToggleAI" in "".join(fases[:i + 1]) and "if not game:GetPartyAI()" in "".join(fases[:i + 1])


def test_a_ordem_das_fases_nao_mudou():
    assert len(c.fases()) == 14 and "fase.14" in "".join(c.passos())

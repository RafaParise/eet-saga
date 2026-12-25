"""itens_certos.py: linhas de mentira; o jogo de verdade é conferido por --provar."""
import itens_certos as m


def test_so_o_numero_muda_e_o_jeito_de_escrever_fica():
    assert m.linha_nova("Peso: 5", "Peso", 15) == "Peso: 15"
    assert m.linha_nova("PACA0: +3", "Acerto", 5) == "PACA0: +5"
    assert m.linha_nova("Dano: 1d8+3 (corte)", "Dano", [1, 8, 4]) == "Dano: 1d8+4 (corte)"
    assert m.linha_nova("Dano: 1d10 +3", "Dano", [2, 4, 3]) == "Dano: 2d4 +3"
    assert m.linha_nova("Dano: 1d6 +4, dobrado contra demônios", "Dano", [1, 6, 0]) == "Dano: 1d6, dobrado contra demônios"
    assert m.linha_nova("Dano: 1d6 (corte)", "Dano", [1, 6, 2]) == "Dano: 1d6+2 (corte)"
    assert m.linha_nova("  4 Força", "Força", 5) == "  5 Força"
    assert m.linha_nova("Peso máximo: 5", "Peso", 9) is None


def test_so_a_primeira_linha_do_campo():
    assert m.acertar("PACA0: +1\nPACA0: +4 contra trolls\nPeso: 2", [("Acerto", 2)]) == ("PACA0: +2\nPACA0: +4 contra trolls\nPeso: 2", [("PACA0: +1", "PACA0: +2")])


def test_o_ponto_da_linha_nao_vira_curinga():
    assert m._regex("Dano: 1d6 +4.") == r"Dano: 1d6 \+4\."

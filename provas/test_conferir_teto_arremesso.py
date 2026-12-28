"""teto da escada do P300: so o que e novo e passa do degrau reprova"""
import conferir_teto_arremesso as c

ITENS = {"liso1": ("dardo", 1, ()), "forte": ("dardo", 3, ()), "quatro": ("dardo", 4, ()), "arco": ("arco", 5, ())}


def test_acima_do_degrau():
    x = c.acima(ITENS, {"BG1": {"liso1": {"l": True}, "forte": {"l": False}, "arco": {"l": True}}})
    assert x == {("BG1", "forte"): (3, False, 1)}


def test_o_degrau_de_cima_so_vale_em_estoque_que_acaba():
    assert not c.acima(ITENS, {"BG2": {"quatro": {"ribald": False}}})
    assert c.acima(ITENS, {"BG2": {"quatro": {"ribald": True}}}) == {("BG2", "quatro"): (4, True, 3)}


def test_o_que_ja_vinha_na_base_nao_e_nosso():
    velho = {("BG1", "forte"): (3, False, 1)}
    assert not c.novos(velho, velho)
    assert c.novos({("BG1", "forte"): (3, True, 1)}, velho)  # a base vendia pouco, a nossa vende sem fim
    assert c.novos(velho, {})


def test_base_com_o_componente_nao_serve(tmp_path):
    (tmp_path / "WeiDU.log").write_text("~UNIVO_EET/UNIVO_EET.TP2~ #0 #2000 // Arremesso\n")
    assert c.main([str(tmp_path), str(tmp_path)]) == 2

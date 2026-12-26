import p174_vale as p


def test_le_os_cinco_roteiros_do_componente():
    r = p.roteiros()
    assert set(r) == {"zombiew", "gdchange", "ldchange", "c6behold", "bd5300"}
    assert r["bd5300"][0] == ['DisplayStringHead("bdhalata"']


def test_acusa_o_que_falta_o_que_sobrou_e_o_arquivo_vazio():
    regras = {"a": (["Novo(1)"], ["Velho(1)"]), "b": (["Novo(1)"], []), "c": (["x"], [])}
    assert p.faltas({"a": "novo( 1 )", "b": "Novo(1)", "c": "x"}, regras) == []
    assert p.faltas({"a": "Velho(1)", "b": "Novo(1)"}, regras) == [("a", "falta Novo(1) (pede 1, tem 0)"), ("a", "sobrou Velho(1)"), ("c", "nao existe ou esta vazio")]


def test_pasta_que_nao_e_jogo_sai_2(tmp_path):
    assert p.main([str(tmp_path)]) == 2


def test_texto_que_a_conversa_original_ja_usa_pede_a_vez_a_mais():
    regras = {"a": ([("X(1)", 2)], [])}
    assert p.faltas({"a": "X(1)"}, regras) == [("a", "falta X(1) (pede 2, tem 1)")]
    assert p.faltas({"a": "X(1) X(1)"}, regras) == []

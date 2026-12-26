from dependencias import dependencias


def test_segue_ate_o_fim_e_acha_os_dados(tmp_path):
    (tmp_path / "a.py").write_text("import b, os\nX = P / 'motivos.json'\nY = 'nao_existe.json'\n")
    (tmp_path / "b.py").write_text("def f():\n    from c import g\n")
    (tmp_path / "c.py").write_text("import a\n")
    (tmp_path / "motivos.json").write_text("{}")
    assert dependencias("a.py", tmp_path) == ["b.py", "c.py", "motivos.json"]


def test_a_entrega_que_chegou_pela_metade():
    d = dependencias("provar_poderes_classe.py")
    assert {"provar_talentos.py", "provar_resistencias.py", "provar_risco.py"} <= set(d)
    assert {"feiticos_iguais.py", "magias_iguais.py", "poderes_motivos.json"} <= set(dependencias("poderes_de_classe.py"))

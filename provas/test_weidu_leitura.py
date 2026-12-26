"""weidu_leitura: a pasta de atalhos"""
import weidu_leitura as w


def test_atalhos_em_maiusculas_e_o_jogo_nao_muda(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override" / "TRIGGER.ids").write_text("x")
    (tmp_path / "chitin.key").write_text("k")
    (tmp_path / "WeiDU.log").write_text("l")
    with w.jogo(tmp_path) as j:
        assert [x.name for x in (j / "override").iterdir()] == ["TRIGGER.IDS"]
        assert (j / "override" / "TRIGGER.IDS").read_text() == "x" and (j / "chitin.key").read_text() == "k"
        assert not (j / "WeiDU.log").exists()  # o que o WeiDU escrevesse no log cairia no do jogo
        (j / "novo.txt").write_text("fica na RAM")
    assert not j.exists() and sorted(x.name for x in tmp_path.iterdir()) == ["WeiDU.log", "chitin.key", "override"]

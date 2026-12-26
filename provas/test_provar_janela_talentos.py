"""O juiz da prova dos talentos le a gravacao mais nova da pasta, nao a primeira que o disco devolver."""
import provar_janela_talentos as p


def test_ultima_gravacao(tmp_path):
    assert p.ultima(tmp_path) is None
    for n in ("000000007-Seis", "000000001-(Abdel)-R-10", "000000001-(Abdel)-R", "000000001-(Abdel)-R-9", "000000001-(Abdel)-R-11"):
        (tmp_path / n).mkdir()
        if not n.endswith("-11"):  # pasta sem o jogo dentro nao conta
            (tmp_path / n / "BALDUR.gam").write_bytes(b"")
    assert p.ultima(tmp_path).name == "000000001-(Abdel)-R-10"

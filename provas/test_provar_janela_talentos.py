"""O juiz da prova dos talentos le a gravacao mais nova da pasta, nao a primeira que o disco devolver."""
import provar_janela_talentos as p


def test_ultima_gravacao(tmp_path):
    assert p.ultima(tmp_path) is None
    for n in ("000000007-Seis", "000000001-(Abdel)-R-10", "000000001-(Abdel)-R", "000000001-(Abdel)-R-9", "000000001-(Abdel)-R-11"):
        (tmp_path / n).mkdir()
        if not n.endswith("-11"):  # pasta sem o jogo dentro nao conta
            (tmp_path / n / "BALDUR.gam").write_bytes(b"")
    assert p.ultima(tmp_path).name == "000000001-(Abdel)-R-10"


def test_exporta_cobra_a_escolha_e_a_vida(monkeypatch, tmp_path):
    def nota(variaveis, vida):
        monkeypatch.setattr(p, "novo", lambda _: [("Abdel", variaveis, 10)])
        monkeypatch.setattr(p, "retrato", lambda *_: {})
        monkeypatch.setattr(p, "vida_posta", lambda _: vida)
        return next(p.julgar(tmp_path, ["exporta"]))[0]
    certas, uma = {"UVQ69": 1, "UVP04": 4, "UVQ69V": 1}, [(3, "UVQ69V1")]
    assert nota(certas, uma)
    assert not nota({"UVQ69": 1, "UVP04": 4}, [])  # antes do conserto: a escolha viajava e a vida nao
    assert not nota(certas, uma * 2) and not nota({"UVQ69": 1, "UVQ69V": 1}, uma)


def test_subir_de_nivel_cobra_area_nivel_escolha_e_vida(monkeypatch, tmp_path):
    def nota(area="AR0700", nivel=3, variaveis=None, vida=((3, "UVQ69V1"),)):
        monkeypatch.setattr(p, "novo", lambda _: [("Abdel", {"UVQ69": 1, "UVQ69V": 1} if variaveis is None else variaveis, 10)])
        monkeypatch.setattr(p, "onde_e_nivel", lambda _: (area, nivel))
        monkeypatch.setattr(p, "retrato", lambda *_: {})
        monkeypatch.setattr(p, "vida_posta", lambda _: list(vida))
        return next(p.julgar(tmp_path, ["bg2"]))[0]
    assert nota()
    assert not nota(area="BG2600") and not nota(nivel=1) and not nota(variaveis={}) and not nota(vida=())

import provar_religa_mapa as p


def test_tira_a_marca_antes_de_viajar():
    f = [x for _, x in p.fases(12)]
    i = next(k for k, x in enumerate(f) if "RemoveWorldmapAreaFlag" in x)
    assert "BG2800" in f[i] and "12" in f[i] and "RevealAreaOnMap" in f[i - 1] and any("MoveToArea" in x for x in f[i + 1:])
    assert not any("RemoveWorldmapAreaFlag" in x for x in f[:i])


def test_o_controle_inverte_a_saida(monkeypatch):
    for veio, controle, quer in ((0, False, 0), (1, False, 1), (0, True, 1), (1, True, 0), (2, True, 2), (2, False, 2)):
        monkeypatch.setattr(p.m, "main", lambda a, v=veio: v)
        assert p.main(["x", "y"] + ["--sem-vizinho"] * controle) == quer


def test_o_mapa_que_nao_fecha_so_vale_no_controle(monkeypatch, tmp_path):
    monkeypatch.setattr(p.m, "main", lambda a: 2)
    (tmp_path / "partida").mkdir()
    (tmp_path / "partida/chegou.png").touch()
    (tmp_path / "partida/jogo.log").write_text("UVREF BORDA\n")
    assert p.main(["x", str(tmp_path), "--sem-vizinho"]) == 0 and p.main(["x", str(tmp_path)]) == 2
    (tmp_path / "partida/jogo.log").write_text("UVREF fase 3\n")  # nem chegou à borda
    assert p.main(["x", str(tmp_path), "--sem-vizinho"]) == 2

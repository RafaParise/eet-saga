import json

import provas_da_final as p


def test_todo_programa_existe_e_nenhum_poe_conserto():
    for n, (_, prog, args) in p.PROVAS.items():
        assert (p.AQUI / prog).exists(), prog
        assert not {"--consertado", "--montado"} & set(args or []), n


def test_montagem_nova_pede_tudo_de_novo(tmp_path):
    p.anotar(tmp_path, "fora", 0, "velha")
    p.anotar(tmp_path, "morte", 1, "nova")
    assert p.estado(tmp_path, "nova") == {"morte": 1} and p.estado(tmp_path, "velha") == {"fora": 0}
    assert json.loads((tmp_path / "resultado.json").read_text())["morte"]["quando"]


def test_so_na_copia_e_a_saida_conta_o_que_falta(tmp_path, monkeypatch):
    j = tmp_path / "_prova-x"
    j.mkdir()
    (j / "WeiDU.log").write_text("a")
    monkeypatch.setattr(p, "SAIDA", tmp_path / "s")
    assert p.main(["estado", str(tmp_path)]) == 2 and p.main(["estado", str(j)]) == 2
    for n in p.PROVAS:
        p.anotar(tmp_path / "s/_prova-x", n, 0, p.impressao(j))
    assert p.main(["estado", str(j)]) == 0
    p.anotar(tmp_path / "s/_prova-x", "fora", 1, p.impressao(j))
    assert p.main(["estado", str(j)]) == 1


def test_so_o_sorteio_repete_e_para_no_primeiro_resultado(tmp_path, monkeypatch):
    j = tmp_path / "_prova-x"
    j.mkdir()
    (j / "WeiDU.log").write_text("a")
    monkeypatch.setattr(p, "SAIDA", tmp_path / "s")
    vezes = []

    class R:
        returncode = 2

    def roda(cmd, **k):
        vezes.append(cmd)
        r = R()
        r.returncode = 0 if len(vezes) == 2 else 2
        return r
    monkeypatch.setattr(p.subprocess, "run", roda)
    p.main(["rodar", str(j), "mapa"])
    assert len(vezes) == 2 and p.estado(tmp_path / "s/_prova-x", p.impressao(j)) == {"mapa": 0}
    p.main(["rodar", str(j), "fora"])
    assert len(vezes) == 3


def test_a_prova_roda_com_as_bibliotecas_do_jogo_de_verdade(tmp_path, monkeypatch):
    """27/12: sem a dos convidados o P23 dava certo na prova e errado no jogo"""
    j = tmp_path / "_prova-x"
    j.mkdir()
    (j / "WeiDU.log").write_text("a")
    monkeypatch.setattr(p, "SAIDA", tmp_path / "s")
    import crash_eet
    monkeypatch.setattr(crash_eet, "com_convidados", lambda c: {"LD_PRELOAD": "/x/convidados.so /x/desarme.so"})
    visto = []
    monkeypatch.setattr(p.subprocess, "run", lambda cmd, **k: visto.append(k["env"].get("UVABRIU_SO")) or type("R", (), {"returncode": 0})())
    p.main(["rodar", str(j), "fora"])
    assert visto == ["/x/convidados.so /x/desarme.so"]

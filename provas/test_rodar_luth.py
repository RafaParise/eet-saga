"""rodar_luth.py: so o que falta, repete o que falhou, e diz a verdade no fim"""
import os
import provar_fim_no_cais as f
import pytest
import rodar_luth as r


@pytest.fixture
def mesa(tmp_path, monkeypatch):
    c = tmp_path / "_prova-x"
    (c / "override").mkdir(parents=True)
    estado, chamadas, digital = {}, [], ["d1"]
    monkeypatch.setattr(r.n, "digital", lambda _c: digital[0])
    monkeypatch.setattr(r.n, "guardado", lambda _c, k: estado.get(k, {}))

    def liga(saida):
        def rodar(_c, nomes):
            chamadas.append(list(nomes))
            for k in nomes:
                estado[k] = {"saida": saida(k, len(chamadas)), "digital": "d1"}
        monkeypatch.setattr(r.n, "rodar", rodar)
    return c, estado, chamadas, digital, liga


def test_o_grupo():
    g = r.grupo()
    assert len(g) == len(set(g)) == 24 and g.index("cais") < g.index("cais-fim") and set(r.VALES) < set(g) and "resistencias" not in g


def test_tudo_certo_e_nada_a_repetir(mesa, capsys):
    c, _e, chamadas, _d, liga = mesa
    liga(lambda k, v: 0)
    assert r.main([str(c)]) == 0 and len(chamadas) == 1 and capsys.readouterr().out.endswith("LUTH saida 0\n")
    assert r.main([str(c)]) == 0 and len(chamadas) == 1


def test_repete_so_o_que_falhou_e_conta(mesa, capsys):
    c, _e, chamadas, _d, liga = mesa
    liga(lambda k, v: int(k == "bau" and v == 1))
    assert r.main([str(c)]) == 0 and chamadas[1] == ["bau"] and "so passaram na repeticao, olhar o porque: bau" in capsys.readouterr().out


def test_reprovada_vence_sem_prova(mesa, capsys):
    c, _e, _ch, _d, liga = mesa
    liga(lambda k, v: {"bau": 1, "cais": 2}.get(k, 0))
    assert r.main([str(c)]) == 1 and "nao deram 0: cais (2) bau (1)\nLUTH saida 1" in capsys.readouterr().out
    liga(lambda k, v: 2 if k in ("bau", "cais") else 0)
    assert r.main([str(c)]) == 2


def test_copia_que_muda(mesa, monkeypatch):
    c, _e, _ch, d, _liga = mesa
    monkeypatch.setattr(r.n, "rodar", lambda _c, nomes: d.__setitem__(0, "d2"))
    assert r.main([str(c)]) == 2


def test_nunca_no_instalado(tmp_path):
    with pytest.raises(SystemExit):
        r.main([str(tmp_path)])


def test_julgar_o_fim_no_cais():
    bom = "UVREF comeca\nUVREF morreu.\nUVNARRAC,m_nValue=1\nUVREF FALA 3 |*Na última noite do ano|\nUVREF segue 4\n"
    assert f.julgar(bom)[0] == 0
    assert f.julgar(bom + "UVREF fim\n")[0] == 1 == f.julgar(bom + "nao veio (o jogo morreu)")[0]
    assert f.julgar("UVREF comeca")[0] == 2 == f.julgar(bom.replace("última noite", ""))[0] == f.julgar(bom.replace("UVNARRAC", "X"))[0]


def copia_falsa(tmp_path, monkeypatch):
    monkeypatch.setattr(r.n, "SAIDAS", tmp_path / "saidas")
    c = tmp_path / "_prova-x"
    (c / "override").mkdir(parents=True)
    (c / "override/ui.menu").write_text("m")
    (c / "override/a.itm").write_text("item")
    (c / "weidu.conf").write_text("lang_dir = pt_BR\n")
    return c


def test_weidu_que_so_leu_nao_muda_a_copia(tmp_path, monkeypatch):
    c = copia_falsa(tmp_path, monkeypatch)
    d = r.digital(c)
    os.utime(c / "weidu.conf", ns=(1, 1))  # 30/12, 15h54: outra sessao leu a copia com o WeiDU e a serie parou em 11 de 24
    assert r.n.digital(c) != d
    assert r.digital(c) == d == r.n.digital(c)


def test_mudanca_de_verdade_continua_parando(tmp_path, monkeypatch):
    c = copia_falsa(tmp_path, monkeypatch)
    d = r.digital(c)
    (c / "weidu.conf").write_text("lang_dir = en_US\n")
    assert r.digital(c) != d
    (c / "weidu.conf").write_text("lang_dir = pt_BR\n")
    assert r.digital(c) == d
    (c / "override/a.itm").write_text("outro item")
    assert r.digital(c) != d


def test_a_serie_confere_pela_mesma_regra(tmp_path, monkeypatch):
    c = copia_falsa(tmp_path, monkeypatch)
    d, original, visto = r.digital(c), r.n.digital, []

    def prova(copia, _nomes):
        os.utime(c / "weidu.conf", ns=(5, 5))
        visto.append(r.n.digital(copia))
    monkeypatch.setattr(r.n, "rodar", prova)
    r.rodar(c, ["cais"])
    assert visto == [d] and r.n.digital is original

"""provas_da_telemetria.py: a lista e a ordem; nenhuma partida abre aqui."""
import provas_da_final as f
import provas_da_telemetria as m


def copia(tmp_path, nome="_prova-x"):
    c = tmp_path / nome
    c.mkdir()
    (c / "WeiDU.log").write_text("~X~ #0 #1\n")
    return c


def test_todo_programa_existe():
    for n, (_, _, prog, _) in m.TODAS.items():
        assert (f.AQUI / prog).is_file(), n


def test_so_quem_abre_o_jogo_pede_vaga(tmp_path):
    for n, (_, joga, *_r) in m.TODAS.items():
        c = m.comando(n, tmp_path / "_prova-x", tmp_path / "s")
        assert (c[0] == str(f.VAGA)) == joga, n
        assert not any("{" in x for x in c), n
    assert "livros-viagem" not in m.LEITURA and "tempo" in m.LEITURA


def test_os_livros_leem_a_viagem_que_ja_rodou():
    o = list(m.TODAS)
    assert o.index("viagem") < o.index("livros-viagem") and o.index("viagem-2") < o.index("livros-viagem-2")


def test_roda_guarda_e_devolve_o_motor(tmp_path, monkeypatch, capsys):
    c, pedidos = copia(tmp_path), []
    monkeypatch.setattr(m, "SAIDA", tmp_path / "saida")
    monkeypatch.setattr(f.subprocess, "run", lambda cmd, **_: pedidos.append(cmd) or type("R", (), {"returncode": 0})())
    antes = f.PROVAS, f.comando, f.SAIDA
    assert m.main(["rodar", str(c), "leitura"]) == 2  # faltam as partidas
    assert len(pedidos) == len(m.LEITURA) and not any(str(f.VAGA) == p[0] for p in pedidos)
    assert (f.PROVAS, f.comando, f.SAIDA) == antes
    assert m.main(["rodar", str(c)]) == 0 and len(pedidos) == len(m.TODAS)  # o que ja saiu 0 nao repete
    assert "falta" not in capsys.readouterr().out.splitlines()[-1]


def test_recusa_jogo_de_verdade_e_nome_errado(tmp_path, capsys):
    assert m.main(["rodar", str(copia(tmp_path, "eet"))]) == 2
    assert m.main(["rodar", str(copia(tmp_path)), "inventada"]) == 2


def test_chefe_novo_reprova_e_o_lido_passa():
    fim = "2 criaturas com vida minima: {}\n"
    assert m.chefes_novos("nunca  sarevo   Sarevok   vida 250\njanela riftc01  Doente\n" + fim) == []
    assert m.chefes_novos("nunca  hellir   Irenicus   vida 250\n" + fim) == ["hellir"]
    assert m.chefes_novos("Traceback") is None

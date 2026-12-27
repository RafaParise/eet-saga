"""provar_divida_interface: a leitura do log, sem abrir o jogo"""
import provar_divida_interface as m

VOLTA = "Name=UVVOLTOU1,m_nValue=1\nName=UVQGIRO,m_nValue=1015\nUVREF vivo\nName=UVQGIRO,m_nValue=1030\n"


def test_sem_divida_e_a_vista_passa():
    assert m.comparar("UVREF divida 1 true\n" + VOLTA + "UVREF divida 0 false\n", 1) == []


def test_divida_que_sobra_reprova():
    assert "sobrou divida" in m.comparar(VOLTA + "UVREF divida 1 false\n", 1)[0]


def test_interface_que_some_reprova():
    some = VOLTA + "UVREF divida 0 true\nName=UVQGIRO,m_nValue=1600\n"
    assert any("sumiu" in x for x in m.comparar(some, 1))


def test_sem_volta_ou_sem_conta_nao_prova():
    assert m.comparar("UVREF divida 0 false", 1)[0].startswith("SEM PROVA")
    assert m.comparar(VOLTA, 1)[0].startswith("SEM PROVA")


def test_a_medida_entra_antes_da_lista_de_fases():
    t = m.lua(m.ida.vi.ROTAS[False], recruta="volta", convidados=False, familiares=False)
    assert t.index("uvConvDivida") < t.rindex("uvP = {") and t.count("uvTickSemDivida = uvTick") == 1


def test_sem_so_vale_a_biblioteca_da_fonte_e_com_so_a_dada(tmp_path, monkeypatch):
    so, pedidos = tmp_path / "a.so", []
    so.write_bytes(b"x")
    (tmp_path / "partida").mkdir()
    (tmp_path / "partida/jogo.log").write_text("")
    monkeypatch.setattr(m.convidados, "compilar", lambda: so)
    monkeypatch.setattr(m.ida, "main", pedidos.append)
    monkeypatch.setattr(m.ida, "lua", m.ida.lua)
    monkeypatch.setenv("UVABRIU_SO", "")
    for a in (["copia", str(tmp_path), "--segunda"], ["copia", str(tmp_path), "--so", str(so), "--segunda"]):
        assert m.main(a) == 2 and m.os.environ["UVABRIU_SO"] == str(so)
    assert pedidos[0] == pedidos[1] and pedidos[0][:3] == ["copia", str(tmp_path), "--segunda"]
    assert m.main([]) == 2

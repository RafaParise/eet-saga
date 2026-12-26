import pytest

q = pytest.importorskip("provar_conversas_iwd")
D = {"0": [('Global("A","GLOBAL",0)', 1, "", "GOTO 1"), ("", 2, "", "EXIT")], "1": [("PartyHasItem(\"x\")", 3, "", "GOTO 9"), ("", 4, "", "GOTO 2")], "2": [("", 5, "", "GOTO 9")], "9": []}
TLK = ["", "um", "dois", "tres", "quatro", "Fala de Hjollder, <GABBER>, e o resto que e bem maior", "estado", "agradeco"]


def test_caminho_nao_passa_por_resposta_com_condicao():
    assert q.caminho(D, "0", "9") == [("0", 0), ("1", 1), ("2", 0)]
    with pytest.raises(ValueError):
        q.caminho(D, "9", "0")


def test_miolo_foge_do_nome_trocado():
    assert q.miolo(TLK[5]) == ", e o resto que e bem maior"


def test_julga_a_tela(monkeypatch):
    monkeypatch.setitem(q.CASOS, "x", ("DX", 0, {}, "0", ("oferece", "0", 0)))
    monkeypatch.setitem(q.CASOS, "y", ("DX", 0, {}, "0", ("vai", "0", 0, "1")))
    monkeypatch.setitem(q.CASOS, "z", ("DX", 0, {}, "0", ("marca", "0", 0, "V")))
    falas, tela = {"0": 6, "1": 7}, ["FALA fim |estado|", "OPCAO fim |um|"]
    assert q.julgar("x", tela, D, falas, TLK)[0] is True and q.julgar("x", ["FALA fim |estado|", "OPCAO fim |dois|"], D, falas, TLK)[0] is False
    assert q.julgar("x", ["FALA fim |outra tela|", "OPCAO fim |um|"], D, falas, TLK)[0] is None
    assert q.julgar("y", [*tela, "FALA depois |agradeco|"], D, falas, TLK)[0] is True and q.julgar("y", [*tela, "FALA depois ||"], D, falas, TLK)[0] is False
    assert [q.julgar("z", [*tela, m], D, falas, TLK)[0] for m in ("marca 1", "marca 0", "")] == [True, False, None]

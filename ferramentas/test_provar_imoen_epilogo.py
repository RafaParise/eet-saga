"""o juiz do provar_imoen_epilogo.py: 660 parado e defeito, acima de 660 e certo, e sem chegar la nao prova nada (01/01/2027)"""
import provar_imoen_epilogo as m
import pytest


def test_parou_em_660():
    assert m.julga("fora", ["chegou com plot 51", "palacio imoen 1", "epilogo 0 plot 650 imoen 0", "epilogo 7 plot 660 imoen 0"])[0] == "parou"


def test_andou():
    assert m.julga("membro", ["chegou com plot 51", "palacio imoen 1", "epilogo 0 plot 660 imoen 1", "epilogo 7 plot 665 imoen 1"]) == ("andou", "BD_PLOT 665, Imoen na area")


def test_sem_prova():
    assert m.julga("fora", ["epilogo 7 plot 665 imoen 1"])[0] == "sem prova"  # nao passou pelo fim do BG1
    assert m.julga("membro", ["chegou com plot 51", "palacio imoen 0", "epilogo 7 plot 660 imoen 0"])[0] == "sem prova"  # a do palacio nao nasceu
    assert m.julga("direto", ["epilogo 7 plot 650 imoen 0"])[0] == "sem prova"
    assert m.julga("direto", [])[0] == "sem prova"


def test_so_o_controle_pula_o_fim_do_bg1():
    tem = {c: any("c#st2so2" in x for _, x in m.fases(c)) for c in m.CASOS}
    assert tem == {"direto": False, "fora": True, "membro": True}
    assert any("JoinParty" in x for _, x in m.fases("membro")) and not any("JoinParty" in x for _, x in m.fases("fora"))


def test_chega_pela_porta_do_jogo_e_nao_salta_depois():
    for c in m.CASOS:
        x = [y for _, y in m.fases(c)]
        k = next(n for n, y in enumerate(x) if "BD6200" in y)
        assert "LeaveAreaLUA" in x[k] and "[1048.616]" in x[k] and "BD_PLOT" in x[k - 1]
        assert not any("JumpToPoint" in y or "MoveToArea" in y for y in x[k:])  # o salto depois da chegada perdia a conversa


def test_passa_pelo_palacio_que_recria_a_imoen_antes_do_epilogo():
    """01/01/2027, rodada 5: pular do plot 51 ao 650 fazia a Imoen faltar no caso membro"""
    for c in ("fora", "membro"):
        x = [y for _, y in m.fases(c)]
        onde = [next(n for n, y in enumerate(x) if t in y) for t in ("chegou com plot", '"BD_PLOT","GLOBAL",54', "'BD0103'", "palacio imoen", '"BD_PLOT","GLOBAL",650', "BD6200")]
        assert onde == sorted(onde), c
    assert not any("BD0103" in y for _, y in m.fases("direto"))


def test_recarga_parte_do_save_do_palacio(tmp_path):
    """01/01/2027: direto do palacio ao epilogo ha duas IMOEN2 na memoria; quem joga de verdade recarrega no meio"""
    for c in ("fora", "membro"):
        x = [y for _, y in m.fases(c, recarga=True)]
        assert not any("c#st2so2" in y or "BD0103" in y for y in x) and any("BD6200" in y for y in x)
        assert any("SaveGame(1)" in y for y in x[-2:])
        assert x[-6:] == [y for _, y in m.fases(c)][-6:]  # o mesmo epilogo, com e sem recarga
    (tmp_path / "fora/s1/000000001-(Abdel)-X").mkdir(parents=True)
    assert m.do_palacio(tmp_path, "fora").name.startswith("000000001-")
    with pytest.raises(SystemExit):
        m.do_palacio(tmp_path, "membro")
    assert m.julga("membro", ["recarga plot 54", "epilogo 7 plot 665 imoen 1"], True)[0] == "andou"
    assert m.julga("membro", ["recarga plot 0", "epilogo 7 plot 665 imoen 1"], True)[0] == "sem prova"

"""o juiz do provar_imoen_epilogo.py: 660 parado e defeito, acima de 660 e certo, e sem chegar la nao prova nada (01/01/2027)"""
import provar_imoen_epilogo as m


def test_parou_em_660():
    assert m.julga("fora", ["chegou com plot 51", "epilogo 0 plot 650 imoen 0", "epilogo 7 plot 660 imoen 0"])[0] == "parou"


def test_andou():
    assert m.julga("membro", ["chegou com plot 51", "epilogo 0 plot 660 imoen 1", "epilogo 7 plot 665 imoen 1"]) == ("andou", "BD_PLOT 665, Imoen na area")


def test_sem_prova():
    assert m.julga("fora", ["epilogo 7 plot 665 imoen 1"])[0] == "sem prova"  # nao passou pelo fim do BG1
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

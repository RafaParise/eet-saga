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


BOM = ["chegou com plot 51", "palacio imoen 1", "epilogo 7 plot 665 imoen 1"]
PAROU = ["chegou com plot 51", "palacio imoen 1", "epilogo 7 plot 660 imoen 0"]


@pytest.mark.parametrize(("volta", "quer"), [(["recarga plot 54", "epilogo 7 plot 665 imoen 1"], 0), (["recarga plot 54", "epilogo 7 plot 660 imoen 0"], 1), ([], 2)])
def test_quem_parou_recomeca_do_palacio_e_a_recarga_decide(monkeypatch, tmp_path, volta, quer):
    rodadas = []

    def rodar(copia, destino, casos, *a, **k):
        rodadas.append((str(destino), list(casos)))
        return {c: volta if "recarga" in str(destino) else PAROU if c == "membro" else BOM for c in casos}
    monkeypatch.setattr(m.p, "rodar", rodar)
    monkeypatch.setattr(m, "do_palacio", lambda antes, caso: tmp_path)
    assert m.main([str(tmp_path), str(tmp_path / "d")]) == quer
    assert rodadas == [(str(tmp_path / "d"), list(m.CASOS)), (str(tmp_path / "d/recarga"), ["membro"])]


def test_controle_parado_nao_prova_nem_recarrega(monkeypatch, tmp_path):
    vezes = []
    monkeypatch.setattr(m.p, "rodar", lambda c, d, casos, *a, **k: vezes.append(1) or {x: PAROU if x == "direto" else BOM for x in casos})
    assert m.main([str(tmp_path), str(tmp_path / "d")]) == 2 and len(vezes) == 1


def test_caminho_passa_pelas_areas_do_siege_entre_o_palacio_e_o_epilogo_sem_recarregar():
    x = [y for _, y in m.fases("membro", caminho=m.CAMINHO)]
    onde = [next(n for n, y in enumerate(x) if t in y) for t in ("palacio imoen", "SaveGame(1)", "'BD4600'", "'BD5200'", '"BD_PLOT","GLOBAL",650', "BD6200")]
    assert onde == sorted(onde)
    assert not any(a in y for y in x for a in ("BD6100", "BD3000", "BD7210"))  # a cena final e a que puxa a equipe de volta: a partida nao chegava ao epilogo (02/01/2027)
    assert not any("caminho" in y for _, y in m.fases("membro"))


def test_parada_no_caminho_reprova_sem_segunda_chance(monkeypatch, tmp_path):
    vezes = []
    monkeypatch.setattr(m.p, "rodar", lambda c, d, f, *a, **k: vezes.append(1) or {"membro": PAROU})
    assert m.main([str(tmp_path), str(tmp_path / "d"), "--so", "membro", "--caminho"]) == 1 and vezes == [1]
    monkeypatch.setattr(m.p, "rodar", lambda c, d, f, *a, **k: {"membro": BOM})
    assert m.main([str(tmp_path), str(tmp_path / "d"), "--so", "membro", "--caminho"]) == 0


def test_so_a_ultima_linha_diz_fim():
    """a espera do fim e por pedaco de texto: "fim do BG1" encerrava a partida antes do save do epilogo (02/01/2027)"""
    for c in m.CASOS:
        for k in ({}, {"caminho": m.CAMINHO}, {"recarga": True}):
            x = [y for _, y in m.fases(c, **k)]
            assert [n for n, y in enumerate(x) if "uvLog('fim" in y] == [len(x) - 1], (c, k)


def test_o_save_do_palacio_e_o_mais_velho(tmp_path):
    for n in ("000000001-(Abdel)-X-10", "000000001-(Abdel)-X-2", "000000001-(Abdel)-X", "000000002-(Abdel)-Y"):
        (tmp_path / "fora/s1" / n).mkdir(parents=True)
    assert m.do_palacio(tmp_path, "fora").name.endswith("X") and [s.name[-3:] for s in m.rapidos(tmp_path / "fora")] == [")-X", "X-2", "-10"]


def test_no_caminho_grava_no_palacio_antes_e_depois_do_epilogo():
    x = [y for _, y in m.fases("membro", caminho=m.CAMINHO)]
    grava = [n for n, y in enumerate(x) if "SaveGame(1)" in y]
    epilogo = next(n for n, y in enumerate(x) if "BD6200" in y)
    assert len(grava) == 3 and grava[1] < epilogo < grava[2] and "caminho BD5200" in x[grava[1] - 1]


def test_a_medida_diz_onde_esta_cada_imoen_e_quem_levou_a_marca(monkeypatch, tmp_path):
    s = tmp_path / "s1/000000001-(Abdel)-X"
    s.mkdir(parents=True)
    (s / "BALDUR.SAV").write_bytes(b"..bd0103.are..BD4600.ARE..")
    gente = [{"onde": "fora da equipe", "area": "", "roteiro": "IMOEN_", "proprias": {}}, {"onde": "area guardada", "area": "BD0103", "roteiro": "BDIMOEN", "proprias": {"K#PARTYSOD": 1}}]
    monkeypatch.setattr(m.de, "procura", lambda p, n: gente)
    x, = m.medida(tmp_path)
    assert "areas guardadas BD0103 BD4600;" in x and "2 IMOEN2" in x
    assert "sem area (fora da equipe, roteiro IMOEN_, marca 0)" in x and "BD0103 (area guardada, roteiro BDIMOEN, marca 1)" in x


def test_heroi_morto_nao_e_defeito_da_historia():
    """02/01/2027: o dragao da BD7210 matou o heroi, BD_PLOT ficou em 660 e a prova disse "parou"; so a foto mostrou "o personagem principal morreu" """
    antes = ["chegou com plot 51", "palacio imoen 1"]
    assert m.julga("fora", antes + ["epilogo 0 plot 660 imoen 0 vivo 0", "epilogo 13 plot 660 imoen 0 vivo 0"])[0] == "sem prova"
    assert m.julga("fora", antes + ["epilogo 0 plot 660 imoen 0 vivo 0", "epilogo 13 plot 660 imoen 0 vivo 1"])[0] == "parou"
    assert m.julga("fora", antes + ["epilogo 13 plot 665 imoen 1 vivo 0"])[0] == "andou"  # a conversa prende a fila de ordens do heroi
    assert all("UVVIVO" in y for _, y in m.epilogo() if "uvLog(" in y)


def test_no_caminho_o_heroi_nao_morre_e_as_areas_se_escolhem(monkeypatch, tmp_path):
    x = [y for _, y in m.fases("membro", caminho=("BD4600",))]
    assert next(n for n, y in enumerate(x) if "MINHP1" in y) < next(n for n, y in enumerate(x) if "'BD4600'" in y)
    assert not any("BD5200" in y for y in x) and not any("MINHP1" in y for _, y in m.fases("membro"))
    viu = []
    monkeypatch.setattr(m.p, "rodar", lambda c, d, f, *a, **k: viu.append([y for _, y in f["membro"] if "uvLog('caminho" in y]) or {"membro": BOM})
    for extra in ([], ["BD4600"]):
        m.main([str(tmp_path), str(tmp_path / "d"), "--so", "membro", "--caminho", *extra])
    assert [len(v) for v in viu] == [2, 1]


def test_a_troca_so_entra_quando_se_pede(monkeypatch, tmp_path):
    viu = []
    monkeypatch.setattr(m.p, "rodar", lambda c, d, f, *a, postos=None, **k: viu.append(postos and postos()) or {"membro": BOM})
    for d in ("override", "troca", "errada"):
        (tmp_path / d).mkdir()
    (tmp_path / "override/IMOEN_.bcs").write_bytes(b"velho")
    (tmp_path / "troca/imoen_.bcs").write_bytes(b"novo")
    for extra in ([], ["--troca", str(tmp_path / "troca")]):
        assert m.main([str(tmp_path), str(tmp_path / "d"), "--so", "membro", "--caminho", *extra]) == 0
    assert viu == [None, {tmp_path.resolve() / "override/IMOEN_.bcs": b"novo"}]
    for nome in (None, "naoexiste.bcs"):
        if nome:
            (tmp_path / "errada" / nome).write_bytes(b"x")
        with pytest.raises(SystemExit):
            m.trocados(tmp_path, tmp_path / "errada")


def test_saiu_entra_e_sai_antes_da_cena_e_nao_roda_sozinho():
    x = [y for _, y in m.fases("saiu", caminho=("BD4600",))]
    onde = [next(n for n, y in enumerate(x) if t in y) for t in ("JoinParty()", "LeaveParty()", "c#st2so2", "'BD0103'", "'BD4600'", "BD6200")]
    assert onde == sorted(onde) and len(set(onde)) == len(onde)
    assert not any("LeaveParty" in y for _, y in m.fases("membro")) and "saiu" not in m.CASOS

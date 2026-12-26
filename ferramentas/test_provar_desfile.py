"""P168: o que cada componente poe em cena, e quem leva a culpa quando o jogo cai. Sem jogo."""
import provar_desfile as d
from provar_passagem import por_no_sav

TEM = {"cre": {"orco"}, "itm": {"esp1", "esp2", "esp3"}, "spl": set(), "sto": {"loja"}, "are": {"ar0100"}}
CRIA, AREAS, NOMES = {"mau.bcs": ["orco"], "fala.dlg": ["orco"]}, {"ar0100": ["ar0100"]}, {"orco": "ORCO"}


def test_acoes_por_tipo_com_limite_e_o_roteiro_pelo_dono():
    x = d.acoes({"esp1.itm", "esp2.itm", "esp3.itm", "mau.bcs", "ar0100.bcs", "fala.dlg", "some.itm", "x.bam"}, TEM, CRIA, AREAS, NOMES, 2)
    assert x == [("cre", "orco", "ORCO"), ("itm", "esp1", ""), ("itm", "esp2", ""), ("dlg", "fala", "orco"), ("are", "ar0100", "")]
    assert d.acoes({"x.bam", "y.2da"}, TEM, CRIA, AREAS, NOMES) == []


def test_toda_acao_se_anuncia_antes_e_a_area_vai_por_ultimo():
    lote = [(0, ("are", "ar0100", "")), (1, ("cre", "orco", "ORCO")), (2, ("sto", "loja", ""))]
    fs = [x for _, x in d.fases(lote, NOMES) if "vai " in x]
    assert ["uvLog('vai %d')" % i in x for i, x in zip((1, 2, 0), fs)] == [True] * 3 and fs[0].index("vai 1") < fs[0].index("CreateCreature")


def test_culpa_e_da_ultima_anunciada():
    lote = [(i, None) for i in range(3)]
    assert d.julgar(["vai 0", "vai 1"], lote) == ({0}, 1, "o jogo caiu ou prendeu")
    assert d.julgar(["vai 0", "vai 1", "vai 2", "acabou", "gravou", "voltou 0 1", "fim"], lote) == ({0, 1, 2}, None, "")
    assert d.julgar(["vai 0", "acabou", "gravou", "voltou 1 1", "fim"], lote)[2] == "gravar e recarregar nao fechou"  # a recarga nao aconteceu: a variavel de sujeira ficou
    assert d.julgar([], lote)[2] == "a partida nem comecou"


def test_a_marca_que_a_prova_espera_casa_com_a_linha_que_o_jogo_escreve():
    import re
    lote = [(8, ("sto", "loja", "")), (80, ("sto", "loja", ""))]
    esperas = [x[4:] for x in d.passos(lote).split() if x.startswith("log:UVREF.vai")]
    linha = "INFO: LUA: UVREF vai 8"  # o numero e a ultima coisa da linha
    assert re.search(esperas[0], linha) and not re.search(esperas[0], linha + "0")


def _are(marcas):
    b = bytearray(0x11C)
    d.struct.pack_into("<II", b, 0x88, len(b), len(marcas))
    return bytes(b) + b"".join(m.encode().ljust(84, b"\0") for m in marcas)


def test_area_so_passa_se_a_marca_ficou_nela():
    crua = _are(["UVD5", "OUTRA"])
    onde = d.visitadas(d.areas_do_sav(por_no_sav(por_no_sav(b"SAV V1.0", "AR0100.are", crua), "AR0200.are", crua)))
    assert onde == {5: {"ar0100", "ar0200"}}
    lote = [(5, ("are", "AR0100", "")), (6, ("are", "ar0100", ""))]
    assert d.aconteceu(["vai 5", "vai 6"], lote, onde) == {5: True, 6: False}  # 26/12: a loja aberta parou o mundo e a area 'passou' sem ninguem entrar
    assert d.aconteceu(["vai 5", "vai 6"], lote, None) == {5: None, 6: None}


def test_conversa_loja_e_criatura_deixam_marca_no_log():
    lote = [(1, ("dlg", "fala", "orco")), (2, ("dlg", "muda", "orco")), (3, ("sto", "loja", "")), (4, ("sto", "loja", "")), (7, ("cre", "orco", "ORCO")), (8, ("cre", "orco", "ORCO")), (9, ("cre", "x", ""))]
    linhas = ["vai 1", "fala ", "fala Oi", "vai 2", "fala ", "vai 3", "loja 3", "vai 4", "vai 7", "nasceu 7 1", "vai 8", "nasceu 8 0", "vai 9", "acabou", "fala Depois"]
    assert d.aconteceu(linhas, lote, {}) == {1: True, 2: False, 3: True, 4: False, 7: True, 8: False, 9: None}


def test_tela_esquecida_fecha_antes_de_cada_acao_e_da_recarga():
    fs = [x for _, x in d.fases([(0, ("are", "ar0100", "")), (3, ("dlg", "fala", "orco"))], NOMES)]
    for i in (0, 3):
        assert any(x.index("uvMundo()") < x.index(f"vai {i}") for x in fs if f"'vai {i}'" in x)
    assert any("uvMundo() loadScreen:LoadGame" in x for x in fs) and sum('SetGlobal("UVD0","MYAREA",1)' in x for x in fs) == 2


def test_areas_em_partida_propria():
    ab = [(0, ["cre", "a", "", ""]), (1, ["are", "b", "", ""]), (2, ["dlg", "c", "", ""]), (3, ["are", "d", "", ""])]
    assert [i for i, _ in d.proximas(ab, 9)] == [0, 2] and [i for i, _ in d.proximas(ab[1:], 9)] == [1, 3] and len(d.proximas(ab, 1)) == 1


def test_so_a_primeira_area_perdida_leva_a_culpa():
    tipos = {1: "are", 2: "are", 3: "are", 4: "are", 7: "dlg", 8: "itm"}
    z = d.julgar_marcas([7, 8, 1, 2, 3, 4], {1: True, 2: False, 3: False, 4: True, 7: False, 8: None}, dict.fromkeys(tipos, ""), tipos, False)
    assert z == {7: "de novo", 8: "passou", 1: "passou", 2: "de novo", 3: "", 4: "passou"}
    assert d.julgar_marcas([2], {2: False}, {2: "de novo"}, tipos, False) == {2: "nao aconteceu"}
    assert d.julgar_marcas([1], {1: None}, {1: ""}, tipos, True) == {1: ""}  # caiu: sem save nao se sabe
    assert d.julgar_marcas([1], {1: None}, {1: ""}, tipos, False) == {1: "de novo"}  # acabou sem gravar: repete, sem laco sem fim


def test_nome_que_o_motor_nao_le_nao_desfila():
    tem = {**TEM, "itm": {"dw#marker_file", "esp1"}}  # 26/12: marcador de mod com 14 letras; o motor procura DW#MARKE, nao acha e cai
    assert d.acoes({"dw#marker_file.itm", "esp1.itm"}, tem, CRIA, AREAS, NOMES) == [("itm", "esp1", "")]


def test_a_abertura_do_bg2_vai_por_ultimo_e_e_pulada():
    lote = [(4, ("are", "ar0602", "")), (5, ("are", "ar0100", "")), (6, ("cre", "orco", "ORCO"))]
    t = d.passos(lote).split()
    assert [x for i, x in enumerate(t) if "vai" in x and x not in t[:i]] == ["log:UVREF.vai.6$", "log:UVREF.vai.5$", "log:UVREF.vai.4$"]
    assert "pula:UVREF.acabou" in t and "pula:" not in d.passos(lote[1:])  # a cena para o relogio da prova: so o Esc do jogador a encurta
    vai = [x for _, x in d.fases(lote, NOMES) if "uvLog('vai " in x]
    assert ["vai 4" in x for x in vai] == [False, False, True]
    dois = d.passos(lote + [(9, ("are", "ar0602", ""))]).split()
    assert dois.index("pula:UVREF.vai.9$") < dois.index("log:UVREF.acabou")


def test_area_de_encontro_se_prova_pelo_lugar_da_equipe_no_save():
    # 26/12: bg5600, bg5601, ar0042 e ar0043 sao descartadas ao sair, com a marca dentro; a equipe ESTAVA na bg5601 quando gravou
    g = bytearray(0x200)
    d.struct.pack_into("<II", g, 0x20, 0x80, 1)
    g[0x80 + 0x18:0x80 + 0x1E] = b"BG5601"
    assert d.onde_parou(bytes(g)) == "bg5601"
    lote = [(5, ("are", "ar0100", "")), (6, ("are", "bg5601", ""))]
    assert d.com_o_lugar({5: {"ar0100"}}, lote, "bg5601") == {5: {"ar0100"}, 6: {"bg5601"}}
    assert d.com_o_lugar({}, lote, "ar0300") == {6: {"ar0300"}}  # parou noutro lugar: a area 6 segue sem prova
    assert d.com_o_lugar({}, [(1, ("dlg", "fala", "orco"))], "ar0300") == {}


def test_area_que_repete_vai_sozinha():
    ab = [(1, ["are", "b", "", "de novo"]), (3, ["are", "d", "", "de novo"]), (4, ["are", "e", "", ""])]
    assert d.proximas(ab, 9) == ab[:1] and [i for i, _ in d.proximas(ab[2:], 9)] == [4]


def test_conversa_que_so_abre_na_missao_recebe_a_condicao_dela():
    est = lambda *c: [("", x, []) for x in c]  # noqa: E731
    assert d.chave_da_conversa(est('Global("DerilLich","GLOBAL",1)\n', 'Global("DerilLich","GLOBAL",2)')) == ['SetGlobal("DerilLich","GLOBAL",1)']
    assert d.chave_da_conversa(est('Global("a","GLOBAL",1)', "NumTimesTalkedTo(0)", "True()\r\n")) == []  # uma ja abre sem nada
    assert d.chave_da_conversa(est('PartyHasItem("X")', 'Global("a","LOCALS",1)')) == []  # nao se sabe preparar: tenta assim mesmo
    assert d.chave_da_conversa(est("", "")) is None  # so entra pela conversa de outro (c6warsa1): nunca abre sozinha
    x = [y for _, y in d.fase(("dlg", "fala", "orco"), NOMES, 3, {"fala": ['SetGlobal("a","GLOBAL",1)']})]
    assert 'SetGlobal("a","GLOBAL",1)' in x[0] and "StartDialogOverride" in x[1]

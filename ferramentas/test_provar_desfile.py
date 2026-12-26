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

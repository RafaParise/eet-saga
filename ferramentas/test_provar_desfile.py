"""P168: o que cada componente poe em cena, e quem leva a culpa quando o jogo cai. Sem jogo."""
import provar_desfile as d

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

import struct

import pytest

import provar_gatilhos_area as g


def gat(vars_=(), mortes=()):
    return {"vars": list(vars_), "mortes": list(mortes)}


def test_acha_o_valor_que_serve_a_todas_as_condicoes():
    assert g.valor([(False, "globalgt", 3), (False, "globallt", 6), (True, "global", 4)]) == 5
    assert g.valor([(False, "global", 1), (False, "global", 2)]) is None
    assert g.valor([(False, "globaltimernotexpired", 0)]) == g.LONGE and 0 < g.valor([(False, "globaltimerexpired", 0)]) < 100


def test_preparo_liga_variavel_de_area_e_a_morte():
    p, m = g.preparo(gat(["global(Abriu,MYAREA,1)", "!global(X,GLOBAL,0)"], ["trgeni01", "!yxun"]), "ar0100")
    assert m == "" and p["ABRIU", "AR0100"] == 1 and p["X", "GLOBAL"] != 0 and p["SPRITE_IS_DEADTRGENI01", "GLOBAL"] > 0 and p["SPRITE_IS_DEADYXUN", "GLOBAL"] <= 0


def test_diz_por_que_nao_da():
    assert "LOCALS" in g.preparo(gat(["global(a,LOCALS,1)"]), "ar0100")[1]
    assert g.preparo(gat(["global(a,GLOBAL,1)", "global(a,GLOBAL,2)"]), "ar0100")[1].startswith("IMPOSSIVEL")


NADA = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
ACAO = 'AC\n120OB\n' + NADA + 'OB\n' + NADA + 'OB\n' + NADA + '0 0 0 0 0"cena%d" "" AC\n'


def roteiro(n):
    bloco = 'CR\nCO\nTR\n16399 %d 0 0 0 "AR0100X" "" OB\n' + NADA + 'TR\nCO\nRS\nRE\n100' + ACAO + 'RE\nRE\n50' + ACAO + 'RE\nRS\nCR\n'
    return ("SC\n" + "".join(bloco % (i, i, i) for i in range(n)) + "SC\n").encode()


def test_marca_so_o_bloco_pedido_em_cada_resposta_e_nao_muda_o_resto():
    import historia_intacta as h
    antes, depois = h.bcs(roteiro(3)), h.bcs(g.marcar(roteiro(3), {1: 42}))
    assert len(depois) == 3 and depois[0] == antes[0] and depois[2] == antes[2] and depois[1][0] == antes[1][0]
    for (peso, a), (peso2, d) in zip(antes[1][1], depois[1][1]):
        assert peso == peso2 and d[1:] == a and d[0].startswith("30OB") and '"GLOBALUVG42"' in d[0]


def test_bloco_que_nao_existe_e_erro():
    import pytest
    with pytest.raises(AssertionError):
        g.marcar(roteiro(2), {5: 1})


def test_o_que_acaba_o_jogo_vai_sozinho_e_ninguem_se_perde():
    da = [{"id": i, "faz": [("endcredits", "")] if i == 3 else [("startcutscene", "x")]} for i in range(8)]
    z = g.dividir(da, 3)
    assert [[x["id"] for x in q] for q in z] == [[0, 1, 2], [4, 5, 6], [7], [3]]


def test_le_a_marca_do_log(tmp_path):
    (tmp_path / "jogo.log").write_text("INFO: LUA: UVREF gat 4 1\nINFO: LUA: UVREF gat 5 0\nINFO: LUA: UVREF gat 6 nil\n")
    assert g.ler_marcas(tmp_path) == {4: True, 5: False, 6: False}


def test_documento_separa_o_que_disparou_do_que_so_tem_motivo():
    base = {"mortes": [], "vars": [], "outras": [], "jogo": "BG2"}
    gat = [{**base, "roteiro": "ar0100", "bloco": 1, "faz": [("startcutscene", "cena1")]}, {**base, "roteiro": "cena1", "bloco": 0, "faz": [("chapter", "3")]},
           {**base, "roteiro": "porta", "bloco": 0, "outras": ["clicked"], "faz": [("startcutscene", "x")]}, {**base, "roteiro": "ar0200", "bloco": 0, "faz": [("startcutscene", "y")]}]
    plano = [{"id": "ar0100#1", "motivo": ""}, {"id": "ar0200#0", "motivo": ""}]
    t = g.documento(gat, plano, {"ar0100#1": "disparou"}, [])
    assert "| ar0100#1 | nada | startcutscene cena1 | disparou |" in t and "quem a comeca: ar0100#1 (disparou em jogo)" in t
    assert "| ar0200#0 | nada | startcutscene y | sem prova |" in t and "pisar, clicar ou abrir" in t


def test_gatilho_que_abre_cena_conta_pela_linha_do_motor(tmp_path):
    """26/12: a cena que ele abre para o relogio da prova, a leitura nunca vem, mas o motor ja escreveu que a marca ligou"""
    (tmp_path / "jogo.log").write_text("INFO: LUA: UVREF gat 12 1\nINFO: sAchieveID=NONE,m_sGlobalName=UVG13,m_nValue=1\nINFO: sAchieveID=NONE,m_sGlobalName=UVG14,m_nValue=0\nnao veio no log: UVREF.gat.13[^0-9]\n")
    assert g.ler_marcas(tmp_path) == {12: True, 13: True}


def test_quem_a_cena_de_outro_calou_volta_em_lote_e_nao_sozinho():
    """26/12: a cena do 1o gatilho para o relogio, 8 de 9 ficavam sem leitura e cada um virava uma partida de 3 min"""
    da = [{"id": f"ar{i}#1", "n": i, "faz": []} for i in range(9)]
    jogadas = []

    def joga(lote, nome):
        ns = [x["n"] for x in lote]
        jogadas.append((nome, ns))
        m = {}
        for n in ns:
            if n == 7:
                break  # prende antes de qualquer marca
            m[n] = n != 5  # o 5 e lido e nao dispara
            if n in (0, 3):
                break  # dispara e abre cena: ninguem depois dele e lido
        return m
    g.rodadas(da, 9, joga)
    assert jogadas == [("lote0", list(range(9))), ("lote1", list(range(1, 9))), ("lote2", [4, 5, 6, 7, 8]), ("lote3", [7, 8]), ("lote4", [8]), ("so-ar5-1", [5]), ("so-ar7-1", [7])]


def test_marca_de_quem_nao_e_do_lote_nao_conta(tmp_path):
    """26/12: o roteiro leva a marca de todos os gatilhos dele, tambem dos que estao em outro lote ("12 de 9 dispararam"); contar os de fora faria o lote parecer lido e voltar para sempre"""
    assert g.do_lote({1: True, 7: True, 9: False}, [{"n": 1}, {"n": 2}, {"n": 9}]) == {1: True, 9: False}


def test_preparo_poe_quantas_mortes_o_roteiro_pede():
    k = ("SPRITE_IS_DEADUDUMB02", "GLOBAL")
    assert p_(["udumb02"], [("global", 3)])[0][k] == 3
    assert p_(["udumb02"], [("globalgt", 5)])[0][k] == 6
    assert p_(["udumb02", "!udumb02"], [("globalgt", 1), ("globalgt", 3)])[0][k] in (2, 3)
    assert p_(["udumb02"], [None])[0][k] >= 1  # Dead("x"): uma basta
    assert p_(["udumb02", "!udumb02"], [("global", 3), ("globalgt", 2)])[1].startswith("IMPOSSIVEL")


def p_(mortes, quantas):
    return g.preparo({**gat(mortes=mortes), "quantas": quantas}, "ar2400")


def test_bloco_anterior_que_tambem_serve_e_calado_pela_condicao_que_so_ele_tem():
    """26/12: id1105#9 (Everard vivo) tomava a vez do #10 (Everard morto), e o 10 constava como quem nao dispara"""
    vivo = {"bloco": 9, "outras": [], **gat(["global(FIM,MYAREA,0)", "global(PORTAL,GLOBAL,0)"], ["!everard"])}
    morto = {"bloco": 10, "outras": [], **gat(["global(FIM,MYAREA,0)", "global(PORTAL,GLOBAL,0)"])}
    prep = g.preparo(morto, "id1105")[0]
    k = ("SPRITE_IS_DEADEVERARD", "GLOBAL")
    assert g.calar([vivo, morto], morto, prep, "id1105")[k] > 0
    assert g.calar([vivo, morto], vivo, g.preparo(vivo, "id1105")[0], "id1105") == {}  # quem vem depois nao toma a vez
    outro = {**vivo, "vars": ["global(FIM,MYAREA,0)", "global(PORTAL,GLOBAL,2)"]}
    assert g.calar([outro, morto], morto, prep, "id1105") == {}  # nao se satisfaz: nada a calar
    assert g.calar([{**vivo, "outras": ["range"]}, morto], morto, prep, "id1105") == {}


def test_o_que_cala_vai_antes_de_entrar_na_area():
    lua = [x for _, x in g.fases([{"n": 7, "area": "id1105", "prep": {("A", "GLOBAL"): 1}, "antes": {("M", "GLOBAL"): 1}}])]
    onde = lambda t: next(i for i, x in enumerate(lua) if t in x)  # noqa: E731
    assert onde('"M"') < onde("MoveToArea") and any('"A"' in x for x in lua[onde("MoveToArea") + 1:])


def test_nunca_mexe_no_capitulo_para_calar():
    y = {"bloco": 1, "outras": [], **gat(["globallt(CHAPTER,GLOBAL,20)", "global(B,GLOBAL,0)"])}
    x = {"bloco": 2, "outras": [], **gat(["global(A,GLOBAL,1)"])}
    assert g.calar([y, x], x, {("A", "GLOBAL"): 1}, "id1105") == {("B", "GLOBAL"): 1}
    assert g.calar([{**y, "vars": y["vars"][:1]}, x], x, {("A", "GLOBAL"): 1}, "id1105") == {}


def test_a_global_do_gatilho_ja_esta_ligada_ao_entrar_e_a_da_area_so_depois():
    fs = [y for _, y in g.fases([{"n": 7, "area": "id9712", "prep": {("RETURN_TO_LONELYWOOD", "GLOBAL"): 1, ("PORTA", "ID9712"): 2}}])]
    entra = next(i for i, y in enumerate(fs) if "MoveToArea('ID9712')" in y)
    com = lambda z: [i for i, y in enumerate(fs) if z in y]  # noqa: E731
    assert com('SetGlobal("RETURN_TO_LONELYWOOD","GLOBAL",1)') == [entra - 1, entra + 1]
    assert com('SetGlobal("PORTA","ID9712",2)') == [entra + 1]


def test_filme_da_primeira_entrada_conta_como_visto():
    """26/12: id9100#3 toca o HOWSEER ao entrar, o relogio da prova para e o #10 e o #11 ficavam sem leitura"""
    bloco = lambda pede, faz: f'CR\nCO\nTR\n{pede} "" OB\n{g.NADA}TR\nCO\nRS\nRE\n100AC\n30OB\n{g.NADA}AC\nAC\n{faz}OB\n{g.NADA}AC\nRE\nRS\nCR\n'  # noqa: E731
    bcs = ("SC\n" + bloco('16399 0 0 0 0 "GLOBALHOW_SEER_MOV"', 167) + bloco('16399 0 0 0 0 "MYAREAFILME"', 167) + bloco('16399 0 0 0 0 "GLOBALOUTRA"', 120) + bloco('16399 0 1 0 0 "GLOBALNEGADA"', 167) + "SC\n").encode()
    assert g.filmes(bcs, "id9100") == {("HOW_SEER_MOV", "GLOBAL"): 1, ("FILME", "ID9100"): 1}
    assert g.filmes(bcs, "id9100", menos=0) == {("FILME", "ID9100"): 1}


def test_o_protagonista_nao_morre_na_chegada():
    fs = [y for _, y in g.fases([{"n": 7, "area": "iw6400", "prep": {("A", "GLOBAL"): 6}}])]
    onde = lambda z: next(i for i, y in enumerate(fs) if z in y)  # noqa: E731
    assert onde("GiveItemCreate(\"MINHP1\"") < onde("XEquipItem(\"MINHP1\"") < onde("MoveToArea('IW6400')")


def test_variavel_de_area_ja_vem_ligada_no_arquivo_da_area():
    """oh8000#29 (26/12): a cena da primeira entrada na taverna segurava o roteiro da area; a variavel que a cala, por SetGlobal antes de a area existir, nao pegava"""
    var = lambda nome, x: struct.pack("<32s8xi40x", nome, x)  # noqa: E731
    are = bytearray(b"AREAV1.0".ljust(0x11C, b"\1")) + var(b"PORTA", 3) + var(b"TAVERNA", 0) + b"fim"
    struct.pack_into("<II", are, 0x88, 0x11C, 2)
    b = g.com_variaveis(bytes(are), {"Taverna": 1, "NOVA": 5})
    o, n = struct.unpack_from("<II", b, 0x88)
    assert {b[o + 84 * i:o + 84 * i + 32].rstrip(b"\0"): struct.unpack_from("<i", b, o + 84 * i + 0x28)[0] for i in range(n)} == {b"PORTA": 3, b"TAVERNA": 1, b"NOVA": 5}
    assert o + 84 * n == len(b) and [k for k in range(len(are)) if b[k] != are[k] and not 0x88 <= k < 0x90] == []
    with pytest.raises(ValueError):
        g.com_variaveis(bytes(0x200), {"A": 1})


def test_dentro_da_area_so_repoe_a_variavel_de_quem_nao_disparou():
    """27/12: zerar MoveOdrenKnights com a cena ja aberta rodou a cena duas vezes e derrubou o jogo"""
    lua = [x for _, x in g.fases([{"n": 7, "area": "ar3000", "prep": {("TRAVA", "AR3000"): 0}}])]
    poe = [x for x in lua if '"TRAVA"' in x]
    assert len(poe) == 1 and poe[0].index("if uvLe('UVG7') ~= 1 then") < poe[0].index('"TRAVA"') and poe[0].endswith("end")


def test_o_que_ja_aconteceu_em_jogo_vai_antes():
    assert g.JA_FOI["BD_FISTS_ATTACK"][("CHAPTER", "GLOBAL")] == 9


def test_filme_de_variavel_com_rs_no_nome():
    b = b'SC\nCR\nCO\nTR\n16399 0 0 0 0 "GLOBALCRUSADERS" "" OB\nTR\nCO\nRS\nRE\n100AC\n167OB\nOB\nAC\nRE\nRS\nCR\nSC\n'
    assert g.filmes(b, "ar0001") == {("CRUSADERS", "GLOBAL"): 1}

"""a regra do motor em provar_contrafeiticos.py, sem jogo"""
import pytest

pr = pytest.importorskip("provar_contrafeiticos", reason="precisa das ferramentas da EET")


def ef(op=1, poder=3, modo=0, escola=1, dissipa=1, nivel=10, tipo=1, fonte="A", p2=0):
    return (op, poder, 0, p2, modo, 9999, escola, dissipa, nivel, tipo, fonte)


@pytest.mark.parametrize("dele,meu,sorteio,sai", [
    (10, 10, 50, False), (10, 10, 51, True),  # igual: 49 em 100
    (10, 20, 0, False), (10, 20, 1, True),  # dez acima: so o 0 falha
    (10, 6, 90, False), (10, 6, 91, True),  # quatro abaixo: 9 em 100
    (22, 10, 99, False), (15, 10, 99, False),  # cinco abaixo ou mais: nunca (Legado de Bhaal soma 12)
])
def test_dissipar(dele, meu, sorteio, sai):
    assert (pr.sobra([ef(nivel=dele)], [(58, 0, 0x20001, 0)], meu, sorteio) == []) == sai


def test_dissipar_respeita_a_marca_e_o_modo_zero_tira_tudo():
    fica = ef(dissipa=0)
    assert pr.sobra([ef(nivel=40), fica], [(58, 0, 0, 0)], 1, 0) == [fica]


def test_tipo_tira_ate_o_nivel_e_poupa_o_permanente():
    alto, fixo, outro = ef(poder=9), ef(modo=9), ef(tipo=2)
    assert pr.sobra([ef(), alto, fixo, outro], [(221, 5, 1, 0)], 1) == [alto, fixo, outro]


def test_um_so_tira_o_de_maior_nivel_e_tudo_da_mesma_magia():
    a, b, a0 = ef(poder=7, fonte="A"), ef(poder=5, fonte="B"), ef(poder=0, fonte="A")
    assert pr.sobra([b, a, a0], [(230, 8, 1, 0)], 1) == [b]
    assert pr.sobra([ef(poder=9), b], [(230, 8, 1, 0)], 1) == [ef(poder=9)]


def test_um_so_nunca_escolhe_nivel_zero():
    so = [ef(poder=0)]
    assert pr.sobra(so, [(230, 9, 1, 0)], 1) == so


def test_quem_barra():
    eu = ("X", 1, 4)
    assert pr.barra(ef(op=205, p2=4), (230, 8, 1, 5), eu) and not pr.barra(ef(op=205, p2=1), (230, 8, 1, 5), eu)
    # Imunidade: Abjuracao segura o Fender (poder 5) e nao o Golpe de Feitico (poder 10): os dois vistos em jogo em 25/12
    fender = ("SPWI513", 1, 15)
    assert pr.barra(ef(op=204, p2=1), (221, 9, 2, 5), fender) and not pr.barra(ef(op=204, p2=1), (221, 9, 1, 10), fender) and not pr.barra(ef(op=204, p2=5), (221, 9, 2, 5), fender)
    assert pr.barra(ef(op=101, p2=230), (230, 8, 1, 5), eu)


def test_ataque_magico_tipo_4_fura_desvio_armadilha_e_imunidade_sem_gastar():
    """SPWI321 e SPWI419 em jogo, 25/12: 34 criaturas so batem com esta regra"""
    ataque, tira = ("SPWI419", 1, 4), [(230, 8, 1, 5)]
    assert not any(pr.barra(ef(op=op, p2=p2), tira[0], ataque) for op, p2 in ((200, 5), (201, 5), (259, 5), (204, 1)))
    assert pr.barra(ef(op=226, p2=4), tira[0], ataque)
    d = protecao(200, 12, 5, "D")
    assert pr.gastar([d], tira, ataque) == [d]


def test_efeito_240_tira_so_o_icone_daquele_numero():
    icone, outro, sono = ef(op=142, p2=36), ef(op=142, p2=7), ef(op=39, p2=36)
    assert pr.sobra([icone, outro, sono], [(240, 2, 36, 9)], 40) == [outro, sono]


def test_efeito_321_tira_pelo_nome_do_feitico():
    assert pr.sobra([ef(op=24, fonte="SPWI205"), ef(op=24, fonte="SPWI811")], [(321, "SPWI811", 0, 3)], 40) == [ef(op=24, fonte="SPWI205")]


def test_escudo_antimagia_e_lancado_por_cada_um_em_si():
    tudo = " ".join(z for _, z in pr.fases([("uvk0", ["SPWI102"])], "SPWI630"))
    assert 'ActionOverride("uvk0",ApplySpellRES("UVWI630",Myself))' in tudo.replace("\\", "")
    assert 'ActionOverride("uvquem",ApplySpellRES("SPWI513","uvk0"))' in " ".join(z for _, z in pr.fases([("uvk0", ["SPWI102"])], "SPWI513")).replace("\\", "")


def test_cura_tira_o_efeito_que_ela_cura():
    assert pr.CURA[161] == (24,) and pr.CURA[162] == (109, 175)
    assert pr.sobra([ef(op=24), ef(op=76)], [(337, -1, z, 0) for z in pr.CURA[161]], 40) == [ef(op=76)]


def test_forca_menor_do_mesmo_feitico_gasta_o_seu_tanto():
    """Favor de Ilmater (forcas 9 e 1) contra o Desvio Menor, em jogo: 4 vira 3"""
    d = protecao(200, 4, 1, "D")
    assert pr.gastar([d], [(0, 0, 0, 1)], ("ILMENDU", 2, 13)) == [protecao(200, 3, 1, "D")]
    assert pr.gastar([d], [(337, -1, 24, 9)], ("ILMENDU", 2, 13)) == [d]


def test_escudo_de_feitico_barra_o_fender_pelo_tipo_15():
    fender = ("SPWI513", 1, 15)
    assert pr.barra(ef(op=226, p2=15), (221, 9, 2, 5), fender) and not pr.barra(ef(op=226, p2=4), (221, 9, 2, 5), fender)


def protecao(op, quanto, nivel, fonte):
    return (op, 7, quanto, nivel, 0, 9999, 1, 0, 10, 1, fonte)


def test_quem_segura_perde_o_nivel_do_contrafeitico_e_em_zero_cai_inteiro():
    fender, tira = ("SPWI513", 1, 15), [(221, 9, 2, 5)]
    desvio, menor, icone = protecao(200, 12, 5, "D"), protecao(201, 4, 5, "M"), ef(op=142, fonte="M")
    assert pr.gastar([desvio, menor, icone], tira, fender) == [protecao(200, 7, 5, "D")]
    assert pr.gastar([protecao(226, 1, 15, "E")], tira, fender) == []
    assert pr.gastar([desvio], [(221, 9, 1, 10)], ("SPWI903", 1, 4)) == [desvio]  # nivel 10 passa


def test_o_controle_espera_o_mesmo_tempo():
    g = [(f"uvk{i:04}", ["SPWI102"]) for i in range(40)]
    assert sum(z[0] for z in pr.fases(g, "nada")) == sum(z[0] for z in pr.fases(g, "SPWI513"))


def test_grupos_poem_todos_uma_vez_e_isolam_quem_protege():
    censo = {"P": [ef(op=102)], **{f"N{i}": [ef(op=54)] for i in range(13)}, "VAZIO": []}
    g = pr.grupos(censo)
    assert ["P"] in g and sorted(sum(g, [])) == sorted(["P", *(f"N{i}" for i in range(13))]) and max(map(len, g)) <= pr.NO_GRUPO


def test_quem_tem_visao_verdadeira_nao_divide_o_bicho_com_ilusao():
    visao = list(ef(op=328))
    visao[3] = 72
    censo = {"SPCL232": [tuple(visao)], "UVW120": [ef(op=159)], "SPPR101": [ef(op=54)]}
    assert ["SPCL232"] in pr.grupos(censo)


def test_toda_partida_com_contrafeitico_marca_o_lance_e_grava_de_novo():
    # 25/12: um comentario no meio da linha engoliu o segundo save e a fila inteira saiu "sem prova"
    gente = [("uva0", ["SPWI408"]), ("uva1", ["SPWI310"])]
    for contra, vezes in ((None, 1), ("nada", 2), ("niveis", 2), ("SPWI321", 2)):
        texto = [c for _, c in pr.fases(gente, contra)]
        assert sum("SaveGame(1)" in x for x in texto) == vezes, contra
        assert sum("'lancado'" in x for x in texto) == vezes - 1, contra
    espera = lambda q: sum(ms for ms, _ in pr.fases(gente, q))  # noqa: E731
    assert espera("nada") == espera("SPWI321")


def test_efeito_que_vence_antes_do_segundo_save_nao_conta():
    e = lambda modo, fim: (248, 3, 0, 0, modo, fim, 1, 1, 20, 1, "SPCL906")  # noqa: E731
    assert not pr.dura_ate(e(4096, 31823), 2123)  # visto em jogo: vencia em 2121 s
    assert pr.dura_ate(e(4096, 36179), 2123) and pr.dura_ate(e(9, 0), 2123)


def test_sem_forma_1_fica_so_a_ultima_do_nivel_1_em_diante():
    import struct
    formas = [bytes([1]) + bytes(15) + struct.pack("<H", n) + bytes(12) + struct.pack("<HH", 1, i) + bytes(6) for i, n in enumerate((1, 2))]
    b = bytes(0x64) + struct.pack("<IHIHH", 0x72, 2, 0x72 + 80, 0, 0) + b"".join(formas) + b"A" * 48 + b"B" * 48
    assert len(formas[0]) == 40
    c = pr.sem_forma_1(b)
    h, n, o = struct.unpack_from("<IHI", c, 0x64)
    nivel, quantos, primeiro = struct.unpack_from("<H", c, h + 0x10)[0], *struct.unpack_from("<HH", c, h + 0x1E)
    assert (n, nivel, quantos, c[o + 48 * primeiro:o + 48 * primeiro + 1]) == (1, 1, 1, b"B")


def test_o_clerigo_entra_na_prova_pela_copia_sem_a_forma_1():
    acoes = " ".join(x for _, x in pr.fases([("uva0", ["SPWI408"])], "SPPR303"))
    assert "UVPR303" in acoes and '"SPPR303"' not in acoes


def test_321_agendado_apaga_a_propria_magia_antes_do_segundo_save():
    # visto em jogo: save em 2116 s e 2124 s, a Mao Esmagadora de Bigby se apaga no quadro 31832
    agenda = lambda modo, fim: (321, 0, 0, 0, modo, fim, 6, 1, 1, 11, "SPWI918A", "SPWI918A")  # noqa: E731
    assert pr.apagados([agenda(7, 31832)], 2124) == {"SPWI918A"}
    assert pr.apagados([agenda(7, 40000)], 2124) == set()  # ainda nao chegou a hora
    assert pr.apagados([agenda(1, 31832)], 2124) == set()  # nao e agendado
    assert pr.apagados([(*agenda(7, 31832)[:11], "")], 2124) == set()


def test_partida_isolada_so_desempata_com_criaturas_bastantes_e_todas_certas():
    certo, errado, vazio = (True, "g", ["A"], "4 efeitos, 0 tirados"), (False, "g", ["A"], "SUMIU A op 39"), (True, "g", ["A"], "0 efeitos, 0 tirados")
    assert pr.da_cena([certo] * 40, "A")
    assert not pr.da_cena([certo] * 39 + [errado], "A")
    assert not pr.da_cena([certo] * 19, "A")
    assert not pr.da_cena([vazio] * 40, "A")  # a magia nem pegou: nao prova nada
    assert not pr.da_cena([certo] * 40, "B") and not pr.da_cena([], "A")

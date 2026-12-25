import struct

import gerar_magias_iwd2 as g
import magias_iwd2 as m2
import magias_novas as mn

STR = {str(k): {"TO_HIT": "0", "DAMAGE": "0"} for k in range(26)} | {"25": {"TO_HIT": "7", "DAMAGE": "14"}}
DEX = {str(k): {"AC": "0"} for k in range(26)} | {"17": {"AC": "-3"}}
SAVE = {k: {str(n): "14" for n in range(1, 51)} for k in ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")}


def cao(**k):
    base = {"for": 13, "des": 17, "nivel": 1, "bba": 1, "classe": 5, "ca": 12, "ataques": 1, "r_magia": 0}
    base |= {"r_" + x: 0 for x in ("fogo", "frio", "elet", "acid", "corte", "esmaga", "perfura", "missil")}
    return base | k


def test_ficha_desconta_o_atributo_que_o_motor_soma():
    f = g.ficha2(cao(), STR, DEX, SAVE)
    assert f["ca"] == 20 - 15 + 3 and f["tac0"] == 20 - 2 and f["dano"] == 1  # CA 15 de la = 5 aqui, com -3 da Destreza por conta do motor
    f = g.ficha2(cao(**{"for": 29, "nivel": 16, "bba": 0, "r_frio": 20, "r_magia": 20}), STR, DEX, SAVE)
    assert f["tac0"] == 20 - 25 + 7 and f["dano"] == 9 - 14 and f["ataques"] == 4 and f["r"]["frio"] == 100 and f["r_magia"] == 15


def test_magia_bem_formada_e_nao_vale_para_este_alvo_e_pergunta_na_hora():
    d = g.spl(1, 6, 3, "uvmw124c", [(1, 1, 100, 3, 1, [g.efeito(mn.e(324, 6, 98, res="@"), 3, "spwi350")]), (5, 1, 100, 3, 1, [g.efeito(mn.dano(mn.FOGO, 2, 6), 3, "spwi350")])])
    ho, hn, eo = struct.unpack_from("<IHI", d, 0x64)
    assert (ho, hn, eo, len(d)) == (0x72, 2, 0x72 + 80, 0x72 + 80 + 96)
    assert struct.unpack_from("<HH", d, ho + 40 + 0x1E) == (1, 1)
    assert d[eo + 12] == 0 and d[eo + 0x14:eo + 0x1B] == b"spwi350"


def test_numero_livre_pula_arquivo_e_ids():
    assert g.livres({"spwi301"}, "IDS\n2302 X\n", 1, 3, range(1, 5)) == [3, 4]


def test_magias_nunca_comecam_mais_fracas_que_o_original():
    esfolar = next(m for m in mn.M if m["iwd"] == "spwi810")
    assert esfolar["f"](1)[0]["dado"] == (16, 4) and esfolar["f"](30)[0]["dado"] == (30, 4)
    assert all(m["niveis"][0] == 1 for m in mn.M)


def test_toda_convocada_tem_molde_e_nome_curto():
    for x in g.usadas():
        assert x in g.MOLDE and len(g.nome_cre(x)) <= 8


def test_marca_da_spell_ids():
    assert m2.nossas("IDS\n2121 UVM_SPWI124_A1\r\n1119 UVM_SPWI124_D1\n2304 WIZARD_FIREBALL\n") == {"spwi124": ["spwi121", "sppr119"]}


def test_imunidade_da_propria_magia_nao_barra_o_resto():
    import auditar_feiticos as af
    es = [g.efeito(mn.e(102, 3, dur=60), 3, "x"), g.efeito(mn.e(185, 0, 2, dur=60), 3, "x"), g.efeito(mn.e(102, 9, dur=60), 3, "x")]
    assert af.barrados(es) == [185, 102]
    assert af.barrados(g.imunidade_no_fim(es)) == [102]  # 102 depois do 102 do mesmo poder: por isso o casco usa poder 9 e poe o nivel 9 por ultimo
    b = g.spl(1, 6, 3, "x", [(1, 1, 100, 3, 1, es[:2])])
    d = g.consertada(b, True, [g.efeito(mn.e(142, dur=5), 3, "x")])
    ho, _, eo = struct.unpack_from("<IHI", d, 0x64)
    assert struct.unpack_from("<H", d, ho + 0x1E)[0] == 3 and [struct.unpack_from("<HB", d, eo + 48 * k) for k in range(3)] == [(185, 2), (142, 2), (102, 2)]

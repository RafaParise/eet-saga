"""as contas do gerador de corpos, sem arquivo do jogo"""
import struct

import bam_foto
import cabecas
import gerar_corpos as c
import numpy as np


def test_bam_vai_e_volta():
    qs = [(np.array([[0, 0, 5], [80, 1, 0]], np.uint8), 1, 2), (np.zeros((1, 1), np.uint8), 0, 0)]
    b = c.grava_bam(qs, [[0, 1, 0], [1]], bytes(1024))
    lidos, ciclos, _, _ = c.le_quadros(b)
    assert ciclos == [[0, 1, 0], [1]]
    assert [(m.tolist(), x, y) for m, x, y in lidos] == [(m.tolist(), x, y) for m, x, y in qs]


def test_escala_mantem_o_pe():
    m, cx, cy = c.escala(np.full((60, 20), 50, np.uint8), 10, 60, .5, .5)
    assert m.shape == (30, 10) and (cx, cy) == (5, 30)


def test_cabeca_vai_ao_lugar_do_elmo_e_tira_a_velha():
    corpo = np.zeros((70, 21), np.uint8)
    corpo[12:70, 5:16] = 60          # couro
    corpo[0:12, 5:16] = 80           # cabelo da cabeca velha
    elmo = np.zeros((70, 21), np.uint8)
    elmo[0:12, 5:16] = 9
    m, cx, cy = c.prega("goblin", (corpo, 10, 70), (elmo, 10, 70), 0, 1, 1, 5)
    assert not ((m >= 76) & (m < 88)).any()           # o goblin nao tem cabelo
    y, x = np.nonzero((m >= 40) & (m < 52))
    assert abs(x.mean() - cx) < 1 and -75 < y.mean() - cy < -55


def test_toda_cabeca_usa_so_as_tintas_do_jogo_e_muda_com_a_direcao():
    for nome in cabecas.CABECAS:
        frente, costas = cabecas.desenho(nome, 0, 5), cabecas.desenho(nome, 8, 5)
        assert frente != costas and set(frente.values()) <= set(range(4, 16)) | set(range(40, 52)) | set(range(76, 88))


def test_loba_muda_o_pelo_e_guarda_o_olho_vermelho():
    pal = bytearray(1024)
    pal[40:43], pal[80:83] = bytes((20, 40, 90)), bytes((10, 20, 200))  # azul, verde, vermelho
    novo = c.pelo_claro(bytes(pal))
    assert novo[80:83] == bytes((10, 20, 200)) and max(novo[40:43]) - min(novo[40:43]) < 25


def test_elmo_casa_pelo_ciclo_quando_o_corpo_tem_quadro_a_mais():
    assert c.par_do_elmo([[0, 1], [3, 4]], [[0, 1], [2, 3]]) == {0: 0, 1: 1, 3: 2, 4: 3}


def test_armadura_completa_vem_do_desenho_de_cada_classe():
    """o nivel 4 do corpo B mora em CHMC4 (clerigo) e CHMF4 (guerreiro); ate 24/12/2026 o gerador procurava CHMB4, que nao existe"""
    from types import SimpleNamespace as N
    nomes = [f"CHM{x}G1" for x in ("B1", "B2", "B3", "C4", "F4", "T1", "T4", "W1", "W4")]
    feito = dict(c.tarefas(N(k=N(r={(n, c.BAM): 0 for n in nomes}, ov={}, j=None))))
    assert feito["ZGMF4G1"] == ("corpo", "gnomo", "F", "4", "G1") and feito["ZGMC4G1"] == ("corpo", "gnomo", "C", "4", "G1")
    assert feito["ZGMT4G1"][2:4] == ("T", "4") and "ZRMF4G1" in feito and not any(n[3:5] == "B4" for n in feito)


def test_figura_em_dois_quadros_vai_e_volta():
    alto, baixo = np.full((64, 20), 50, np.uint8), np.full((70, 18), 9, np.uint8)
    q = c.desmonta(c.mesa([(alto, -25, -16), (baixo, -26, 0)]))
    assert [(m.tolist(), x, y) for m, x, y in q] == [(alto.tolist(), -25, -16), (baixo.tolist(), -26, 0)]


def test_figura_crescida_leva_a_arma_junto():
    """a mao e o cabo no mesmo ponto antes de crescer continuam no mesmo ponto depois, em toda raca"""
    for nome in c.FIGURAS:
        mao, cabo = np.zeros((320, 320), np.uint8), np.zeros((320, 320), np.uint8)
        mao[c.TELA_Y + 84:c.TELA_Y + 94, c.TELA_X + 28:c.TELA_X + 38] = 45
        cabo[c.TELA_Y + 84:c.TELA_Y + 94, c.TELA_X + 28:c.TELA_X + 38] = 9
        a, b = (np.argwhere(c.estica(t, *c.ajuste(nome))) for t in (mao, cabo))
        assert len(a) and (a == b).all()


def test_estica_nao_inventa_tinta():
    t = np.zeros((320, 320), np.uint8)
    t[100:120, 100:110], t[100:120, 110:120] = 45, 80
    assert set(np.unique(c.estica(t, 1.42, 1.5, (131, 154), (62, 62)))) == {0, 45, 80}


def test_cada_raca_e_sexo_tem_letra_propria_para_as_armas_da_figura():
    letras = [c.RACAS[n][4][2] for n in c.FIGURAS]
    assert len(set(letras)) == len(letras) == 24 and not set(letras) & set("SMLNH")  # S M L N H sao do jogo


def test_barba_sai_e_o_peito_fecha():
    t = np.zeros((320, 320), np.uint8)
    t[c.TELA_Y + 50:c.TELA_Y + 100, c.TELA_X + 40:c.TELA_X + 84] = 30   # roupa
    t[c.TELA_Y + 40:c.TELA_Y + 50, c.TELA_X + 56:c.TELA_X + 68] = 45    # rosto
    t[c.TELA_Y + 50:c.TELA_Y + 80, c.TELA_X + 56:c.TELA_X + 68] = 80    # barba
    novo, _, _ = c.tira_cabeca(t, 62, 51, False, False)
    peito = novo[c.TELA_Y + 66:c.TELA_Y + 80, c.TELA_X + 56:c.TELA_X + 68]
    assert not ((novo >= 76) & (novo < 88)).any() and ((peito >= 28) & (peito < 40)).all()


def test_arma_que_passa_da_tela_da_figura_encolhe_so_no_comprimento_e_a_que_cabe_fica_igual():
    """o motor pinta a figura em 128 por 160 e corta o resto: na raca grande a ponta da lamina sumia (P122, 25/12)"""
    mao = np.array([40.0, 90.0])

    def tela(y0, y1):
        t = np.zeros((320, 320), np.uint8)
        t[c.TELA_Y + y0:c.TELA_Y + y1, c.TELA_X + 37:c.TELA_X + 43] = 45
        return t
    curta, longa = tela(80, 95), tela(20, 95)
    for nome in ("ogro", "kobold"):
        assert (c.arma_na_tela(curta, nome, mao) == c.estica(curta, *c.ajuste(nome))).all()
    antes, depois = (np.argwhere(t) - (c.TELA_Y, c.TELA_X) for t in (c.estica(longa, *c.ajuste("ogro")), c.arma_na_tela(longa, "ogro", mao)))
    assert antes[:, 0].min() < 0 <= depois[:, 0].min() <= 3                              # a ponta aparece, e a arma vai ate a borda
    assert abs(int(antes[:, 0].max()) - int(depois[:, 0].max())) <= 1                     # do lado que cabia, nada muda
    assert abs(int(np.ptp(antes[:, 1])) - int(np.ptp(depois[:, 1]))) <= 1                  # a grossura e a da raca


def test_raca_nova_tem_todas_as_tabelas_e_numero_so_dela():
    """P318: a pixie entrou em RACAS e ficou fora de SO, e o gerador caia com KeyError"""
    novas = [n for n in c.RACAS if n not in c.JA_TEM]
    assert set(novas) == set(c.NOVAS) == set(c.FIGURAS) == set(c.SO) and all(c.FIGURAS[n][0] in c.QUEIXO for n in novas)
    assert len(set(c.NOVAS.values())) == len(novas) and max(c.NOVAS.values()) < 0xE0  # 0xE0 em diante e de outra gente


def test_cabeca_desenhada_tem_contorno_e_a_pixie_ganha_asas_sem_cobrir_o_corpo():
    for nome in ("homem-lagarto", "mulher-lagarto", "minotauro", "minotaura"):
        m, x, queixo = c.desenhado(nome, 1.1)
        assert 0 < x < m.shape[1] and 0 < queixo <= m.shape[0] and set(np.unique(m)) <= {0, *range(4, 16), *range(40, 52), *range(76, 88)}
    corpo = np.zeros((320, 320), np.uint8)
    corpo[c.TELA_Y + 60:c.TELA_Y + 150, c.TELA_X + 50:c.TELA_X + 74] = 30
    novo = corpo.copy()
    c.asas_e_antenas(novo, "pixie", c.TELA_X + 62, c.TELA_Y + 80, .8)
    assert (novo[corpo > 0] == 30).all() and ((novo >= 4) & (novo < 16)).sum() > 150


def test_nome_que_ja_esta_no_jogo_nosso_refaz_dos_gigantes_fica_e_de_terceiro_reprova(tmp_path):
    from types import SimpleNamespace as N

    import pytest
    for d, n in (("univo_aparencia/dados/bam0", "ZGMB1G1"), ("univo_eet/gigantes", "ZRMB1G1")):
        (tmp_path / d).mkdir(parents=True)
        (tmp_path / d / f"{n}.BAM").touch()
    (tmp_path / "WeiDU.log").touch()
    k = lambda *mais: N(k=N(r={(n, c.BAM): 0 for n in ("CHMB1G1", "CDMB1G1", *mais)}, ov={}, j=tmp_path))  # noqa: E731
    feito = dict(c.tarefas(k("ZGMB1G1", "ZRMB1G1")))
    assert "ZGMB1G1" in feito and "ZRMB1G1" not in feito and "ZRMB1G1" in dict(c.tarefas(k()))
    with pytest.raises(AssertionError):
        c.tarefas(k("ZGFB1G1", "CHFB1G1"))


def test_nenhuma_raca_nova_veste_a_figura_original_so_com_outra_cabeca():
    """leva 18f: o homem-lagarto era a figura do humano, na mesma altura e com a mesma roupa, com outra cabeca (14 pares acima de 70%)"""
    for nome, (base, roupa, sx, sy, *_) in c.FIGURAS.items():
        if base in ("CHM", "CHF"):  # quem usa o corpo do humano quase do tamanho dele muda de roupa
            assert all(roupa[k] != k for k in "FCT"), nome


def test_arco_que_o_1070_ja_pos_para_as_racas_nao_para_a_montagem_do_zero(tmp_path):
    """01/01/2027: a _prova-zero parou na aparencia porque os arcos com flecha das racas novas ja estavam na override, postos por nos"""
    from types import SimpleNamespace as N
    (tmp_path / "univo_eet/flecha").mkdir(parents=True)
    (tmp_path / "univo_eet/flecha/WGSBSSA.BAM").touch()
    (tmp_path / "WeiDU.log").touch()
    feito = dict(c.tarefas(N(k=N(r={(n, c.BAM): 0 for n in ("WQLBSSA", "WGSBSSA")}, ov={}, j=tmp_path))))
    assert "WGSBSSA" in feito

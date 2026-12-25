"""elmos_iguais.py com cabeças de mentira: nenhum desenho do jogo."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path.home() / "Projetos/univo-unificado/entregas-eet"))
import elmos_iguais as m
import provar_elmos_iguais as prova
from estocada_antiga import Bam, escrever


def cabeca(alto=10, dy=0, dx=0, cor=70, lado=5):
    y, x = np.mgrid[0:alto, -lado:lado + 1]
    return y.ravel() + dy, x.ravel() + dx, np.full(y.size, cor, np.uint8)


def bam(pontos, ciclos):
    import chapeu_antigo as ch
    return Bam(escrever([ch.quadro(p, 0, 0, 0) for p in pontos], ciclos, bytes(1024), 0))


def test_cada_parte_vai_para_a_sua_no_mesmo_tom():
    t = m.tabela(m.TROCA["H5"])
    assert t[4 + 3] == 64 + 3 and t[64 + 3] == 64 + 3 and t[28] == 28 and list(t[:4]) == [0, 1, 2, 3]
    assert {(i - 4) // 12 for i in m.tabela(m.TROCA["QS"])[4:88]} == {4}


def test_repinta_nao_mexe_em_lugar_nem_no_fundo():
    b = bam([cabeca(dy=-50, dx=3, cor=10)], [[0]])
    n = Bam(m.repinta(b, m.TROCA["H5"]))
    assert (n.pontos(0)[0] == b.pontos(0)[0]).all() and set(n.pontos(0)[2]) == {70} and n.transp == b.transp


def test_nove_direcoes_do_corpo_novo_nas_cinco_do_antigo():
    assert [m.direcao(c) for c in range(9)] == [0, 1, 1, 2, 2, 3, 3, 4, 4] and m.direcao(9) == 0


def test_braco_na_frente_da_cabeca_esconde_o_elmo_ali():
    cheio = cabeca(12)
    cheio[2][:] = 64 + (cheio[1] + 5) + cheio[0] % 2  # os tons dizem qual pedaço da cabeça é este
    atras = cheio[0] - 40, cheio[1] + 6, cheio[2]
    fica = atras[1] > 5  # metade esquerda coberta
    dy, dx, some = m.coberto(tuple(q[fica] for q in atras), cheio)
    assert (dy, dx) == (-40, 6) and some and all(x <= 5 for _, x in some)


def corpo(posicoes, ciclos=9):
    """nove direções iguais, a cabeça em cada posição pedida"""
    n = len(posicoes)
    return bam([cabeca(10, y, x) for y, x in posicoes], [list(range(n))] * ciclos)


def test_elmo_novo_segue_a_cabeca_quadro_a_quadro():
    lugares = [(-50, 0), (-48, 4), (-40, 9), (-30, 12)]
    casco, chifre = cabeca(10, -45), cabeca(14, -49, 0, 8, 7)
    ler = {"WQLH0A1": corpo(lugares), "WQLH3A1": corpo(lugares), "WPLH0A1": bam([casco], [[0]] * 8), "WPLH3A1": bam([chifre], [[0]] * 8)}.get
    b = Bam(m.novo(ler, "H3", "WQL", "A1")[0])
    assert [(int(b.pontos(k)[0].min()), round(b.pontos(k)[1].mean())) for k in range(4)] == [(y - 4, x) for y, x in lugares]
    assert not prova.saltos(b, ler("WQLH0A1"))


def test_a_prova_acusa_elmo_que_fica_para_tras():
    cab = corpo([(-50, 0), (-50, 0), (-30, 10)])
    assert prova.saltos(corpo([(-54, 0)] * 3), cab) and not prova.saltos(cab, cab)


def test_compacta_e_lido_igual():
    d = escrever([(np.full((3, 3), 70, np.uint8), 1, 2)], [[0]], bytes(1024), 0)
    assert m.compacta(d)[:4] == b"BAMC" and (Bam(m.compacta(d)).pontos(0)[2] == 70).all()


def test_nao_gera_por_cima_do_que_ja_trocou(monkeypatch):
    for cor, ja in ((55, False), (70, True)):
        monkeypatch.setattr(m, "leitor", lambda _j, cor=cor: {"WQLH0G1": corpo([(0, 0)])}.get if cor == 70 else {"WQLH0G1": bam([cabeca(cor=55)], [[0]])}.get)
        assert m.ja_aplicado("x") is ja

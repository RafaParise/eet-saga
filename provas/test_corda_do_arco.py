"""corda_do_arco.py (P297): a corda so entra em ponto vazio, liga as duas pontas da vara, passa pela mao so na mira e fica do lado visivel do corpo"""
from pathlib import Path

import corda_do_arco as c
import flecha_na_cor as f
import numpy as np
import pytest

JOGO = Path.home() / "Jogos/_prova-cong-pc3"  # copia da montagem de 368, sem nada meu por cima; so leitura
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo com o componente 1070")
VARA = np.zeros((21, 9), np.uint8)  # um arco de lado: pontas embaixo e em cima, barriga a direita
for i in range(21):
    VARA[i, round(8 * (1 - ((i - 10) / 10) ** 2))] = 55


@pytest.fixture(scope="module")
def j():
    return f.cb.Jogo(JOGO, f.EET)


@pytest.fixture(scope="module")
def feitos(j):
    return c.gerar(j)


def test_reta_de_ponta_a_ponta():
    pts = c.linha((VARA, 4, 10), None, None, 2, 0, False)
    assert set(c.pontas((VARA, 4, 10))) == {(-4, -10), (-4, 10)} <= set(pts)
    assert {x for x, _ in pts} == {-4} and len(set(pts)) == 21
    novo, cx, cy = c.poe((VARA, 4, 10), pts)
    assert (cx, cy) == (4, 10) and (novo[VARA > 0] == VARA[VARA > 0]).all() and set(novo[(novo > 0) & (VARA == 0)]) == {c.CORDA}


def test_arco_de_frente_nao_tem_corda():
    assert c.linha((VARA[8:13], 4, 2), None, None, 0, 0, False) == []


def test_o_quadro_cresce_sem_mudar_o_pe():
    m, cx, cy = c.poe((np.full((2, 2), 55, np.uint8), 0, 0), [(-3, -2), (0, 0)])
    assert (cx, cy) == (3, 2) and m[0, 0] == c.CORDA and m[cy, cx] == 55 and m.shape == (4, 5)


@precisa
def test_so_ponto_vazio_vira_corda(j, feitos):
    assert len(feitos) >= 124 and {n[:3] for n in feitos if n.startswith("WP")} == {"WPL", "WPM", "WPS"} and "WPLBWSAE.BAM" in feitos
    com = 0
    for n, b in list(feitos.items())[::6]:
        novo, velho = f.gc.le_quadros(b), f.gc.le_quadros(j.pega(n[:-4], f.cb.BAM))
        assert novo[1] == velho[1] and (np.asarray(novo[2]) == np.asarray(velho[2])).all(), n
        for (x, cx, cy), (y, ox, oy) in zip(novo[0], velho[0]):
            dx, dy = cx - ox, cy - oy
            assert dx >= 0 and dy >= 0, n
            dentro = x[dy:dy + y.shape[0], dx:dx + y.shape[1]]
            assert (dentro[y > 1] == y[y > 1]).all(), n
            resto = x.copy()
            resto[dy:dy + y.shape[0], dx:dx + y.shape[1]][y > 1] = 0
            assert set(resto[resto > 1]) <= {c.CORDA}, n
            com += bool((resto == c.CORDA).any())
    assert com > 500


@precisa
@pytest.mark.parametrize("nome, lado, mira", [("WQLBWSA", 4, c.fl.MIRA), ("WPLBWSAE", 6, c.fl.MIRA_ANTIGA)])
def test_na_mira_a_corda_dobra_na_mao_e_volta_reta(j, feitos, nome, lado, mira):
    """arqueiro de lado: fora da mira os pontos caem numa reta; na mira ha um ponto longe dela"""
    q = f.gc.le_quadros(feitos[nome + ".BAM"])
    limpo, hoje = c.Desenhista(j).le(nome), f.gc.le_quadros(j.pega(nome, f.cb.BAM))

    def desvio(k):
        i = q[1][lado][k]
        m, cx, cy = q[0][i]
        (ax, ay), (bx, by) = c.pontas(limpo[0][limpo[1][lado][k]])
        velho, ox, oy = hoje[0][i]
        antes = {(X - ox, Y - oy) for Y, X in zip(*np.nonzero(velho > 1))}
        y, x = zip(*((Y, X) for Y, X in zip(*np.nonzero(m == c.CORDA)) if (X - cx, Y - cy) not in antes))
        return max(abs((bx - ax) * (Y - cy - ay) - (by - ay) * (X - cx - ax)) for X, Y in zip(x, y)) / ((bx - ax) ** 2 + (by - ay) ** 2) ** .5
    assert min(desvio(k) for k in mira) > 4
    assert desvio(len(q[1][lado]) - 1) < 1.5


@precisa
def test_casa_com_a_flecha_colorida(j, feitos, tmp_path):
    """a corda se gera por cima do jogo que ja tem o P296: as faixas da flecha continuam la"""
    a = f.arcos(j)["WQLBWSA.BAM"]
    guarda = j.k.ov["WQLBWSA.BAM"]
    try:
        (tmp_path / "WQLBWSA.BAM").write_bytes(a)
        j.k.ov["WQLBWSA.BAM"] = tmp_path / "WQLBWSA.BAM"
        novos, _ = c.Desenhista(j).arco("WQL", "BW", "SA")
    finally:
        j.k.ov["WQLBWSA.BAM"] = guarda
    antes = f.gc.le_quadros(a)[0]
    for v in (20, 25, 31, 33):
        assert sum((q[0] == v).sum() for q in novos) == sum((q[0] == v).sum() for q in antes) > 0


@precisa
def test_a_besta_carregada_e_solta(j, feitos):
    """so ponto vazio vira corda; de lado, na mira, ela dobra para tras ate a coronha; na segunda metade do tiro nao ha corda puxada"""
    nomes = [n for n in feitos if n[3:5] == "CB"]
    assert len(nomes) >= 50 and {n[5:7] for n in nomes} == {"SX", "G1"} and {"WPLCBSX.BAM", "WPSCBSXE.BAM"} <= set(nomes)
    for n in [*nomes[::7], "WPLCBSX.BAM"]:
        novo, velho = f.gc.le_quadros(feitos[n]), f.gc.le_quadros(j.pega(n[:-4], f.cb.BAM))
        assert novo[1] == velho[1], n
        for (x, cx, cy), (y, ox, oy) in zip(novo[0], velho[0]):
            dentro = x[cy - oy:cy - oy + y.shape[0], cx - ox:cx - ox + y.shape[1]]
            assert (dentro[y > 1] == y[y > 1]).all() and set(x[x > 1]) - set(y[y > 1]) <= {c.CORDA}, n
    quadro = c.Desenhista(j).le("WQLCBSX")
    mira = quadro[0][quadro[1][4][5]]
    solta, puxada = (c.corda_da_besta(mira, None, 4, p) for p in (False, True))
    assert solta[0] == puxada[0] and solta[-1] == puxada[-1] and max(x for x, _ in puxada) - max(x for x, _ in solta) >= 4

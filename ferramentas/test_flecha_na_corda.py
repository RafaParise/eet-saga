"""flecha_na_corda.py com desenho inventado: nada do jogo aqui"""
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import flecha_na_corda as f  # noqa: E402


def quadro(pontos, cor):
    """[(x, y)] em volta do pé -> (matriz, cx, cy)"""
    xs, ys = zip(*pontos)
    m = np.zeros((max(ys) - min(ys) + 1, max(xs) - min(xs) + 1), np.uint8)
    for x, y in pontos:
        m[y - min(ys), x - min(xs)] = cor
    return m, -min(xs), -min(ys)


def arco(x=-25, y=-44):
    m, cx, cy = quadro([(x, y + i) for i in range(-10, 11)], 56)
    m[9:12] = 66  # o punho
    return m, cx, cy


ELMO = quadro([(x, y) for x in range(-3, 4) for y in range(-51, -44)], 30)
TRONCO = quadro([(x, y) for x in range(-6, 7) for y in range(-52, 1)], 60)


def bam(q):
    """9 direções de 14 posições, cada uma com o seu quadro"""
    return [q] * 126, [[d * 14 + k for k in range(14)] for d in range(9)]


def roda(a=None, corpo=TRONCO, sx=1.0, sy=1.0, base=None):
    a = a or bam(arco())
    return f.conjunto(a, base or a, bam(ELMO), bam(corpo), sx, sy)


def test_arco_sem_flecha_e_acusado_so_na_mira():
    novos, c = roda()
    assert c == {"com": 0, "sem": 27, "atras": 0, "perdido": 0}
    mudou = {i % 14 for i, q in enumerate(novos) if q[0].shape != arco()[0].shape}
    assert mudou == set(f.MIRA)


def test_rodar_de_novo_nao_dobra_a_flecha():
    novos, _ = roda()
    de_novo, c = f.conjunto((novos, bam(None)[1]), bam(arco()), bam(ELMO), bam(TRONCO))
    assert c["sem"] == 0 and c["com"] == 27
    assert all(a is b for a, b in zip(novos, de_novo))


def test_a_vara_fica_no_lugar_e_por_cima():
    novos, _ = roda()
    m, cx, cy = novos[6]
    v, vx, vy = arco()
    y, x = np.nonzero(v)
    assert (m[y - vy + cy, x - vx + cx] == v[y, x]).all()


def test_flecha_vai_da_mao_ate_passar_o_punho():
    pts = f.trajeto(arco(), ELMO, TRONCO, 0)
    assert pts[0] == (-5, -42)  # elmo em (0, -48) mais (-5, 6)
    assert pts[-1][0] == -28    # punho em -25, mais 3
    assert f.poe(arco(), pts)[0].max() < 88


def test_de_frente_passa_na_frente_e_de_lado_o_tronco_cobre():
    assert any(-6 <= x <= 6 for x, _ in f.trajeto(arco(), ELMO, TRONCO, 2))
    assert not any(-6 <= x <= 6 for x, _ in f.trajeto(arco(), ELMO, TRONCO, 4))


def test_o_braco_longe_do_tronco_nao_cobre():
    braco = quadro([(x, y) for x in range(-24, 7) for y in range(-52, 1)], 60)
    assert any(x < -12 for x, _ in f.trajeto(arco(), ELMO, braco, 4))


def test_toda_atras_do_corpo_nao_e_falta():
    c = roda(bam(arco(-3, -60)), quadro([(x, y) for x in range(-9, 10) for y in range(-75, 1)], 60))[1]
    assert c["atras"] == 18 and c["sem"] + c["com"] == 9  # de frente, arco e flecha em pé podem coincidir


def test_sem_punho_e_perdido_e_nao_passa_calado():
    so_vara = quadro([(-25, y) for y in range(-54, -33)], 56)
    assert roda(bam(so_vara))[1]["perdido"] == 27


def test_raca_nova_usa_a_escala_em_volta_do_pe():
    g = f.trajeto(arco(), ELMO, TRONCO, 0, 2.0, 2.0)
    assert g[0] == (-10, -84) and g[-1][0] == -56


def test_quadro_vazio_do_arco_recebe_a_flecha():
    t, cx, cy = f.poe((np.zeros((1, 1), np.uint8), 0, 0), [(x, -40) for x in range(-9, -21, -1)])
    linha = [int(t[-40 + cy, x + cx]) for x in range(-9, -21, -1)]
    assert linha == [f.PENA] * 3 + [f.HASTE] * 7 + [f.PONTA] * 2


def test_contorno_escuro_de_um_lado_so_e_nunca_por_cima_do_que_existe():
    t, cx, cy = f.poe((np.zeros((1, 1), np.uint8), 0, 0), [(x, -40) for x in range(-9, -21, -1)])
    assert all(t[-39 + cy, x + cx] == f.CONTORNO for x in range(-12, -20, -1))
    assert not any(t[-41 + cy, x + cx] for x in range(-12, -20, -1))
    em_pe, cx, cy = f.poe((np.zeros((1, 1), np.uint8), 0, 0), [(0, y) for y in range(-40, -52, -1)])
    assert em_pe[-46 + cy, 1 + cx] == f.CONTORNO and cx == 0  # nada à esquerda


def test_rabo_escondido_pelo_corpo_nao_ganha_pena_no_meio():
    t, _, _ = f.poe((np.zeros((1, 1), np.uint8), 0, 0), [(x, -40) for x in range(-14, -26, -1)], mao=(-5, -40))
    assert not (t == f.PENA).any()


def test_a_flecha_antiga_e_acusada_e_vira_a_nova_no_mesmo_lugar():
    """a instalação já tem a flecha de 1 ponto (54 e 5): tem de ser trocada, não aceita como pronta nem dobrada"""
    m, cx, cy = arco()
    pts = f.trajeto(arco(), ELMO, TRONCO, 0)
    velho = f.poe((m, cx, cy), pts)
    t = np.where(np.isin(velho[0], (f.HASTE, f.PENA, f.PONTA)), 54, np.where(velho[0] == f.CONTORNO, 0, velho[0])).astype(np.uint8)
    assert f.coberto((t, velho[1], velho[2]), pts) < f.COBRE
    novo = f.poe((t, velho[1], velho[2]), pts)
    assert not (novo[0] == 54).any() and f.coberto(novo, pts) >= f.COBRE


@pytest.mark.parametrize("sub", ["override", "x/override", "nova"])
def test_nao_grava_dentro_do_jogo(tmp_path, sub, capsys):
    assert f.main([str(tmp_path), "--saida", str(tmp_path / sub)]) == 2
    assert not (tmp_path / sub).exists()


def test_nem_na_override_de_outro_jogo(tmp_path):
    (tmp_path / "a").mkdir()
    assert f.main([str(tmp_path / "a"), "--saida", str(tmp_path / "b/override")]) == 2


def antigo(q):
    """12 posições, 5 direções no arquivo principal e 3 no E; os ciclos que o arquivo não tem apontam para quadro vazio"""
    vazio = (np.zeros((1, 1), np.uint8), 0, 0)
    return {"": ([q] * 5 + [vazio], [[d] * 12 for d in range(5)] + [[5] * 6] * 3), "E": ([q] * 3 + [vazio], [[3] * 3] * 5 + [[d] * 12 for d in range(3)])}


def test_corpos_antigos_oito_direcoes_em_dois_arquivos():
    a, e, c = (antigo(q) for q in (arco(), ELMO, TRONCO))
    for parte, quantas in (("", 5), ("E", 3)):
        novos, conta = f.conjunto_antigo(a[parte], e[parte], c[parte], parte, "WPL")
        assert conta["sem"] + conta["com"] + conta["atras"] == 6 * quantas and conta["perdido"] == 0 and conta["sem"] >= 1
        assert (novos[0][0] == f.HASTE).any() and novos[-1][0].size == 1   # o quadro vazio das outras direções não muda
        _, de_novo = f.conjunto_antigo((novos, a[parte][1]), e[parte], c[parte], parte, "WPL")
        assert de_novo["sem"] == 0


def test_antigo_de_frente_nao_se_esconde_e_de_costas_sim():
    mao = f.MAO_ANTIGA["WPL"]
    assert len(mao) == len(f.MAO_ANTIGA["WPS"]) == 8
    de_frente = f.trajeto(arco(), ELMO, TRONCO, 6, mao=mao, frente=f.FRENTE_ANTIGA)
    de_costas = f.trajeto(arco(), ELMO, TRONCO, 2, mao=mao, frente=f.FRENTE_ANTIGA)
    assert any(-6 <= x <= 6 for x, _ in de_frente) and not any(-6 <= x <= 6 for x, _ in de_costas)


def test_elmo_trocado_pelo_1130_sai_da_medida(tmp_path):
    """31/12: com a aparencia refeita depois do 1130, o gerador media a mao pelo elmo novo (68 quadros sem flecha na leva 18)"""
    from types import SimpleNamespace

    import flecha_na_corda as fl
    (tmp_path / "univo_eet/elmos").mkdir(parents=True)
    for n in ("wqlh0sa.bam", "WXXH0SA.BAM"):
        (tmp_path / "univo_eet/elmos" / n).write_bytes(b"")
    k = SimpleNamespace(ov=dict.fromkeys(("WQLH0SA.BAM", "WXXH0SA.BAM", "WQNH0SA.BAM", "WQLBWSA.BAM")), r={("WQLH0SA", 0x3E8): 1, ("WQNH0SA", 0x3E8): 1})
    fl.elmos_de_fabrica(k, tmp_path)
    assert sorted(k.ov) == ["WQLBWSA.BAM", "WQNH0SA.BAM", "WXXH0SA.BAM"]  # sai so o trocado que tem original no .bif

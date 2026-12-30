import bonecos_gigantes as b
import numpy as np


def haste(tampada=False):
    """haste de 20 pontos com o cabo no ponto 10 e uma cabeca larga na ponta de cima"""
    m = np.zeros((20, 7), np.uint8)
    m[:, 3] = 100
    m[:4, 1:6] = 60
    if tampada:
        m[8:12] = 0
    return m, 3, 30


def test_o_cabo_nao_sai_do_lugar_e_a_ponta_cresce():
    q = haste()
    n, cx, cy = b.amplia(q, (0.5, -19.5), 1.4)
    ys, xs = np.nonzero(n)
    antes = np.nonzero(q[0])[0]
    assert n[round(-19.5 + cy), cx] == 100  # ainda ha haste no ponto do cabo
    assert abs((np.ptp(ys) + 1) / (np.ptp(antes) + 1) - 1.4) < 0.08
    assert set(np.unique(n)) <= set(np.unique(q[0]))  # nenhuma cor inventada


def test_vao_do_corpo_nao_corta_a_haste():
    com, sem = b.amplia(haste(True), (0.5, -20.0), 1.4), b.amplia(haste(True), (0.5, -20.0), 1.4, 0)
    buraco = lambda q: int((q[0].max(1) == 0).sum())  # noqa: E731
    assert buraco(sem) > 4 >= buraco(com)


def test_quadro_sem_cabo_usa_o_vizinho():
    q = haste()
    onde, chutes = b.cabos_de([q, q, q], [[0, 1, 2]], {(0, 0): np.array([0.0, -20.0])})
    assert chutes == 2 and np.hypot(*(onde[2] - (0, -20))) <= 1


def bloco_devagar(g, linhas, colunas):
    """a conta ponto por ponto, como era antes de virar conta em lote"""
    o = np.zeros((len(linhas[0]), len(colunas[0])), np.uint8)
    for y, (a, c) in enumerate(zip(*linhas, strict=True)):
        for x, (d, e) in enumerate(zip(*colunas, strict=True)):
            z = g[a:c, d:e].ravel()
            if z.size == 0 or np.count_nonzero(z) * 2 < z.size:
                continue
            z = np.sort(z[z > 0])
            tinta = np.where(z < 4, 0, np.where(z < 88, 1 + (z.astype(int) - 4) // 12, 100 + z.astype(int) // 16))
            v, n = np.unique(tinta, return_counts=True)
            z = z[tinta == v[n.argmax()]]
            o[y, x] = z[len(z) // 2]
    return o


def test_conta_em_lote_igual_a_ponto_por_ponto():
    r = np.random.default_rng(122)
    for e in (1.15, 1.3, 1.6):
        g = (r.integers(0, 256, (48, 36)) * (r.random((48, 36)) < 0.7)).astype(np.uint8)
        ls, cs = b._blocos(22, -4, 5.5, e, 12), b._blocos(18, -3, 4.5, e, 9)
        assert np.array_equal(b._tinta_do_bloco(g, ls, cs), bloco_devagar(g, ls, cs))


def test_quadro_que_nao_existe_vira_vazio_so_na_medida():
    qs, cic = b.sem_quadro_fora([haste()], [[0, 65535]])
    assert cic == [[0, 1]] and not qs[1][0].any()


def test_cabo_fora_do_retangulo():
    q = haste()
    for onde in ((30.0, -60.0), (-30.0, 20.0)):
        n, cx, cy = b.amplia(q, onde, 1.4)
        assert np.count_nonzero(n) >= np.count_nonzero(q[0])


def test_figura_do_inventario_cresce_inteira_em_volta_da_mao():
    cima, baixo = np.full((30, 4), 100, np.uint8), np.full((20, 4), 100, np.uint8)
    qs, cic = b.figura_do_inventario([(cima, -20, -50), (baixo, -20, 0)], [[0, 0, 1, 1]], (22, 80), 1.4)
    t = b.gc.mesa(qs)
    ys, xs = np.nonzero(t)
    assert cic == [[0, 0, 1, 1]] and abs(np.ptp(ys) + 1 - 70) <= 2  # 50 pontos viram 70, sem emenda aberta
    assert (t[ys.min():ys.max() + 1, 22 + b.gc.TELA_X] > 0).all()


def test_arma_comprida_para_na_borda_da_tela_do_boneco():
    baixo = np.full((70, 4), 100, np.uint8)  # da mao (y 80) ate y 149: com 1,3 a ponta iria a 170, e o motor corta em 160
    baixo[-6:] = 200
    qs, cic = b.figura_do_inventario([(np.full((1, 4), 100, np.uint8), -40, -79), (baixo, -40, 0)], [[0, 0, 1, 1]], (42, 80), 1.3)
    ys, xs = np.nonzero(b.gc.mesa(qs))
    assert 156 <= ys.max() - b.gc.TELA_Y <= 159 and (b.gc.mesa(qs)[ys.max()] == 200).any()  # a ponta esta la
    assert np.ptp(xs) + 1 >= 5  # e a lamina engordou


def test_onde_a_comum_ja_sai_da_tela_o_piso_decide():
    p = np.array([[60, 80], [60, 199]])
    assert b.cabe(p, (60, 80), 1.3, 0.65)[1][1] == 79 / 120 and b.cabe(p, (60, 80), 1.3, 1)[1][1] == 1
    assert b.cabe(p[:1], (60, 80), 1.3, 0.65) == ((1.3, 1.3), (1.3, 1.3))


def test_alabarda_vai_na_mao_e_nao_na_cabeca():
    assert [x for x in ("HB", "CL", "CB", "WH", "S2", "AX", "BW", "D1", "D4", "H0", "C3") if b.assenta_no_corpo(x)] == ["D1", "D4", "H0", "C3"]


def test_componente_so_troca_as_letras():
    t = b.tph({"U2HAM2A": ["VB", "WH", 1.36]})
    assert "COPY ~%MOD_FOLDER%/gigantes~ ~override~" in t and t.count("WRITE_") == 1 and "WRITE_ASCII 0x22 ~VB~ #2" in t


def test_decisao_do_2420_entra_na_copia_de_antes_e_so_ela():
    import struct

    def item(*ca):
        e = b"".join(struct.pack("<HBBii", 0, 1, 0, v, p2).ljust(48, b"\0") for v, p2 in ca)
        x = bytearray(0x72) + e
        x[:8] = b"ITM V1  "
        struct.pack_into("<IHIHH", x, 0x64, 0x72, 0, 0x72, 0, len(ca))
        return bytes(x)
    antes = item((4, 0), (-4, 2), (-4, 4))
    assert b.decidido("Z1SHLDSG", antes) == item((4, 0), (-1, 2), (-1, 4))
    assert b.decidido("Z1SHLDSG", item((4, 0), (-4, 9))) == item((4, 0), (-4, 9)) and b.decidido("OUTRO", antes) == antes

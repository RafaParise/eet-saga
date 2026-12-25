"""Testes do icones_certos.py com desenho inventado (nenhuma arte de jogo)."""
import struct

import numpy as np
from estocada_antiga import Bam, escrever
from icones_certos import ACO_PRETO, FERRO_VERMELHO, LONGE, TABELA, brilhos_novos, cf, com_tintas, cor_do_brilho, extremos, faltantes, remendo, te, tinge
from provar_icones_certos import devolvidas, pedido
from test_cor_e_figura import GRAUS, Falso, bam, itm


def icone():
    """20 x 20: metade esquerda marrom em dois tons, metade direita cinza em dois tons, uma linha de sombra (1), uma de quase preto e o resto vazio"""
    q = np.zeros((20, 20), np.uint8)
    q[2:16, 2:10], q[2:8, 2:10] = 10, 11
    q[2:16, 10:18], q[2:8, 10:18] = 12, 13
    q[17], q[18] = 1, 14
    pal = np.zeros((256, 4), np.uint8)
    for i, rgb in {0: (0, 255, 0), 10: (120, 70, 30), 11: (160, 100, 50), 12: (110, 110, 110), 13: (200, 200, 200), 14: (8, 4, 4)}.items():
        pal[i, :3] = rgb[::-1]
    return escrever([(q, 0, 0)], [[0]], pal.tobytes(), 0)


def rgb(d):
    b = Bam(d)
    q = b.quadros[0][0]
    return np.frombuffer(b.paleta, np.uint8).reshape(-1, 4)[:, 2::-1][q], q


def test_so_a_parte_pedida_muda_e_a_luz_continua():
    novo, fatia, _cor = tinge(icone(), lambda p: p["c"] < 10, ACO_PRETO)
    (a, qa), (n, qn) = rgb(icone()), rgb(novo)
    assert abs(fatia - 0.5) < 0.01
    assert (a[2:16, 2:10] == n[2:16, 2:10]).all()  # o marrom não mudou
    assert n[2:16, 10:18].max() <= max(ACO_PRETO[2])  # o cinza virou aço preto
    assert n[3, 12].sum() > n[12, 12].sum()  # o claro continua mais claro
    assert ((qa == 0) == (qn == 0)).all() and (qn[17] == 1).all()  # vazio e sombra no lugar
    assert (n[18] == a[18]).all()  # sombra quase preta não é tingida (a espada de ouro ganhava sombra marrom)


def test_o_remendo_diz_o_que_faz_e_os_nomes_cabem():
    t = remendo([("AAA", "IUVX", "motivo", {21: 7, 16: 3}), ("BBB", "IUVY", "outro", {}), ("CCC", "", "só tinta", {37: 9})])
    assert pedido(t) == {"AAA": ("IUVX", {21: 7, 16: 3}, {}), "BBB": ("IUVY", {}, {}), "CCC": ("", {37: 9}, {})}
    nomes = [x[0] for x in TABELA.values()]
    assert len(set(nomes)) == len(nomes) and all(len(n) <= 8 for n in nomes)


def test_a_tinta_que_vai_ao_creme_e_recusada():
    creme = [(248, 247, 242), (229, 214, 206), (200, 174, 155), (178, 139, 119), (163, 115, 94), (143, 90, 70), (122, 62, 44), (95, 34, 25), (69, 18, 18), (48, 10, 16), (15, 10, 10), (0, 0, 0)]
    vermelho = [(230, 73, 54), (223, 69, 50), (215, 62, 46), (202, 54, 40), (188, 49, 34), (173, 44, 29), (155, 36, 24), (139, 28, 19), (121, 20, 15), (100, 15, 11), (85, 11, 5), (69, 5, 3)]
    figura = {(5, t): 10 for t in range(12)} | {(4, t): 50 for t in range(12)}  # o couro não entra na conta
    longe, onde = extremos(FERRO_VERMELHO, figura, [creme, vermelho], {5: 0, 4: 0})
    assert onde == "claros" and longe > LONGE > extremos(FERRO_VERMELHO, figura, [creme, vermelho], {5: 1, 4: 0})[0]
    assert extremos(FERRO_VERMELHO, figura, [creme], {4: 0}) is None


def escudo(tintas, brilho=None, golpe=False):
    """escudo inventado D4: figura com 40 pontos na parte 5 e 40 na 2"""
    b = bytearray(itm(tipo=12, letras="D4", tintas=tintas))
    if brilho:
        b += struct.pack("<HBBiI", 9, 1, 0, 0x64646400, brilho | 40 << 16) + bytes(36)
        struct.pack_into("<H", b, 0x70, len(tintas) + 1)
    if golpe:  # um ataque cujos efeitos vêm depois dos de uso
        n = struct.unpack_from("<H", b, 0x70)[0]
        b[0x72:0x72] = bytes(56)
        struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 56)
        struct.pack_into("<HH", b, 0x72 + 0x1E, 1, 1 + n)
        b += b"\x63" + bytes(47)
    return bytes(b)


def jogo(**itens):
    fig = bam([4 + 5 * 12] * 40 + [4 + 2 * 12] * 40)
    return te.Jogo(Falso(itens, {"WPLD4INV": fig, "WQLD4G1": fig}))


def test_a_tinta_volta_no_lugar_certo_e_o_resto_do_item_nao_anda():
    for golpe in (False, True):
        b = escudo(((0x25, 1),), 0x22, golpe)
        n = com_tintas(b, {0x22: 7, 0x24: 9})
        assert cf.tintas(n) == {0x22: 7, 0x24: 9, 0x25: 1} and len(n) == len(b) + 96
        assert [x for x in cf.brilhos(n) if x[0] == 9] == [x for x in cf.brilhos(b) if x[0] == 9]
        assert com_tintas(n, {0x22: 7, 0x24: 9}) == n and com_tintas(b, {}) == b
        if golpe:
            of, h = struct.unpack_from("<I", n, 0x6A)[0], struct.unpack_from("<I", n, 0x64)[0]
            assert n[of + 48 * struct.unpack_from("<H", n, h + 0x20)[0]] == 0x63  # o ataque ainda acha o efeito dele


def test_quem_recebe_a_tinta_de_volta(monkeypatch):
    monkeypatch.setattr(cf, "degrades", lambda j: GRAUS)
    apagado, inteiro, liso = escudo(((0x25, 1),), 0x22), escudo(((0x25, 1), (0x22, 2))), escudo(((0x25, 1),))
    assert faltantes(jogo(X=apagado), [], {"X": inteiro}) == {"X": {0x22: 2}}
    assert faltantes(jogo(X=apagado), [jogo(X=apagado), jogo(X=inteiro)], {}) == {"X": {0x22: 2}}  # o BG:EE apagou igual; o BG2 diz a cor
    assert faltantes(jogo(X=apagado), [jogo(X=liso)], {}) == {}  # ninguém sabe a cor
    assert faltantes(jogo(X=liso), [jogo(X=liso), jogo(X=inteiro)], {}) == {}  # escudo comum sai da cor de quem veste, como num dos comprados
    assert faltantes(jogo(X=liso), [jogo(X=inteiro)], {}) == {"X": {0x22: 2}}
    assert faltantes(jogo(X=inteiro), [jogo(X=inteiro)], {"X": inteiro}) == {}


def test_o_remendo_devolve_antes_de_trocar():
    s = remendo([("AAA", "", "motivo", {0x22: 126}, {0x280022: 3066352896})], {"AAA": {0x22: 25}, "BBB": {0x32: 3, 0x34: 4}})
    assert devolvidas(s) == {"AAA": {0x22: 25}, "BBB": {0x32: 3, 0x34: 4}} and pedido(s) == {"AAA": ("", {0x22: 126}, {0x280022: 3066352896})}
    assert s.index("ADD_ITEM_EQEFFECT") < s.index("ALTER_EFFECT") and s.count("DELETE_EFFECT") == 4 and "(0 - 1228614400)" in s


def test_o_brilho_segue_a_tinta_nova_so_se_vinha_da_velha():
    graus = [[(10 * k + t, k, 200) for t in range(12)] for k in range(3)]
    def brilha(cor):
        b = bytearray(escudo(((0x22, 1), (0x25, 0)), 0x22))
        struct.pack_into("<I", b, len(b) - 48 + 4, cor)
        return bytes(b)
    velho = cor_do_brilho(graus, 1)
    assert velho == 14 << 8 | 1 << 16 | 200 << 24
    assert brilhos_novos(brilha(velho), {0x22: 2}, graus) == {0x280022: cor_do_brilho(graus, 2)}
    assert brilhos_novos(brilha(velho), {0x22: 1}, graus) == {} == brilhos_novos(brilha(velho), {0x25: 2}, graus)
    assert brilhos_novos(brilha(0x64646400), {0x22: 2}, graus) == {}  # escolha do autor do item

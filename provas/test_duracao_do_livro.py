"""duracao_do_livro.py: magias de mentira; o jogo de verdade e conferido por --provar."""
import struct

import duracao_do_livro as m


def spl(habs, tipo=1):
    """habs = [(nivel, [(tempo do efeito, duracao)])]"""
    n, fx = len(habs), sum(len(e) for _, e in habs)
    b = bytearray(0x72 + 0x28 * n + 0x30 * fx)
    b[:8] = b"SPL V1  "
    struct.pack_into("<H", b, 0x1C, tipo)
    struct.pack_into("<IHI", b, 0x64, 0x72, n, 0x72 + 0x28 * n)
    i = 0
    for k, (nivel, efeitos) in enumerate(habs):
        p = 0x72 + 0x28 * k
        struct.pack_into("<H", b, p + 0x10, nivel)
        struct.pack_into("<HH", b, p + 0x1E, len(efeitos), i)
        for t, d in efeitos:
            q = 0x72 + 0x28 * n + 0x30 * i
            b[q + 0xC] = t
            struct.pack_into("<i", b, q + 0xE, d)
            i += 1
    return bytes(b)


IMAGEM = m.Regra(18, 6, 0, 18, 3, "3 rodadas/nível")


def test_o_livro_e_mais_longo_em_todo_nivel():
    for arq, r in m.REGRAS.items():
        for n in range(r.ini, m.ATE + 1):
            assert r.nova(n) > r.velha(n), (arq, n)


def test_abaixo_do_nivel_minimo_vale_o_minimo():
    assert (IMAGEM.velha(1), IMAGEM.nova(1), IMAGEM.nova(4)) == (36, 54, 72)


def test_perfil_so_olha_efeito_com_prazo_e_o_mais_longo():
    b = spl([(1, [(0, 36), (1, 0), (0, 2), (4, 33)]), (4, [(0, 42)])])
    assert m.perfil(b) == [(1, 36), (4, 42)]


def test_segue_a_regra_velha():
    assert m.segue(spl([(1, [(0, 36)]), (4, [(0, 42)])]), IMAGEM)
    assert not m.segue(spl([(1, [(0, 36)]), (12, [(0, 90)]), (13, [(0, 90)])]), IMAGEM)
    assert not m.segue(spl([(1, [(1, 0)])]), IMAGEM)


def test_buraco_na_escada_de_niveis_nao_segue():
    # sem a habilidade do nivel 5, a do 4 valeria para os dois: o componente nao sabe consertar isso
    assert not m.segue(spl([(1, [(0, 36)]), (4, [(0, 42)]), (6, [(0, 54)])]), IMAGEM)


def test_efeito_novo_guarda_o_aviso_e_alinha_o_atrasado():
    # aviso 3 s antes do fim continua 3 s antes; o que acabava uma rodada antes (defeito da Acao Livre) acaba junto; som curto fica
    assert [m.efeito_novo(d, 60, 300) for d in (60, 57, 54, 2)] == [300, 297, 300, 2]


def test_linha_da_duracao():
    assert m.linha_nova("Nome\nDuração: 4 horas \nÁrea: 1", "1 hora/nível") == ["Duração: 4 horas ", "Duração: 1 hora/nível"]
    assert m.linha_nova("O efeito dura 2 horas", "1 hora/nível") is None


def test_tph_guarda_o_que_nao_conhece_e_leva_o_pergaminho():
    t = m.gerar([dict(arq="spwi212", linha=["Duração: a", "Duração: b"], itens=["scrl96"], **IMAGEM._asdict())])
    assert "PATCH_WARN ~duracao_do_livro: spwi212 com outra duração; ficou como estava~" in t
    assert "vb = 18 vp = 6 nb = 0 np = 18 ini = 3" in t and "COPY_EXISTING ~scrl96.itm~" in t

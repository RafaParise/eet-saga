import copy
import struct

import provar_cor_fica as c


def bom():
    o, t, u = c.esperado(c.OUTRA), c.esperado(c.TERCEIRA), {}
    vivas, mortas = [False] * 3, [True] * 3
    return {"pintada": ([o, o, o], vivas, False), "carregada": ([o, o, o], vivas, False), "morta": ([u, o, o], mortas, True),
            "viva": ([u, o, o], vivas, True), "repintada": ([u, t, t], vivas, True)}


def com(parada, i, valor, campo=0):
    d = copy.deepcopy(bom())
    d[parada][campo][i] = valor
    return c.julgar(d)


def test_certo_passa():
    assert c.julgar(bom()) == ([], [])


def test_controle_que_guarda_a_cor_nao_prova_nada():
    assert com("viva", 0, c.esperado(c.OUTRA))[1]


def test_perder_a_cor_ou_sobrar_tinta_velha_reprova():
    assert com("viva", 1, {})[0]
    dobrada = c.esperado(c.TERCEIRA)
    dobrada[6] = [c.OUTRA["H"], c.TERCEIRA["H"]]
    assert com("repintada", 2, dobrada)[0]


def test_quem_nao_morreu_ou_nao_voltou_nao_vale():
    assert com("morta", 1, False, 1)[1]
    assert com("viva", 2, True, 1)[1]


def test_recarga_que_nao_aconteceu_nao_vale():
    d = bom()
    d["carregada"] = (*d["carregada"][:2], True)
    assert c.julgar(d)[1]


def test_modo9_serve_ao_gerador_antigo_e_ao_consertado():
    o = 0x6A
    nova = c.modo9(c.g.magia(6, 30))
    velha = bytearray(nova)
    ini = c.struct.unpack_from("<I", nova, o)[0]
    modos = range(ini + 12, len(nova), 48)
    assert len(modos) == 2 and all(nova[i] == 9 for i in modos)
    for i in modos:
        velha[i] = 1
    assert c.modo9(bytes(velha)) == nova


def test_doze_magias_com_nome_de_ate_oito_letras():
    a = c.arquivos()
    assert len(a) == 12 and all(len(n) <= 12 and n.startswith("UVX") for n in a)

import struct

import arma_que_fere as a

CLAVA3 = {"enc": 3, "flags": a.MAGICA, "tipos": {"esm"}}
COMUM = {"enc": 0, "flags": 0, "tipos": {"corte"}}


def alvo(imune=(), **res):
    return {"imune": list(imune), "res": res}


def test_imunidade_a_arma_por_encanto_e_por_ser_comum():
    assert a.fere(CLAVA3, alvo([(0, 2), (2, 0)])) and not a.fere(CLAVA3, alvo([(0, 3)])) and not a.fere(COMUM, alvo([(2, 0)])) and not a.fere(CLAVA3, alvo([(1, 0)]))


def test_prata_ferro_frio_e_duas_maos():
    prata, duas = {**COMUM, "flags": a.PRATA}, {**CLAVA3, "flags": a.MAGICA | a.DUAS}
    assert a.fere(prata, alvo([(5, 0)])) and not a.fere(COMUM, alvo([(5, 0)])) and a.fere(CLAVA3, alvo([(5, 0)]))
    assert not a.fere(duas, alvo([(6, 0)])) and a.fere(CLAVA3, alvo([(6, 0)])) and a.fere({**COMUM, "flags": a.FERRO}, alvo([(11, 0)])) and not a.fere(COMUM, alvo([(11, 0)]))


def test_resistencia_de_100_so_cai_com_outro_tipo_ou_elemento():
    golem = alvo(corte=100, perf=100, fogo=50)
    assert not a.fere(COMUM, golem) and a.fere(CLAVA3, golem) and a.fere({**COMUM, "tipos": {"corte", "fogo"}}, golem) and a.fere(COMUM, alvo(corte=99))


def test_pericia_pela_tabela_da_classe():
    t = "2DA V1.0\n0\nID NAME_REF DESC_REF MAGE FIGHTER THIEF\nBASTARDSWORD 89 1 2 0 5 0\nDAGGER 96 1 2 1 5 1\nEXTRA2 3 0 0 0 0 0\n"
    r = a.treina(t)
    assert r["guerreiro"] == {89, 96} and r["mago"] == {96} == r["ladrao"] and r["monge"] == set()


def test_obrigatorio_junta_a_morte_direta_e_a_por_variavel():
    assert a.obrigatorios([{"mortes": ["Sarevok"], "por_variavel": []}, {"mortes": [], "por_variavel": ["yaga"]}]) == {"sarevok", "yaga"}


def test_a_imunidade_que_vem_da_arma_na_mao_conta():
    """31/12: a segunda arma do Belhifet de Dragonspear barra encanto ate +2, e a equipe foi com armas +2"""
    itm = bytearray(0x72) + struct.pack("<HBBiI", 120, 2, 0, 2, 0).ljust(48, b"\0")
    itm[:4] = b"ITM "
    struct.pack_into("<I", itm, 0x6A, 0x72)
    struct.pack_into("<HH", itm, 0x6E, 0, 1)
    cre = bytearray(0x2D4 + 80) + b"ARMA2".ljust(20, b"\0")
    cre[:8] = b"CRE V1.0"
    cre[0x33] = 1
    struct.pack_into("<I", cre, 0x14, 100)
    struct.pack_into("<II", cre, 0x2B8, 0x2D4, 0x2D4 + 80)
    for i in range(40):
        struct.pack_into("<h", cre, 0x2D4 + 2 * i, 0 if i == 10 else -1)

    class L:
        def ler(self, n, x): return bytes(cre if x == "cre" else itm)
        def txt(self, n): return "x"
    assert (0, 2) in a.inimigos(L(), ["x"], {})["x"]["imune"]

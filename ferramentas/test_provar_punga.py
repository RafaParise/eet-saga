import provar_punga as pp

REG = "\n".join(["entrou 0 4 0 -", *["punga-tirou 1 195 1 uvt0", "item AMUL14 9 21 4 uvvit0"] * 4, "punga-cheia 2 195 1 uvt1", "punga-notada 4 -4 1 uvt3", "punga-tirou 5 195 1 uvt4"])


def caso(**troca):
    a = {"reg": pp.registro(REG), "meus": {0: ["DAGG01", *pp.SAEM.values()], 1: ["MISC16"], 4: ["DAGG01"]}, "dela": {0: list(pp.FICAM.values()), 1: ["AMUL14"]}, "efeito": True, "unicos": 1}
    return pp.comparar(**{**a, **troca})


def test_tudo_certo_sai_0():
    assert caso()[0] == 0


def test_cada_defeito_reprova():
    certo = pp.registro(REG)
    assert caso(meus={0: [*pp.SAEM.values(), "KEY09"], 1: []})[0] == 1  # item de historia saiu
    assert caso(dela={0: [*pp.FICAM.values(), "BELT01"], 1: ["AMUL14"]})[0] == 1  # em dobro
    assert caso(reg={**certo, "uvt1": certo["uvt1"] * 2})[0] == 1  # aviso repetido
    assert caso(reg={**certo, "uvt2": [("punga-tirou", 1, 1)]})[0] == 1  # de cajado
    assert caso(efeito=False)[0] == 1 and caso(unicos=2)[0] == 1 and caso(unicos=0)[0] == 1


def test_sem_prova():
    assert pp.comparar({}, {}, {}, False, 0)[0] == 2
    assert caso(reg={k: x for k, x in pp.registro(REG).items() if k != "uvt4"})[0] == 2

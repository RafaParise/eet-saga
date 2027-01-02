"""provar_templo_morto: a comparacao e o roteiro, sem abrir o jogo"""
import copy
from collections import Counter

import provar_templo_morto as m

LOG = "UVREF curas 10=0 150=1 custo 150\n"
FICHA = {"experiência": 1, "vida máxima": 8, "raça e classe": (1, 2), "níveis": (1, 1, 1), "atributos": (9,) * 7}


def boa():
    def foto(morta, itens, chao, ouro=500):
        return {"ouro": ouro, "area": "BG0100", "campanha": "C#STSD", "lista": ["MINSC", m.QUEM], "dela": [("BG0100", morta, Counter(itens))], "ficha": dict(FICHA), "chao": Counter(chao), "sujo": False}
    return copy.deepcopy(dict(zip(m.PARADAS, (foto(False, "AB", "Z"), foto(True, "", "ABZ"), foto(True, "", "ABZ"), foto(False, "", "ABZ", 350)))))


def test_tudo_certo():
    assert m.comparar(boa(), LOG, "c#stsd") == []


def test_cada_falha_aparece():
    for texto, muda in (("SEM PROVA: ela nao morreu", lambda s: s["morta"].update(dela=[("BG0100", False, Counter("AB"))])),
                        ("SEM PROVA: ela devia comecar viva", lambda s: s["viva"].update(dela=[("BG0100", False, Counter())])),
                        ("nao foi carregado", lambda s: s["carregou"].update(sujo=True)),
                        ("carregou: devia estar morta", lambda s: s["carregou"].update(dela=[])),
                        ("templo: devia estar viva", lambda s: s["templo"].update(dela=[("BG0100", True, Counter())])),
                        ("templo: devia estar viva", lambda s: s["templo"].update(dela=[("BG0200", False, Counter())])),
                        ("lugar na lista", lambda s: s["templo"].update(lista=[m.QUEM, "MINSC"])),
                        ("sumiram {'B': 1}", lambda s: s["carregou"].update(chao=Counter("AZ"))),
                        ("sobraram {'A': 1}", lambda s: s["templo"].update(chao=Counter("AABZ"))),
                        ("mudou vida máxima", lambda s: s["templo"]["ficha"].update({"vida máxima": 7})),
                        ("devia cobrar", lambda s: s["templo"].update(ouro=500)),
                        ("nao ficou em", lambda s: s["viva"].update(campanha="BG1"))):
        s = boa()
        muda(s)
        assert any(texto in x for x in m.comparar(s, LOG, "c#stsd")), texto
    assert any("SEM PROVA: Lua" in x for x in m.comparar(boa(), LOG + "UVREF ERRO x\n"))


def test_uma_parada_para_cada_save_e_o_carregado_e_o_da_morte():
    t = " ".join(m.passos())
    assert all(f"saves:{n},{i} " in t + " " for i, n in enumerate(m.PARADAS, 1))
    nomes = [n for n, *_ in m.fases()]
    assert nomes.index("viva") < nomes.index("morre") < nomes.index("morta") < nomes.index("suja") < nomes.index("carrega") < nomes.index("carregou") < nomes.index("templo")
    assert "Gravação-Rápida-2'" in dict((n, x) for n, _, _, x in m.fases())["carrega"]  # o 2o save e o da morte

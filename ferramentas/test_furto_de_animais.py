"""P355: a pagina do que se furta de animal, com o que o livro diz de cada um."""
from pathlib import Path

import furto_de_animais as fa

FONTES = [Path(__file__).resolve().parent.parent / "entrada-duet" / n for n in ("FONTES-FURTO.md", "FONTES-ANIMAIS-2.md")]


def bicho(ficha, nome, classe="NO_CLASS", itens=(), ouro=0):
    return (ficha, nome, ouro, 0, list(itens), classe)


def test_o_bicho_certo_pelo_nome_e_pela_classe():
    def quem(nome, classe="NO_CLASS"):
        x = fa.do_livro(nome, classe)
        return x and x[0]
    assert quem("Lobo das Estepes", "WOLF_WINTER") == "lobo invernal"
    assert quem("Lobo Terrível", "WOLF_DIRE") == "lobo, worg e lobo atroz"
    assert quem("Leão da Montanha") == "grande felino"
    assert quem("Rato Gigante") == "rato gigante" and quem("Rato") == "rato"
    assert quem("Víbora Gigante") == "cobra"
    assert quem("Aranha Translocadora", "SPIDER_PHASE") == "aranha de fase"
    assert quem("Cão Infernal") == quem("Cão do Inferno") == "cão infernal" and quem("Cão Teleportador") == "cão teleportador"
    assert quem("Líder da Matilha Deslocador") == quem("Fera Deslocadora") == "fera deslocadora"
    assert quem("Pantera") == "grande felino" and quem("Furão") == "furão" and quem("Gato") == "gato"
    assert quem("Besouro do Fogo") == quem("Besouro de Fogo") == "besouro de fogo" and quem("Besouro Broca") == "besouro broca"


def test_quem_ninguem_leu_nao_vira_nada():
    for nome in ("Cão Celestial", "Gato Demoníaco", "Gato Infernal", "Gato de Batalha", "Boalisk", "Besouro", "Rainha dos Besouros de Fogo", "Galinha", "Cachorro", ""):
        assert fa.do_livro(nome, "NO_CLASS") is None, nome


def test_a_pagina_separa_historia_vazio_e_nao_lido():
    t = fa.pagina([bicho("aranha", "Aranha", "SPIDER_HUGE"), bicho("winwolf", "Lobo das Estepes", "WOLF_WINTER", [("rapido 1", "misc01", "Pele")]), bicho("lobovaz", "Lobo da Neve", "WOLF_WINTER"), bicho("galo", "Galinha")], {"misc01"})
    assert "| winwolf | Lobo das Estepes | 0 | 0 | Pele (`misc01`, rapido 1) | `misc01` | lobo invernal: tesouro I; a pele em bom estado vale 5.000 po |" in t
    assert "| lobo invernal | 2 | 1 | I |" in t
    assert "está vazia: aranha enorme (`aranha`)." in t  # J-N, Q: o bicho leva
    assert "não leva no corpo: lobo invernal." in t  # I: so na toca
    assert "não lido, 1 fichas: Galinha 1." in t


def test_tesouro_de_toca_nao_e_do_corpo():
    assert [x for x in ("I", "C", "(C)", "(D)", fa.NIL, fa.SEM, "See below") if fa.no_corpo(x)] == []
    assert fa.no_corpo("J-N, Q") and fa.no_corpo("C, R, S, T")


def test_toda_pagina_citada_esta_na_fonte():
    if all(f.is_file() for f in FONTES):
        t = "".join(f.read_text(encoding="utf-8") for f in FONTES)
        assert [x[6] for x in fa.LIVRO if x[3] and fa.WIKI + x[6] not in t] == []

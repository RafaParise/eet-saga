"""P355: a pagina do que se furta de animal, com o que o livro diz de cada um."""
from pathlib import Path

import furto_de_animais as fa

FONTE = Path(__file__).resolve().parent.parent / "entrada-duet/FONTES-FURTO.md"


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


def test_quem_ninguem_leu_nao_vira_nada():
    for nome in ("Cão Infernal", "Cão Teleportador", "Gato Demoníaco", "Boalisk", "Furão", "Besouro Broca", "Galinha", "Gato", ""):
        assert fa.do_livro(nome, "NO_CLASS") is None, nome


def test_a_pagina_separa_historia_vazio_e_nao_lido():
    t = fa.pagina([bicho("winwolf", "Lobo das Estepes", "WOLF_WINTER", [("rapido 1", "misc01", "Pele")]), bicho("lobovaz", "Lobo da Neve", "WOLF_WINTER"), bicho("furao", "Furão")], {"misc01"})
    assert "| winwolf | Lobo das Estepes | 0 | 0 | Pele (`misc01`, rapido 1) | `misc01` | lobo invernal: tesouro I; a pele em bom estado vale 5.000 po |" in t
    assert "| lobo invernal | 2 | 1 | I |" in t
    assert "está vazia: lobo invernal (`lobovaz`)" in t
    assert "não lido, 1 fichas: Furão 1." in t


def test_toda_pagina_citada_esta_na_fonte():
    if FONTE.is_file():
        t = FONTE.read_text(encoding="utf-8")
        assert [x[6] for x in fa.LIVRO if x[3] and fa.WIKI + x[6] not in t] == []

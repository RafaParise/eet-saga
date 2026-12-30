import achar_no_livro as a

NOMES = ["Alchemy Jug", "Boccob's Blessed Book", "Books of Exalted Deeds", "Book of Infinite Spells", "Gem of Seeing", "Harp of Charming", "Horn of Valhalla", "Wings of Flying"]


def livro(pedidas):
    def ler(n):
        pedidas.append(n)
        return f"{NOMES[n]}-- Magical Item (Dungeon Master Guide) {NOMES[n]}: texto"
    return ler


def test_acha_todos_mesmo_o_fora_de_ordem():
    for i, n in enumerate(NOMES):
        assert a.achar(n, 0, 7, livro([]))[::2] == (i, True), n


def test_nome_que_nao_existe_nao_vira_achado():
    assert a.achar("Harp of Pandemonium", 0, 7, livro([]))[2] is False
    assert a.achar("Zzz", 0, 7, livro([]))[2] is False


def test_pede_poucas_paginas():
    p = []
    a.achar("Gem of Seeing", 0, 7, livro(p))
    assert len(p) <= 6


def test_nome_da_lista_e_do_titulo_curto():
    assert a.nome("List of Wands (Dungeon Master Guide) List of Wands Wand of Conjuration: x") == "Wand of Conjuration"
    assert a.nome("Cubic Gate-- Magical Item (DMG) Cubic Gate: x") == "Cubic Gate"

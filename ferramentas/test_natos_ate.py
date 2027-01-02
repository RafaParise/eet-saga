"""gerar_racas.natos_ate: os poderes de raca que a ficha tem em cada nivel (02/01/2027: a subida cobrava no nivel 10 a lista do nivel 1)."""
import pytest

import gerar_racas as gr


@pytest.mark.parametrize("nome", sorted(gr.RACAS))
def test_no_nivel_1_e_o_que_se_nasce_sabendo(nome):
    assert gr.natos_ate(nome, 1) == gr.natos(nome)


@pytest.mark.parametrize(("nome", "nivel", "quer"), [
    ("hobgoblin", 8, ["UVRPHOB"]), ("hobgoblin", 9, ["UVRPHOB"] * 2), ("hobgoblin", 17, ["UVRPHOB"] * 3), ("goblin", 17, ["UVRPGOB"] * 3),
    ("homem-lagarto", 10, ["UVLGARS", "UVRPLAG", "UVRPLAG"]), ("pixie", 2, ["UVPCON", "UVPDIS", "UVPINV", "UVPTEN"]), ("pixie", 3, ["UVPCON", "UVPDIS", "UVPINV", "UVPTEN", "UVRPPIX"]),
    ("ogro mago", 2, ["UVOENC", "UVOGAS", "UVOINV"]), ("ogro mago", 10, ["UVOCON", "UVOENC", "UVOESC", "UVOGAS", "UVOINV", "UVOSON"]), ("orc", 10, [])])
def test_cada_nivel_soma_o_seu(nome, nivel, quer):
    assert gr.natos_ate(nome, nivel) == quer

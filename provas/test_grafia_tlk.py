import json

import grafia_tlk as G
import pytest


def lista(tmp_path, *t):
    p = tmp_path / "t.json"
    p.write_text(json.dumps({"trocas": [[a, b, "x"] for a, b in t]}), encoding="utf-8")
    return p


def test_a_lista_de_verdade_abre():
    assert len(G.trocas()) > 150


@pytest.mark.parametrize("t", [[("oi", "oi!")], [("", "x")], [("a", "b"), ("a", "c")]])
def test_troca_que_nao_presta(tmp_path, t):
    with pytest.raises(ValueError):
        G.trocas(lista(tmp_path, *t))


def test_troca_certa_nao_tem_defeito():
    ruim, novos = G.defeitos(["um monghe", "nada"], [("monghe", "monge")])
    assert ruim == [] and novos == ["um monge", "nada"]


def test_trecho_que_nao_existe():
    assert "nao existe" in G.defeitos(["nada"], [("monghe", "monge")])[0][0]


def test_troca_que_recria_o_erro_de_outra():
    assert any("sobrou" in x for x in G.defeitos(["xa"], [("b", "c"), ("xa", "b")])[0])


def test_ficha_dele_nao_muda():
    pares = [("golems", "golens")]
    assert any("Rafael" in x for x in G.defeitos(["quatro\ngolems"], pares, {"quatro golems"})[0])
    assert G.defeitos(["quatro\ngolems"], pares, {"outra"})[0] == []


def test_na_ordem_da_lista():
    assert G.aplicar(["uma excelente arconduide"], [("arconduide", "arquidruida"), ("uma excelente arquidruida", "um excelente arquidruida")])[0] == ["um excelente arquidruida"]


def test_sem_ficha_na_copia_nao_confere(tmp_path):
    assert G.main([str(tmp_path)]) == 2

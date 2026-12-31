import re
"""P304: quem domina quem, a leitura dos efeitos e o conserto com o WeiDU de verdade numa copia das magias do jogo."""
import pytest

import juiz_racas as j


def test_domina_so_quem_nao_perde_em_nada():
    assert j.vence({"a": 1, "b": 1}, {"a": 1}) == ["b"]
    assert j.vence({"a": 1}, {"a": 1}) is None                      # igual nao domina
    assert j.vence({"a": 2}, {"a": 1, "b": 1}) is None              # perde em b
    assert j.vence({"a": 1}, {"a": 1, "pena": -1}) == ["pena"]      # nao ter a pena tambem e vantagem
    assert j.vence({"a": 2}, {"a": 1, "l": 5}, {"l"}) == ["a"]


def test_dentro_e_fora_da_raca():
    r = j.julgar({"x1": ("X", {"a": 1}), "x2": ("X", {"a": 2}), "y": ("Y", {"b": 1})})
    assert [(d, q, m) for d, q, _, m in r] == [("x1", "x2", True)]


def test_efeitos_e_limite_de_atributo():
    o, aj = {}, [0] * 6
    j.aplicar(o, aj, [(44, 1, 0, "", 0), (219, 5, 3, "", 4), (0, 5, 16, "", 0), (171, 0, 0, "P", 0), (171, 0, 0, "P", 0), (104, 90, 2, "", 0)])
    assert aj[0] == 1 and o == {"CA contra gigantes": 2, "CA natural": 5, "poder P": 2, "experiência": 90}
    t = {}
    j.aplicar(t, [0] * 6, [(278, -1, 0, "", 0), (0, -1, 0, "", 0), (0, 7, 16, "", 0)])  # raca grande: o tamanho pesa contra, a armadura natural segue a parte
    assert t == {"acerto pelo tamanho": -1, "armadura": -1, "CA natural": 3} and j.vence({}, {"acerto pelo tamanho": -1}) == ["acerto pelo tamanho"]
    with pytest.raises(ValueError):
        j.aplicar({}, aj, [(999, 0, 0, "", 0)])
    j.notas(o, [3] * 6, [18] * 6, aj, False)
    assert o["Força com 18"] == 19
    j.notas(o, [6] * 6, [18] * 6, aj, True)
    assert o["Força com 18"] == 18 and o["Força com 3"] == 6


def test_classe_e_classe_dupla_saem_da_clsrcreq(monkeypatch):
    """a abclasrq nao diz quem pode duplicar classe: o Humano parecia o unico, e era dominado pelo meio-elfo sem ninguem ver"""
    import test_racas_livro as trl
    if not trl.JOGO:
        pytest.skip("sem copia de prova")
    racas = j.ler_jogo(trl.JOGO)
    com_dupla = {r[0] for r in racas.values() if r[1].get("dupla classe")}
    assert {"Humano", "Meio-elfo", "Anão"} <= com_dupla
    humano = next(v for n, v in racas.items() if n.startswith("Humano: humano"))[1]
    if humano["experiência"] == 100:  # copia de antes do racas_livro.tph: o medidor tem de acusar
        assert any(d.startswith("Humano: humano") for d, *_ in j.julgar(racas))


def test_moral_e_labirinto_do_minotauro_tem_regra():
    import juiz_racas as jr
    olhos = {}
    jr.aplicar(olhos, {}, [(23, 3, 0, "", 0), (101, 0, 213, "", 0), (101, 0, 109, "", 0)])
    assert olhos == {"moral": 3, "imune a labirinto": 1, "imune a paralisia": 1}


def test_nenhuma_raca_nova_some_na_leitura():
    """o ogro mago acaba em "leal = true }" e os outros em "} }": a pixie, logo depois dele, era engolida"""
    lua = "x = {\n  { corpo = 14, nome = 1, min = {1},\n    leal = true },\n  { corpo = 15, nome = 2, classes = { [1] = true } },\n  { corpo = 16, nome = 3, classes = { [1] = true } },\n}"
    assert [re.search(r"nome = (\d)", b)[1] for b in j.blocos(lua)] == ["1", "2", "3"]

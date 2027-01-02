"""provar_animais.py: conta pela diferenca ate o teto de invocados, e sem save ou sem bicho nao ha prova (01/01/2027)"""
import collections

import provar_animais as m


def test_um_save_depois_de_cada_lancamento():
    f = [x for _, x in m.fases()]
    lanca = [n for n, x in enumerate(f) if "SPPR402" in x]
    assert len(lanca) == m.VEZES and all("SaveGame" in f[n + 1] for n in lanca)


def roda(monkeypatch, tmp_path, contas, magia="sppr402", partidas="1"):
    saves = iter(contas)
    monkeypatch.setattr(m.i.pe, "do_bloco", lambda pasta, n: next(saves))
    monkeypatch.setattr(m, "contar", lambda s: collections.Counter({"dogwasu": s}))
    return m.main([str(tmp_path), str(tmp_path), "--partidas", partidas, "--magia", magia, "--so-ler"])


def test_saidas(monkeypatch, tmp_path):
    assert roda(monkeypatch, tmp_path, [2, 4, 7, 7]) == 0
    assert roda(monkeypatch, tmp_path, [1, 3, 5, 5]) == 0  # a partida p1 de 01/01/2027: 1, 2 e o teto; o texto de hoje diz 1 ou 2
    assert roda(monkeypatch, tmp_path, [3, 4, 5, 5]) == 1
    assert roda(monkeypatch, tmp_path, [2, None, 4, 5]) == 2
    assert roda(monkeypatch, tmp_path, [2, 2, 4, 5]) == 2


def test_diferenca_e_teto():
    assert m.por_lancamento([1, 3, 5, 5]) == [1, 2, None, None]


def test_cada_magia_contra_o_proprio_texto(monkeypatch, tmp_path):
    assert roda(monkeypatch, tmp_path, [1, 3, 4, 5], "sppr501") == 0  # o texto da II promete de 1 a 3
    assert roda(monkeypatch, tmp_path, [1, 3, 4, 5], "sppr602") == 1  # o da III, 2 ou 3
    assert roda(monkeypatch, tmp_path, [1, 3, 4, 5, 2, 4, 5, 5], "sppr501,sppr602") == 0
    assert roda(monkeypatch, tmp_path, [2, 4, 5, 5, 1, 3, 4, 5], "sppr501,sppr602") == 1  # vale a pior
    assert all("SPPR604" in x for _, x in m.fases("sppr604") if "ReallyForce" in x)


def test_bichos_da_tabela():
    assert m.bichos(b"2DA V1.0\n0\n     RESREF\n1    bearblsu\n2    CATJAGSU\n\n") == ["bearblsu", "catjagsu"]

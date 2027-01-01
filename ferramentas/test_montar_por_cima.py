"""montar_por_cima.py: o plano, a retomada e a parada, sem WeiDU e sem jogo (01/01/2027)"""
import collections

import montar_por_cima as m
import pytest

LOG = """~EET/EET.TP2~ #0 #0 // x
~UNIVO_SUBRACAS/UNIVO_SUBRACAS.TP2~ #0 #0 // x
~UNIVO_EET/UNIVO_EET.TP2~ #0 #970 // x
~IWD2_UI/IWD2_UI.TP2~ #0 #0 // x
~UNIVO_EET/UNIVO_EET.TP2~ #0 #1280 // x
~UNIVO_EET/UNIVO_EET.TP2~ #0 #1370 // x
~UNIVO_EET/UNIVO_EET.TP2~ #0 #1290 // x
~UNIVO_EET/UNIVO_EET.TP2~ #0 #1350 // x
~UNIVO_SUBRACAS/UNIVO_SUBRACAS.TP2~ #0 #0 // x
~UNIVO_ITEM/UNIVO_ITEM.TP2~ #0 #0 // x
~UNIVO_BOLSA/UNIVO_BOLSA.TP2~ #0 #0 // x
~UNIVO_MUNICAO/UNIVO_MUNICAO.TP2~ #0 #0 // x
~UNIVO_EET/UNIVO_EET.TP2~ #0 #1300 // x
~UNIVO_EET/UNIVO_EET.TP2~ #0 #2190 // x
~UNIVO_APARENCIA/UNIVO_APARENCIA.TP2~ #0 #0 // x
~UNIVO_APARENCIA/UNIVO_APARENCIA.TP2~ #0 #1 // x
~UNIVO_APARENCIA/UNIVO_APARENCIA.TP2~ #0 #2 // x
~UNIVO_APARENCIA/UNIVO_APARENCIA.TP2~ #0 #3 // x
~UNIVO_MODELOS/UNIVO_MODELOS.TP2~ #0 #0 // x
~UNIVO_APARENCIA/UNIVO_APARENCIA.TP2~ #0 #4 // x
~UNIVO_EET/UNIVO_EET.TP2~ #0 #1690 // x
"""


@pytest.fixture
def leva(tmp_path):
    (tmp_path / "leva").mkdir()
    (tmp_path / "leva/WeiDU.log").write_text(LOG)
    return tmp_path / "leva"


def test_alvo(leva):
    lista, ordem = m.componentes(leva), m.ordem_do_instalador()
    r = m.alvo(lista, ordem)
    assert collections.Counter(r) == collections.Counter(x for x in m.de_cima(lista) if x[0] != "univo_subracas")  # nada se perde
    eet = [n for mod, n in r if mod == "univo_eet"]
    assert eet == sorted(eet, key=ordem.index)  # fora da ORDEM, o instalar_na_prova.sh tiraria os de cima
    assert r.index(("univo_municao", 0)) == r.index(("univo_modelos", 0)) + 1
    tres = r.index(("univo_aparencia", 3))
    assert r[tres + 1:tres + 4] == [("univo_item", 0), ("univo_bolsa", 0), ("univo_modelos", 0)]  # cada um depois de quem exige
    nomes = [n for n, *_ in m.passos(leva, lista, ordem)]
    assert len(nomes) == len(set(nomes)) and nomes.index("equipe") < nomes.index("retratos") < nomes.index("ajustes") < nomes.index("01-iwd2_ui-0")


def test_mod_desconhecido_para(leva):
    (leva / "WeiDU.log").write_text(LOG + "~NOVO/NOVO.TP2~ #0 #0 // x\n")
    with pytest.raises(SystemExit):
        m.passos(leva, m.componentes(leva), m.ordem_do_instalador())


def test_rodar(leva, tmp_path, monkeypatch):
    monkeypatch.setattr(m, "REGISTROS", tmp_path)
    assert m.rodar("a", [["true"]], [("univo_eet", 970)], leva) == 0
    assert m.rodar("b", [["false"], ["touch", str(tmp_path / "nao")]], [], leva) == 1 and not (tmp_path / "nao").exists()
    assert m.rodar("c", [["true"]], [("univo_eet", 9999)], leva) == 1  # saiu 0 e nao esta no log
    assert m.rodar("d", [["sh", "-c", 'echo pedi $0', "FALTAM"]], [("univo_eet", 970), ("univo_eet", 5)], leva) == 1
    assert "pedi 5\n" in (tmp_path / "d.txt").read_text()  # so o que falta
    (leva / "override").mkdir()
    (leva / "override/BERSES.bmp").touch()
    assert m.rodar("e", [["true"]], [], leva) == 0
    (leva / "override/berses.bmp").touch()
    assert m.rodar("e", [["true"]], [], leva) == 1 and m.repetidos(leva) == ["override/berses.bmp"]


def test_recusa(tmp_path, leva):
    assert m.main([str(tmp_path / "eet"), "--leva", str(leva), "--aplicar"]) == 2
    assert not (tmp_path / "eet").exists()


def test_folga():
    assert m.folga(0, 0) and not m.folga(10 ** 6, 0)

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


def test_com_mais(leva):
    lista, ordem = m.componentes(leva), m.ordem_do_instalador()
    r = m.com_mais(lista, ordem, [2840, 975])
    assert [x for x in r if x[1] not in (2840, 975)] == [x for x in lista if x[1] not in (2840, 975)]
    eet = [n for mod, n in m.alvo(r, ordem) if mod == "univo_eet"]
    assert eet == sorted(eet, key=ordem.index) and eet[-2:] == [2840, 1690] and eet[0] == 975
    assert m.com_mais(r, ordem, [2840]) == r  # ja esta: nao repete
    copia = str(m.Path.home() / "Jogos/_prova-nao-existe")
    assert [m.main([copia, "--leva", str(leva), "--mais", n]) for n in ("2840", "9999")] == [0, 2]


def test_torto():
    bom = "1:SUCCESSFULLY INSTALLED x\nweidu 0 (/r/weidu-_prova-zero-980.log)\n0 texto(s) sumidos\n"
    assert m.torto("") is None and m.torto(bom) is None
    assert m.torto(bom + "gerador caiu\n") is None  # o que falhou nem entrou: o 980 esta certo
    assert m.torto(bom + "9:INSTALLED WITH WARNINGS y\nweidu 3 (/r/weidu-_prova-zero-985.log)\n") == 985
    assert m.torto(bom + "weidu 0 (/r/weidu-_prova-zero-1430.log)\nroteiro ou conversa mal escrita: ver /r\n") == 1430


def test_retomada_refaz_o_torto(leva, tmp_path, monkeypatch):
    """o que parou com aviso fica no WeiDU.log; a retomada tem de o refazer antes de pedir os que faltam"""
    monkeypatch.setattr(m, "REGISTROS", tmp_path)
    monkeypatch.setattr(m, "AQUI", tmp_path)
    (leva / ".montagem").mkdir()
    falso = tmp_path / "instalar_na_prova.sh"
    falso.write_text('''C=$1; shift; echo "$*" >> "$C/pedidos"
for n in "$@"; do
  grep -q "#$n " "$C/WeiDU.log" || echo "~UNIVO_EET/UNIVO_EET.TP2~ #0 #$n // x" >> "$C/WeiDU.log"
  [ $n = 990 ] && [ -e "$C/gerador-cai" ] && { rm "$C/gerador-cai"; sed -i '/#990 /d' "$C/WeiDU.log"; exit 2; }
  [ $n = 985 ] && [ ! -e "$C/consertado" ] && { echo "weidu 3 (/r/weidu-x-985.log)"; exit 3; }
  echo "weidu 0 (/r/weidu-x-$n.log)"
done
exit 0
''')
    passo = ("p", [["bash", str(falso), str(leva), "FALTAM"]], [("univo_eet", n) for n in (980, 985, 990)], leva)
    assert m.rodar(*passo) == 3 and m.rodar(*passo) == 3  # fonte ainda errado: para outra vez no mesmo
    (leva / "consertado").touch()
    (leva / "gerador-cai").touch()
    assert m.rodar(*passo) == 2  # o 985 refeito deu certo e parou no gerador do 990: a proxima nao refaz o 985
    assert not list((leva / ".montagem").glob("refazer-*"))
    assert m.rodar(*passo) == 0
    assert (leva / "pedidos").read_text().split("\n")[:-1] == ["980 985 990", "985", "985", "990", "990"]
    assert not list((leva / ".montagem").glob("refazer-*"))


def test_recusa(tmp_path, leva):
    assert m.main([str(tmp_path / "eet"), "--leva", str(leva), "--aplicar"]) == 2
    assert not (tmp_path / "eet").exists()


def test_folga():
    assert m.folga(0, 0) and not m.folga(10 ** 6, 0)

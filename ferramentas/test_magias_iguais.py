import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import magias_iguais as g

JOGO, IWD2, IWD1 = Path.home() / "Jogos/_prova-iwd2ui", g.EET / "Icewind Dale 2", g.EET / "Icewind Dale Enhanced Edition"
com_jogo = pytest.mark.skipif(not all(p.is_dir() for p in (JOGO, IWD2, IWD1)), reason="sem os jogos neste aparelho")


@pytest.mark.parametrize("texto,nivel,jogo,segundos", [
    ("Duration: 10 rounds", 20, "iwd2", 70), ("Duration: 3 rounds + 1 round/level", 10, "iwd2", 91), ("Duração: 1 turno", 5, "saga", 60),
    ("Duração: 1 rodada/2 níveis", 10, "saga", 30), ("Duração: Instantânea", 5, "saga", 0), ("Duration: Special", 5, "iwd2", None), ("sem a linha", 5, "saga", None),
])
def test_duracao_do_texto(texto, nivel, jogo, segundos):
    assert g.duracao_texto(texto, nivel, jogo) == segundos


@pytest.mark.parametrize("golpe,media", [("10d6 fogo", 35), ("3d6 fogo ×2", 21), ("1d8+5", 9.5), ("17 mágico", 17), ("não tem", 0), ("tudo", 0), ("1 mágico ×3", 3)])
def test_media_do_golpe(golpe, media):
    assert g.media(golpe) == media


def test_celula_diz_o_que_vale_hoje():
    assert g.celula(("8", "8"), ("17", "17")) == "8 → **17**"
    assert g.celula(("8", "8"), ("8", "8")) == "= 8"
    assert g.celula(("Reflexos, metade", (True, True)), ("contra magia, metade", (True, True))) == "= Reflexos, metade lá, contra magia, metade aqui"


def test_tempo():
    assert [g.tempo(x) for x in (0, 7, 70, 3600)] == ["instantânea", "7 s", "1 min 10 s", "1 h"]


@pytest.fixture(scope="module")
def tudo():
    return g.fazer(JOGO, IWD2)


@com_jogo
@pytest.mark.parametrize("arq,campo,certo", [  # conferidas a mao contra o texto dos dois jogos
    ("spwi304", "dano", "= 5d6 fogo a 10d6 fogo"), ("spwi304", "resistência", "= Reflexos, metade lá, contra magia, metade aqui"),
    ("sppr103", "cura", "1d8+1 a 1d8+5 → **8**"), ("spwi908", "dano", "24d6 fogo → **4d10 fogo**"), ("sppr503", "dano", "9d6 fogo a 15d6 fogo → **9d8 fogo a 20d8 fogo**"),
    ("sppr523", "dano", "11d8 eletricidade a 16d8 eletricidade → **11d8 eletricidade a 22d8 eletricidade**"), ("sppr611", "dano", "= deixa com 1 a 4 de vida"),
    ("spwi222", "nível", "2º → **1º**"), ("spwi322", "dano", "= 1d4+3 projétil / 3 fogo"),
])
def test_magias_conferidas_a_mao(tudo, arq, campo, certo):
    assert next(x for x in tudo[0] if x["arq"] == arq)["campos"][campo][0] == certo


@com_jogo
def test_nenhuma_escondida_e_uma_linha_por_magia(tudo):
    uma = [x["arq"] for x in tudo[0] if not x["extra"]]
    assert len(uma) == len(set(uma)) == 261
    assert not [x["par"] for x in tudo[0] if x["some"]]
    assert next(x for x in tudo[0] if x["arq"] == "sppr416")["par"] == "sppr428"  # a 414 e a do BG2, escondida; a que se aprende e a do IWD1


@com_jogo
def test_curas_sao_as_do_iwd1(tudo):
    from lojas_itens import Leitor
    assert {z[0] for z in g.curas(tudo[1], Leitor(IWD1)) if not z[5]} == set()


def test_batidas():
    """a partir da prova feita nas frentes do univo-core; la a duracao passava sempre do fim da luta e o prazo ficava sem prova"""
    def b(op, dentro=(), **k):
        return list(g.batidas({"op": op, "quando": 0, "dur": 300, "p1": 1, "p2": 0, "fundo": 5, "esp": 0} | k, dentro))
    ataques = lambda n: [{"op": 1, "p2": 1, "fundo": 6, "p1": n}]  # noqa: E731
    fim = g.LUTA
    assert b(272) == list(range(fim)) and b(272, dur=10) == b(272, dur=10, quando=10) == list(range(10))
    assert b(272, dur=10, quando=1) == list(range(fim))  # permanente: a duracao nao conta
    assert b(272, p1=2, p2=2, dur=3) == [0, 0, 1, 1, 2, 2] and b(272, p1=4, p2=3, dur=10) == [0, 4, 8] and b(272, p2=99) == []
    assert b(333, p1=5, esp=3) == [0, 3, 6, 9, 12] and b(333, p1=2) == [0, 6] and b(333, p1=0) == [0]
    assert b(333, p1=100, esp=50) == [0, 50, 100]  # para no fim da luta
    for op in (111, 122):
        assert b(op, p1=3) == [0, 6, 12] and b(op, p1=0, dur=18) == [0, 6, 12]
        assert b(op, ataques(3), p1=7) == [0, 0, 0, 6, 6, 6, 12] and b(op, ataques(8), p1=0, dur=12) == [0, 0, 6, 6]  # 8 = 2,5 ataques
        assert b(op, [ataques(3)[0] | {"fundo": 7}], p1=2) == [0, 6]  # ataque de outra arma, mais funda, nao conta
    assert b(12) == b(146) == [0]

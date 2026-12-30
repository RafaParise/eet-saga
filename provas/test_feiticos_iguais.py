import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import feiticos_iguais as f

JOGO = Path.home() / "Jogos/_prova-iwd2ui"
com_jogo = pytest.mark.skipif(not JOGO.is_dir(), reason="sem o jogo neste aparelho")


def ef(op=5, p1=0, dur=30, filtro=(), sb=0, res=""):
    return f.limpo({"op": op, "p1": p1, "p2": 3, "quando": 0, "dur": dur, "dados": 0, "lados": 0, "sv": 1, "sb": sb, "res": res, "filtro": filtro})


def d(e, uso=(1, 30, 0, "")):
    return {5: ((e,), uso), 20: ((e,), uso)}


@pytest.mark.parametrize("a,b,certo", [
    (d(ef()), d(ef()), "igual"), (d(ef()), d(ef(), (1, 60, 0, "")), "uso"), (d(ef()), d(ef(), (1, 30, 0, "só inimigos")), "uso"),
    (d(ef()), d(ef(dur=60)), "tempo"), (d(ef()), d(ef(sb=-2)), "tempo"), (d(ef()), d(ef(p1=1)), None),
    (d(ef(filtro=((177, 1, 2),))), d(ef(filtro=((177, 3, 2),))), None),  # Palavra Sagrada pega os maus; a Profana, os bons
    (d(ef(op=67, res="lobo")), d(ef(op=67, res="urso")), None), ({5: ((), ())}, {5: ((), ())}, None),
])
def test_compara(a, b, certo):
    assert f.compara(a, b) == certo


def test_nome_sem_enfeite():
    assert f.sem_enfeite("Bênção de Lathander (lançado anteriormente)") == f.sem_enfeite("Benção de Lathander") == "bencaodelathander"


def test_marca_da_dificuldade_nao_e_imunidade():
    class L:
        def ler(self, *_):
            return b"V1.0\n0\n STAT VALUE RELATION\n15_ELFO 1 2 3\n300_UV_INCHADA01 0x103 1 2\n301_UV_INCHADA_CONTRARIA 0x104 1 2\n302_UV_NAO_INCHADA 0x104 1 2\n"
    fora = f.marcas(L())
    assert fora == {63, 300, 301, 302}
    e = lambda y: {"op": 324, "p1": 0, "p2": y, "res": "x", "fundo": 0}  # noqa: E731
    assert f.imunes([e(15), e(300)], "x", fora) == f.imunes([e(15)], "x", fora) == (("elfo é imune",), ((0, 15),))


@pytest.fixture(scope="module")
def jogo():
    return f.carregar(JOGO)


@com_jogo
def test_pares_do_jogo(jogo):
    l, m, tem, esconde, _, _ = jogo
    v = {(a, b): c for c, a, b, _, _ in f.pares(l, m, {"sppr506", "spwi408", "spwi302", "spwi326", "sppr710", "sppr715", "sppr405", "spwi506", "spwi304", "spwi308", "spwi516", "spwi520"})}
    assert v[("sppr506", "spwi408")] == "igual"       # Peles de Ferro e Pele de Pedra
    assert v[("spwi302", "spwi326")] == "uso"         # Remover Magia poupa o grupo; Dissipar Magia, nao
    assert v[("sppr405", "spwi506")] == "igual"       # desde o passivas_racas.tph as duas poupam elfo e meio-elfo; um e do sacerdote e o outro do mago: ficam os dois
    fora = {n: d["fora"] for _, a, b, x, y in f.pares(l, m, {"sppr710", "sppr715"}) for n, d in ((a, x), (b, y))}
    assert fora == {"sppr710": ("só maus",), "sppr715": ("só bons",)}
    assert ("spwi304", "spwi308") not in v and ("spwi516", "spwi520") not in v  # fogo e raio; elemental do fogo e do ar


@com_jogo
def test_todo_escondido_tem_destino(jogo):
    l, m, tem, esconde, _, _ = jogo
    esc = {x[0]: x[4] for x in f.escondidos(l, m, tem, esconde)[0]}
    assert "?" not in esc.values()
    assert "spwi402" not in esc  # P26: o componente 977 da EET pôs a Porta Dimensional entre as que se aprendem
    assert esc.get("spin825", f.OPCAO) == f.OPCAO and esc["iwwi909"] in ("P93", "cópia")  # vira cópia quando o P93 cria a magia
    assert not {"spcl918", "sppr150", "spwi228", "spwi304", "spwi222"} & set(esc)  # alto nivel, xama, liberado, comum e magia selvagem se alcancam


def test_poder_de_criatura_com_nome_e_texto_nao_e_feitico_esquecido():
    assert f.classe("bdlon", 1, 1, False, set()) == "poder" and f.classe("iwwi081", 1, 9, False, set()) == "poder"
    assert f.classe("xx!nada", 1, 5, False, set()) == "?"  # feitico de verdade sem destino continua reprovando
    assert f.classe("xx!nada", 1, 5, True, set()) == "cópia" and f.classe("iwpr1", 2, 5, False, {"iwpr1"}) == "P93" and f.classe("x", 4, 5, False, set()) == "poder"


def test_par_igual_sem_motivo_reprova():
    m = {"sppr221": (2, 2, "Lâmina de Gelo"), "sppr332": (2, 3, "Lâmina de Gelo"), "sppr101": (2, 1, "Bênção"), "marw201": (1, 2, "X"), "spwi210": (1, 2, "Y"), "sppr108": (2, 1, "Z")}
    p = lambda c, a, b: (c, a, b, {}, {})  # noqa: E731
    assert f.sem_motivo([p("igual", "sppr221", "sppr332")], m) == []                      # motivo escrito
    assert f.sem_motivo([p("igual", "sppr108", "spwi210")], m) == []                      # um do mago, outro do sacerdote
    assert f.sem_motivo([p("tempo", "sppr101", "sppr221")], m) == []                      # número diferente fica (P93)
    assert f.sem_motivo([p("igual", "sppr101", "sppr221")], m) == [("sppr101", "sppr221")]
    assert f.sem_motivo([p("igual", "marw201", "spwi210")], m) == [("marw201", "spwi210")]  # a lista vem do tipo do arquivo, não do nome


@com_jogo
def test_motivos_dos_iguais_valem_no_arquivo(jogo):
    l, m, *_ = jogo
    fora = lambda n: struct.unpack_from("<I", l.ler(n, "spl"), 0x1E)[0] >> 30  # noqa: E731
    assert (fora("sppr221"), fora("sppr332")) == (1, 2)  # uma não é do clérigo, a outra não é do druida
    assert set(f.IGUAIS) <= {(a, b) for c, a, b, *_ in f.pares(l, m, {x for p in f.IGUAIS for x in p}) if c == "igual"}  # motivo velho não fica sobrando

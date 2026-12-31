"""guia_monstros.py: o texto do efeito, a compactacao, e a volta (o que o guia escreve basta para montar a ficha). Sem o jogo, so os de regra; com ele, os de verdade."""
import struct
from pathlib import Path

import pytest

import guia_monstros as m

JOGO = Path.home() / "Jogos/_prova-final"
com_jogo = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="sem a copia do jogo")


def ef(op, p1=0, p2=0, rec="", **k):
    return {"op": op, "alvo": 2, "p1": p1, "p2": p2, "tempo": 1, "resist": 0, "dur": 0, "prob": (0, 100), "rec": rec, "dados": (0, 0), "save": 0, "bonus": 0, "esp": 0, **k}


@pytest.fixture(scope="module")
def g():
    return m.Guia(JOGO)


def test_faixas_e_momentos():
    assert m.faixas([3, 1, 2, 7]) == "1 a 3, 7"
    assert m.momentos([None, (1.0, "rodada"), (2.0, "rodadas"), (3.0, "rodadas")]) == "na hora e depois de 1, 2 e 3 rodadas"
    assert m.momentos([None]) == ""


def test_compacta_junta_sem_perder():
    v = m.compacta(["imune a projétil 1", "imune a projétil 2", "imune a Medo (`A`)", "imune a Medo (`B`)", "imune a armas de encanto até +1", "imune a armas de encanto até +3", "resistência a frio +50%", "resistência a fogo +50%"])
    assert v == ["resistência a frio e fogo +50%", "imune a Medo (`A`, `B`), armas de encanto até +3, projéteis 1 a 2 (números da PROJECTL)"]


@com_jogo
def test_frase_do_efeito(g):
    assert g.inteira(ef(12, 12, 8 << 16, dados=(24, 10), save=2, esp=0x100)) == "dano 24d10+12 de fogo (salvamento contra sopro corta pela metade)"
    assert g.frase(ef(12, 4, 0x40 << 16, esp=0x48)) == "dano 4 de magia, e quem causou ganha essa vida"
    assert g.fim(ef(45, tempo=0, dur=60, prob=(0, 49))) == "49% de chance; por 10 rodadas"
    assert g.frase(ef(101, 0, 24)) == "imune a medo"
    assert g.frase(ef(142, 0, 55)) == ""


@com_jogo
def test_nao_ha_efeito_sem_traducao_calado(g):
    antes = sum(g.falta.values())
    assert "SEM TRADUÇÃO" in g.frase(ef(366)) and sum(g.falta.values()) == antes + 1
    g.falta.clear()


@com_jogo
def test_ghoul_paralisa_e_o_anel_conta(g):
    f = g.ficha("ghoul", g.l.ler("ghoul", "cre"))
    assert "paralisa" in g.golpes(f["armas"][0])
    assert ("anel esquerdo", "ring95") in f["veste"] and {"sono", "paralisia"} <= set(f["imune"]) and f["resiste"][173] == 100


@com_jogo
def test_a_receita_do_texto_basta(g):
    for n in ("ghoul", "dragred", "nevaziah", "shiron"):
        f = g.ficha(n, g.l.ler(n, "cre"))
        (r,) = m.ler_guia("\n".join(m.bloco(g, [f])) + "".join(f"\n- `{b.upper()}` ({len(g.roteiro(b))}): " + ", ".join(f"`{x}`" for x in g.roteiro(b)) for b in f["roteiros"]) + "\n").values()
        d = m.montar(g, m.pessoa(f["classe"], f["nivel"]), r)
        v = g.ficha("prova", d)
        assert (v["resiste"], v["imune"], v["armas"], v["corpo"]) == (f["resiste"], f["imune"], f["armas"], f["corpo"])
        assert struct.unpack_from("<I", d, 0x2A4)[0] == len(r["poderes"])
        r["efeitos"] = r["itens"] = []
        assert g.ficha("prova", m.montar(g, m.pessoa(), r))["imune"] != f["imune"], "a prova tem de reprovar receita sem os itens e efeitos"

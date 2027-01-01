import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import provar_classes_do_livro as p  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-final-r"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_o_que_se_espera():
    l = Leitor(COPIA)
    m = cl.montar(l)
    nato, sempre = p.esperado(m, "FIGHTER", 9)
    assert sorted(nato.values()) == [3] and list(sempre.values()) == [2]  # Retomar o folego 3 vezes; Treino com arma, +2 e +2
    assert sorted(p.esperado(m, "OLD_ORDER", 9)[0].values()) == [1, 3]  # Curar a si; Postura no 2, 5 e 9
    q = {k: (c, v) for k, c, v in p.quem(l)}
    assert q["ABJURER"] == (1, 0x400000) and q["KENSAI"] == (2, 0x40030000) and q["FIGHTER"] == (2, 0)
    assert all(a < b < c for a, b, c in p.experiencia(l).values())


class Molde:
    spl = {"uvma02": (b"", 0), "uvje05": (b"", 0), "uvta01": (b"", 0), "uvmo06a": (b"", 0)}


def julga(monkeypatch, memo, nato, troca, kit="OHMASK"):
    monkeypatch.setattr(p.c, "ler_cre", lambda _f: {"efeitos": {}, "memo": memo})
    monkeypatch.setattr(p, "pela_cor", lambda _m: set())
    monkeypatch.setattr(p, "esperado", lambda *_a: (p.collections.Counter(nato), {}))
    return p.erros(b"", Molde, kit, 9, troca)


def test_feitico_juntado_pelo_2750_conta_pelo_nome_que_ficou(monkeypatch):
    """01/01/2027: a Sugestao da Mascara (uvma02) virou uvje05 e a prova reprovou 17 kits certos"""
    troca = {"uvma02": "uvje05"}
    assert julga(monkeypatch, {"uvje05": 3}, {"UVMA02": 3}, troca) == []
    assert julga(monkeypatch, {"uvje05": 2}, {"UVMA02": 3}, troca) == ["UVJE05: 2 usos, esperava 3"]  # conta errada segue reprovando
    assert julga(monkeypatch, {"uvje05": 3}, {"UVMA02": 3}, {}) == ["UVJE05: 3 usos, esperava 0", "UVMA02: 0 usos, esperava 3"]  # jogo sem o 2750


def test_dois_que_viraram_um_se_somam_e_o_controle_continua_vigiado(monkeypatch):
    troca = {"uvma02": "uvbn01", "uvta01": "uvbn01"}
    assert julga(monkeypatch, {"uvbn01": 5}, {"UVMA02": 3, "UVTA01": 2}, troca) == []
    assert julga(monkeypatch, {"uvbn01": 1}, {}, troca, p.CONTROLE) == [f"o {p.CONTROLE} ficou com UVBN01"]
    assert julga(monkeypatch, {"spcl811": 1}, {}, {"uvmo06a": "spcl811"}, p.CONTROLE) == []  # feitico do proprio jogo nao e nosso

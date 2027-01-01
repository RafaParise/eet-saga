"""a flecha numa copia sem a aparencia: os corpos antigos esperam; com parte deles, para (montagem do zero, 01/01/2027)"""
import pytest

import flecha_na_corda as fl
import gerar_aparencias as g
import gerar_flecha as gf


def preparar(monkeypatch, tmp_path, tem):
    class F:
        def __init__(self, jogo):
            self.k = type("K", (), {"ov": {}, "r": {}})()

        def tem(self, n, t):
            return n in tem

    def flechas(f):
        for c in fl.CORPO_ANTIGO.values():
            if not f.tem(f"{c}SA", g.BAM):
                raise KeyError(c)
        return {f"N{i}.BAM": b"x" for i in range(52 + 4 * len(fl.CORPO_ANTIGO))}

    monkeypatch.setattr(fl, "CORPO_ANTIGO", dict(fl.CORPO_ANTIGO))
    monkeypatch.setattr(g, "Fonte", F)
    monkeypatch.setattr(g, "flechas", flechas)
    return [str(tmp_path), str(tmp_path / "s")]


def test_sem_aparencia(monkeypatch, tmp_path):
    a = preparar(monkeypatch, tmp_path, ())
    assert gf.main(a) == 0
    assert len(list((tmp_path / "s").iterdir())) == 52


def test_com_aparencia(monkeypatch, tmp_path):
    a = preparar(monkeypatch, tmp_path, {f"{c}SA" for c in fl.CORPO_ANTIGO.values()})
    assert gf.main(a) == 0
    assert len(list((tmp_path / "s").iterdir())) == 64


def test_com_parte_para(monkeypatch, tmp_path):
    a = preparar(monkeypatch, tmp_path, {"WHM24SA"})
    with pytest.raises(KeyError):
        gf.main(a)

"""de_fora.py: cada lado ve o seu modulo de mesmo nome"""
import sys

import de_fora


def test_cada_lado_ve_o_seu(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "path", sys.path[:])
    (tmp_path / "devolve.py").write_text("LADO = 'fora'\n")
    (tmp_path / "zz_so_de_la.py").write_text("import devolve\nLADO = devolve.LADO\n")
    import devolve
    assert de_fora.traz("zz_so_de_la", tmp_path).LADO == "fora"
    assert sys.modules["devolve"] is devolve
    del sys.modules["devolve"]  # quem importar depois recebe o daqui, mesmo sem ele ter sido trazido antes
    import devolve as outro
    assert hasattr(outro, "lembra")
    monkeypatch.setitem(sys.modules, "devolve", devolve)
    del sys.modules["zz_so_de_la"]

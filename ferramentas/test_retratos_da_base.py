import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retratos_da_base as r  # noqa: E402


def cre(rosto, resto=b"x"):
    return b"CRE V1.0" + bytes(0x34 - 8) + rosto.encode().ljust(8, b"\0") + b"None\0\0\0\0" + resto * 40


def test_so_quem_perdeu_o_rosto():
    copia = {"a.cre": cre(""), "b.cre": cre("BLANK"), "c.cre": cre("OUTRO"), "d.cre": cre(""), "e.cre": cre("S9X"), "f.cre": cre("")}
    base = {"a.cre": cre("S9X"), "b.cre": cre("S9X", b"y"), "c.cre": cre("S9X"), "d.cre": cre("SUMIU"), "e.cre": cre("S9X")}
    troca, outro = r.plano(copia, base, {"s9xs", "outrom", "blank"})
    assert troca == [(n, base[n][r.CAMPO]) for n in ("a.cre", "b.cre")] and outro == [("c.cre", "outro", "s9x")]


def test_grava_so_o_campo_e_so_em_prova(tmp_path, monkeypatch):
    class L:
        def __init__(self, _): pass
        def nomes(self, _): return ["S9XS"]
    monkeypatch.setattr(r, "Leitor", L)
    for p, rosto, resto in (("_prova-x", "", b"n"), ("base", "S9X", b"v"), ("jogo", "", b"n")):
        (tmp_path / p / "override").mkdir(parents=True)
        (tmp_path / p / "override/A.cre").write_bytes(cre(rosto, resto))
    a = [str(tmp_path / "_prova-x"), "--base", str(tmp_path / "base")]
    assert r.main(a) == 1 and r.main([*a, "--aplicar"]) == 0 and r.main(a) == 0
    assert (tmp_path / "_prova-x/override/A.cre").read_bytes() == cre("S9X", b"n")
    try:
        r.main([str(tmp_path / "jogo"), "--base", str(tmp_path / "base"), "--aplicar"])
        raise AssertionError("gravou no jogo")
    except SystemExit:
        assert (tmp_path / "jogo/override/A.cre").read_bytes() == cre("", b"n")

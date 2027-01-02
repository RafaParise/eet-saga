"""os mudados entram no lugar, o resto e atalho, data/ e pasta de verdade e o jogo nao muda"""
import jogo_virtual as j


def test_monta(tmp_path):
    jogo, v = tmp_path / "jogo", tmp_path / "v"
    for p in ("override", "data", "outra"):
        (jogo / p).mkdir(parents=True)
    (jogo / "data/a.bif").write_bytes(b"bif")
    (jogo / "override/AA.spl").write_bytes(b"velho")
    (jogo / "override/bb.itm").write_bytes(b"item")
    (jogo / "WeiDU.log").write_text("~X~ #0 #1\n")
    muda = j.monta(jogo, v, {"aa.spl": b"velho", "cc.spl": b"c"}, {"aa.spl": b"novo", "cc.spl": b"c", "dd.spl": b"d"}, 2970)
    assert set(muda) == {"aa.spl", "dd.spl"}
    o = v / "override"
    assert {p.name: p.read_bytes() for p in o.iterdir()} == {"aa.spl": b"novo", "bb.itm": b"item", "dd.spl": b"d"}
    assert (o / "bb.itm").is_symlink() and not (o / "aa.spl").is_symlink()
    assert not (v / "data").is_symlink() and (v / "data/a.bif").is_symlink() and (v / "outra").is_symlink()
    assert "#2970" in (v / "WeiDU.log").read_text() and (jogo / "override/AA.spl").read_bytes() == b"velho" and "2970" not in (jogo / "WeiDU.log").read_text()

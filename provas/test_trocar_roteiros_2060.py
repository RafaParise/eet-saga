import trocar_roteiros_2060 as t


def test_refazer_guarda_o_que_veio_depois():
    assert t.refazer(b"SC\nAB\nSC\n", b"SC\nAB\nSC\n", b"SC\nN\nSC\n") == b"SC\nN\nSC\n"
    assert t.refazer(b"SC\nX\nAB\nSC\n", b"SC\nAB\nSC\n", b"SC\nN\nSC\n") == b"SC\nX\nN\nSC\n"
    assert t.refazer(b"SC\nX\nSC\n", b"SC\nAB\nSC\n", b"SC\nN\nSC\n") is None


def test_vai_e_volta(tmp_path):
    c, over, bk = tmp_path / "_prova-x", tmp_path / "_prova-x/override", tmp_path / "_prova-x/univo_eet/backup/2060"
    over.mkdir(parents=True), bk.mkdir(parents=True), (tmp_path / "n").mkdir()
    for n in "abc":
        (over / f"{n}.bcs").write_bytes(b"SC\nvelho\nSC\n")
    (bk / "a.bcs").write_bytes(b"SC\norig a\nSC\n"), (bk / "b.bcs").write_bytes(b"SC\norig b\nSC\n")
    (bk / "UNINSTALL.2060").write_text("override/a.bcs\noverride/b.bcs\noverride/c.bcs\n")
    (tmp_path / "n/a.bcs").write_bytes(b"SC\nnovo a\nSC\n")
    assert t.montar(c, tmp_path / "n", tmp_path / "pac") == 0
    assert t.aplicar(c, tmp_path / "pac") == 0
    assert (over / "a.bcs").read_bytes() == b"SC\nnovo a\nSC\n" and (over / "b.bcs").read_bytes() == b"SC\norig b\nSC\n" and not (over / "c.bcs").exists()
    assert t.desfazer(c) == 0 and all((over / f"{n}.bcs").read_bytes() == b"SC\nvelho\nSC\n" for n in "abc")
    (over / "a.bcs").write_bytes(b"outro")
    assert t.aplicar(c, tmp_path / "pac") == 1 and (over / "a.bcs").read_bytes() == b"outro"

"""o que norte_na_copia.py troca, recusa e devolve, com um WeiDU de mentira"""
import norte_na_copia as n
import pytest

TPH = "// topo\n<<<<<<<< .../uvn-ar0702.baf\n{}\n>>>>>>>>\n<<<<<<<< .../uvn-ar5003.baf\nigual\n>>>>>>>>\nfim\n"


@pytest.fixture
def copia(tmp_path, monkeypatch):
    c = tmp_path / "_prova-x"
    (c / "override").mkdir(parents=True)
    (c / "univo_eet/lib").mkdir(parents=True)
    (c / "univo_eet/lib/itens_do_norte.tph").write_text(TPH.format("carga 1"))
    (c / "override/AR0702.bcs").write_bytes(b"SC\ncarga 1\nresto\nSC\n")
    (tmp_path / "novo.tph").write_text(TPH.format("carga 3"))
    monkeypatch.setattr(n, "compilar", lambda _c, bafs: {k: b.encode() for k, b in bafs.items()})
    return c


def test_simula_aplica_repete_e_desfaz(copia):
    alvo, args = copia / "override/AR0702.bcs", [str(copia), "--tph", str(copia.parent / "novo.tph")]
    antes = alvo.read_bytes()
    assert n.main(args) == 1 and alvo.read_bytes() == antes
    assert n.main([*args, "--aplicar"]) == 0 and alvo.read_bytes() == b"SC\ncarga 3\nresto\nSC\n"
    assert n.main(args) == 0
    assert n.main([str(copia), "--desfazer"]) == 0 and alvo.read_bytes() == antes
    assert n.main(args) == 1


def test_recusa(copia, tmp_path):
    args = [str(copia), "--tph", str(tmp_path / "novo.tph"), "--aplicar"]
    (copia / "override/AR0702.bcs").write_bytes(b"SC\noutro\nSC\n")
    assert n.main(args) == 2 and (copia / "override/AR0702.bcs").read_bytes() == b"SC\noutro\nSC\n"
    (tmp_path / "novo.tph").write_text(TPH.format("carga 3") + "item novo\n")
    assert n.main(args) == 2
    assert n.main([str(tmp_path)]) == 2


def test_miolo():
    assert n.miolo(b"SC\nCR\nCR\nSC\n") == b"CR\nCR\n"
    with pytest.raises(ValueError):
        n.miolo(b"CR\n")

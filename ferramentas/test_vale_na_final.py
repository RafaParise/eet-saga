import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vale_na_final as v  # noqa: E402


def test_ruins(monkeypatch):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        monkeypatch.setattr(v, "FINAL", d)
        (d / "WeiDU.log").write_text("x")
        os.utime(d / "WeiDU.log", (1000, 1000))
        for n, s, g, t in (("boa", "0", "A", 2000), ("velha", "0", "B", 2000), ("caiu", "1", "A", 2000), ("leitura", "0", None, 2000), ("antiga", "0", None, 500)):
            (d / f"{n}.saida").write_text(s + "\n")
            os.utime(d / f"{n}.saida", (t, t))
            if g:
                (d / f"{n}.digital").write_text(g + "\n")
        r = v.ruins(["boa", "leitura"], d, "A")
        assert r == []
        assert [x.split(":")[0] for x in v.ruins(["velha", "caiu", "antiga", "sumida"], d, "A")] == ["velha", "caiu", "antiga", "sumida"]


def test_comando_que_falha_reprova(capsys):
    assert v.main(["--e", "exit 3"]) == 1
    assert v.main(["--e", "test -n '{FINAL}'"]) == 0


def test_digital_e_a_do_provar_final(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/ui.menu").write_text("a")
    x = v.digital(tmp_path)
    assert len(x) == 64
    (tmp_path / "override/ui.menu").write_text("b")
    assert v.digital(tmp_path) != x


def test_de_fora(tmp_path):
    (tmp_path / "pclx-cong").mkdir()
    for n, s, d in (("boa", "0", v.REFERENCIA), ("outra", "0", "ffff"), ("caiu", "1", v.REFERENCIA)):
        (tmp_path / f"pclx-cong/{n}.saida").write_text(s)
        (tmp_path / f"pclx-cong/{n}.digital").write_text(d)
    (tmp_path / "eet-nucleo-cong.log").write_text("certa  fora (P229)  x\nerrada  trono (P229)  x\n")
    (tmp_path / "provas-da-telemetria/c").mkdir(parents=True)
    (tmp_path / "provas-da-telemetria/c/resultado.json").write_text('{"viagem": {"saida": 0, "jogo": "%s"}, "gat": {"saida": 1, "jogo": "%s"}}' % (v.MONTAGEM, v.MONTAGEM))
    log = v.MONTAGEM + "00"
    assert [v.de_fora(n, tmp_path, log) is None for n in ("pclx:boa", "pclx:outra", "pclx:caiu", "nuc:fora", "nuc:trono", "tel:viagem", "tel:gat")] == [True, False, False, True, False, True, False]
    assert not any(v.de_fora(n, tmp_path, "0000") is None for n in ("pclx:boa", "nuc:fora", "tel:viagem"))

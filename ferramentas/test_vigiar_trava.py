"""vigiar_trava.py: acha o jogo certo pela pasta, e so chama de trava o log mudo com o jogo vivo"""
import os

import vigiar_trava as t


def test_so_o_jogo_da_copia(tmp_path):
    a, b, proc = tmp_path / "a", tmp_path / "b", tmp_path / "proc"
    for pid, exe in ((10, a / "BaldursGateII"), (11, b / "BaldursGateII"), (12, a / "outro")):
        exe.parent.mkdir(exist_ok=True)
        exe.write_text("")
        (proc / str(pid)).mkdir(parents=True)
        os.symlink(exe, proc / str(pid) / "exe")
    (proc / "self").mkdir()
    (proc / "13").mkdir()     # processo que acabou no meio
    assert t.do_jogo(a, proc) == [10]


def test_mudo_com_o_jogo_vivo_e_trava_e_morto_nao():
    assert t.calou(100, 50, [10], 45) and not t.calou(100, 60, [10], 45) and not t.calou(100, 50, [], 45)


def test_processador_com_parentese_no_nome(tmp_path):
    (tmp_path / "7").mkdir()
    (tmp_path / "7/stat").write_text("7 (Jogo (x) y) S " + " ".join(["0"] * 10) + " 150 50 0")
    assert t.processador(7, tmp_path) == 200 / os.sysconf("SC_CLK_TCK")

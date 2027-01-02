"""por_por_cima.sh com um WeiDU de mentira: o arquivo que so outra lib chama tambem tem de chegar a copia, e o que a montagem gerou la nao se perde"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

S = Path(__file__).with_name("por_por_cima.sh")
WEIDU = '#!/bin/bash\n[ -f univo_eet/lib/roteiro.baf ] || { echo "ERROR: falta o roteiro"; exit 2; }\necho "~UNIVO_EET/UNIVO_EET.TP2~ #0 #2930 // x" >> WeiDU.log\necho SUCCESSFULLY INSTALLED\n'


@pytest.fixture
def casa():
    t = Path(tempfile.mkdtemp(dir=Path.home() / ".cache"))  # a copia instantanea pede btrfs, que o /tmp nao e
    yield t
    shutil.rmtree(t)


def test_leva_o_arquivo_que_so_a_lib_chama(casa):
    m, c = casa / "p/mods/univo_eet", casa / "Jogos/_prova-x"
    for d in (casa / "p/ferramentas", m / "lib", m / "tra/pt_br", c / "univo_eet/lib", c / "univo_eet/tra/pt_br", c / "override", casa / ".cache/eet-audit"):
        d.mkdir(parents=True)
    shutil.copy(S, casa / "p/ferramentas")
    (casa / "p/ferramentas/instalar_na_prova.sh").write_text("")
    (casa / "p/ferramentas/foto_jogo.py").write_text("MENU = ''\n")
    (m / "univo_eet.tp2").write_text("BEGIN @1 DESIGNATED 2930 LABEL ~x~\nINCLUDE ~univo_eet/lib/a.tph~\n")
    (m / "tra/pt_br/setup.tra").write_text("")
    for n, x in (("a.tph", "novo"), ("roteiro.baf", "r"), ("gerado.json", "do git")):
        (m / "lib" / n).write_text(x)
    (c / "univo_eet/lib/a.tph").write_text("velho")
    (c / "univo_eet/lib/gerado.json").write_text("da montagem")
    (c / "WeiDU.log").write_text("")
    (c / "weidu").write_text(WEIDU)
    (c / "weidu").chmod(0o755)
    r = subprocess.run(["bash", str(casa / "p/ferramentas/por_por_cima.sh"), str(c), "2930"], env=dict(os.environ, HOME=str(casa), Q=str(casa / "q")), capture_output=True, text=True, timeout=60)
    assert "COMPONENTES 0 antes, 1 agora" in r.stdout, r.stdout + r.stderr
    assert (c / "univo_eet/lib/a.tph").read_text() == "novo" and (c / "univo_eet/lib/gerado.json").read_text() == "da montagem"
    assert (casa / "Jogos/_prova-x-antes").is_dir()

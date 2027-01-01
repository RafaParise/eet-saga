"""provar_final.sh pesadas: a conta da equipe com itens so vale para o jogo em que rodou (EET, 01/01/2027: a bateria nao pode sair 0 sem ela, nem com ela de antes da ultima instalacao)."""
import os
import shutil
import subprocess
from pathlib import Path

import pytest

AQUI = Path(__file__).parent
CONTA = '''import os, sys
from pathlib import Path
a = sys.argv[1:]
if "--juntar" in a:
    sys.exit(0 if all(Path(x).is_file() for x in a[a.index("--juntar") + 1:]) else 2)
m = a[a.index("--momentos") + 1]
if os.environ.get("INSTALA") == m:
    (Path(a[0]) / "override/novo.itm").write_text("x")
if os.environ.get("CAI") == m:
    sys.exit(3)
Path(a[a.index("--guardar") + 1]).write_text(m)
'''


@pytest.fixture
def roda(tmp_path):
    f, jogo, q = tmp_path / "raiz/ferramentas", tmp_path / "jogo", tmp_path / "q"
    f.mkdir(parents=True)
    (jogo / "override").mkdir(parents=True)
    (jogo / "override/ui.menu").write_text("a")
    (jogo / "WeiDU.log").write_text("~UNIVO_EET/UNIVO_EET.TP2~ #0 #2610 // itens\n")
    shutil.copy(AQUI / "provar_final.sh", f)
    (f / "equipe_de_itens.py").write_text(CONTA)
    (f / "cobertura_componentes.py").write_text("")

    def r(*args, **mais):
        x = subprocess.run(["bash", str(f / "provar_final.sh"), *args], capture_output=True, text=True, timeout=60,
                           env={**os.environ, "HOME": str(tmp_path), "JOGO": str(jogo), "Q": str(q), **mais})
        return x.returncode, x.stdout
    r.jogo = jogo
    return r


def test_sem_rodar_reprova(roda):
    s, t = roda("pesadas", "falta")
    assert s == 1 and t.count("SEM RESULTADO") == 6
    assert roda("resumo")[0] == 1


def test_rodada_vale_ate_a_proxima_instalacao(roda):
    assert roda("pesadas")[0] == 0
    assert roda("pesadas", "falta") == (0, "")
    assert roda("resumo")[0] == 0
    (roda.jogo / "override/espada.itm").write_text("nova")
    s, t = roda("pesadas", "falta")
    assert s == 1 and t.count("antes da ultima instalacao") == 6
    assert roda("resumo")[0] == 1


def test_refazer_um_momento_nao_salva_os_outros(roda):
    assert roda("pesadas")[0] == 0
    (roda.jogo / "override/espada.itm").write_text("nova")
    s, t = roda("pesadas", "7")
    assert s == 1 and t.count("antes da ultima instalacao") == 5 and "momento 7 " not in t


def test_instalacao_no_meio_da_conta_reprova(roda):
    assert roda("pesadas", INSTALA="12")[0] == 1


def test_momento_que_caiu_reprova_e_se_refaz_sozinho(roda):
    s, t = roda("pesadas", CAI="16")
    assert s == 1 and "SEM RESULTADO no momento 16 (saida 3" in t
    assert roda("pesadas", "16")[0] == 0
    assert roda("resumo")[0] == 0


def test_jogo_sem_o_componente_nao_cobra(roda):
    (roda.jogo / "WeiDU.log").write_text("")
    assert roda("pesadas", "falta") == (0, "")


def test_a_bateria_inteira_cobra_a_pesada():
    t = (AQUI / "testar_tudo.sh").read_text(encoding="utf-8")
    assert "pesadas falta > /dev/null && { echo \"nada mudou" in t
    assert "pesadas falta > /dev/null || passo pesadas " in t

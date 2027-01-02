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
                           env={**os.environ, "LC_ALL": "C.UTF-8", "HOME": str(tmp_path), "JOGO": str(jogo), "Q": str(q), **mais})
        return x.returncode, x.stdout
    r.jogo, r.q = jogo, q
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


ITENS = "~UNIVO_EET/UNIVO_EET.TP2~ #0 #2610 // itens\n"
MAIS = "~UNIVO_EET/UNIVO_EET.TP2~ #0 #2930 // armas\n"
LUTH = "~UNIVO_VIDENTE/UNIVO_VIDENTE.TP2~ #0 #0 // vidente\n"


@pytest.fixture
def com_luth(roda, tmp_path):
    """a versao final tem o mod do Luth; a gemea e ela sem ele. A conta de mentira recusa a copia com ele, como a de verdade"""
    f = tmp_path / "raiz/ferramentas/equipe_de_itens.py"
    f.write_text(CONTA.replace("m = a[", 'if b"VIDENTE" in (Path(a[0]) / "WeiDU.log").read_bytes():\n    sys.exit("SEM PROVA: tem o Luth")\nm = a[', 1))
    gemea = tmp_path / "a gemea"
    shutil.copytree(roda.jogo, gemea)
    (gemea / "WeiDU.log").write_text("// Log\n" + ITENS + MAIS)
    (roda.jogo / "WeiDU.log").write_text(ITENS + MAIS + LUTH)
    roda.gemea = gemea
    return roda


def test_jogo_com_o_luth_sem_gemea_reprova_e_diz_o_que_fazer(com_luth):
    for modo in (("pesadas", "falta"), ("pesadas",), ("resumo",)):
        s, t = com_luth(*modo)
        assert s == 1 and "pesadas gemea PASTA" in t


def test_a_conta_da_gemea_vale_e_a_saida_diz_de_onde_veio(com_luth):
    g = str(com_luth.gemea)
    assert com_luth("pesadas", "gemea", g)[0] == 1  # dita a gemea, falta medir
    assert com_luth("pesadas")[0] == 0
    s, t = com_luth("pesadas", "falta")
    assert s == 0 and f"vem da gemea {g}" in t and "nao mede as armas do Luth" in t
    s, t = com_luth("resumo")
    assert s == 0 and f"vem da gemea {g}" in t


def test_resultado_ja_medido_na_gemea_se_aproveita(com_luth, tmp_path):
    g, de = str(com_luth.gemea), tmp_path / "medidos"
    assert com_luth("pesadas", JOGO=g, Q=str(de))[0] == 0
    assert com_luth("pesadas", "gemea", g, str(de))[0] == 0
    assert com_luth("pesadas", "falta")[0] == 0
    assert com_luth("pesadas", "gemea", g, str(tmp_path / "nada"))[0] == 2


@pytest.mark.parametrize("log", [ITENS, ITENS + MAIS + "~OUTRO/OUTRO.TP2~ #0 #1 // a mais\n", MAIS + ITENS, ITENS + MAIS + LUTH, ""],
                         ids=["a menos", "a mais", "fora de ordem", "com o Luth", "vazio"])
def test_gemea_que_nao_e_o_mesmo_jogo_reprova(com_luth, log):
    g = str(com_luth.gemea)
    com_luth("pesadas", "gemea", g)
    assert com_luth("pesadas")[0] == 0
    (com_luth.gemea / "WeiDU.log").write_text(log)
    assert com_luth("pesadas", "falta")[0] == 1 and com_luth("resumo")[0] == 1
    assert com_luth("pesadas", "gemea", g)[0] == 1


def test_diferenca_numa_linha_com_acento_reprova(com_luth):
    """o WeiDU.log de verdade tem acento em latin-1: sem -a o grep omite essas linhas, e a diferenca nelas passava"""
    a_mais = "~X/X.TP2~ #0 #1 // poção\n".encode("latin-1")
    (com_luth.jogo / "WeiDU.log").write_bytes(a_mais + (ITENS + MAIS + LUTH).encode())
    (com_luth.gemea / "WeiDU.log").write_bytes(a_mais + (ITENS + MAIS).encode())
    com_luth("pesadas", "gemea", str(com_luth.gemea))
    assert com_luth("pesadas")[0] == 0
    (com_luth.gemea / "WeiDU.log").write_text(ITENS + MAIS)
    s, t = com_luth("pesadas", "falta")
    assert s == 1 and "componentes diferentes" in t


def test_gemea_que_mudou_ou_sumiu_depois_da_conta_reprova(com_luth):
    com_luth("pesadas", "gemea", str(com_luth.gemea))
    assert com_luth("pesadas")[0] == 0
    (com_luth.gemea / "override/espada.itm").write_text("nova")
    s, t = com_luth("pesadas", "falta")
    assert s == 1 and t.count("antes da ultima instalacao") == 6
    shutil.rmtree(com_luth.gemea)
    s, t = com_luth("pesadas", "falta")
    assert s == 1 and "nao existe mais" in t


def test_jogo_sem_o_luth_ignora_gemea(roda, tmp_path):
    assert roda("pesadas", "gemea", str(tmp_path))[0] == 2
    (roda.q / "equipe-de-itens.gemea").write_text("/nao/existe")
    assert roda("pesadas")[0] == 0 and roda("pesadas", "falta") == (0, "")


def test_a_bateria_inteira_cobra_a_pesada():
    t = (AQUI / "testar_tudo.sh").read_text(encoding="utf-8")
    assert "pesadas falta > /dev/null && { echo \"nada mudou" in t
    assert "pesadas falta > /dev/null || passo pesadas " in t

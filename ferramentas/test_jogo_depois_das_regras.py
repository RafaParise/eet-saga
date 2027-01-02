"""jogo_depois_das_regras.sh: so joga depois do FIM regras, e so na copia identica (provar_final.sh de mentira)"""
import os
import subprocess
import time
from pathlib import Path

F = Path(__file__).resolve().parent
S = F / "jogo_depois_das_regras.sh"


def cena(t, reprova=0):
    for n in ("_prova-a", "_prova-b"):
        (t / n).mkdir(parents=True)
        (t / n / "x").write_text("igual")
    (t / "p.sh").write_text(f'case $1 in digital) cat "$2/x";; jogo) [ "$2" = lista ] && echo mapa || {{ echo "$JOGO $COPIA" > "$Q/../jogou"; echo {reprova} > "$Q/mapa.saida"; exit {reprova}; }};; esac\n')
    return [str(S), str(t / "_prova-a"), str(t / "_prova-b"), str(t / "espera"), str(t / "q")], dict(os.environ, PROVAR=str(t / "p.sh"), PAUSA="0.1")


def test_espera_e_joga_passe_ou_nao_a_bateria(tmp_path):
    c, amb = cena(tmp_path)
    p = subprocess.Popen(["bash", *c], env=amb, stdout=subprocess.PIPE, text=True)
    time.sleep(0.6)
    assert p.poll() is None and not (tmp_path / "jogou").exists()
    (tmp_path / "espera").write_text("02:10:00 FIM regras saida 1\n")
    assert p.wait(10) == 0 and (tmp_path / "jogou").read_text().split() == c[1:3] and "FIM jogo saida 0" in p.stdout.read()


def test_reprovada_aparece_e_copia_diferente_nao_joga(tmp_path):
    c, amb = cena(tmp_path, reprova=1)
    (tmp_path / "espera").write_text("FIM regras saida 0\n")
    r = subprocess.run(["bash", *c], env=amb, capture_output=True, text=True, timeout=20)
    assert r.returncode == 1 and "reprovadas: mapa" in r.stdout
    (tmp_path / "jogou").unlink()
    (tmp_path / "_prova-b/x").write_text("outro")
    assert subprocess.run(["bash", *c], env=amb, capture_output=True, timeout=20).returncode == 4 and not (tmp_path / "jogou").exists()
    assert subprocess.run(["bash", str(S), c[1], c[1], c[3], c[4]], capture_output=True, timeout=20).returncode == 2


def test_o_modo_digital_existe(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/ui.menu").write_text("m")
    r = [subprocess.run(["bash", str(F / "provar_final.sh"), "digital", str(tmp_path)], capture_output=True, text=True, timeout=30, env=dict(os.environ, Q=str(tmp_path.parent / "q"))) for _ in "ab"]
    assert r[0].returncode == 0 and len(r[0].stdout.strip()) == 64 and r[0].stdout == r[1].stdout

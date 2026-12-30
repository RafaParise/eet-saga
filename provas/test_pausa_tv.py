"""pausa_tv.sh: segura entre dois lotes com a TV ligada e solta quando ela desliga (processo de mentira, pasta de rede de mentira)."""
import os, signal, subprocess, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def estado(pid):
    return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]


def espera(cond, s=12):
    fim = time.time() + s
    while time.time() < fim:
        if cond():
            return True
        time.sleep(0.05)
    return False


def test_segura_entre_lotes_e_solta(tmp_path):
    rede = tmp_path / "net"; rede.mkdir(); tv = rede / "p2p-wlp0"; tv.mkdir()
    nome = f"prova_falsa_{os.getpid()}.py"
    (tmp_path / nome).write_text("import subprocess, time\nsubprocess.run(['sleep', '1.5'])\ntime.sleep(60)\n")
    p = subprocess.Popen(["python3", "-u", nome], cwd=tmp_path)
    amb = dict(os.environ, REDE=str(rede), NOME=nome, PASSO="0.3")
    g = None
    try:
        time.sleep(0.4)
        g = subprocess.Popen(["bash", str(AQUI / "pausa_tv.sh")], env=amb, stdout=subprocess.PIPE, text=True)
        time.sleep(0.5)
        assert estado(p.pid) != "T"  # partida no ar: nao congela
        assert espera(lambda: estado(p.pid) == "T")
        tv.rmdir()
        assert espera(lambda: estado(p.pid) != "T")
        tv.mkdir()
        assert espera(lambda: estado(p.pid) == "T")
        g.send_signal(signal.SIGTERM)  # morto no meio: solta
        assert espera(lambda: estado(p.pid) != "T")
    finally:
        p.kill(); p.wait()
        if g:
            g.kill(); g.wait()

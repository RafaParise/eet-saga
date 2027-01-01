import signal
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def test_segundo_sinal_nao_corta_a_limpeza(tmp_path):
    f = tmp_path / "limpou"
    p = subprocess.Popen([sys.executable, "-c", f"""
import signal, sys, time
sys.path.insert(0, {str(AQUI)!r})
from uma_saida import uma_saida
signal.signal(signal.SIGTERM, uma_saida)
try:
    print('pronto', flush=True); time.sleep(20)
finally:
    print('finally', flush=True); time.sleep(0.5); open({str(f)!r}, 'w').close()
"""], stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline() == "pronto\n"
    p.send_signal(signal.SIGTERM)
    assert p.stdout.readline() == "finally\n"
    p.send_signal(signal.SIGTERM)
    time.sleep(0.1)
    assert p.wait(10) == 143 and f.exists()


def test_nenhuma_prova_usa_a_saida_que_se_deixa_cortar():
    ruim = "signal.signal(signal.SIGTERM, lambda *_: " + "sys.exit(143))"
    assert [x.name for x in AQUI.glob("*.py") if not x.name.startswith("test_") and ruim in x.read_text("utf-8")] == []

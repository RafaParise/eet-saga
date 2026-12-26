#!/usr/bin/env python3
"""vigiar_trava.py - o jogo congelou sem cair? Tira a pilha enquanto ele ainda esta congelado, que depois de morto nao ha o que ler (P180, 26/12: 6 min mudo, sem queda registrada)

  python3 vigiar_trava.py COPIA LOG SAIDA [--mudo 45] [--minutos 30]

Fica olhando o LOG da partida; se ele passa --mudo segundos sem crescer com o jogo da COPIA vivo, grava em SAIDA duas pilhas com 5 s entre elas e o processador gasto nesse meio tempo:
gastando = laco sem fim; parado = esperando alguma coisa. So le o processo, nao o mata. Saida 0 = tirou a pilha; 1 = a partida acabou (ou o prazo) sem calar.
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path


def do_jogo(copia, proc=Path("/proc")):
    """[pid] do BaldursGateII que roda de dentro da COPIA"""
    out = []
    for d in proc.iterdir():
        if d.name.isdigit():
            try:
                exe = os.readlink(d / "exe")
            except OSError:
                continue
            if os.path.basename(exe).startswith("BaldursGateII") and Path(exe).parent.resolve() == copia.resolve():
                out.append(int(d.name))
    return sorted(out)


def processador(pid, proc=Path("/proc")):
    """segundos de processador ja gastos"""
    z = (proc / str(pid) / "stat").read_text().rsplit(")", 1)[1].split()
    return (int(z[11]) + int(z[12])) / os.sysconf("SC_CLK_TCK")


def calou(agora, mudou, vivo, mudo):
    return bool(vivo) and agora - mudou >= mudo


def pilha(pid):
    return subprocess.run(["gdb", "-p", str(pid), "-batch", "-nx", "-ex", "thread apply all bt 40"], capture_output=True, text=True, timeout=120).stdout


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("log", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument("--mudo", type=int, default=45)
    ap.add_argument("--minutos", type=int, default=30)
    o = ap.parse_args(argv)
    fim, comecou = time.time() + 60 * o.minutos, time.time()
    while time.time() < fim:
        time.sleep(3)
        if not o.log.exists() or o.log.stat().st_mtime < comecou:  # o log da rodada passada
            continue
        pids = do_jogo(o.copia)
        if calou(time.time(), o.log.stat().st_mtime, pids, o.mudo):
            pid, a = pids[0], processador(pids[0])
            um = pilha(pid)
            t, b = time.time(), processador(pid)
            time.sleep(5)
            gasto = (processador(pid) - b) / (time.time() - t)
            o.saida.write_text(f"mudo desde {time.strftime('%H:%M:%S', time.localtime(o.log.stat().st_mtime))}; pid {pid}; processador {gasto:.0%} de um nucleo ({a:.0f} s no total)\n"
                               f"\n=== pilha 1\n{um}\n=== pilha 2\n{pilha(pid)}", encoding="utf-8")
            print("congelou: pilha em", o.saida)
            return 0
    print("nao calou")
    return 1


if __name__ == "__main__":
    sys.exit(main())

"""folga.py - uma partida por vez, com folga entre elas, para a fila das outras sessoes tambem andar (pedido da telemetria, 25/12, 19h59)."""
import subprocess
import time

SEGUNDOS, TETO = 15, 3


def abertas():
    return int(subprocess.run(["pgrep", "-xc", "BaldursGateII"], capture_output=True, text=True).stdout or 0)


def rodar(p, copia, destino, casos, passos, base, espera=time.sleep, conta=abertas, **mais):
    """o rodar() da prova_rapida, caso a caso: antes de cada um, 15 s parado e uma vaga livre na maquina. mais: ganchos, extra, ini e prazo, como la"""
    saidas = {}
    for nome in casos:
        espera(SEGUNDOS)
        while conta() >= TETO:
            espera(3)
        saidas |= p.rodar(copia, destino, {nome: casos[nome]}, {nome: passos[nome]}, base=base, juntos=1, **mais)
    return saidas

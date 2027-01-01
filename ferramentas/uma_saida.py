"""uma_saida.py - encerrar uma vez so: signal.signal(signal.SIGTERM, uma_saida)

O systemd manda um SIGTERM a todos e, quando o processo principal morre, manda OUTRO: o sys.exit repetido corta o finally no meio e a copia fica com o gancho (01/01/2027)."""
import signal
import sys


def uma_saida(*_):
    """o 1o SIGTERM encerra pelo finally; os outros nao o interrompem. Funcao vazia, e nao SIG_IGN, porque o SIG_IGN passaria para o jogo aberto depois"""
    signal.signal(signal.SIGTERM, lambda *_: None)
    sys.exit(143)

#!/usr/bin/env python3
"""foto_da_partida.py - fotografa as provas de jogo que estão correndo AGORA, sem tocar na tela do Rafael e sem parar a partida.

Cada prova corre num gamescope escondido (uma tela que só existe na memória). A foto sai de dentro dele, pelo gamescopectl.
Uso: python3 entregas-eet/foto_da_partida.py [parte do nome da cópia]     (sem nome: todas)
Fotos em ~/.cache/fotos-da-partida (ficam no PC: são imagens do jogo). Partida na tela de verdade do Rafael não é fotografada.
Saída 0 = ao menos uma foto; 1 = alguma falhou; 2 = nenhuma partida.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

JOGO = "BaldursGateII"
DESTINO = Path.home() / ".cache/fotos-da-partida"
PRECISA = ("GAMESCOPE_WAYLAND_DISPLAY", "DISPLAY", "XDG_RUNTIME_DIR")


def partidas(proc=Path("/proc")):
    """[(pid, cópia, ambiente)] de cada jogo que corre dentro de um gamescope"""
    out = []
    for d in sorted((x for x in proc.iterdir() if x.name.isdigit()), key=lambda x: int(x.name)):
        try:
            if (d / "comm").read_text().strip() != JOGO:
                continue
            tudo = dict(x.split("=", 1) for x in (d / "environ").read_bytes().decode(errors="replace").split("\0") if "=" in x)
            copia = Path(os.readlink(d / "cwd")).name
        except OSError:  # acabou no meio da leitura, ou é de outro usuário
            continue
        if tudo.get(PRECISA[0]):
            out.append((int(d.name), copia, {k: tudo[k] for k in PRECISA if k in tudo}))
    return out


def fotografar(pid, copia, ambiente, destino, chama=subprocess.run, espera=5):
    """o caminho da foto, ou None. O gamescopectl volta antes de o arquivo estar inteiro: espera o fim do PNG"""
    destino.mkdir(parents=True, exist_ok=True)
    foto = destino / f"{copia}-{pid}.png"
    foto.unlink(missing_ok=True)
    try:
        chama(["gamescopectl", "screenshot", str(foto)], env={**os.environ, **ambiente}, timeout=8, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None
    fim = time.monotonic() + espera
    while True:
        if foto.is_file() and b"IEND" in foto.read_bytes()[-16:]:
            return foto
        if time.monotonic() >= fim:
            return None
        time.sleep(0.1)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0].startswith("-"):
        print(__doc__)
        return 0
    quais = [x for x in partidas() if not argv or argv[0] in x[1]]
    if not quais:
        print("nenhuma partida escondida no ar")
        return 2
    fotos = [(x, fotografar(*x, DESTINO)) for x in quais]
    for (pid, copia, _), f in fotos:
        print(f"{copia} (pid {pid}): {f or 'a foto não saiu'}")
    return 0 if all(f for _, f in fotos) else 1


if __name__ == "__main__":
    sys.exit(main())

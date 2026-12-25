#!/usr/bin/env python3
"""provar_opcoes_sem_mundo.py - P165: a queda da semente 11 reduzida a cinco cliques de gente, sem gancho nenhum no jogo. Numa CÓPIA; 1 partida por vez, ~1 min por caso.

criacao: menu, "Um jogador", "Novo jogo", "Cancelar" na criação, "Opções", e espera. controle: o mesmo sem passar pela criação. jogou: antes de tudo abre um save e volta ao menu por clique (só este usa o gancho da prova_rapida para abrir o save, e o desliga em seguida).
Uso: python3 provar_opcoes_sem_mundo.py COPIA DESTINO [--casos criacao,controle,jogou]
Saída 0 = o jogo continua de pé em todos; 1 = caiu ou não chegou às Opções; 2 = sem vaga."""
import argparse
import subprocess
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas")]
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402

import estresse  # noqa: E402

OPCOES = "clique:390,471 espera:3 foto:opcoes espera:12 foto:fim"
JOGOU = f"clique:390,315 espera:4 clique:390,315 espera:4 clique:390,315 espera:4 foto:criacao clique:CHARGEN/CANCEL_BUTTON espera:4 foto:voltou {OPCOES}"
CASOS = {
    "criacao": f"{f.MENU} clique:390,315 espera:4 clique:390,315 espera:4 clique:390,315 espera:4 foto:criacao clique:CHARGEN/CANCEL_BUTTON espera:4 foto:voltou {OPCOES}",
    "controle": f"{f.MENU} clique:390,315 espera:4 foto:voltou {OPCOES}",
}


def quedas(desde):
    r = subprocess.run(["coredumpctl", "list", "--no-pager", "--no-legend", "--since", f"@{int(desde)}"], capture_output=True, text=True).stdout
    return [x for x in r.splitlines() if "BaldursGateII" in x]


def iguais(a, b):
    """a mesma tela? (em 25/12 o "Novo jogo" não abriu, a foto era o menu e o caso passou sem provar nada)"""
    from PIL import Image, ImageChops
    x = ImageChops.difference(*(Image.open(q).convert("L").resize((320, 180)) for q in (a, b)))
    return sum(v > 24 for v in x.tobytes()) < 0.05 * 320 * 180


def julga(n, destino, desde, copia, chegou):
    """0 = de pé, com as telas certas; 1 = caiu, não chegou ao fim ou a criação não abriu"""
    caiu = [x for x in quedas(desde) if copia.name in x]
    fotos = [destino / n / f"{x}.png" for x in ("criacao", "voltou")]
    if caiu or not chegou:
        print(f"{n}: {'CAIU' if caiu else 'não chegou ao fim'}")
        return 1
    if n != "controle" and iguais(*fotos):
        print(f"{n}: a tela de criação não abriu; o caso não vale")
        return 1
    print(f"{n}: de pé")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="criacao,controle,jogou")
    a = ap.parse_args(argv)
    copia, ruim = a.copia.resolve(), 0
    if not copia.name.startswith("_prova"):
        ap.error("só em cópia _prova-*")
    casos = a.casos.split(",")
    if "jogou" in casos:
        casos.remove("jogou")
        if int(subprocess.run(["pgrep", "-xc", "BaldursGateII"], capture_output=True, text=True).stdout or 0) >= 3:
            print("3 partidas abertas na máquina: esperar")
            return 2
        t = time.time()
        p.rodar(copia, a.destino, {"jogou": [(1500, "uvLog('comeca') uvEntra = function() return '' end")]}, {"jogou": f"{estresse.SAIR} {JOGOU}"}, base=estresse.BASE, juntos=1)
        time.sleep(3)
        ruim |= julga("jogou", a.destino, t, copia, (a.destino / "jogou/fim.png").is_file())
    with p.tranca(copia):
        for n in casos:
            if int(subprocess.run(["pgrep", "-xc", "BaldursGateII"], capture_output=True, text=True).stdout or 0) >= 3:
                print("3 partidas abertas na máquina: esperar")
                return 2
            t = time.time()
            r = subprocess.run([sys.executable, f.__file__, str(copia), str(a.destino / n), *CASOS[n].split()], capture_output=True, text=True, timeout=300)
            time.sleep(3)
            ruim |= julga(n, a.destino, t, copia, r.returncode == 0)
    return ruim


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""provar_monte.py - P173, numa COPIA com os componentes 730 e 1240: o monte de armas do comeco dos dois Black Pits ABRE no jogo, com foto.

Uma partida por lugar: a equipe vai a area, encosta no monte (posicao lida da ficha da area) e o clique no meio da tela o abre. A prova le do motor se a tela de saque
abriu; o que ha dentro e com o conferir_arsenal.py. As fotos tem de ser olhadas.
A taverna da primeira luta do Black Pits 2 (oh8000) fica so com o conferir_arsenal.py: a cena de abertura para o relogio da prova, e a historia derruba a equipe ali (28/12).
Uso: python3 ferramentas/provar_monte.py COPIA DESTINO [--casos oh9310,oh8100]     (~1 min cada)
Saida 0 = a tela do monte abriu em todos; 1 = nao abriu em algum; 2 = a partida nao acabou.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = p.r.eval_
LUGARES = ("oh9310", "oh8100")
ABERTO = "uvLog('saque ' .. tostring(Infinity_IsMenuOnStack('WORLD_CONTAINER')))"


def monte(l, area):
    """(x, y) do monte de mais itens da area"""
    d = l.ler(area, "are")
    o, n = struct.unpack_from("<I", d, 0x70)[0], struct.unpack_from("<H", d, 0x74)[0]
    return max((struct.unpack_from("<I", d, z + 68)[0], struct.unpack_from("<HH", d, z + 32)) for z in range(o, o + 192 * n, 192))[1]


def fases(area, x, y):
    cena = E("EndCutSceneMode()")
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (9000, f"game:SelectAll() uvC:MoveToArea('{area.upper()}')"), (3000, cena), (1500, E(f"ActionOverride(Player1,JumpToPoint([{x - 40}.{y + 30}]))")),
            (1500, cena + " " + E(f"MoveViewPoint([{x}.{y}],INSTANT)")), (12000, "uvLog('pronto')"), (500, ABERTO), (500, "uvLog('fim')")]


PASSOS = f"log:UVREF.pronto foto:antes clique:640,360 espera:5 foto:monte {p.FIM}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(LUGARES))
    a = ap.parse_args(argv)
    l, casos = Leitor(a.copia), a.casos.split(",")
    r = p.rodar(a.copia, a.destino, {c: fases(c, *monte(l, c)) for c in casos}, dict.fromkeys(casos, PASSOS), juntos=1)
    ruim = 0
    for c in casos:
        s = [x for x in r.get(c, []) if "saque " in x]
        print(f"{c}: {s[-1] if s else 'SEM PROVA'}", *(x for x in r.get(c, []) if x.startswith(("ERRO", "nao"))), sep="\n   ")
        ruim = max(ruim, 2 if not s else 0 if s[-1].split()[-1] in ("true", "1") else 1)
    return ruim


if __name__ == "__main__":
    sys.exit(main())

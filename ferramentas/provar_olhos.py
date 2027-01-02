#!/usr/bin/env python3
"""provar_olhos.py - P369, em partida: cria os seis clicando e fotografa a mochila de cada um e a equipe no mapa, de noite e de dia, duas vezes ao mesmo tempo: com a olhos.so e sem ela.
P415: depois o Sarevok e a Caelar entram, um de cada vez, no sexto lugar da equipe (mochila), e no fim aparecem os outros do mundo, para a foto no mapa.

Uso: python3 ferramentas/provar_olhos.py COPIA DESTINO [--so-contar]     ~4 min, duas partidas (cada uma pede a sua vaga)
A tela suaviza a figura, e a cor exata nao chega a foto: vale a diferenca entre as duas. Saida 0 = no rosto de cada um dos oito os pontos dos olhos foram para a cor da biografia, e nada mais mudou
"""
import argparse
import contextlib
import itertools
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import olhos  # noqa: E402
import olhos_dos_seis as o  # noqa: E402
import provar_biografia_na_tela as t  # noqa: E402

BARRA = [(792 + 58 * k, 553) for k in range(6)]  # os retratos, em 1280x720
ROSTO = (590, 110, 710, 260)
E = "C:Eval('{}')".format
# copias mudas (sem roteiro, sem conversa, com nome proprio) das fichas do mundo, postas no jogo so durante a prova: o Sarevok de verdade puxa a conversa dele ao nascer e trava a cena (02/01/2027)
MUDOS = {f"uvolh{k:02}": c for k, c in enumerate(["sarevok", "bdcaelar", *(x[4][0] for x in o.OUTROS.values())])}
NASCE = lambda q: " ".join(map(E, ("ActionOverride(Player6,LeaveParty())", f'ActionOverride(Player3,CreateCreatureObjectOffset("{q}",Player3,[0.45]))')))  # noqa: E731
# noutro comando, segundos depois: ordem dada a quem ainda nao nasceu se perde (02/01/2027, 13h05: a vaga abriu e ninguem entrou)
ENTRA = lambda q: E(f'ActionOverride("{q}",JoinParty())')  # noqa: E731
# um de cada linha de OUTROS, em tres fileiras. Num laco (o Lua do jogo e o 5.2): o console corta o comando perto dos 500 caracteres
CENA = (f"for i=0,{len(o.OUTROS) - 1} do C:Eval('ActionOverride(Player3,CreateCreatureObjectOffset(\"'..string.format('uvolh%02d',i+2)..'\",Player3,['..(i%4*55-60)..'.'..(math.floor(i/4)*50+50)..']))') end")
NOITE = E("DayNight(0)") + " " + E("MoveViewObject(Player3,INSTANT)")
USOS = [NOITE, E("DayNight(12)"), NASCE("uvolh00"), ENTRA("uvolh00"), NASCE("uvolh01"), ENTRA("uvolh01"), CENA, NOITE]
# na ordem inversa do uso, o comando da vez esta sempre na mesma linha do historico, que so tem 10 (02/01/2027: o setimo caia fora, e a Caelar nao entrou)
CONSOLE = USOS[::-1]
assert all(len(c) < 450 for c in CONSOLE)
PESSOAS = [*o.SEIS.values(), o.TODOS["SAREVOK"], o.TODOS["CAELAR"]]  # na ordem das fotos rosto1 a rosto8


def passos():
    p = t.passos("bg1")
    p = p[:p.index("foto:jogo")]
    usa = (f"console:{k}" for k in range(len(USOS), 0, -1))
    p += f"{next(usa)} espera:1.5 tecla:Escape espera:2.5 foto:noite {next(usa)} espera:1.5 tecla:Escape espera:2.5 foto:dia tecla:i espera:2".split()
    for k, (x, y) in enumerate(BARRA, 1):
        p += [f"clique:{x},{y}", "espera:0.8", f"foto:rosto{k}"]
    p += ["tecla:i", "espera:2"]
    for k in (7, 8):
        # quem foi criado na tela se despede ao sair, e a conversa tapa a mochila: a resposta 2 e o adeus (02/01/2027; calar o dplayer2 nao a evita). Sem conversa, a tecla so escolhe o segundo da equipe
        p += f"{next(usa)} espera:4 tecla:Escape espera:2 tecla:2 espera:2 tecla:2 espera:2 {next(usa)} espera:2 tecla:Escape espera:3 foto:entrou{k} tecla:i espera:2 clique:{BARRA[5][0]},{BARRA[5][1]} espera:0.8 foto:rosto{k} tecla:i espera:2".split()
    p += f"{next(usa)} espera:1.5 tecla:Escape espera:1 tecla:space espera:1 foto:mundo-dia {next(usa)} espera:1.5 tecla:Escape espera:2 foto:mundo-noite".split()
    return p


def muda(b, nome):
    """a ficha sem roteiro nem conversa, com o nome de roteiro dado"""
    b = bytearray(b)
    for onde in (0x248, 0x250, 0x258, 0x260, 0x268, 0x2CC):
        b[onde:onde + 8] = bytes(8)
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    return bytes(b)


@contextlib.contextmanager
def postos(arquivos):
    """poe os arquivos e, no fim, devolve os que ja existiam com o conteudo e a DATA de antes (a data conta na impressao digital da copia)"""
    antes = {x: lembra(x) for x in arquivos}
    try:
        for x, b in arquivos.items():
            x.write_bytes(b)
        yield
    finally:
        for x in arquivos:
            devolve(x, antes[x])


def acesos(com, sem, cor):
    """(pontos que foram para a cor dos olhos, outros que mudaram) no rosto"""
    a, b = (np.asarray(Image.open(x).convert("RGB").crop(ROSTO)).astype(int) for x in (com, sem))
    longe = lambda m: np.abs(m - np.array(cor)).sum(-1)  # noqa: E731
    mudou = np.abs(a - b).sum(-1) > 24
    foi = mudou & (longe(a) < longe(b))
    return int(foi.sum()), int((mudou & ~foi).sum())


def igual(a, b, corte=None):
    """quase a mesma tela (ou o mesmo corte dela): menos de 2% dos pontos mudaram"""
    x, y = (np.asarray(Image.open(f).convert("RGB").crop(corte)).astype(int) for f in (a, b))
    return (np.abs(x - y).sum(-1) > 24).mean() < 0.02


def contar(destino):
    ruim = 0
    for lado in ("com", "sem"):  # clique perdido na criacao: a equipe sai com cinco, e o sexto retrato repete o quinto
        # quase igual, e nao igual: um ponto de diferenca fez a Elowen passar por Caelar (02/01/2027, 13h27). Medido: a mesma pessoa 0,000; duas pessoas, 0,189 ou mais
        for a, b in itertools.combinations(range(1, len(PESSOAS) + 1), 2):
            if igual(destino / lado / f"rosto{a}.png", destino / lado / f"rosto{b}.png", ROSTO):
                print(f"SEM PROVA: em {lado}/ a foto de {PESSOAS[b - 1][0]} mostra a mesma pessoa que a de {PESSOAS[a - 1][0]}; falta gente na equipe")
                return 2
        for k in (7, 8):
            if igual(destino / lado / f"entrou{k}.png", destino / lado / f"rosto{k}.png"):
                print(f"SEM PROVA: em {lado}/ a mochila nao abriu para {PESSOAS[k - 1][0]} (conversa aberta?)")
                return 2
    for k, x in enumerate(PESSOAS, 1):
        foi, resto = acesos(*(destino / d / f"rosto{k}.png" for d in ("com", "sem")), x[6])
        print(f"{x[0]}: {foi} pontos acesos no rosto, {resto} mudaram para outra cor")
        ruim += foi < 4 or resto > 0
    print(f"{ruim} de 8 com falta; olhe tambem noite, dia, mundo-dia e mundo-noite, em com/")
    return int(ruim > 0)


def jogar(a):
    """as duas partidas; True = alguma parou antes da ultima foto"""
    p = []
    for lado in ("com", "sem"):
        amb = {k: v for k, v in os.environ.items() if k != "UVABRIU_SO"}
        if lado == "com":
            amb["UVABRIU_SO"] = str(olhos.compilar())
        p.append(subprocess.Popen([str(Path.home() / ".cache/eet-vaga.sh"), sys.executable, str(Path(__file__).with_name("foto_jogo.py")), str(a.copia), str(a.destino / lado),
                                   *(x for c in CONSOLE for x in ("--console", c)), *passos()], env=amb))
        if os.environ.get("EET_VAGA_DENTRO"):  # dentro de uma vaga cabe uma partida: uma depois da outra
            p[-1].wait()
    return any([x.wait() for x in p])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-contar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_contar:
        l = o.Leitor(a.copia)
        with postos({a.copia / "override" / f"{n}.cre": muda(l.ler(c, "cre"), n) for n, c in MUDOS.items()}):
            faltou = jogar(a)
        if faltou:
            print("SEM PROVA: faltou foto")
            return 2
    return contar(a.destino)


if __name__ == "__main__":
    sys.exit(main())

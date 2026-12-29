#!/usr/bin/env python3
"""provar_busca.py - P329, em partida, numa COPIA (com ou sem o componente 2150): o que o ladrao, o monge e o xama acham na mesma sala da Torre de Durlag (BG0514).

Uma partida por pessoa, no mesmo lugar, com 100 na pericia e o modo de busca ligado por um minuto. As armadilhas em volta: duas mecanicas e uma magica.
Esperado: o ladrao acha as tres; o monge, so as mecanicas; o xama, so a magica.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_busca.py COPIA DESTINO --equipe SAVE [--so-comparar]     (~4 min)
Saida 0 = certo; 1 = a busca fez outra coisa; 2 = sem prova
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import convidados  # noqa: E402
import pericias  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_desarme as d  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402

E = pn.E
MECANICAS, MAGICAS = ("arrowtrap", "crushtrap2"), ("firetrap",)
# a busca do motor alcanca metade da visao (14 x 16 = 224 pontos), lido no CheckModal em 29/12: a prova visita as tres, uma por uma, num ponto pisavel ao lado e fora de todas
ONDE = ("4017.2127", "4216.1916", "4560.2167")  # firetrap, arrowtrap, crushtrap2
QUEM = {"ladrao": (4, {*MECANICAS, *MAGICAS}), "monge": (20, set(MECANICAS)), "xama": (21, set(MAGICAS))}


def gente(molde, classe):
    b = bytearray(pn.ficha(molde, classe, (10, 0)))
    b[0x64], b[0x69] = (100, 0) if classe == 21 else (0, 100)  # o xama usa Detectar Ilusoes; os outros, Achar Armadilhas
    return bytes(b)


def fases():
    mata = " ".join([E("Kill(NearestEnemyOf(Player1))"), E('ActionOverride("uvt0",Kill(NearestEnemyOf(Myself)))')] * 10)
    longe = " ".join([E("Kill(NearestEnemyOf(Player1))")] * 10)  # so o Player1 mata: ordem ao uvt0 desligaria a busca
    imune = " ".join(E(f'ActionOverride({q},ApplySpellRES("{d.MINIMA}",Myself))') for q in ("Player1", '"uvt0"'))
    return [(800, "uvLog('comeca')"), (1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (1500, imune), (12000, f"game:SelectAll() uvC:MoveToArea('{d.AREA}')"), (2000, mata), (2000, mata), (3500, E("SaveGame(1)")),
            *[x for o in ONDE for x in ((2000, E(f'ActionOverride("uvt0",JumpToPoint([{o}]))') + " " + E(f"MoveViewPoint([{o}],INSTANT)")), (1500, E('ActionOverride("uvt0",FindTraps())')), *[(5000, longe)] * 4)],
            (3000, "uvLog('meio')"), (3500, E("SaveGame(2)")), (500, "uvLog('fim')")]


def comparar(vistas):
    """vistas = {quem: (reveladas antes, reveladas depois)}, so as tres armadilhas da prova. Devolve (saida, linhas)"""
    s, linhas = 0, []
    for quem, (_, quer) in QUEM.items():
        if not vistas.get(quem) or vistas[quem][0]:
            linhas.append(f"SEM PROVA: {quem}: {'ja comecou com ' + str(sorted(vistas[quem][0])) if vistas.get(quem) else 'a partida nao acabou'}")
            s = s or 2
            continue
        certo = vistas[quem][1] == quer
        linhas.append(f"{'certo ' if certo else 'ERRADO'} {quem}: achou {sorted(vistas[quem][1])}, esperado {sorted(quer)}")
        s = s if certo else 1
    return s, linhas


def reveladas(destino, quem):
    out = []
    for k in (1, 2):
        save = next(iter((destino / quem / "s0").glob(f"00000000{k}-*")), None)
        if not save:
            return None
        r = {n.lower(): x for n, x in d.ler(save)["revelada"].items()}
        out.append({n for n in (*MECANICAS, *MAGICAS) if r[n]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    a.destino.mkdir(parents=True, exist_ok=True)
    log = a.destino / "registro.txt"
    if not a.so_comparar:
        log.unlink(missing_ok=True)
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        bases = {}
        for quem, (classe, _) in QUEM.items():
            bases[quem] = a.destino / f"base-{quem}"
            shutil.rmtree(bases[quem], ignore_errors=True)
            shutil.copytree(p.BASE, bases[quem])
            gam = v.gam_de(bases[quem])
            gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, gente(molde, classe))])))
        os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {pericias.compilar()}", UVPERICIAS_LOG=str(log))
        vida = a.copia / "override" / f"{d.MINIMA}.SPL"  # ninguem morre: as aranhas de Durlag acabaram com a primeira partida
        if vida.exists():
            sys.exit("outra prova esta com a copia")
        vida.write_bytes(d.magia(208, 1))
        try:
            res = p.rodar(a.copia, a.destino, {q: fases() for q in QUEM}, {q: "log:UVREF.comeca log:UVREF.meio log:UVREF.meio log:UVREF.meio log:UVREF.meio log:UVREF.meio foto:busca log:UVREF.fim saves:s0,0" for q in QUEM}, base=bases, juntos=1)
        finally:
            vida.unlink(missing_ok=True)
        for quem, linhas in res.items():
            print(*(f"{quem}: {x}" for x in linhas if x.startswith(("ERRO", "nao"))), sep="\n", end="")
    if log.is_file():
        print(*sorted({" ".join(x.split()[:1]) + " " + x.split(None, 4)[-1] for x in log.read_text(errors="replace").splitlines()}), sep="; ")
    s, linhas = comparar({q: reveladas(a.destino, q) for q in QUEM})
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())

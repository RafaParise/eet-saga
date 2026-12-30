#!/usr/bin/env python3
"""provar_cena_sem.py - P35/P82, numa COPIA: cena do cenas_frageis.py com a pessoa que a encerra MORTA antes, e com ela viva (o controle) (univo-core, 26/12/2026)

  mordomo   BG2, fortaleza De'Arnise (CUT32M): Roenall invade, morre no patio, e a cena seguinte espera o mordomo (KPDOMO01), que morreu antes
            Risco BAIXO: so a conversa dele leva KeepPlot a 11; no jogo, ele teria de morrer entre essa conversa e a morte de Roenall. Aqui a variavel e posta a mao
  clerigo   Trono de Bhaal, Amkethran (AMPRMK2): a briga do monge com o clerigo (AMCLER01), morto de longe antes de a equipe chegar
Na cena a barra some e o relogio da prova para com ela: se ela nunca acaba, o "fim" nunca sai no registro.
Uso: python3 provar_cena_sem.py COPIA DESTINO [--casos mordomo,clerigo] [--consertado] [--so-comparar]     duas partidas por caso, 1 a 4 min cada
--consertado: joga com o consertos_cenas_sem.tph posto so durante a prova; o roteiro da copia volta no fim.
Saida 0 = o jogo segue nas duas; 1 = prende com a pessoa morta (e o defeito); 2 = falta prova, ou prende ate com ela viva.
"""
import argparse
import shutil
import sys
from pathlib import Path

import provar_cenas_presas as c
from provar_magias_novas import forte  # noqa: E402

E = c.E
CASOS = {"mordomo": "ar1304.bcs", "clerigo": "ammonk01.bcs"}  # caso: roteiro que o conserto troca


def fases(caso, morre):
    ini = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end uvLog('comeca')")]
    if caso == "mordomo":
        meio = [(9000, "uvC:MoveToArea('AR1306')"), (3000, E('Kill("kpdomo01")') if morre else "uvLog('mordomo vivo')"), (9000, "game:SelectAll() uvC:MoveToArea('AR1304')"),
                (6000, E('SetGlobal("KeepPlot","GLOBAL",11)') + " uvLog('chegou')"), (3000, E('Kill("kproen01")') + " uvLog('Roenall morto')")]
    else:
        meio = [(9000, E('SetGlobal("Chapter","GLOBAL",21)') + " uvC:MoveToArea('AR5500')"), (3000, E('Kill("amcler01")') if morre else "uvLog('clerigo vivo')"),
                (3000, "uvLog('chegou')"), (3000, E("ActionOverride(Player1,JumpToPoint([3060.2380]))") + " uvLog('perto')")]
    return ini + meio + [(20000, "uvLog('espera a cena')"), (3000, "uvLog('livre')"), (3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.chegou " * 2 + "espera:14 foto:cena " + "log:UVREF.livre " * 3 + "foto:livre log:UVREF.fim saves:s0,1"


def julgar(linhas):
    """linhas = {(caso, morre): [registro]} -> [(True segue | False prende | None sem prova, texto)]"""
    for caso in dict.fromkeys(k for k, _ in linhas):
        vivo, morto = linhas.get((caso, False), []), linhas.get((caso, True), [])
        if "chegou" not in vivo or "chegou" not in morto:
            yield None, f"{caso}: uma das partidas nao chegou la"
        elif "fim" not in vivo:
            yield None, f"{caso}: prende ate com a pessoa viva, a prova e que esta errada"
        else:
            yield "fim" in morto, f"{caso}: com a pessoa morta {'o jogo segue' if 'fim' in morto else 'o jogo FICA PRESO na cena'}; viva, segue"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--casos", default=",".join(CASOS))
    a.add_argument("--so-comparar", action="store_true")
    a.add_argument("--consertado", action="store_true")
    a = a.parse_args(argv)
    copia, casos = a.copia.resolve(), a.casos.split(",")
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    todos = [(k, m) for k in casos for m in (False, True)]
    nome = lambda k, m: f"{k}-{'morto' if m else 'vivo'}"
    if not a.so_comparar:
        base = c.provar_boo.base_bg2(a.destino / "_base-bg2/000000007-Prova")
        gam = c.provar_boo.v.gam_de(base)
        gam.write_bytes(forte(gam.read_bytes()))  # 400 de vida: na briga da fortaleza o heroi de nivel 1 morreria antes da cena
        quais = tuple(CASOS[k] for k in casos)
        troca = c.consertados(copia, quais, "consertos_cenas_sem.tph") if a.consertado else {}
        onde = {q: next((x for x in (copia / "override").iterdir() if x.name.lower() == q), copia / "override" / q) for q in troca}
        antes = {q: x.read_bytes() if x.exists() else None for q, x in onde.items()}
        try:
            for q, x in onde.items():
                x.write_bytes(troca[q])
            for k, m in todos:
                n = nome(k, m)
                shutil.rmtree(a.destino / n, ignore_errors=True)
                z = c.p.rodar(copia, a.destino, {n: fases(k, m)}, {n: PASSOS}, base=base, juntos=1, ganchos={**c.p.CAPITULO, "name 'WORLD_DIALOG_CONFIRM'": "uvFala()"})[n]
                (a.destino / f"{n}.txt").write_text("\n".join(z))
                print(f"{n}:", *z, sep="\n   ", flush=True)
        finally:
            for q, x in onde.items():
                x.write_bytes(antes[q]) if antes[q] is not None else x.unlink(missing_ok=True)
    ler = lambda k, m: (a.destino / f"{nome(k, m)}.txt").read_text().splitlines() if (a.destino / f"{nome(k, m)}.txt").exists() else []
    js = list(julgar({(k, m): ler(k, m) for k, m in todos}))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'DEFEITO'} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))

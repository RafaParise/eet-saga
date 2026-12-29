#!/usr/bin/env python3
"""provar_a_vista.py - P319, em partida, numa COPIA: esconder-se com inimigo olhando (pericias.so + uvavista.txt do componente 2190).

Quatro pessoas ao lado de um inimigo vivo, com 200 em Esconder-se, mandadas se esconder varias vezes: assassino 13 e patrulheiro 17 conseguem;
assassino 12 e patrulheiro 16, no mesmo lugar e na mesma hora, nunca (e o que mostra que o inimigo estava mesmo olhando).
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_a_vista.py COPIA DESTINO --equipe SAVE [--so-comparar]     (~2 min)
Saida 0 = certo; 1 = alguem fez o contrario; 2 = sem prova
"""
import argparse
import collections
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import classes_do_livro  # noqa: E402
import convidados  # noqa: E402
import pericias  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_desarme as d  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = pn.E
ASSASSINO, SEM_KIT = 0x400A0000, 0x40000000
QUEM = {"ASSASSINO13": (4, ASSASSINO, 13, True), "ASSASSINO12": (4, ASSASSINO, 12, False), "PATRULHA17": (12, SEM_KIT, 17, True), "PATRULHA16": (12, SEM_KIT, 16, False)}
VEZES, MINIMO = 14, 5
INIMIGO = "gibber"


def pessoa(reg, molde, nome):
    classe, kit, nivel, _ = QUEM[nome]
    b, r = bytearray(pn.ficha(molde, classe, (nivel, 0))), bytearray(reg)
    struct.pack_into("<I", b, 0x244, kit)
    b[0x45] = b[0x68] = 200
    r[0xC0:0xE0] = nome.encode().ljust(32, b"\0")
    return bytes(r), bytes(b)


def fases():
    minima = " ".join(E(f'ActionOverride({q},ApplySpellRES("{d.MINIMA}",Myself))') for q in ("Player1", *(f'"uvt{i}"' for i in range(len(QUEM))), "NearestEnemyOf(Player1)"))
    esconde = " ".join(E(f'ActionOverride("uvt{i}",Hide())') for i in range(len(QUEM)))
    return [(800, "uvLog('comeca')"), (1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (1500, E(f'ActionOverride(Player1,CreateCreatureObjectOffset("{INIMIGO}",Player1,[60.40]))')), (1500, minima), (1500, E("SaveGame(1)")),
            *[(2000, esconde)] * VEZES, (2500, "uvLog('meio')"), (500, "uvLog('fim')")]


def comparar(texto):
    """o registro da biblioteca -> (saida, linhas). So valem as rodadas em que o inimigo olhava: ate a primeira em que alguem sem o poder consegue (29/12: ele foi embora na 8a)"""
    vezes = collections.defaultdict(list)
    for x in texto.splitlines():
        c = x.split(None, 4)
        if len(c) == 5 and c[0] == "esconde":
            vezes[c[4].strip()].append(int(c[3]))
    sem = [vezes[n] for n, (*_, pode) in QUEM.items() if not pode]
    janela = min((v.index(1) if 1 in v else len(v)) for v in sem)
    if janela < MINIMO:
        return (1 if janela == 0 and all(sem) else 2), [f"SEM PROVA: o inimigo so olhou {janela} rodadas, pede {MINIMO}: {dict(vezes)}"]
    s, linhas = 0, []
    for nome, (*_, pode) in QUEM.items():
        sim, n = sum(vezes[nome][:janela]), len(vezes[nome][:janela])
        certo = n == janela and (sim > 0) == pode
        linhas.append(f"{'certo ' if certo else 'ERRADO'} {nome}: com o inimigo olhando escondeu {sim} de {n}, {'tem de conseguir' if pode else 'nunca pode'}")
        s = s if certo else 1
    return s, linhas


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
        base = a.destino / "base-vista"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [pessoa(reg, molde, n) for n in QUEM])))
        os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {pericias.compilar()}", UVPERICIAS_LOG=str(log))
        vida, vista = a.copia / "override" / f"{d.MINIMA}.SPL", a.copia / "override/uvavista.txt"
        if vida.exists():
            sys.exit("outra prova esta com a copia")
        empresta = not vista.exists()  # a copia ainda sem o 2190 de hoje
        vida.write_bytes(d.magia(208, 1))
        if empresta:
            vista.write_text(classes_do_livro.quem_a_vista(Leitor(a.copia)), encoding="ascii")
        try:
            res = p.rodar(a.copia, a.destino, {"vista": fases()}, {"vista": "log:UVREF.comeca log:UVREF.meio log:UVREF.meio foto:vista log:UVREF.fim saves:s0,0"}, base={"vista": base}, juntos=1)
        finally:
            vida.unlink(missing_ok=True)
            if empresta:
                vista.unlink(missing_ok=True)
        print(*(x for x in res["vista"] if x.startswith(("ERRO", "nao"))), sep="\n")
    s, linhas = comparar(log.read_text(errors="replace") if log.is_file() else "")
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""provar_cancoes.py - P94, em jogo, numa COPIA: o bardo de kit recrutado aprende as cancoes do Icewind Dale, canta a escolhida e volta a propria?

Recruta o Haer'Dalis (10o nivel), o Voghiln (7o) e o Garrick e grava; escolhem a cancao mais alta que tem e cantam, grava; voltam a propria e cantam, grava.
Le nos saves os poderes de cada um e em quem da equipe cada cancao deixou efeito: tem de estar em quem canta e em mais alguem.
Uso: python3 ferramentas/provar_cancoes.py COPIA DESTINO [--base SAVE] [--so-comparar]   (uma partida, ~70 s)
Saida 0 = certo; 1 = falta poder ou a cancao nao chegou ao aliado; 2 = a partida nao acabou.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as ap_  # noqa: E402
import conferir_cancoes as c  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_paladino as pal  # noqa: E402
import provar_volta as v  # noqa: E402

E = p.r.eval_
BASE = Path.home() / ".cache/eet-prova-volta/base"
CRE = 1009
INIMIGOS = struct.pack("<H", 338)  # o projetil das cancoes que so pegam inimigo
QUEM = {"HaerDalis": "HAER10", "VOGHILN": "VOGHIL7", "GARRICK": "GARRIC"}  # nome interno: ficha


def ficha_de(k, arq):
    """(nivel, tabela do kit) da ficha: 0x4000 = sem kit"""
    b = k.pega(arq, CRE)
    kit = struct.unpack_from("<H", b, 0x246)[0] & 0x3FFF
    linhas = [z.split() for z in k.pega("KITLIST", c.DOIS).decode("latin-1").splitlines()[3:]]
    tab = next((z[5].upper() for z in linhas if len(z) > 8 and z[0] == str(kit)), "CLABBA01") if kit else "CLABBA01"
    return b[0x234], tab


def espera_de(k, arq):
    """(poderes de cancao que a tabela da ate o nivel dele, o que volta a propria)"""
    nivel, tab = ficha_de(k, arq)
    t = c.tabela(k.pega(tab, c.DOIS))
    propria = next((s for _, como, x in t if como == "AP" and (s := c.canta(k.pega, x))), None)
    dadas = [x for n, como, x in t if como == "GA" and n <= nivel and c.canta(k.pega, x)]
    return dadas, next((x for x in dadas if propria and c.canta(k.pega, x) == propria), None)


def fases(k):
    alta = {n: [x for x in espera_de(k, a)[0] if x.startswith("#BARD")][-1] for n, a in QUEM.items()}
    volta = {n: x for n, a in QUEM.items() if (x := espera_de(k, a)[1])}
    canta = " ".join(E(f'ActionOverride("{n}",BattleSong())') for n in QUEM)
    poe = lambda d: " ".join(E(f'ActionOverride("{n}",ReallyForceSpellRES("{x}",Myself))') for n, x in d.items())  # noqa: E731
    grava = E("SaveGame(1)")
    return [(6000, " ".join(f"C:CreateCreature('{a}') " + E(f'ActionOverride("{n}",JoinParty())') for n, a in QUEM.items())), (4000, grava),
            (4000, poe(alta)), (8000, canta), (4000, "uvLog('alta') " + grava), (4000, poe(volta)), (12000, canta), (4000, "uvLog('propria') " + grava), (500, "uvLog('fim')")], alta, volta


def sabe(ficha):
    o, n = struct.unpack_from("<II", ficha, 0x2A0)
    return {ficha[o + 12 * i:o + 12 * i + 8].split(b"\0")[0].decode("latin1").upper() for i in range(n)}


def equipe(save):
    """({nome interno: ficha} de quem esta na equipe, ficha do protagonista). O v.criados nao serve: recrutado nao tem nome no registro."""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    r = [(struct.unpack_from("<H", g, o + 352 * i + 2)[0], *struct.unpack_from("<II", g, o + 352 * i + 4)) for i in range(n)]
    f = {vaga: g[co:co + ct] for vaga, co, ct in r if vaga < 6}
    return {b[0x280:0x2A0].split(b"\0")[0].decode("latin1").upper(): b for b in f.values()}, f[0]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=BASE)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    k = ap_.Auditoria(a.copia).k
    roteiro, alta, volta = fases(k)
    if not a.so_comparar:
        r = p.rodar(a.copia, a.destino, {"canta": roteiro}, {"canta": "log:UVREF.alta foto:alta log:UVREF.propria foto:propria log:UVREF.fim saves:fim,3"}, base=a.base)
        print(*(x for x in r["canta"] if x.startswith("ERRO")), sep="\n", end="")
    saves = sorted((a.destino / "canta/fim").glob("000000001-*"), key=lambda x: struct.unpack_from("<I", v.gam_de(x).read_bytes(), 8)[0])
    if len(saves) < 3:
        print(f"SEM PROVA: {len(saves)} save(s)")
        return 2
    ruim = []
    tem, _ = equipe(saves[0])
    for n, arq in QUEM.items():
        quer = set(espera_de(k, arq)[0])
        falta = quer - sabe(tem[n.upper()]) if n.upper() in tem else quer
        print(f"{n} (nivel {ficha_de(k, arq)[0]}, {ficha_de(k, arq)[1]}): " + (f"FALTAM {sorted(falta)}" if falta else f"tem {sorted(quer)}"))
        ruim += [n] * bool(falta)
    for quando, save, poder in (("cancao escolhida", saves[1], alta), ("de volta a propria", saves[2], volta)):
        juntos, _ = equipe(save)
        for n, x in poder.items():
            musica = c.canta(k.pega, x)
            b = k.pega(musica, c.SPL)
            inimigo = b[struct.unpack_from("<I", b, 0x64)[0] + 0x26:][:2] == INIMIGOS
            ouvem = sorted(q for q, f in juntos.items() if pal.efeitos(f, musica))
            certo = n.upper() in ouvem and (inimigo or len(ouvem) > 1)
            print(f"{quando}: {n} {x} -> {musica}: " + (f"em {ouvem}" if ouvem else "em NINGUEM") + (" (cancao contra inimigos: aqui so se ve que ele a canta)" if inimigo else ""))
            ruim += [x] * (not certo)
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())

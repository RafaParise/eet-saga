#!/usr/bin/env python3
"""provar_casas.py - casas para a equipe (P234), numa COPIA: em cada uma entra, guarda um item no bau, descansa pelo botao do jogo, sai e grava (pc-linux, 26/12/2026)

O que decide, lido do save gravado DEPOIS de sair: o item continua no bau daquela area, e o relogio andou 8 horas entre antes e depois do descanso.
O relogio sai do proprio jogo: SetGlobalTimer guarda a hora do momento numa variavel. Ouro contado antes e depois: descansar em casa tem de custar nada.
As casas saem do levantamento casas_da_saga.py: porta para a rua, ninguem morando, marca de poder descansar dentro e bau sem tranca.
Uso: ~/.cache/eet-vaga.sh python3 provar_casas.py COPIA DESTINO [--casos bg1,...] [--so-comparar]      3 partidas de ~3 min. OLHAR AS FOTOS: arquivo nao mostra se a casa presta.
Saida 0 = todas guardam e deixam descansar; 1 = alguma nao; 2 = falta prova.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_escolha
import provar_liia
import provar_saidas as q

p, E = q.p, q.E
CASAS = {  # area: (bau, o lugar)
    "bg1": {"bg3353": ("Container 2", "Beregost, casa grande vazia"), "bg3344": ("Container 1", "Beregost, casa pequena"), "bg3354": ("Container 1", "Beregost, outra casa pequena"), "bg0110": ("Container 1", "Palacio Ducal, 3o andar (Endless BG1)")},
    "bg2": {"ar0409": ("Drawer 1", "Athkatla, Favelas"), "ar0525": ("Container 3", "Athkatla, Ponte"), "ar0527": ("Drawer 1", "Athkatla, Ponte"), "ar0710": ("Container 1", "Athkatla, Passeio de Waukeen"), "ar1107": ("Weapon Cabinet", "Colinas de Umar, cabana do patrulheiro")},
    "iwd": {"id1013": ("Container 1", "Easthaven (IWD1)"), "id2115": ("Locked Crate", "Kuldahar (IWD1)"), "id2106": ("Container 1", "Kuldahar (IWD1)"), "iw1006": ("Crate 1", "Targos (IWD2)"), "iw1105": ("Nightstand", "Targos (IWD2)"), "iw6006": ("Desk", "Kuldahar (IWD2)")},
}
ITEM, HORA = "misc42", 4500  # uma gema que nenhum desses baus tem; 4500 marcas do relogio = uma hora
FORA = "BG3300"


def fases(caso):
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end")]
    for a, (bau, _) in CASAS[caso].items():
        out += [(3000, f"game:SelectAll() uvC:MoveToArea('{a.upper()}')"), (9000, f"game:CenterOnGroupLeader() uvLog('e{a}.')"),
                (2500, E(f'ActionOverride("{bau}",CreateItem("{ITEM}",1,0,0))') + " " + E(f'SetGlobalTimer("UVA{a}","GLOBAL",1)')),
                (1500, "e:GetActiveEngine():OnRestButtonClick()"), (15000, E(f'SetGlobalTimer("UVD{a}","GLOBAL",1)') + f" uvLog('d{a}.')")]
    return out + [(3000, f"game:SelectAll() uvC:MoveToArea('{FORA}')"), (10000, E("SaveGame(1)")), (3000, "uvLog('fora.')"), (8000, "uvLog('fim')")]


def passos(caso):
    return " ".join(f"log:UVREF.e{a}[.] foto:{a} log:UVREF.d{a}[.] foto:{a}-dormiu" for a in CASAS[caso]) + " log:UVREF.fora[.] saves:fim,0 log:UVREF.fim"


def no_bau(are, bau):
    """[item] do bau com este nome na area"""
    t = lambda b: b.split(b"\0")[0].decode("latin-1").lower()  # noqa: E731
    n, itens = struct.unpack_from("<H", are, 0x74)[0], struct.unpack_from("<I", are, 0x78)[0]
    o, = struct.unpack_from("<I", are, 0x70)
    for i in range(n):
        c = are[o + 0xC0 * i:o + 0xC0 * (i + 1)]
        if t(c[:32]) == bau.lower():
            de, q_ = struct.unpack_from("<II", c, 0x40)
            return [t(are[itens + 20 * (de + k):itens + 20 * (de + k) + 8]) for k in range(q_)]
    return []


def ler(pasta, caso):
    """{area: (guardou?, horas)} do save do fim; {} = nao ha save"""
    g = max((x for x in pasta.rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: x.stat().st_mtime, default=None)
    if not g:
        return {}
    v = {k.replace(" ", "").upper(): n for k, n in provar_escolha.globais(g.read_bytes()).items()}
    areas = provar_liia.areas(next(x for x in g.parent.iterdir() if x.name.lower() == "baldur.sav").read_bytes())
    return {a: (ITEM in no_bau(areas[f"{a}.are"], bau) if f"{a}.are" in areas else None, round((v.get(f"UVD{a}".upper(), 0) - v.get(f"UVA{a}".upper(), 0)) / HORA, 1)) for a, (bau, _) in CASAS[caso].items()}


def julgar(r):
    """(certo? ou None) de uma casa"""
    return None if r is None or r[0] is None else r[0] and r[1] >= 8


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(CASAS))
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    copia, casos = o.copia.resolve(), o.casos.split(",")
    if not copia.name.startswith("_prova") or set(casos) - set(CASAS):
        ap.error(f"so em copia _prova-*, e os casos sao {list(CASAS)}")
    if not o.so_comparar:
        for c in casos:
            for z in p.rodar(copia, o.destino, {c: fases(c)}, {c: passos(c)}, base={c: p.BASE}, juntos=1, extra=q.TELA).values():
                print(f"== {c}", *(y[:200] for y in z if y.startswith(("ERRO", "nao"))), sep="\n   ")
    r = []
    for c in casos:
        lido = ler(o.destino / c / "fim", c)
        for a, (bau, lugar) in CASAS[c].items():
            r.append(julgar(lido.get(a)))
            print({None: "SEM PROVA", True: "ok       ", False: "NAO SERVE"}[r[-1]], a, lugar, *([] if a not in lido else [f"| guardou em {bau}: {lido[a][0]} | {lido[a][1]} h"]))
    return 2 if None in r else int(not all(r))


if __name__ == "__main__":
    sys.exit(main())

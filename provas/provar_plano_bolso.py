#!/usr/bin/env python3
"""provar_plano_bolso.py - a habilidade do Plano de Bolso continua depois de salvar e carregar? numa CÓPIA (P82; univo-core, 26/12/2026)

Relato de fórum (2023, sem conserto): no Trono, a habilidade SPIN649 some ao recarregar e, refeita pelo console, só toca a animação. Duas partidas:
  1  a equipe chega ao Plano (AR4500), sai para Athkatla (AR0700; Saradush em guerra segura a gravação) já com o direito (GavePocketPlane) e salva
  2  carrega ESSE save, espera, salva de novo e usa a habilidade: a equipe tem de aparecer na AR4500
Uso: python3 provar_plano_bolso.py COPIA DESTINO [--base SAVE_DO_TRONO] [--so-comparar]     ~4 min
O save tem de ser de quem JÁ passou ao Trono: o EET põe na ficha uma imunidade à SPIN649 dentro do Plano, e quem a tira na saída é o roteiro de mundo do Trono (baldur25). Num save do
BG2 com o capítulo trocado à força esse roteiro não roda, e a habilidade só toca a animação (26/12: era a prova, não o jogo).
Saída 0 = a habilidade fica e leva ao Plano; 1 = some ou não leva; 2 = sem prova
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_trono as t

pp = t.pp
ev = pp.r.eval_
TRONO = Path.home() / ".cache/eet-trono2/partida/trono"  # atravessou de verdade para o Trono (provar_trono.py)
PLANO, FORA, HABILIDADE = "AR4500", "AR0700", b"SPIN649"


def primeira():
    return [(3000, ev('SetGlobal("UVPROVA","GLOBAL",1)')), (20000, f"uvC:MoveToArea('{PLANO}')"), (4000, ev('SetGlobal("GavePocketPlane","GLOBAL",1)')),
            (20000, f"uvC:MoveToArea('{FORA}')"), (7000, ev("SaveGame(1)")), (2000, "uvLog('fim')")]


def segunda():
    return [(12000, ev("SaveGame(1)")), (25000, ev('ActionOverride(Player1,ReallyForceSpellRES("SPIN649",Player1))')), (7000, ev("SaveGame(2)")), (2000, "uvLog('fim')")]


def passos(paradas):
    """paradas = [(fase seguinte ao SaveGame, nome)]"""
    r = pp.v.ABRE
    for n, nome in paradas:
        r += f"log:UVREF.faz.{n}[.] " * 3 + f"foto:{nome} saves:{nome},1 "  # cada log espera 40 s; em seguida, somam
    return r.split()


def ler(save):
    """(área da equipe, quantas vezes a habilidade está na ficha do protagonista, imune a ela?)"""
    g = pp.v.gam_de(save).read_bytes()
    p = struct.unpack_from("<I", g, 0x20)[0]
    co, ct = struct.unpack_from("<II", g, p + 4)
    c = g[co:co + ct]
    k, n = struct.unpack_from("<II", c, 0x2A0)
    eo, en = struct.unpack_from("<II", c, 0x2C4)
    return pp.c.txt(g[p + 0x18:p + 0x20]).upper(), sum(c[z:z + 7].upper() == HABILIDADE for z in range(k, k + 12 * n, 12)), any(c[z + 8] == 206 and c[z + 0x28:z + 0x2F].upper() == HABILIDADE for z in range(eo, eo + 264 * en, 264))


def comparar(s):
    if s["salvou"][0] != FORA or not s["salvou"][1]:
        return [f"SEM PROVA: antes de salvar a equipe não estava em {FORA} com a habilidade: {s['salvou']}"]
    ruim = [] if s["carregou"][1] == s["salvou"][1] else [f"a habilidade estava {s['salvou'][1]} vezes na ficha e, depois de carregar, está {s['carregou'][1]}"]
    ruim += [f"{n}: fora do Plano e ainda imune à própria habilidade" for n in ("salvou", "carregou") if s[n][2]]
    return ruim + ([] if s["usou"][0] == PLANO else [f"usada, a equipe ficou em {s['usou'][0]}, e não no Plano ({PLANO})"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=TRONO)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.consertado, raiz, s = False, a.destino, {}
    for vez, fases, paradas in (("1", primeira(), [(6, "salvou")]), ("2", segunda(), [(2, "carregou"), (4, "usou")])):
        a.destino = raiz / vez
        if not a.so_comparar and t.jogar(a, t.moldura(fases), passos(paradas)):
            return 2
        for _, nome in paradas:
            pasta = a.destino / "partida" / nome
            save = next(iter(sorted(pasta.glob("000000002-*"))), None) if nome == "usou" else pp.v.ultimo(pasta)  # o SaveGame(2) vai para a vaga 2, e o "último" é o da vaga 1
            if not save:
                print(f"SEM PROVA: a partida {vez} não chegou a {nome}")
                return 2
            s[nome], a.base = ler(save), save
            print(nome, s[nome])
    ruim = comparar(s)
    print(*ruim or ["a habilidade fica no save e leva ao Plano de Bolso depois de carregar"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())

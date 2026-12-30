#!/usr/bin/env python3
"""provar_pressa.py - P340 (2400), em partida, numa COPIA: quanto tempo a magia leva de verdade, com e sem o teto do livro.

Sete pessoas comecam uma magia no mesmo instante; cada magia, ao sair, marca uma variavel, lida a cada 0,1 s. Os itens somam 7 (Traje de Vecna 4, Sangue de Kossuth 2, Chapeu de Mago 1).
Com o teto: aliado e protagonista de tempo 9 saem em 7, e de tempo 4 em 3; o inimigo e o "menos 10" do SCS seguem como o motor conta.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_pressa.py COPIA DESTINO [--sem-teto]     (~2 min; nao precisa do 2400 instalado: a marca entra so durante a partida)
Saida 0 = cada um no tempo que a regra manda (folga de meio ponto, 0,3 s); 1 = diferente; 2 = a partida nao acabou.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import gerar_magias_iwd2 as gm  # noqa: E402
import lugar_aberto as la  # noqa: E402
import magias_novas as mn  # noqa: E402
import pericias  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_resistencias as q  # noqa: E402
from pressa_do_livro import MARCA, sai_em  # noqa: E402

E, ALIADO, INIMIGO, PASSO = p.r.eval_, 4, 255, 100
# (quem, lado, soma do que encurta, tempo da magia)
CASOS = [("aliado sem item", ALIADO, 0, 9), ("aliado com 7", ALIADO, 7, 9), ("aliado com 7", ALIADO, 7, 4), ("inimigo com 7", INIMIGO, 7, 9), ("inimigo com 7", INIMIGO, 7, 4), ("aliado com 10 (SCS)", ALIADO, 10, 9), ("protagonista com 7", None, 7, 9)]


def deve(caso, teto):
    _, lado, soma, tempo = caso
    return sai_em(tempo, soma) if teto and lado != INIMIGO and soma < 10 else max(0, tempo - soma)


def magia(i, tempo):
    return gm.spl(1, 0, 1, "", [(1, 5, 1, tempo, 1, [gm.efeito(mn.e(265, 1, 0, alvo=mn.EU, res=f"UVPRESS{i}"), 0, "")])])


def comparar(linhas, teto):
    """linhas 'pressa MS 0101001' -> (tabela, falhas). O ponto de tempo vale o que o caso sem item mediu / 9"""
    saiu = {}
    for x in linhas:
        if m := re.match(r"pressa (\d+) (\d+)", x):
            for i, v in enumerate(m[2]):
                if v != "0":
                    saiu.setdefault(i, int(m[1]))
    if len(saiu) < len(CASOS):
        return [], [f"SEM PROVA: nao saiu a magia de {[CASOS[i][0] for i in range(len(CASOS)) if i not in saiu]}"]
    zero = saiu[5]  # o de menos 10 sai na hora: e o atraso da propria acao
    ponto = (saiu[0] - zero) / 9
    tab, ruim = [], []
    for i, c in enumerate(CASOS):
        foi, quer = (saiu[i] - zero) / ponto if ponto else -1, deve(c, teto)
        tab.append(f"{c[0]:20} tempo {c[3]}: saiu em {foi:4.1f}, a regra manda {quer}   ({saiu[i]} ms)")
        if abs(foi - quer) > .6:
            ruim.append(f"{c[0]}, tempo {c[3]}: {foi:.1f} em vez de {quer}")
    return tab, ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--sem-teto", action="store_true")
    a = ap.parse_args(argv)
    copia, over = a.copia.resolve(), a.copia.resolve() / "override"
    if a.sem_teto and (over / MARCA).exists():
        sys.exit("a copia ja tem o 2400: sem teto nao da")
    molde = q.mm.alvo(gm.Leitor(copia), "a")
    postos = {over / f"uvprs{i}.spl": magia(i, c[3]) for i, c in enumerate(CASOS)}
    postos[over / "uvprsx.spl"] = gm.spl(4, 0, 1, "", [(1, 5, 1, 0, 1, [gm.efeito(mn.e(189, 7, 0, dur=300, alvo=mn.EU), 0, "")])])
    if not a.sem_teto:
        postos[over / MARCA] = b"prova\n"
    gente = [i for i, c in enumerate(CASOS) if c[1]]
    for i in gente:
        postos[over / f"uvprc{i}.cre"] = q.bicho(molde, f"uvprc{i}", ficha={0x270: CASOS[i][1]}, efs=[(189, CASOS[i][2], 0)] if CASOS[i][2] else ())
    cria = " ".join(E(f'ActionOverride(Player1,CreateCreatureObjectOffset("uvprc{i}",Player1,[{120 * k - 300}.110]))') for k, i in enumerate(gente))
    fases = la.fases(cria)
    fases.append((1500, E('ActionOverride(Player1,ApplySpellRES("uvprsx",Myself))')))
    fases.append((PASSO, "uvT0 = Infinity_GetClockTicks() " + " ".join(E(f'ActionOverride({f"{chr(34)}uvprc{i}{chr(34)}" if c[1] else "Player1"},ForceSpellRES("uvprs{i}",Myself))') for i, c in enumerate(CASOS))))
    le = "uvLog('pressa ' .. (Infinity_GetClockTicks() - uvT0) .. ' ' .. " + " .. ".join(f"uvLe('UVPRESS{i}')" for i in range(len(CASOS))) + ")"
    fases += [(PASSO, le)] * 90 + [(300, "uvLog('fim')"), (500, "")]
    a.destino.mkdir(parents=True, exist_ok=True)
    log = a.destino / "pressa.txt"
    log.unlink(missing_ok=True)
    os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {pericias.compilar()}", UVPERICIAS_LOG=str(log.resolve()))
    saida = p.rodar(copia, a.destino, {"pressa": fases}, {"pressa": "log:UVREF.fim"}, postos=postos)["pressa"]
    linhas = ["".join(x) for x in saida]
    print(*[x for x in linhas if "nao veio" in x or "rror" in x], sep="\n")
    tab, ruim = comparar(linhas, not a.sem_teto)
    print(*tab, *(ruim or ["cada magia saiu no tempo da regra"]), sep="\n")
    print("teto aplicado, no diario da biblioteca:", sum(x.startswith("pressa ") for x in log.read_text(errors="replace").splitlines()) if log.is_file() else 0)
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())

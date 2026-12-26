#!/usr/bin/env python3
"""provar_diario_saga.py - P232, numa COPIA: as passagens da saga jogadas com o diario CHEIO, contando o que se perdeu em cada parada.

  python3 provar_diario_saga.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so passagem,trono] [--so-comparar]     ~3 a 6 min por passagem

Marca o save-base (diario_saga.marcar: ~290 anotacoes das tres secoes, uma escrita e uma emendada pelo jogador, uma nota dele em cada mapa) e joga com ele as provas de passagem que ja existem:
passagem = BG1 > Dragonspear > BG2; trono = BG2 > Trono de Bhaal; viagem = BG1 > Vale do Vento Gelado > BG1; viagem2 = Athkatla > Icewind Dale 2 > Athkatla.
O que a prova de passagem reprovar por conta dela (item, ficha) sai na tela, mas nao conta aqui. O fim dos Icewind Dale e do provar_diario_iwd.py.
Saida 0 = nada se perdeu; 1 = perdeu; 2 = sem prova.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diario_saga as d  # noqa: E402
import provar_diario_iwd as di  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

AQUI = Path(__file__).resolve().parent
# passagem: (prova, argumentos, paradas na ordem)
PROVAS = {"passagem": ("provar_passagem.py", [], ("bg1", "palacio", "pegou", "masmorra", "saida")),
          "trono": ("provar_trono.py", [], ("antes", "trono")),
          "viagem": ("provar_viagem.py", [], ("antes", "chegada", "volta")),
          "viagem2": ("provar_viagem.py", ["--segunda"], ("antes", "chegada", "volta"))}


def julgar(paradas, refs):
    """(sem prova?, [perda]) de [(nome, save lido ou None)]"""
    falta = [n for n, s in paradas if s is None]
    if falta:
        return True, ["a partida nao gravou em " + ", ".join(falta)]
    primeiro = paradas[0][1]
    if len([r for r in refs if r in primeiro["diario"]]) < len(refs) or not d.total(primeiro)["textos do jogador"]:
        return True, ["as anotacoes de prova nao entraram no jogo"]
    return False, [f"ate {n}: {x}" for (_, a), (n, b) in zip(paradas, paradas[1:]) for x in d.comparar(a, b)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so", default=",".join(PROVAS))
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    l, saida = Leitor(o.copia), 0
    refs = sorted({r for n in di.ROTEIROS for r in di.citadas(l.ler(n, "bcs"))})
    base = o.destino / "base"
    if not o.so_comparar:
        shutil.rmtree(base, ignore_errors=True)
        base.parent.mkdir(parents=True, exist_ok=True)
        d.marcar(o.base, base, refs)
    for nome in o.so.split(","):
        prova, mais, paradas = PROVAS[nome]
        onde = o.destino / nome
        if not o.so_comparar:
            subprocess.run([sys.executable, str(AQUI / prova), str(o.copia), str(onde), "--base", str(base), "--equipe", str(o.equipe), *mais], check=False)
        saves = [v.ultimo(onde / "partida" / n) if (onde / "partida" / n).is_dir() else None for n in paradas]
        lidos = [(n, d.ler(s) if s else None) for n, s in zip(paradas, saves)]
        print(f"== diario, {nome}:", *(f"{n} {d.total(s) if s else '?'}" for n, s in lidos), sep="\n  ")
        sem, ruim = julgar(lidos, refs)
        print("SEM PROVA" if sem else f"PERDEU {len(ruim)}" if ruim else "nada se perdeu", *ruim[:15], sep="\n  ", flush=True)
        saida = 2 if sem or saida == 2 else 1 if ruim or saida else 0
    return saida


if __name__ == "__main__":
    sys.exit(main())

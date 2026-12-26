#!/usr/bin/env python3
"""livros_nas_passagens.py - P233: os livros da saga atravessam BG1 > Dragonspear > BG2, com a captura no meio, sem sumir nem repetir?

  python3 livros_nas_passagens.py PARTIDA     (PARTIDA = DESTINO/partida do provar_passagem.py, jogado numa copia com os livros instalados)     segundos

  python3 livros_nas_passagens.py PARTIDA --de trono|viagem|viagem2     (PARTIDA do provar_trono.py, do provar_viagem.py e do provar_viagem.py --segunda)

So le os saves de cada parada: soma os livros com a equipe e nos baus de todas as areas. Na masmorra a historia deixa a equipe sem nada, e o livro pode estar so num bau ou voltar na saida.
Saida 0 = nenhum repetido, e no fim BG1, Dragonspear e BG2 com a equipe ou no bau dos escombros, um de cada; 1 = nao; 2 = falta save.
Com --de: o livro que a equipe levava e o do jogo de destino terminam com ela ou, na viagem, no bau do lugar de partida, para onde ela voltou.
"""
import argparse
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_passagem as pas  # noqa: E402
import provar_volta as v  # noqa: E402

ESCOMBROS = "AR0700.ARE"  # no BG2 nao se volta ao palacio nem ao acampamento: livro num bau de la esta perdido (26/12: a prova o aceitava)
NO_FIM = {2: "BG1", 3: "Dragonspear", 4: "BG2"}  # numero do livro, como no livros.baf
NOMES = {1: "Black Pits", **NO_FIM, 5: "Trono de Bhaal", 6: "Icewind Dale", 7: "Icewind Dale II"}
IDAS = {"trono": (("antes", "trono"), 5, None), "viagem": (("antes", "chegada", "volta"), 6, "BG1001.ARE"), "viagem2": (("antes", "chegada", "volta"), 7, "AR0406.ARE")}  # paradas, livro do destino, bau que ainda se alcanca


def livros(save, so=None):
    """({livro: quantos com a equipe}, {livro: quantos em baus}) de um save ja lido; so = conta apenas os baus dessa area"""
    num = lambda x: int(m[1]) if (m := re.fullmatch(r"UVLIVR([1-7])", x)) else None  # noqa: E731
    com = collections.Counter({num(x): n for x, n in save["itens"].items() if num(x)})
    baus = collections.Counter(num(x) for (a, _), b in save["baus"].items() if so in (None, a.upper()) for x in b if num(x))
    return com, baus


def julgar(paradas, escombros):
    """[defeito]; paradas = {nome: (com a equipe, nos baus)}, na ordem do jogo; escombros = os livros no bau da saida da masmorra, o unico que ainda se alcanca"""
    ruim = [f"{nome}: {n} livros {k}" for nome, (com, baus) in paradas.items() for k, n in (com + baus).items() if n > 1]
    com, baus = paradas["saida"]
    return ruim + [f"saida: livro {j} " + ("ficou num bau onde nao se volta" if baus[k] else "sumiu") for k, j in NO_FIM.items() if not (com + escombros)[k]]


def julgar_ida(paradas, destino, no_bau):
    """[defeito] de uma passagem so; no_bau = os livros no bau que a equipe ainda alcanca no fim"""
    ruim = [f"{nome}: {n} livros {k}" for nome, (com, baus) in paradas.items() for k, n in (com + baus).items() if n > 1]
    (_, (tinha, _)), *_, (fim, (com, baus)) = paradas.items()
    if not tinha:
        return ruim + ["antes: a equipe nao levava livro, nada a provar"]
    return ruim + [f"{fim}: livro {NOMES[k]} " + ("ficou num bau onde nao se volta" if baus[k] else "sumiu") for k in sorted({*tinha, destino}) if not (com + no_bau)[k]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("partida", type=Path)
    ap.add_argument("--de", choices=IDAS)
    o = ap.parse_args(argv)
    nomes, destino, bau = IDAS[o.de] if o.de else ([x for x, _ in pas.PARADAS], None, ESCOMBROS)
    lidas = {}
    for nome in nomes:
        s = v.ultimo(o.partida / nome)
        if not s:
            print(f"SEM PROVA: falta o save de {nome}")
            return 2
        x = pas.ler(s)
        lidas[nome], alcanca = livros(x), livros(x, bau)[1] if bau else collections.Counter()
        print(f"{nome} ({x['area']}): com a equipe {sorted(lidas[nome][0].elements())}, em baus {sorted(lidas[nome][1].elements())}")
    ruim = julgar_ida(lidas, destino, alcanca) if o.de else julgar(lidas, alcanca)
    print(*ruim or ["nenhum livro sumiu nem se repetiu"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())

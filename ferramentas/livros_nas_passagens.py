#!/usr/bin/env python3
"""livros_nas_passagens.py - P233: os livros da saga atravessam BG1 > Dragonspear > BG2, com a captura no meio, sem sumir nem repetir?

  python3 livros_nas_passagens.py PARTIDA     (PARTIDA = DESTINO/partida do provar_passagem.py, jogado numa copia com os livros instalados)     segundos

So le os saves de cada parada: soma os livros com a equipe e nos baus de todas as areas. Na masmorra a historia deixa a equipe sem nada, e o livro pode estar so num bau ou voltar na saida.
Saida 0 = nenhum repetido, e no fim BG1, Dragonspear e BG2 com a equipe ou no bau dos escombros, um de cada; 1 = nao; 2 = falta save.
"""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_passagem as pas  # noqa: E402
import provar_volta as v  # noqa: E402

ESCOMBROS = "AR0700.ARE"  # no BG2 nao se volta ao palacio nem ao acampamento: livro num bau de la esta perdido (26/12: a prova o aceitava)
NO_FIM = {2: "BG1", 3: "Dragonspear", 4: "BG2"}  # numero do livro, como no livros.baf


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


def main(argv):
    if len(argv) != 1 or argv[0].startswith("-"):
        print(__doc__)
        return 2
    lidas = {}
    for nome, _ in pas.PARADAS:
        s = v.ultimo(Path(argv[0]) / nome)
        if not s:
            print(f"SEM PROVA: falta o save de {nome}")
            return 2
        x = pas.ler(s)
        lidas[nome], escombros = livros(x), livros(x, ESCOMBROS)[1]
        print(f"{nome} ({x['area']}): com a equipe {sorted(lidas[nome][0].elements())}, em baus {sorted(lidas[nome][1].elements())}")
    ruim = julgar(lidas, escombros)
    print(*ruim or ["nenhum livro sumiu nem se repetiu"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

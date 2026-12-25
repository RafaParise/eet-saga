#!/usr/bin/env python3
"""conferir_criacao.py - P102, P103, P113, P114: o que se escolheu na janela de cores da criacao chegou ao save? Le os saves das provas cria-* do provar_final.sh.

Uso: python3 ferramentas/conferir_criacao.py [PASTA_DAS_FOTOS]     saida 0 = as sete cores e o modelo de cada um iguais ao clicado; 1 = diferente; 2 = falta o save
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from provar_aparencia import tintas  # noqa: E402
from provar_equipe import lidos  # noqa: E402
from provar_rupert import equipe  # noqa: E402

PADRAO = {0: [30], 1: [47], 2: [55], 3: [12], 4: [23], 5: [28], 6: [2]}  # as sete, com a principal que mantos e grupo clicam
# {prova: [(modelo na ficha, sete cores)]}, uma pessoa por linha; os cliques estao em prova_criacao_iwd2.sh
QUER = {
    "cores": [(0x6100, {0: [212], 1: [47], 2: [76], 3: [12], 4: [23], 5: [28], 6: [163]})],
    "manto6": [(0x6220, PADRAO)], "manto7": [(0x6221, PADRAO)], "manto8": [(0x6222, PADRAO)],
    "grupo": [(0x5600, {**PADRAO, 2: [100]}), (0x6100, PADRAO)],
}


def main(argv=None):
    raiz = Path((argv or sys.argv[1:] or [Path.home() / "Jogos/_fotos-provas"])[0])
    ruim = 0
    for nome, quer in QUER.items():
        saves = sorted(lidos(raiz / f"final-cria-{nome}"), key=lambda g: struct.unpack_from("<I", g, 8)[0])
        if not saves:
            print(f"{nome}: sem save")
            return 2
        tem = [(struct.unpack_from("<I", c, 0x28)[0], tintas(c)) for c in equipe(saves[-1])]
        ruim |= tem != quer
        print(f"{'ok' if tem == quer else 'ERRO':5} {nome}: {[(hex(m), t) for m, t in tem]}")
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())

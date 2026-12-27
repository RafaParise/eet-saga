#!/usr/bin/env python3
"""pacote_da_municao.py - P295 a P298 numa pasta so, pronta para a EET instalar por ultimo: bala, flecha e virote na cor, corda no arco e na besta, martelos do Norte, arremesso na cor (pc-linux, 27/12/2026)

A corda se desenha por cima dos arcos que ja tem a flecha colorida; por isso a ordem fica aqui e nao na cabeca de ninguem.
Uso: python3 pacote_da_municao.py JOGO SAIDA      JOGO = a montagem com o 1070 e sem nada disto; so leitura. SAIDA/municao.tph instala tudo com %UV_MUN% = a pasta do pacote
Os desenhos (SAIDA/bam) saem dos arquivos do jogo de quem instala: nao vao para o git. Saida 0 = gerou.
"""
import shutil
import sys
from pathlib import Path

import arremesso_na_cor as a
import corda_do_arco as c
import flecha_na_cor as f

AQUI = Path(__file__).resolve().parent
PRONTOS = ("bala_na_cor.tph", "martelos_do_norte.tph")
TPH = """// municao.tph - gerado por pacote_da_municao.py. Antes do INCLUDE: OUTER_SPRINT UV_MUN ~pasta deste pacote~
COPY ~%UV_MUN%/bam~ ~override~
INCLUDE ~%UV_MUN%/cores.tph~
INCLUDE ~%UV_MUN%/bala_na_cor.tph~
INCLUDE ~%UV_MUN%/martelos_do_norte.tph~
INCLUDE ~%UV_MUN%/arremesso_na_cor.tph~
"""


def gerar(jogo, saida):
    """{arquivo: bytes} dos desenhos; grava a pasta inteira"""
    shutil.rmtree(saida / "bam", ignore_errors=True)
    (saida / "bam").mkdir(parents=True)
    j = f.cb.Jogo(jogo, f.EET)
    texto, _ = f.componente(j)  # antes de trocar os desenhos: so le itens e tiros
    bams = f.arcos(j) | f.bestas(j)
    for n, b in bams.items():
        (saida / "bam" / n).write_bytes(b)
        j.k.ov[n] = saida / "bam" / n
    bams |= c.gerar(j)
    for n, b in bams.items():
        (saida / "bam" / n).write_bytes(b)
    (saida / "cores.tph").write_text(texto)
    arremesso, *_, martelos = a.componente(f.cb.Jogo(jogo, f.EET))
    (saida / "arremesso_na_cor.tph").write_text(arremesso)
    bams |= martelos
    for n, b in martelos.items():
        (saida / "bam" / n).write_bytes(b)
    (saida / "municao.tph").write_text(TPH)
    for n in PRONTOS:
        shutil.copy(AQUI / n, saida)
    return bams


if __name__ == "__main__":
    if len(sys.argv) != 3 or "-h" in sys.argv:
        sys.exit(print(__doc__) or 2)
    print(len(gerar(Path(sys.argv[1]), Path(sys.argv[2]))), "desenhos em", sys.argv[2])

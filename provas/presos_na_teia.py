#!/usr/bin/env python3
"""presos_na_teia.py PASTA_DA_LUTA...: quem da equipe ficou preso, em que segundos, e em quantos deles a nossa Teia estava agindo. So le o jogo.log.
A funcao presos() foi escrita pelo Univo do celular em 31/12/2026 (treino 20261231-152117), revista aqui; os dois textos do registro viraram parametro."""
import sys

EQUIPE = ("Clerigo", "Guerreiro", "Patrulheiro", "Paladino", "Mago 1", "Mago 2")


def presos(linhas, equipe=EQUIPE, preso="Imobilização", imune="Imune aos efeitos de Teia"):
    """{nome: {"segundos": [...], "na_trava": N}}; na_trava = segundos em que alguem apareceu imune a Teia, sinal de que ela agia"""
    tempo, quando, agia = 0, {}, set()
    for linha in linhas:
        if "UVREF luta" in linha:
            tempo += 2
        elif "DIARIO " in linha:
            resto = linha.split("DIARIO ", 1)[1].rstrip()
            if resto.endswith(": " + preso):
                nome = resto[:-len(preso) - 2].strip()
                if nome in equipe:
                    quando.setdefault(nome, set()).add(tempo)
            elif imune in resto:
                agia.add(tempo)
    return {n: {"segundos": sorted(s), "na_trava": len(s & agia)} for n, s in quando.items()}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for pasta in sys.argv[1:]:
        with open(pasta + "/jogo.log", errors="replace") as f:
            print(pasta, presos(f) or "ninguem preso")

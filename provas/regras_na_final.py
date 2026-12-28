#!/usr/bin/env python3
"""regras_na_final.py - P276: as regras do livro medidas em partida continuam como foram aceitas? (univo-core, 28/12/2026)

Os medir_regras_*.py saem 0 quando MEDEM, mesmo diferente do livro. Aqui a diferença reprova, menos as de ACEITAS, cada uma com o motivo.
Uso: python3 regras_na_final.py COPIA DESTINO --medida combate|vida|sorte|golpe|classe [--so-comparar]
Saída 0 = igual ao livro ou diferença aceita; 1 = diferença nova; 2 = regra sem medida, ou a medição não acabou.
"""
import argparse
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ACEITAS = {  # começo da regra: motivo
    "alvo atordoado": "o motor acerta sem jogada quem não se defende",
    "10% a mais com atributo principal": "o Rafael disse NÃO aos 10% (fala ee80b498, 27/12)",
    "salvamento 40: so o 20 passa": "o motor não dá sucesso automático no 20",
    "salvamento 1: so o 1 falha": "o motor não dá falha automática no 1",
    "salvamento 1 com +10": "o motor não dá falha automática no 1",
    "um nivel por vez": "o motor guarda a experiência inteira",
    "ladrao de 10o nivel le pergaminho": "no jogo a trava é do pergaminho; o ladrão ganha isso no poder Usar Qualquer Item",
    "atacar por tras": "o motor não olha a direção do golpe; a tabela da EET aceita (Combat/1, decisão jogo, 28/12)",
    "Inteligencia 19": "o jogo não tem imunidade a ilusão por atributo, como no original",
    "carregado 1 acima do limite": "o jogo tem uma faixa lenta, a metade do passo, e depois para; a tabela da EET aceita (Encumbrance/1, 28/12)",
    "anao anda": "todas as raças andam igual, como no original; a tabela da EET aceita (Movement/0, 28/12)",
    "halfling anda": "todas as raças andam igual, como no original; a tabela da EET aceita (Movement/0, 28/12)",
}
MINIMO = {"combate": 12, "vida": 10, "sorte": 6, "golpe": 7, "classe": 10}  # linhas da última medição completa: menos que isso é regra que sumiu


def julgar(texto, medida):
    """(saída, [linhas a mostrar])"""
    linhas = [[c.strip() for c in x.split("|", 2)] for x in texto.splitlines() if "| livro:" in x]
    falta = [x for x in linhas if x[0] == "SEM MEDIDA"]
    novas = [x for x in linhas if x[0] == "DIFERENTE" and not any(x[1].startswith(a) for a in ACEITAS)]
    mostra = [f"DIFERENÇA NOVA: {x[1]} | {x[2]}" for x in novas] + [f"SEM MEDIDA: {x[1]}" for x in falta]
    mostra += [f"aceita: {x[1]} ({next(m for a, m in ACEITAS.items() if x[1].startswith(a))})" for x in linhas if x[0] == "DIFERENTE" and x not in novas]
    mostra += [f"medida sem veredito: {x[1]} | {x[2]}" for x in linhas if x[0] == "medido"]
    if len(linhas) < MINIMO[medida]:
        mostra.append(f"SEM PROVA: {len(linhas)} regras lidas, esperadas {MINIMO[medida]}")
    return 1 if novas else 2 if falta or len(linhas) < MINIMO[medida] else 0, mostra


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia")
    ap.add_argument("destino")
    ap.add_argument("--medida", choices=MINIMO, required=True)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    cmd = [sys.executable, str(AQUI / f"medir_regras_{a.medida}.py"), a.copia, a.destino] + ["--so-comparar"] * a.so_comparar
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    print(r.stdout, r.stderr, sep="")
    saida, mostra = julgar(r.stdout, a.medida)
    print(*mostra, sep="\n")
    return saida or (0 if r.returncode == 0 else 2)


if __name__ == "__main__":
    sys.exit(main())

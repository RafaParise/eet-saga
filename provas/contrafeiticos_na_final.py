#!/usr/bin/env python3
"""contrafeiticos_na_final.py - P179 em etapas, na ordem que o provar_contrafeiticos.py pede: censo, casos e niveis, tudo no mesmo DESTINO (28/12/2026: chamado sem o censo, ele cai).

Uso: python3 contrafeiticos_na_final.py COPIA DESTINO [--inteira]
  sem nada   censo, o controle e tres contrafeiticos que nao tinham diferenca em 25/12 (Perfurar Magia, Visao Verdadeira, Raio Rubi), e a regra dos niveis do Dissipar (~15 min)
  --inteira  os 22 contrafeiticos (mais de 1 h). As diferencas com motivo escrito estao no P179-CONTRAFEITICOS.md, em "O que sobra": aqui elas ainda saem 1
Saida 0 = tudo como a regra; 1 = alguma etapa diferente; 2 = falta prova. Censo que nao fecha nao segue: sem ele nada se compara.
"""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
POUCOS = "nada,SPWI608,SPWI609,SPWI704"


def main(argv, roda=subprocess.run):
    if len([a for a in argv if not a.startswith("--")]) != 2 or set(a for a in argv if a.startswith("--")) - {"--inteira"}:
        print(__doc__)
        return 2
    copia, destino = (a for a in argv if not a.startswith("--"))
    Path(destino).mkdir(parents=True, exist_ok=True)
    saidas = []
    for etapa, args in (("censo", ["--casos", "censo"]), ("casos", [] if "--inteira" in argv else ["--casos", POUCOS]), ("niveis", ["--casos", "niveis"])):
        print(f"== {etapa}", flush=True)
        s = roda([sys.executable, "-u", str(AQUI / "provar_contrafeiticos.py"), copia, destino, *args]).returncode
        print(f"== {etapa}: saida {s}", flush=True)
        if etapa == "censo" and not (Path(destino) / "censo.json").is_file():
            return 2
        saidas.append(s)
    return 1 if set(saidas) - {0, 2} else max(saidas)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

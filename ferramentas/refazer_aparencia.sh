#!/bin/bash
# Refaz os corpos e os quatro componentes do univo_aparencia NA ORDEM: tira 3, 2, 1; corpos; poe 0, 1, 2, 3 (o 3 e sempre o ultimo).
# refazer_aparencia.sh COPIA [--sem-corpos]   (~12 min; em systemd-run, sem limite de tempo: cortar o WeiDU no meio estraga a copia). Saida 0 = tudo instalado e conferido.
set -e
cd "$(dirname "$0")"
C=$(realpath "$1"); [[ $(basename "$C") == _prova* ]] || { echo "so numa copia _prova*"; exit 2; }
echo "$(date +%T) tirar"; for x in corpo_fica racas tintas; do python3 gerar_$x.py tirar "$C" --aplicar; done
[ "$2" = --sem-corpos ] || { echo "$(date +%T) corpos"; python3 gerar_corpos.py montar "$C" "$C"; }
for x in aparencias tintas racas corpo_fica; do echo "$(date +%T) $x"; python3 gerar_$x.py instalar "$C" --aplicar; done
for x in aparencias tintas racas corpo_fica; do python3 gerar_$x.py conferir "$C"; done
echo "$(date +%T) TUDO NO LUGAR"

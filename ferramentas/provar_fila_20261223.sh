#!/bin/bash
# Duas provas em fila (mexem na mesma copia, nunca juntas): P65 (~2 min) e os 20 recrutaveis dispensados (~6 min).
# Resultado em ~/.cache/eet-fila/{dupla,dispensados}.txt; a ultima linha e "saida N" (0 = passou).
cd "$(dirname "$0")/.." || exit 1
mkdir -p ~/.cache/eet-fila
C=${COPIA:?passe COPIA=~/Jogos/_prova-NOME}
{ python3 ferramentas/provar_dupla.py $C ~/.cache/eet-fila/dupla --base ~/.cache/eet-prova-volta/base --equipe ~/.cache/eet-p32/consertados/especiais; echo "saida $?"; } > ~/.cache/eet-fila/dupla.txt 2>&1
{ python3 ferramentas/provar_lote.py $C ~/.cache/eet-prova-lote-fora --dispensados; echo "saida $?"; } > ~/.cache/eet-fila/dispensados.txt 2>&1

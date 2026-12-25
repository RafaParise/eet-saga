#!/bin/bash
# P112: cria clicando cinco racas novas, junta as cinco, leva do BG1 ao BG2 e confere ficha e corpo em cada parada. provar_saga_racas.sh COPIA (~12 min; sem outra prova na mesma copia). Saida 0 = tudo certo.
set -e
cd "$(dirname "$0")"
C=$1; Q=(orc:clerigo:f hobgoblin:ladrao:f kobold:clerigo/ladrao:f gnoll:xama:f bugbear:guerreiro/ladrao:f); E=~/.cache/eet-racas-equipe; D=~/Jogos/_fotos-provas/passa-racas
python3 provar_criacao_racas.py "$C" cria --so "${Q[@]}" --juntas 3
python3 provar_criacao_racas.py "$C" cria --equipe "$E"
python3 provar_passagem.py "$C" "$D" --base ~/.cache/eet-prova-volta/base --equipe "$E"
python3 provar_criacao_racas.py "$C" cria --na-saga "$D" --so "${Q[@]}"
echo "SAGA CERTA: cinco racas novas, do BG1 ao BG2, ficha e corpo iguais"

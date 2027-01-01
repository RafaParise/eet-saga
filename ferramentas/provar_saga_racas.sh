#!/bin/bash
# P112, P318: cria clicando as racas novas, junta (ate cinco), leva do BG1 ao BG2 e confere ficha e corpo em cada parada. Saida 0 = tudo certo.
# provar_saga_racas.sh COPIA [CASO...]   (~12 min; sem outra prova na mesma copia; CASO = raca:classe:sexo, padrao as cinco do P112). CRIADAS=PASTA usa as ja criadas em _fotos-provas/PASTA
set -e
cd "$(dirname "$0")"
C=$1; shift; n=racas; Q=("$@")
if [ $# -eq 0 ]; then Q=(orc:clerigo:f hobgoblin:ladrao:f kobold:clerigo/ladrao:f gnoll:xama:f bugbear:guerreiro/ladrao:f); else n=racas-$(printf %s "$*" | md5sum | cut -c1-6); fi
E=~/.cache/eet-$n-equipe; D=~/Jogos/_fotos-provas/passa-$n; P=${CRIADAS:-cria}
[ -n "${CRIADAS:-}" ] || python3 provar_criacao_racas.py "$C" "$P" --so "${Q[@]}" --juntas 1   # tres juntas enchiam a maquina e a criacao nao chegava ao fim (18d, 01/01/2027); uma por vez, 7 de 7
python3 provar_criacao_racas.py "$C" "$P" --equipe "$E" --so "${Q[@]}"
python3 provar_passagem.py "$C" "$D" --base ~/.cache/eet-prova-volta/base --equipe "$E"
python3 provar_criacao_racas.py "$C" "$P" --na-saga "$D" --so "${Q[@]}"
echo "SAGA CERTA: ${#Q[@]} pessoas de raca nova, do BG1 ao BG2, ficha e corpo iguais"

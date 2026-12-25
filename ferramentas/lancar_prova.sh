#!/bin/bash
# lancar_prova.sh NOME PROVA.py COPIA [opcoes] - roda uma prova de jogo fora da sessao (systemd --user), com o save-base e a equipe do Rafael.
# Destino ~/.cache/eet-NOME, saida em ~/.cache/eet-NOME.out (ultima linha "saida N"). Uma prova por copia de cada vez.
set -u
cd "$(dirname "$0")/.." || exit 2
[ $# -ge 3 ] || { sed -n 2,3p "$0"; exit 2; }
if [ "$1" = --dentro ]; then
  shift; nome=$1 prova=$2 copia=$3; shift 3
  EQ=$(find "$HOME/Jogos/_saves-do-windows" -type d -path '*Morte De Gorion*/000000007-(Rafael Parise)-Pr*' | sort | head -1)
  timeout "${TETO:-600}" python3 "ferramentas/$prova" "$copia" "$HOME/.cache/eet-$nome" --base "$HOME/.cache/eet-prova-volta/base" --equipe "$EQ" "$@" > "$HOME/.cache/eet-$nome.out" 2>&1
  echo "saida $?" >> "$HOME/.cache/eet-$nome.out"; exit
fi
[[ $(basename "$3") == _prova* && -d $3 && -f ferramentas/$2 ]] || { echo "so em copia _prova-*, com uma prova que exista"; exit 2; }
exec systemd-run --user --collect --quiet --unit="eet-$1" /usr/bin/bash "$PWD/ferramentas/lancar_prova.sh" --dentro "$@"

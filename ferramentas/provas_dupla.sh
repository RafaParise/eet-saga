#!/bin/bash
# As provas em jogo da classe dupla, numa COPIA, com os argumentos certos (os roteiros soltos de ~/.cache/eet-fila podem sumir).
# Uso: bash ferramentas/provas_dupla.sh instalar 640|630          reinstala o componente do univo_eet na copia
#      bash ferramentas/provas_dupla.sh unidas|pericias|tela|cancelar|arma [--sem-depuracao] [--so-comparar]
# Variaveis: COPIA (padrao ~/Jogos/_prova-companheiros), SAIDA (padrao ~/.cache/eet-fila/NOME). Uma prova por copia de cada vez.
set -u
cd "$(dirname "$0")/.." || exit 2
COPIA=${COPIA:-$HOME/Jogos/_prova-companheiros}
[[ $(basename "$COPIA") == _prova* ]] || { echo "so em copia _prova-*"; exit 2; }
nome=${1:?diga a prova}; shift
if [ "$nome" = instalar ]; then
  cp -r mods/univo_eet/. "$COPIA/univo_eet/" && cd "$COPIA" || exit 2
  exec timeout 170 ./weidu univo_eet/univo_eet.tp2 --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 0 --force-install "${1:?numero}" </dev/null
fi
declare -A PROVA=([unidas]=classes_unidas [pericias]=pericias [tela]=tela_dupla [cancelar]=cancelar_dupla [arma]=arma_proibida)
declare -A PASTA=([cancelar]=cancela)
[ -n "${PROVA[$nome]:-}" ] || { echo "prova desconhecida: $nome"; exit 2; }
EQUIPE=$(find "$HOME/Jogos/_saves-do-windows" -type d -path '*Morte De Gorion*/000000007-(Rafael Parise)-Pr*' | sort | head -1)
[ -d "$EQUIPE" ] || { echo "nao achei o save da equipe"; exit 2; }
exec timeout 280 python3 "ferramentas/provar_${PROVA[$nome]}.py" "$COPIA" "${SAIDA:-$HOME/.cache/eet-fila/${PASTA[$nome]:-$nome}}" \
  --base "$HOME/.cache/eet-prova-volta/base" --equipe "$EQUIPE" "$@"

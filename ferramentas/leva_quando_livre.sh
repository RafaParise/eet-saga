#!/bin/bash
# leva_quando_livre.sh COMPONENTE... - religa a leva sozinha: espera 3 min sem partida e as pastas de SEM="nome nome" sairem, e abre a unidade eet-leva (montar_leva.sh).
# Passadas 2 h (LIMITE=, em voltas de 10 s) segue sem esperar as pastas, nunca com partida aberta; 5 h com partida = desiste. Rodar numa unidade com OUTRO nome (eet-leva-espera).
# SECO=1 so diz o que abriria. Desfazer: systemctl --user stop eet-leva-espera (ou eet-leva).
set -u
{
cd "$(dirname "$0")/.." || exit 2
J=${J:-$HOME/Jogos}; LIMITE=${LIMITE:-720}; PASSO=${PASSO:-10}; CALMA=${CALMA:-18}; JOGO=${JOGO:-BaldursGateII}; n=0; calmo=0
[ $# -gt 0 ] || { echo "uso: leva_quando_livre.sh COMPONENTE..."; exit 2; }
while :; do
  resta=""; for d in ${SEM:-}; do [ ! -e "$J/$d" ] || resta="$resta $d"; done
  [ $n -lt "$LIMITE" ] || resta=""
  if pgrep -x "$JOGO" > /dev/null || [ -n "$resta" ]; then calmo=0; else calmo=$((calmo + 1)); fi
  [ $calmo -lt "$CALMA" ] || break
  [ $n -lt $((LIMITE * 5 / 2)) ] || { echo "PAROU: partida aberta ha tempo demais"; exit 1; }
  [ $((n % 60)) != 0 ] || echo "$(date +%T) espera; restam:${resta:- nenhuma}"
  n=$((n + 1)); sleep "$PASSO"
done
echo "$(date +%T) livre: abre a eet-leva com $*"
[ "${SECO:-0}" = 0 ] || exit 0
systemd-run --user --unit=eet-leva --collect -p WorkingDirectory="$PWD" bash -c 'bash ferramentas/montar_leva.sh "$@" > ~/.cache/eet-audit/leva.log 2>&1' leva "$@"; exit $?
}

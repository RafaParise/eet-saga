#!/bin/bash
# Fila da candidata: espera um servico acabar, monta os componentes pedidos e roda as partidas do familiar e das emboscadas nela (26/12/2026)
# Uso (sempre por systemd-run --user): bash ferramentas/fila_candidata.sh SERVICO_A_ESPERAR COMPONENTE...
fila() {
  cd "$(dirname "$0")/.." || exit 2
  local s=$1 C=~/Jogos/_prova-iwd2ui A=~/.cache/eet-audit E=~/Projetos/univo-core/entregas-eet p; shift
  while systemctl --user is-active -q "$s"; do sleep 10; done
  bash ferramentas/espera_montar_1700.sh "$@" > "$A/candidata-$1.log" 2>&1; echo "FIM saida $?" >> "$A/candidata-$1.log"
  n=$(for c in "$@"; do grep -ciE "^~univo_eet/univo_eet.tp2~ #0 #$c " "$C/WeiDU.log"; done | paste -sd+ | bc)
  [ "$n" = $# ] || { echo "faltou componente: $n de $#; partidas nao rodaram" >> "$A/candidata-$1.log"; exit 1; }
  for p in conversa_familiar emboscadas; do
    ~/.cache/eet-vaga.sh python3 -u "$E/provar_$p.py" "$C" ~/.cache/eet-cand-$p > "$A/cand-$p.log" 2>&1; echo "FIM saida $?" >> "$A/cand-$p.log"
  done
}
fila "$@"; exit

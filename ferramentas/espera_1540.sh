#!/bin/bash
# monta 1540, 1560, 1360 (e o 1570, se a partida do Guello ja saiu 0) por cima da candidata do 1530, so com a volta e a viagem provadas nela
L=~/.cache/eet-audit; C=~/Jogos/_prova-iwd2ui
for _ in $(seq 2500); do grep -q '^FIM' $L/viagem-so.log 2>/dev/null && break; sleep 10; done
grep -q '^FIM saida 0' $L/viagem-so.log 2>/dev/null || { echo "PAROU: volta ou viagem sem prova na candidata"; exit 1; }
pgrep -af "provar_|foto_jogo" | grep -v espera_1540 | grep -qE "_prova-iwd2ui" && { echo "PAROU: ainda ha prova usando a candidata"; exit 1; }
n="1540"; grep -q '^FIM 0' ~/.cache/p1570-guello.out && n="$n 1570"
echo "monta $n 1560 1360"
bash ferramentas/montar_candidata.sh $C $n 1560 1360

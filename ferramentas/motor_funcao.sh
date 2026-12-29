#!/bin/bash
# motor_funcao.sh "TEXTO DO NOME" [DE] [ATE] - mostra uma funcao do executavel do jogo desmontada, com endereco e destino das chamadas (P327, 29/12/2026). So le.
# Ex.: motor_funcao.sh "<CGameSprite::Hide()>:" 1 120      Na 1a vez desmonta o executavel inteiro em ~/.cache/eet-motor.txt (98 MB, ~20 s); apagar o arquivo refaz.
# Listar nomes: grep -oE "^[0-9a-f]+ <CGameSprite::[^>]*>" ~/.cache/eet-motor.txt | grep -i hide
set -u
[ $# -ge 1 ] || { sed -n 2,4p "$0"; exit 2; }
X="$(dirname "$0")/../Baldur's Gate II Enhanced Edition/BaldursGateII"; D=$HOME/.cache/eet-motor.txt
[ -s "$D" ] || { objdump -d -C --no-show-raw-insn "$X" > "$D.tmp" && mv "$D.tmp" "$D"; } || exit 1
awk -v n="$1" 'index($0,n)&&/^0/{p=1} p&&/^$/{exit} p' "$D" | sed -E 's/^ +([0-9a-f]+):\t/\1 /; s/<[^>]*\)\+(0x[0-9a-f]+)>/<+\1>/' | sed -n "${2:-1},${3:-120}p"

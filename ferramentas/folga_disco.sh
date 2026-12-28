#!/bin/bash
# folga_disco.sh - ha disco para montar uma copia inteira? Saida 0 = sim; 1 = nao, e diz o que falta. So le, sem root.
# O df engana no btrfs: apagar copia libera METADADO, que fica reservado e nao aparece como livre (28/12: 8 copias apagadas e o df caiu de 22 para 16 GB).
# DADO = folga nos blocos de dado + nao alocado. METADADO = folga nos blocos de metadado, sem o nao alocado, para nao contar o mesmo espaco duas vezes.
# A montagem inteira de 27/12 deixou 3,05 GB de dado; pede 12 (DADO=), pela sobra do WeiDU ao trocar e pelas outras sessoes. Metadado: pede 8 (META=).
# USO=arquivo le uma medida guardada (teste). Fora do btrfs: df com 25 GB.
set -u
P=${P:-$HOME}
uso=$(if [ -n "${USO:-}" ]; then cat "$USO"; else btrfs filesystem usage -b "$P" 2>/dev/null; fi)
if ! grep -q '^Metadata,' <<< "$uso"; then
  l=$(df --output=avail -BG "$P" | tail -1 | tr -dc 0-9); echo "df: $l GB livres (pede 25)"; [ "${l:-0}" -ge 25 ]; exit $?
fi
read -r d m < <(awk '/Device unallocated/{u=$3} /^(Data|Metadata),/{t=$1; gsub(/.*Size:|Used:|\(.*|,/," "); split($0,a," "); f=a[1]-a[2]; if (t ~ /^Data/) dd+=f; else mm+=f} END{printf "%d %d\n", (dd+u)/1e9, mm/1e9}' <<< "$uso")
echo "dado: $d GB de folga (pede ${DADO:-12}); metadado: $m GB (pede ${META:-8})"
[ "$d" -ge "${DADO:-12}" ] && [ "$m" -ge "${META:-8}" ]

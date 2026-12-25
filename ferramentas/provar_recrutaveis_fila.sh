#!/bin/bash
# provar_recrutaveis_fila.sh COPIA DESTINO [--segunda] - P142: provar_recrutaveis_nivel.py com todos, cinco por partida, uma partida de cada vez (~2,5 min cada).
# Espera a vez se ja ha 3 partidas (o gamescope se chama gamescope-wl: contar pelo jogo) na maquina. Um .txt por grupo em DESTINO e o resumo em DESTINO/resumo.txt; grupo que ja saiu 0 nao se repete (apague o .txt para refazer).
set -u
cd "$(dirname "$0")/.." || exit 2
[ $# -ge 2 ] || { sed -n 2,3p "$0"; exit 2; }
copia=$1 destino=$2; shift 2; mkdir -p "$destino"
mapfile -t nomes < <(python3 ferramentas/provar_recrutaveis_nivel.py "$copia" "$destino" "$@" --listar | grep -vE '^FORA|recrutaveis$' | cut -d' ' -f"$([ $# -gt 0 ] && echo 2 || echo 1)" | grep .)
[ ${#nomes[@]} -gt 0 ] || { echo "nenhum recrutavel na lista"; exit 2; }
for ((i = 0; i < ${#nomes[@]}; i += 5)); do
  g=$(IFS=,; echo "${nomes[*]:i:5}"); saida=$destino/${nomes[i]}.txt
  grep -qx 'saida 0' "$saida" 2>/dev/null && continue
  while [ "$(pgrep -xc BaldursGateII)" -ge 3 ]; do sleep 5; done
  timeout 600 python3 ferramentas/provar_recrutaveis_nivel.py "$copia" "$destino" "$@" --quem "$g" > "$saida" 2>&1
  echo "saida $?" >> "$saida"
done
certos=$(grep -lx 'saida 0' "$destino"/*.txt 2>/dev/null | wc -l)
{ grep -hE '^(SEM PROVA|FORA)|: ' "$destino"/*.txt | grep -v 'recrutaveis certos'; grep -h 'recrutaveis certos' "$destino"/*.txt; } > "$destino/resumo.tmp"; mv "$destino/resumo.tmp" "$destino/resumo.txt"
total=$(( (${#nomes[@]} + 4) / 5 )); echo "grupos em 0: $certos de $total"
[ "$certos" -eq "$total" ]

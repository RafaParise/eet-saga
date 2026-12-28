#!/bin/bash
# bateria_da_leva.sh COPIA DESTINO - da montagem pronta ao fim das partidas, sem ninguem olhando: depois_da_leva.sh (textos, municao, 84 leituras), copia identica em DESTINO e as partidas que faltam (~100, horas).
# So passa adiante com tudo em 0. DESTINO antigo so sai se for uma _prova-final-* sem partida aberta. Resultados em ~/.cache/eet-FINAL (o nome do destino). Rodar de novo continua: a prova que ja vale para estes bytes nao se repete.
set -u
{
cd "$(dirname "$0")/.." || exit 2
C=$(realpath "$1"); D=$HOME/Jogos/$2; [[ $2 == _prova-final-* && $2 != */* ]] || { echo "DESTINO: _prova-final-ALGO"; exit 2; }
export JOGO=$C COPIA=$D
Q=$HOME/.cache/eet-depois bash ferramentas/depois_da_leva.sh "$C" || { echo "PAROU nas leituras"; exit 1; }
export Q=$HOME/.cache/eet-${2#_prova-}
if [ -e "$D" ]; then
  pgrep -af BaldursGateII | grep -qF "$2" && { echo "PAROU: partida aberta em $2"; exit 1; }
  chmod -f u+w "$D/dw_lanthorn"; rm -rf -- "$D"
fi
bash ferramentas/folga_disco.sh || exit 1
bash ferramentas/provar_final.sh copiar || { echo "PAROU na copia"; exit 1; }
bash ferramentas/provar_final.sh jogo faltam; s=$?
echo "$(date +%T) BATERIA saida $s; reprovadas: $(for f in "$Q"/*.saida; do [ "$(cat "$f")" = 0 ] || basename "$f" .saida; done | tr '\n' ' ')"; exit $s
}

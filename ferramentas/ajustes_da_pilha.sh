#!/bin/bash
# ajustes_da_pilha.sh COPIA [--conferir] - refaz o que os nossos scripts gravam por cima dos mods e o WeiDU desfaz ao tirar e repor a pilha (28/12: 14 leituras reprovaram por isso).
# Hora certa: depois dos componentes de baixo e ANTES do 975 (o 1610 le as fichas ja certas; o criaturas_originais.py depois dele tirou a salvaguarda de cinco). Por isso recusa com o 1610 posto.
# Fora daqui de proposito: retratos.py (aplicar de novo devolve ficha velha: voltar pela base, comparar_copias.py) e o guia (missoes.py, no fim do montar_candidata.sh).
# ~2 min. Saida 0 = os quatro aplicados e conferidos. Desfazer: --desfazer de cada um.
set -u
F=$(cd "$(dirname "$0")" && pwd); C=$(realpath "$1"); [[ $C == */Jogos/_prova-* || ${2:-} == --conferir ]] || { echo "so numa copia _prova-*"; exit 2; }
if [ "${2:-}" != --conferir ] && grep -qi '^~univo_eet/univo_eet.tp2~ #0 #1610 ' "$C/WeiDU.log"; then echo "o 1610 ja esta posto: os ajustes vem antes dele"; exit 1; fi
ruim=0
for x in itens_do_iwd criaturas_originais acertos_fichas mapa; do  # itens e criaturas sempre juntos (P149)
  [ "${2:-}" = --conferir ] || python3 "$F/$x.py" "$C" --aplicar < /dev/null | tail -n 1 | cut -c1-200
  python3 "$F/$x.py" "$C" --conferir < /dev/null > /dev/null 2>&1; s=$?; echo "$(date +%T) $x: conferir $s"; [ $s = 0 ] || ruim=1
done
exit $ruim

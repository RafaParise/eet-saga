#!/bin/bash
# Reinstala a interface numa COPIA e tudo o que tem de vir depois dela, na ordem: interface, aparencia (sem corpos), univo_eet do 975 em diante.
# refazer_interface.sh COPIA [--sem-interface] [COMPONENTE...]   (~50 min; em systemd-run. --sem-interface: ela ja entrou, segue dali; COMPONENTE: novos do univo_eet, ex. 1210)
# Saida 0 = a ultima linha e "TUDO saida 0".
cd "$(dirname "$0")" || exit 2
C=$(realpath "$1"); [[ $(basename "$C") == _prova* ]] || { echo "so numa copia _prova*"; exit 2; }
shift; inteira=1; cima=0; [ "$1" = --so-de-cima ] && { cima=1; inteira=0; shift; }  # --so-de-cima: o 690 e a aparencia ja entraram; so repoe a lista do postos.txt (28/12)
 [ "$1" = --sem-interface ] && { inteira=0; shift; }
p() { echo "$(date +%T) $1"; shift; "$@" || { echo "PAROU saida $?"; exit 1; }; }
# os 975 em diante saem ANTES de tudo: com eles postos o WeiDU repunha todos a cada passo (1 h) e o arco do 1070 ficava com o nome da aparencia (25/12)
[ $cima = 1 ] || p tirar-univo_eet bash instalar_na_prova.sh "$C" --tirar
if [ $inteira = 1 ]; then
  echo "$(date +%T) interface"
  S=$(python3 iwd2_ui.py instalar "$C" --aplicar 2>&1); r=$?; echo "$S"
  # a interface por cima apaga a ficha das racas novas, que o passo seguinte repoe: esse aviso sozinho nao e erro (25/12: parou a montagem por ele)
  [ $r = 0 ] || [ "$(grep -v '^$' <<<"$S" | tail -n 1 | grep -c '^ui.menu sem uvRacaInfo')" = 1 ] || { echo "PAROU saida $r"; exit 1; }
fi
[ $cima = 1 ] || p aparencia bash refazer_aparencia.sh "$C" --sem-corpos
lista="975 980 $(cat "$C/univo_eet/postos.txt")"
# retomada: so os que faltam (dar um ja posto o tiraria, com todos os de cima)
[ $cima = 0 ] || lista=$(for n in $(echo $lista "$@" | tr ' ' '\n' | awk '!v[$0]++'); do grep -qi "^~univo_eet/univo_eet.tp2~ #0 #$n " "$C/WeiDU.log" || echo "$n"; done)
[ $cima = 0 ] || set --  # os novos ja estao na lista; os de baixo, no lugar: da-los de novo tiraria a pilha (29/12)
p univo_eet bash instalar_na_prova.sh "$C" $lista "$@"
rm -f "$C/univo_eet/postos.txt"
! grep -qi "^~univo_eet/univo_eet.tp2~ #0 #1360 " "$C/WeiDU.log" || p talentos-conferidos python3 gerar_talentos.py conferir "$C"
p interface-conferida python3 iwd2_ui.py conferir "$C"
echo "$(date +%T) TUDO saida 0"

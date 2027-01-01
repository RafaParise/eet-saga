#!/bin/bash
# partidas_por_cima.sh COPIA DESTINO [--aplicar] - as duas partidas do 2920, com o que esta INSTALADO na copia, sem por nada na hora: a queda do titulo (P401) e a compra do Norte que some das lojas (P289)
# Sem --aplicar so confere e mostra os comandos. Uma de cada vez, na fila de 3 da maquina. OLHAR as fotos taerum, bdwaizah, ribald e sarbar01, e as -comprou.
# Saida 0 = as duas certas; 1 = alguma diferente ou sem prova; 2 = a copia nao serve
set -u
AQUI=$(cd "$(dirname "$0")/.." && pwd); F=$AQUI/ferramentas; E=$HOME/Projetos/univo-core/entregas-eet
[ $# -ge 2 ] || { sed -n 2,4p "$0"; exit 2; }
C=$(realpath "$1"); D=$(realpath -m "$2")
case "$C" in */Jogos/_prova-*) ;; *) echo "so em copia _prova-*"; exit 2;; esac
python3 "$F/por_cima.py" "$C" || { echo "a copia ainda nao tem o 2920: nada a provar"; exit 2; }
ruim=0; APLICAR=0; [ "${3:-}" = --aplicar ] && { APLICAR=1; mkdir -p "$D"; }
p() { local n=$1 s; shift; echo "$n: $*"; [ "$APLICAR" = 1 ] || return 0; "$HOME/.cache/eet-vaga.sh" "$@" > "$D/$n.txt" 2>&1; s=$?; echo "$n: saida $s ($D/$n.txt)"; [ $s = 0 ] || ruim=1; }
p queda python3 "$F/provar_queda.py" "$C" "$D/queda" --instalado
p compra-norte python3 "$E/provar_itens_do_norte.py" "$C" "$D/compra-norte" --tph "$AQUI/mods/univo_eet/lib/itens_do_norte.tph"
exit $ruim

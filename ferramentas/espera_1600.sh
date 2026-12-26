#!/bin/bash
# P174, na _prova-boo, depois da fila do 1590: templos do Icewind Dale na tela sem o 1600 (tem de reprovar) e com ele (tem de passar)
cd "$(dirname "$0")/.." || exit 2
C=~/Jogos/_prova-boo; S=~/.cache/eet-1600; V=~/.cache/eet-vaga.sh; L=~/.cache/eet-audit
for _ in $(seq 2000); do grep -q '^FIM' $L/prova-1590.log && break; sleep 10; done
grep -q '^FIM' $L/prova-1590.log || { echo "PAROU: a fila do 1590 nao acabou"; exit 1; }
grep -qi 'univo_eet.tp2~ #0 #1600 ' $C/WeiDU.log && { echo "a copia ja tem o 1600: sem controle"; exit 2; }
$V python3 ferramentas/provar_templos.py $C $S/antes; echo "ANTES saida $? (certo = 1)"
for _ in $(seq 180); do pgrep -x weidu > /dev/null || break; sleep 5; done
bash ferramentas/instalar_na_prova.sh $C 1600 || { echo "PAROU: 1600 nao instalou"; exit 1; }
python3 ferramentas/templos_iwd.py $C; l=$?; echo "LEITURA saida $l (certo = 0)"
$V python3 ferramentas/provar_templos.py $C $S/depois; s=$?; echo "DEPOIS saida $s (certo = 0)"; exit $((s | l))

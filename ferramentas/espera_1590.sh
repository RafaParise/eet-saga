#!/bin/bash
# P174, na _prova-boo: a Torre de Vigia sem o conserto (tem de reprovar) e com ele (tem de passar); junto, a Mao do P177
cd "$(dirname "$0")/.." || exit 2
C=~/Jogos/_prova-boo; S=~/.cache/eet-1590; V=~/.cache/eet-vaga.sh
grep -qi 'univo_eet.tp2~ #0 #1590 ' $C/WeiDU.log && { echo "a copia ja tem o 1590: sem controle"; exit 2; }
$V python3 ferramentas/provar_gatilhos_iwd.py $C $S/antes --casos vigia,mao; echo "ANTES saida $? (certo = 1: vigia reprovada, mao certa)"
for _ in $(seq 180); do pgrep -x weidu > /dev/null || break; sleep 5; done
bash ferramentas/instalar_na_prova.sh $C 1590 || { echo "PAROU: 1590 nao instalou"; exit 1; }
$V python3 ferramentas/provar_gatilhos_iwd.py $C $S/depois --casos vigia; s=$?; echo "DEPOIS saida $s (certo = 0)"; exit $s

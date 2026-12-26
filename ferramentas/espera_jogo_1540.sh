#!/bin/bash
# bateria de jogo da candidata com o 1540: so depois da montagem e das leituras em 0
L=~/.cache/eet-audit; C=~/Jogos/_prova-iwd2ui
for _ in $(seq 3000); do grep -q '^FIM' $L/candidata-1540.log 2>/dev/null && break; sleep 10; done
grep -q '^FIM saida 0' $L/candidata-1540.log 2>/dev/null || { echo "PAROU: a montagem do 1540 nao saiu 0"; exit 1; }
COPIA=$C JOGO=$C Q=~/.cache/eet-candidata bash ferramentas/provar_final.sh jogo saidas-jogo volta viagem passagem chefes-iwd boo-jogo foruns-jogo sequenciadores alma fimdovale

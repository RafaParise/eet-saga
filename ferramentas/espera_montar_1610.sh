#!/bin/bash
# monta 1620, 1360 e 1610 na candidata, so com a fila candidata-1630 em 0
cd "$(dirname "$0")/.." || exit 2
L=~/.cache/eet-audit/candidata-1630.log; C=~/Jogos/_prova-iwd2ui; E=~/Projetos/univo-core/entregas-eet
for _ in $(seq 3000); do grep -q '^FIM' $L 2>/dev/null && break; sleep 10; done
grep -q '^FIM saida 0' $L || { echo "PAROU: candidata-1630 nao saiu 0"; exit 1; }
pgrep -af "provar_|foto_jogo" | grep -v espera_ | grep -qE "_prova-iwd2ui" && { echo "PAROU: ainda ha prova usando a candidata"; exit 1; }
bash ferramentas/montar_candidata.sh $C 1620 1360 1610; echo "MONTAGEM saida $? (os relatos abertos reprovam: ler a lista)"
python3 $E/salvaguarda_bhaal.py medir $C; a=$?; echo "SALVAGUARDA saida $a"
n=$(grep -cE '^~univo_eet/univo_eet.tp2~ #0 #(1610|1620) ' -i $C/WeiDU.log); echo "COMPONENTES $n de 2"
w=$(grep -c 'cenas_sem:' ~/.cache/eet-audit/weidu-_prova-iwd2ui-1620.log); echo "CENAS avisos $w"
[ $a = 0 ] && [ "$n" = 2 ] && [ "$w" = 0 ]

#!/bin/bash
# monta 1630, 1550, 1580 e 1360 na candidata depois da fila candidata-1600 (que sai 1 so pelos relatos abertos: aqui valem a vigia e os templos)
cd "$(dirname "$0")/.." || exit 2
L=~/.cache/eet-audit/candidata-1600.log; C=~/Jogos/_prova-iwd2ui; E=~/Projetos/univo-core/entregas-eet
for _ in $(seq 3000); do grep -q '^FIM' $L 2>/dev/null && break; sleep 10; done
for n in VIGIA TEMPLOS; do grep -q "^$n saida 0" $L || { echo "PAROU: $n nao saiu 0"; exit 1; }; done
pgrep -af "provar_|foto_jogo" | grep -v espera_ | grep -qE "_prova-iwd2ui" && { echo "PAROU: ainda ha prova usando a candidata"; exit 1; }
bash ferramentas/montar_candidata.sh $C 1630 1550 1580 1360; echo "MONTAGEM saida $? (os relatos abertos reprovam: ler a lista)"
python3 ferramentas/restos_relatos.py $C & a=$!; python3 $E/sem_versao.py $C --leva 3 & b=$!
wait $a; a=$?; wait $b; b=$?; echo "RESTOS saida $a"; echo "PERSEGUICAO saida $b"
n=$(grep -cE '^~univo_eet/univo_eet.tp2~ #0 #(1550|1580|1630) ' -i $C/WeiDU.log); echo "COMPONENTES $n de 3"
[ $((a | b)) = 0 ] && [ "$n" = 3 ]

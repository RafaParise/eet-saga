#!/bin/bash
# monta o 1640 (e o 1610 atras dele, que e o ultimo) na candidata, so com a fila candidata-1610 em FIM e os portoes dela certos
cd "$(dirname "$0")/.." || exit 2
L=~/.cache/eet-audit/candidata-1610.log; C=~/Jogos/_prova-iwd2ui; E=~/Projetos/univo-core/entregas-eet
for _ in $(seq 3000); do grep -q '^FIM' $L 2>/dev/null && break; sleep 10; done
grep -q '^FIM saida 0' $L || { echo "PAROU: candidata-1610 nao saiu 0"; exit 1; }
pgrep -af "provar_|foto_jogo" | grep -v espera_ | grep -qE "_prova-iwd2ui" && { echo "PAROU: ainda ha prova usando a candidata"; exit 1; }
bash ferramentas/montar_candidata.sh $C 1640; echo "MONTAGEM saida $? (os relatos abertos reprovam: ler a lista)"
python3 $E/encapuzados.py medir $C; a=$?; echo "MAGOS saida $a"
python3 $E/salvaguarda_bhaal.py medir $C; b=$?; echo "SALVAGUARDA saida $b"
n=$(grep -cE '^~univo_eet/univo_eet.tp2~ #0 #(1610|1640) ' -i $C/WeiDU.log); echo "COMPONENTES $n de 2"
[ $a = 0 ] && [ $b = 0 ] && [ "$n" = 2 ]

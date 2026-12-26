#!/bin/bash
# monta o 1650 na candidata (e, atras dele, o 1640 e o 1610), so com ela livre
cd "$(dirname "$0")/.." || exit 2
C=~/Jogos/_prova-iwd2ui; E=~/Projetos/univo-core/entregas-eet
pgrep -af "provar_|foto_jogo" | grep -v espera_ | grep -qE "_prova-iwd2ui" && { echo "PAROU: ainda ha prova usando a candidata"; exit 1; }
bash ferramentas/montar_candidata.sh $C 1650; echo "MONTAGEM saida $? (os relatos abertos reprovam: ler a lista)"
r=$(grep -c "name 'UV_CONVIDADOS'" $C/override/ui.menu); echo "RETRATOS $r"
python3 $E/encapuzados.py medir $C; a=$?; echo "MAGOS saida $a"
python3 $E/salvaguarda_bhaal.py medir $C; b=$?; echo "SALVAGUARDA saida $b"
n=$(grep -ciE '^~univo_eet/univo_eet.tp2~ #0 #(1610|1640|1650) ' $C/WeiDU.log); echo "COMPONENTES $n de 3"
[ "$r" = 1 ] && [ $a = 0 ] && [ $b = 0 ] && [ "$n" = 3 ]

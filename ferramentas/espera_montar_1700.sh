#!/bin/bash
# monta 1680, 1650, 1660, 1700, 1710 e 1690 na candidata (e refaz o 1360, o 1640 e o 1610, que ficam entre eles), so com ela livre
cd "$(dirname "$0")/.." || exit 2
C=~/Jogos/_prova-iwd2ui; E=~/Projetos/univo-core/entregas-eet; Q=~/.cache/eet-candidata
pgrep -af "provar_|foto_jogo" | grep -v espera_ | grep -qE "_prova-iwd2ui" && { echo "PAROU: ainda ha prova usando a candidata"; exit 1; }
inicio=$(mktemp)
bash ferramentas/montar_candidata.sh $C ${*:-1680 1650 1660 1700 1710 1690}; echo "MONTAGEM saida $? (os relatos abertos reprovam: ler a lista)"
r=$(grep -c "name 'UV_CONVIDADOS'" $C/override/ui.menu); echo "RETRATOS $r"
python3 $E/encontros_montar.py conferir $C; b=$?; echo "BANDOS saida $b"
python3 ferramentas/sorteio_sem_fim.py $C; s=$?; echo "SORTEIO saida $s"
python3 ferramentas/conferir_passagens.py $C; p=$?; echo "PASSAGENS saida $p"
python3 $E/salvaguarda_bhaal.py medir $C; l=$?; echo "SALVAGUARDA saida $l"
n=$(grep -ciE '^~univo_eet/univo_eet.tp2~ #0 #(1360|1610|1640|1650|1660|1680|1690|1700|1710|1720|1730|1740|1750|1760|1770|1780|1790|1800|1810|1820|1830|1840|1850|1860|1870|1880|1890) ' $C/WeiDU.log); echo "COMPONENTES $n de 27"
novas=$(find $Q -name '*.saida' -newer $inicio | wc -l); echo "LEITURAS desta montagem: $novas (0 = a auditoria nao rodou)"
echo "REPROVADAS: $(find $Q -name '*.saida' -newer $inicio | while read -r f; do [ "$(cat $f)" = 0 ] || basename $f .saida; done | tr '\n' ' ')"; rm -f $inicio
[ "$r" = 1 ] && [ $((b + s + p + l)) = 0 ] && [ "$n" = 27 ] && [ "$novas" -gt 50 ]

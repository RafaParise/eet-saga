#!/bin/bash
# monta 1570, 1590, 1600 e 1360 na candidata, so com as filas de antes em 0; depois joga nela a Torre de Vigia e os templos
cd "$(dirname "$0")/.." || exit 2
L=~/.cache/eet-audit; C=~/Jogos/_prova-iwd2ui; V=~/.cache/eet-vaga.sh
for f in jogo-1540 prova-1590 prova-1600; do
  for _ in $(seq 3000); do grep -q '^FIM' $L/$f.log 2>/dev/null && break; sleep 10; done
  grep -q '^FIM saida 0' $L/$f.log 2>/dev/null || { echo "PAROU: $f nao saiu 0"; exit 1; }
done
pgrep -af "provar_|foto_jogo" | grep -v espera_ | grep -qE "_prova-iwd2ui" && { echo "PAROU: ainda ha prova usando a candidata"; exit 1; }
bash ferramentas/montar_candidata.sh $C 1570 1590 1600 1360; m=$?; echo "MONTAGEM saida $m (os conhecidos abertos reprovam: ler a lista)"
$V python3 ferramentas/provar_gatilhos_iwd.py $C ~/.cache/eet-1600/cand-vigia --casos vigia; a=$?; echo "VIGIA saida $a"
$V python3 ferramentas/provar_templos.py $C ~/.cache/eet-1600/cand-templos; b=$?; echo "TEMPLOS saida $b"
exit $((m | a | b))

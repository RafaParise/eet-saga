#!/bin/bash
# Poe os mesmos componentes nas duas copias gemeas (a que vira a final, com o mod do Luth, e a _prova-zero, sem ele), uma de cada vez, e devolve a grafia.
# A conta pesada so vale pela gemea se as duas tiverem os mesmos componentes na mesma ordem (provar_final.sh, medido()).
# Uso: bash ferramentas/por_nas_gemeas.sh N [N...]            simula: diz o que faria e o que impede
#      bash ferramentas/por_nas_gemeas.sh --aplicar N [N...]
# Desfazer: ./weidu univo_eet/univo_eet.tp2 --force-uninstall N na copia (e grafia_override.py COPIA --aplicar depois). GEMEAS="A B" troca as copias.
set -u
{
cd "$(dirname "$0")/.." || exit 2
faz=0; [ "${1:-}" = --aplicar ] && { faz=1; shift; }
[ $# -gt 0 ] || { sed -n 2,7p "$0"; exit 2; }
J=${JOGOS:-$HOME/Jogos}; G=${GRAFIA:-$HOME/Projetos/univo-core/entregas-eet/grafia_override.py}; I=${INSTALA:-ferramentas/instalar_na_prova.sh}
for c in ${GEMEAS:-_prova-final-s _prova-zero}; do
  C=$J/$c; [ -f "$C/WeiDU.log" ] || { echo "PAROU: nao achei $C"; exit 2; }
  # jogo ou WeiDU com a pasta aberta: gravar por baixo estraga a partida e a copia
  for p in $(pgrep -x "BaldursGateII|weidu"); do [ "$(readlink "/proc/$p/cwd")" != "$(realpath "$C")" ] || { echo "PAROU: o processo $p usa $c"; exit 1; }; done
  livre=$(df --output=avail -k "$C" | tail -1); [ "$livre" -gt "${MINIMO_KB:-3000000}" ] || { echo "PAROU: so $((livre/1024)) MB livres"; exit 1; }
  [ $faz = 1 ] || { echo "$c: poria $* ($((livre/1024)) MB livres)"; continue; }
  echo "$(date +%T) $c: $*"; bash "$I" "$C" "$@"; s=$?
  # a grafia volta mesmo se a instalacao falhou: sem ela o jogo varre a pasta inteira a cada arquivo
  python3 "$G" "$C" --aplicar | tail -1; g=${PIPESTATUS[0]}
  [ $s = 0 ] && [ "$g" = 0 ] || { echo "PAROU: $c, instalacao $s, grafia $g"; exit 1; }
  for n in "$@"; do grep -aqi "^~univo_eet/univo_eet.tp2~ #0 #$n " "$C/WeiDU.log" || { echo "PAROU: o $n nao ficou em $c"; exit 1; }; done
done
[ $faz = 0 ] && echo "simulacao: nada foi gravado" || echo "$(date +%T) FIM gemeas: 0"; exit 0
}

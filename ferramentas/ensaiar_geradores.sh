#!/bin/bash
# Montagem do zero (P84): roda ANTES, num clone, os geradores que o instalar_na_prova.sh chama para os componentes que ainda faltam, sem WeiDU. Acha em minutos o gerador que
# depende de algo que nesta ordem vem depois (1070, 01/01/2027), em vez de descobrir horas adiante. Queda aqui e hipotese: falta tambem o que os componentes do meio poriam.
# Uso: bash ferramentas/ensaiar_geradores.sh ~/Jogos/_prova-zero [N...]     O clone (_prova-ensaio-geradores) e apagado no fim. Registros: ~/.cache/eet-ensaio-geradores/N.txt
# Saida 0 = nenhum caiu; 1 = caiu algum (a lista no fim); 2 = nao comecou.
O=$(realpath "$1"); shift; AQUI=$(cd "$(dirname "$0")/.." && pwd)
case "$O" in */Jogos/_prova-*) ;; *) echo "so copia _prova-*"; exit 2;; esac
C=$HOME/Jogos/_prova-ensaio-geradores; R=$HOME/.cache/eet-ensaio-geradores; mkdir -p "$R"
[ ! -e "$C" ] || { echo "o clone ja existe: $C (outro ensaio rodando?)"; exit 2; }
trap 'chmod -R u+w "$C"; rm -rf -- "$C"' EXIT  # o dw_lanthorn vem com pastas so de leitura
cp -a --reflink=always "$O" "$C" || exit 2
cp -r "$AQUI/mods/univo_eet/." "$C/univo_eet/"
ORDEM=$(sed -n 's/^ORDEM="\([0-9 ]*\)".*/\1/p' "$AQUI/ferramentas/instalar_na_prova.sh")
CASOS=$(sed -n '/^  case \$n in/,/^  esac/p' "$AQUI/ferramentas/instalar_na_prova.sh")
[ -n "$ORDEM" ] && [ -n "$CASOS" ] || { echo "nao li o instalar_na_prova.sh"; exit 2; }
um() {
  t=$SECONDS; ( n=$1; eval "$CASOS" ) > "$R/$1.txt" 2>&1; s=$?
  echo "$1 saida $s ($((SECONDS - t)) s) $([ $s = 0 ] || tail -1 "$R/$1.txt" | cut -c1-200)"
  return $s
}
lista=()
for n in ${*:-$ORDEM}; do
  grep -qE "^ +$n\)" <<< "$CASOS" || continue
  [ $# -gt 0 ] || ! grep -qi "^~univo_eet/univo_eet.tp2~ #0 #$n " "$C/WeiDU.log" || continue
  lista+=("$n")
done
# juntos, conforme a memoria livre (2 GB por gerador, no maximo 4); quem cair repete sozinho no fim, porque alguns leem o que outro gerou
livre=$(awk '/MemAvailable/ {print int($2 / 2000000)}' /proc/meminfo); J=$((livre < 1 ? 1 : livre > 4 ? 4 : livre)); echo "${#lista[@]} geradores, $J por vez"
talvez=$(mktemp)
for n in "${lista[@]}"; do
  while [ "$(jobs -rp | wc -l)" -ge "$J" ]; do wait -n; done
  { um "$n" > "$R/$n.linha" && cat "$R/$n.linha" || echo "$n" >> "$talvez"; } &
done
wait; caiu=()
for n in $(sort -n "$talvez"); do um "$n" || caiu+=("$n"); done
rm -f "$talvez"
echo "FIM: ${#caiu[@]} caiu: ${caiu[*]}"; [ ${#caiu[@]} = 0 ]

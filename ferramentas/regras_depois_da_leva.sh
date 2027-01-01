#!/bin/bash
# regras_depois_da_leva.sh TUDO.txt COPIA NOVA: espera o ACABOU da leva, tira na hora um clone so para a bateria das regras (antes que outra sessao jogue na COPIA) e roda nele o provas_das_regras.py (~4 h)
# Por systemd-run. Saida: a do provas_das_regras.py; 3 = a leva parou no meio; 4 = havia partida na COPIA ou o clone saiu diferente ou sujo (nao serve de prova: apagar e repetir quando as outras sessoes acabarem)
set -u
T=${1:?tudo.txt da leva}; C=${2:?copia}; N=${3:?nome do clone}; cd "$(dirname "$0")/.." || exit 2
[[ $(basename "$C") == _prova* && $(basename "$N") == _prova* && ! -e $N ]] || { echo "as duas se chamam _prova*, e o clone nao pode existir"; exit 2; }
# a montagem do zero (montar_por_cima.py, largar*.sh) acaba com "FIM saida N"; parada no meio so diz "PAROU" ou "montagem saida N". O FIM com a hora na frente e dos passos de dentro: nao vale (01/01/2027)
until grep -qE '^(ACABOU|FIM saida)|PAROU|(FIM|montagem) saida [1-9]' "$T" 2>/dev/null; do sleep 2; done
grep -qE 'PAROU|(FIM|montagem) saida [1-9]' "$T" && { echo "$(date +%T) a montagem parou no meio: sem clone"; exit 3; }
grep -q ' parou em ' "$T" && { echo "$(date +%T) a leva parou no meio: sem clone"; exit 3; }
jogando() { for p in $(pgrep -x BaldursGateII); do [ "$(readlink -f "/proc/$p/cwd")" = "$(readlink -f "$C")" ] && return 0; done; return 1; }
jogando && { echo "$(date +%T) ja havia partida na copia"; exit 4; }
eval "$(grep -m1 '^digital() ' ferramentas/provar_final.sh)"
cp -a --reflink=always "$C" "$N" || exit 4
jogando && { echo "$(date +%T) comecou partida durante o clone: apagar $N e repetir"; exit 4; }
novo=$(find "$N" -type f -newer "$T" | head -3)  # a leva acabou e alguem ja escreveu na copia: resto de prova, mesmo sem partida aberta
[ -z "$novo" ] || { echo "$(date +%T) clone sujo, mais novo que o ACABOU: $novo"; exit 4; }
a=$(digital "$C"); b=$(digital "$N"); [ "$a" = "$b" ] || { echo "$(date +%T) clone diferente da copia: $a $b"; exit 4; }
echo "$(date +%T) clone igual: $N $a"
python3 ferramentas/provas_das_regras.py rodar "$N"; s=$?; echo "$(date +%T) REGRAS saida $s"; exit $s

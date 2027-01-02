#!/bin/bash
# jogo_depois_das_regras.sh JOGO COPIA ESPERA Q - as partidas antigas (passagens, classes, recrutaveis: provar_final.sh jogo) logo depois da bateria das regras, sem ninguem mandar (02/01/2027).
# As duas listas nao se cruzam: a bateria tem 111 provas de regra, e nenhuma destas. ESPERA = arquivo da bateria; comeca quando ele disser "FIM regras", passe ela ou nao.
# So joga com a COPIA identica ao JOGO (a prova numa copia diferente nao vale). Rodar de novo faz so as que faltam. Em systemd-run (~3 h). Saida 0 = todas valem; 1 = ha reprovada; 2 = uso; 4 = copia diferente
set -u
{
F=$(cd "$(dirname "$0")" && pwd); P=${PROVAR:-$F/provar_final.sh}
[ $# = 4 ] && [[ $(basename "$1") == _prova-* && $(basename "$2") == _prova-* && "$1" != "$2" && -d $2 ]] || { sed -n 2,4p "$0"; exit 2; }
export JOGO=$(realpath "$1") COPIA=$(realpath "$2") Q=$4; mkdir -p "$Q"
echo "$(date +%T) espera FIM regras em $3"; until grep -q "FIM regras" "$3" 2>/dev/null; do sleep "${PAUSA:-20}"; done
a=$(bash "$P" digital "$JOGO"); b=$(bash "$P" digital "$COPIA")
[ -n "$a" ] && [ "$a" = "$b" ] || { echo "$(date +%T) FIM jogo saida 4: a copia esta diferente do jogo ($a / $b)"; exit 4; }
echo "$(date +%T) comeca: $(bash "$P" jogo lista)"
bash "$P" jogo faltam; s=$?
ruins=$(for f in "$Q"/*.saida; do [ -e "$f" ] && [ "$(cat "$f")" != 0 ] && basename "$f" .saida; done | tr '\n' ' ')
echo "$(date +%T) reprovadas: $ruins"; echo "$(date +%T) FIM jogo saida $s"; exit $s
}

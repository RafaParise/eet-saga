#!/bin/bash
# provar_extras.sh COPIA PLACAR [NOME...] - partidas que fecham pedido e nao estao na bateria (28/12/2026): P171 save-inicial (~20 min), P145 formas-morrer, P173 monte, P205 escudo-caos, dweomer-nivel e poderes-classe.
# COPIA tem de ser uma _prova-*, identica a versao final. Uma partida por vez, pela eet-vaga. Escreve PLACAR/NOME.saida e NOME.digital (a mesma impressao do provar_final.sh), que o vale_na_final.py le.
# Rodar de novo so repete o que nao vale. Saida 0 = tudo passou; 1 = alguma nao.
set -u
cd "$(dirname "$0")/.." || exit 2
C=$(realpath "$1") || exit 2; Q=$(realpath -m "$2"); shift 2
[[ $(basename "$C") == _prova* && -d $C ]] || { echo "COPIA tem de ser uma _prova-*"; exit 2; }
eval "$(grep -m1 '^digital() ' ferramentas/provar_final.sh)"
BASE=$HOME/.cache/eet-prova-volta/base; eval "$(grep -m1 '^ *EQ=' ferramentas/provar_final.sh)"
[ -d "$BASE" ] && [ -d "$EQ" ] || { echo "falta o save de base ou o da equipe"; exit 2; }
E=$HOME/Projetos/univo-core/entregas-eet; VAGA=$HOME/.cache/eet-vaga.sh; ruim=0; mkdir -p "$Q"
[ $# -gt 0 ] || set -- monte escudo-caos dweomer-nivel poderes-classe poderes-vazios-jogo formas-morrer save-inicial
for n in "$@"; do
  d=$(digital "$C")
  [ "$(cat "$Q/$n.saida" 2>/dev/null)" = 0 ] && [ "$(cat "$Q/$n.digital" 2>/dev/null)" = "$d" ] && { echo "$n: ja vale"; continue; }
  case $n in
    monte)          c=(python3 ferramentas/provar_monte.py "$C" "$Q/$n") ;;
    escudo-caos)    c=(python3 "$E/provar_escudo_caos.py" "$C" "$Q/$n") ;;
    dweomer-nivel)  c=(python3 "$E/provar_dweomer_nivel.py" "$C" "$Q/$n") ;;
    poderes-classe) c=(python3 ferramentas/provar_poderes_classe.py "$C" "$Q/$n") ;;
    poderes-vazios-jogo) c=(python3 ferramentas/provar_poderes_vazios.py "$C" "$Q/$n") ;;
    formas-morrer)  c=(python3 "$E/provar_formas_morrer.py" "$C" "$Q/$n" --base "$BASE" --equipe "$EQ") ;;
    save-inicial)   c=(python3 ferramentas/provar_save_inicial.py "$C" "$Q/$n" --juntos 1) ;;
    *) echo "prova desconhecida: $n"; exit 2 ;;
  esac
  echo "$d" > "$Q/$n.digital"; timeout $((${EET_VAGA_ESPERA:-10800}+3600)) "$VAGA" "${c[@]}" > "$Q/$n.txt" 2>&1; s=$?; echo $s > "$Q/$n.saida"; echo "$(date +%T) $n: saida $s"; [ $s = 0 ] || ruim=1
done
exit $ruim

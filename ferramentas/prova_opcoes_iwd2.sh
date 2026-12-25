#!/bin/bash
# Prova das telas de opcoes do IWD2 (P83) numa copia, tudo clicado: prova_opcoes_iwd2.sh JOGO PASTA telas|grava|fimjogo|fimgraf|inicio|lingua
# telas  = as nove paginas de dentro da partida
# grava  = muda uma opcao de cada pagina, Pronto, reabre: a segunda foto tem de mostrar a mudanca; no fim muda e cancela
# fimjogo, fimgraf = a ultima opcao das listas compridas (as do EEex); fimgraf tambem poe as vozes em Nunca: muda, Pronto, reabre
# inicio = as opcoes do menu inicial e as paginas abertas de la;  lingua = legendas mudadas, cancelar
# Podem rodar juntas, cada uma na sua PASTA. Ponto na foto = 160 + 1,2 x da tela de 800; 1,2 y.
set -e
cd "$(dirname "$0")"
J=$1; D=$2
V=~/Jogos/_fotos-provas/iwd2ui/partida/"000000007-(Abdel)-Prologue Start"
NAO="clique:819,420 espera:0.7"; SIM="clique:967,420 espera:0.7"
GRAF="clique:896,218 espera:1"; SOM="clique:896,254 espera:1"; JOGO="clique:896,290 espera:1"; TECLAS="clique:896,338 espera:1"
case $3 in
telas) SAVE=$V bash foto_iwd2ui.sh "$J" "$D" tecla:o espera:1.5 foto:esc $GRAF foto:graf $NAO $SOM foto:som clique:449,313 espera:1 foto:vozes $NAO $NAO \
  $JOGO foto:jogab clique:315,420 espera:1 foto:mens $NAO clique:463,420 espera:1 foto:pausa $NAO $NAO $TECLAS foto:teclas ;;
grava) SAVE=$V bash foto_iwd2ui.sh "$J" "$D" tecla:o espera:1.5 $GRAF foto:graf1 clique:647,134 espera:0.5 clique:647,170 espera:0.5 foto:graf2 $SIM $GRAF foto:graf3 $NAO \
  $SOM clique:600,97 espera:0.5 foto:som2 clique:449,313 espera:1 clique:647,97 espera:0.3 clique:350,313 espera:0.5 foto:vozes2 $SIM $SIM $SOM foto:som3 clique:449,313 espera:1 foto:vozes3 $NAO $NAO \
  $JOGO clique:647,240 espera:0.3 clique:647,277 espera:0.5 foto:jogab2 clique:315,420 espera:1 clique:647,240 espera:0.5 foto:mens2 $SIM clique:463,420 espera:1 clique:647,97 espera:0.5 foto:pausa2 $SIM $SIM \
  $JOGO foto:jogab3 clique:315,420 espera:1 foto:mens3 $NAO clique:463,420 espera:1 foto:pausa3 clique:647,129 espera:0.5 $NAO clique:463,420 espera:1 foto:pausa4 $NAO $NAO \
  $TECLAS clique:700,170 espera:0.7 foto:tecla2 tecla:k espera:0.7 foto:tecla3 clique:819,420 espera:1 foto:tecla4 ;;
fimjogo) B=$(printf 'clique:675,390 espera:0.1 %.0s' $(seq 45))
  SAVE=$V bash foto_iwd2ui.sh "$J" "$D" tecla:o espera:1.5 $JOGO $B foto:jogo1 clique:647,369 espera:0.5 foto:jogo2 $SIM $JOGO $B foto:jogo3 ;;
fimgraf) G=$(printf 'clique:675,420 espera:0.1 %.0s' $(seq 45))
  SAVE=$V bash foto_iwd2ui.sh "$J" "$D" tecla:o espera:1.5 $GRAF $G foto:graf1 clique:647,415 espera:0.5 foto:graf2 $SIM $GRAF $G foto:graf3 $NAO \
  $SOM clique:449,313 espera:1 clique:350,313 espera:0.5 foto:vozes2 $SIM clique:449,313 espera:1 foto:vozes3 ;;
inicio|lingua)
  P=$(python3 -c "import foto_jogo as f;print(f.MENU)"); D=~/Jogos/_fotos-provas/$D; mkdir -p "$D"
  A="clique:390,469 espera:2"
  [ "$3" = inicio ] && set -- $A foto:opcoes clique:896,97 espera:1 foto:som $NAO clique:896,133 espera:1 foto:graf $NAO clique:896,169 espera:1 foto:jogab clique:860,346 espera:1 foto:teclas $SIM $NAO clique:896,420 espera:1.5 foto:menu \
    || set -- $A clique:896,217 espera:1.5 foto:lingua1 clique:647,420 espera:0.5 foto:lingua2 $NAO foto:opcoes
  timeout 200 python3 foto_jogo.py "$J" "$D" $P "$@" | tail -1
  grep -iE "attempt|invalid token|not found" "$D/jogo.log" || true
  python3 - "$D" $(printf '%s\n' "$@" | sed -n 's/^foto://p') <<'P'
import sys
from PIL import Image
d, *ns = sys.argv[1:]
o = Image.new("RGB", (1920, 540 * ((len(ns) + 1) // 2)))
for i, n in enumerate(ns):
    o.paste(Image.open(f"{d}/{n}.png").convert("RGB").resize((960, 540), 1), (i % 2 * 960, i // 2 * 540))
o.save(f"{d}/folha.png")
P
  ;;
esac

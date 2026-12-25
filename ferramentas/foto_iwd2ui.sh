#!/bin/bash
# Fotos da interface do IWD2 (P83) numa copia, com uma folha de todas: foto_iwd2ui.sh JOGO PASTA passos...
# Entra numa partida nova (o "Pronto" da janela de cores ja no lugar novo) e segue os passos do foto_jogo.py. Saida em ~/Jogos/_fotos-provas/PASTA.
# Ponto na foto = (171 + x da tela de 1024) x 0,9375. Uma rodada por vez.
# Rodada das telas prontas: bash foto_iwd2ui.sh ~/Jogos/_prova-iwd2ui iwd2ui-inv telas
# Console no fim: passos... console:1 foto:x --console "C:Eval(...)"
# Console sem abrir tela depois: fechar com tecla:Escape
# HEROI=PASSOS troca o Abdel por outro da lista de importar. Ex.: HEROI=clique:957,491 (clerigo)
# SAVE=PASTA entra por uma copia dessa partida salva (ou da pasta com varias: carrega a primeira da lista) em vez de criar personagem (mais rapido). Ex.: SAVE="$HOME/Jogos/_fotos-provas/iwd2ui/partida/000000007-(Abdel)-Prologue Start"
set -e
cd "$(dirname "$0")"
J=$1; D=~/Jogos/_fotos-provas/$2; shift 2
[ "$1" = telas ] && set -- tecla:i espera:1.5 foto:inv direito:902,80 espera:1.5 foto:item clique:832,551 espera:1 clique:488,254 espera:1.5 foto:cor \
  clique:451,551 espera:1 tecla:r espera:1.5 foto:ficha1 clique:819,44 espera:0.7 foto:ficha2 clique:918,44 espera:0.7 foto:ficha3 clique:1016,44 espera:0.7 foto:ficha4 \
  clique:537,383 espera:1 foto:info
mkdir -p "$D"
P=$(python3 -c "import foto_jogo as f;print(f.ROTEIROS['interface'].split('foto:jogo')[0].replace('foto:menu','').replace('foto:importar','').replace('clique:544,662 espera:1.2 clique:544,662','foto:criacor clique:832,551 espera:1.2 clique:544,662').replace('clique:957,635','${HEROI:-clique:957,635}'))")
perfil=()
if [ -n "${SAVE:-}" ]; then
  T=$(mktemp -d ~/.cache/iwd2ui-perfil-XXXX); trap 'rm -rf "$T"' EXIT
  mkdir "$T/save"; [ -f "$SAVE/BALDUR.gam" ] && cp -r "$SAVE" "$T/save/" || cp -r "$SAVE"/. "$T/save/"; perfil=(--perfil "$T")
  P="$(python3 -c 'import foto_jogo as f;print(f.MENU)') clique:390,315 espera:2 clique:886,318 espera:4 foto:lista clique:982,121 espera:8"
fi
timeout 280 python3 foto_jogo.py "$J" "$D" "${perfil[@]}" $P "$@" | tail -1
grep -iE "string not found|attempt|invalid token|nao veio" "$D/jogo.log" || true
python3 - "$D" "$@" <<'P'
import sys
from PIL import Image
d = sys.argv[1]
import os
ns = ["lista" if os.environ.get("SAVE") else "criacor"] + [a[5:] for a in sys.argv[2:] if a.startswith("foto:")]
o = Image.new("RGB", (1920, 540 * ((len(ns) + 1) // 2)))
for i, n in enumerate(ns):
    o.paste(Image.open(f"{d}/{n}.png").convert("RGB").resize((960, 540), 1), (i % 2 * 960, i // 2 * 540))
o.save(f"{d}/folha.png")
print(f"{d}/folha.png:", *ns)
P

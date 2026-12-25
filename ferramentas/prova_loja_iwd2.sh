#!/bin/bash
# Fotos da loja com a interface do IWD2 (P83), numa copia: prova_loja_iwd2.sh JOGO PASTA vende|identifica|templo|doa|quarto|bebe|bolsa|rouba
# Rodadas de pastas diferentes podem correr juntas (3 por vez). Ponto da tela de 800x600 do IWD2 = (160 + 1,2x ; 1,2y) na foto.
cd "$(dirname "$0")"
J=$1; D=$2
export SAVE="${SAVE:-$HOME/Jogos/_fotos-provas/iwd2ui/partida/000000007-(Abdel)-Prologue Start}"
c() { echo "clique:$((160 + $1 * 6 / 5)),$(($2 * 6 / 5)) espera:1"; }
abre() { echo "C:Eval('ActionOverride(\"HULL\",StartStore(\"$1\",Player1))')"; }
f() { echo "foto:$1"; }
case $3 in
  vende) L=highhedg; X="C:CreateItem('ring06')"
    P="$(c 250 130) $(c 250 175) $(f marcou) $(c 720 203) $(f comprou) $(c 621 92) $(f tudo) $(c 720 232) $(f vendeu) direito:460,156 espera:1 $(f descr)" ;;
  identifica) L=highhedg; X="C:CreateItem('ring06')"
    P="$(c 64 201) $(f aba) $(c 250 130) $(f marcou) $(c 720 135) $(f feito)" ;;
  templo) L=tem3402; X="C:Eval('ApplyDamage(Player1,5,CRUSHING)')"
    P="$(f abriu) $(c 64 116) $(f p1) $(c 250 130) $(c 720 135) $(f p1b) $(c 64 201) $(f p2) $(c 250 130) $(c 720 135) $(f p2b) $(c 64 286) $(f p3)" ;;
  quarto) L=inn2616; X="C:Eval('ApplyDamage(Player1,5,CRUSHING)')"
    P="$(c 190 228) $(f quarto) $(c 720 135) espera:3 $(f alugou) $(c 64 286) $(c 270 126) $(f bebida) $(c 720 135) $(c 720 135) $(f bebeu) $(c 720 396) espera:2 $(f fechou)" ;;
  doa) L=tem3402; X="C:AddGold(1)"
    P="$(c 270 350) $(c 270 350) $(f mais) $(c 325 397) tecla:End texto:0 espera:1 $(f digitou) $(c 720 135) espera:1.5 $(f doou)" ;;
  bebe) L=inn2616; X="C:AddGold(1)"
    P="$(c 64 286) $(c 270 126) $(f marcou) $(c 720 135) $(c 720 135) $(c 720 135) $(f bebeu) $(c 270 126) $(c 720 396) espera:2 $(f fechou)" ;;
  bolsa) L=; X="C:CreateItem('ring06')"
    P="tecla:Escape espera:1 tecla:i espera:1.5 $(f inv) direito:483,428 espera:1.5 $(f arca) $(c 401 459) espera:2 $(f abriu) $(c 250 130) $(c 621 92) $(c 720 232) $(f guardou) $(c 355 92) $(c 720 203) $(f tirou) $(c 720 396) espera:2 $(f fechou)" ;;
  rouba) L=inn2616; X="C:Eval('ChangeClass(Player1,THIEF)')"
    P="$(c 64 201) $(c 250 130) $(f marcou) $(c 720 261) espera:2 $(f roubou)" ;;
  *) sed -n 2,3p "$0"; exit 2 ;;
esac
Y=$([ -n "$L" ] && abre $L || echo "C:CreateItem('uvarca')")
bash foto_iwd2ui.sh "$J" "$D" console:1 espera:0.7 console:2 espera:0.7 console:3 espera:2.5 $P --console "C:AddGold(5000)" --console "$X" --console "$Y"

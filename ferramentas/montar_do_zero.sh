#!/bin/bash
# montar_do_zero.sh base|conferir - a montagem do zero, sem o mod Subrace (P84). Parte 1: a BASE, da foto da EET-iwd anterior ao PPE ate o 970, em ~/Jogos/EET-zero. Nunca toca no jogo instalado nem em copia de prova.
# A foto (76 componentes) e igual, um a um, ao comeco do WeiDU.log das levas; dali em diante a ordem e a do instalar_mods.py, conferida no fim contra a leva LEVA (padrao _prova-leva20).
# A base pronta serve para qualquer montagem: a parte de cima (975 em diante) entra numa copia dela. ~7 h (so o SCS levou 4 h 25 em 23/12), em systemd-run. Retoma de onde parou: rodar de novo.
# ESPERA="ARQ|TEXTO": so comeca quando ARQ tiver uma linha com TEXTO (o WeiDU conta como partida na vaga). Um passo atras: instalar_mods.py --base ~/Jogos/EET-zero --desfazer. Tudo: apagar a EET-zero.
# ATE=passo: ensaio curto, so ate ele. Saida 0 = base inteira, na ordem da leva.
set -u
tudo() {
cd "$(dirname "$0")/.." || exit 2
I=$HOME/Jogos/EET-iwd; Z=${ZERO:-$HOME/Jogos/EET-zero}; FOTO=${FOTO:-$I/_fotos/eet-ANTES-ppe-20261223-111157}; LEVA=${LEVA:-$HOME/Jogos/_prova-leva20}
diz() { echo "$(date +%T) $*"; }
comps() { LC_ALL=C grep -a '^~' "$1/WeiDU.log" | LC_ALL=C sed -E 's/^(~[^~]+~) #[0-9]+ #([0-9]+).*/\L\1 \2/'; }
# a leva ate o 970, sem o que o P84 tira (Subrace, 740, 750) e com as nossas sub-racas no lugar dele. Dentro de um mesmo mod a ordem dos numeros e a do WeiDU: por isso o nostalgia 70/80 nao conta
esperado() { comps "$LEVA" | sed '/^~univo_eet\/univo_eet.tp2~ 970$/q' | sed -E 's/^~subrace\/subrace.tp2~ 200$/~univo_subracas\/univo_subracas.tp2~ 0/; /^~univo_eet\/univo_eet.tp2~ 7[45]0$/d'; }
nostalgia() { sed -E 's/^(~nostalgiapack.*~) (70|80)$/\1 70ou80/'; }
conferir() { diff <(esperado | nostalgia) <(comps "$Z/eet" | nostalgia) && diz "ORDEM igual a da $(basename "$LEVA"), $(comps "$Z/eet" | wc -l) componentes"; }
case "${1:-}" in
conferir) conferir; exit $?;;
base) ;;
*) sed -n 2,7p "$0"; exit 2;;
esac
if [ -n "${ESPERA:-}" ]; then diz "espero '${ESPERA#*|}' em ${ESPERA%%|*}"; until grep -qF "${ESPERA#*|}" "${ESPERA%%|*}"; do sleep 20; done; fi
if [ ! -e "$Z/eet" ]; then
  bash ferramentas/folga_disco.sh || { diz "PAROU: falta disco"; exit 1; }
  diff <(comps "$FOTO") <(comps "$LEVA" | head -n "$(comps "$FOTO" | wc -l)") || { diz "PAROU: a foto nao e o comeco da leva"; exit 1; }
  mkdir -p "$Z" && cp -a --reflink=always "$I/_instaladores" "$Z/_instaladores" && rm -rf "$Z/_instaladores"/univo-* "$Z/_instaladores/continuidade" && cp -a --reflink=always "$FOTO" "$Z/eet.parte" && mv "$Z/eet.parte" "$Z/eet" || { diz "PAROU: copia"; exit 1; }
  diz "foto copiada"
fi
for ate in ${ATE:-univo-espera a7-banter univo-950}; do  # cada parada poe em portugues o que os mods trouxeram em ingles
  python3 ferramentas/instalar_mods.py --base "$Z" --idioma pt_BR --sem-teste --minimo-gb 6 --ate $ate --aplicar; s=$?; diz "ATE $ate saida $s"; [ $s = 0 ] || { diz "FIM saida $s"; exit $s; }
done
[ -z "${ATE:-}" ] || { diz "FIM saida 0 (ensaio ate $ATE)"; exit 0; }
conferir; s=$?; diz "FIM saida $s"; exit $s
}
tudo "$@"

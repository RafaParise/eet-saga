#!/bin/bash
# fechar_zero.sh COPIA TUDO: o que falta entre a montagem do zero acabada e a marca "zero-pronta", que solta a auditoria e as provas (01/01/2027).
# Antes era uma lista de seis passos na memoria de quem estivesse na sessao. Nada aqui reinstala a interface: isso apagaria a chamada dos retratos dos convidados e a ficha das racas novas.
#   1 espera TUDO dizer "FIM saida 0"; parada de montagem = saida 3
#   2 espera os de POR_CIMA estarem no univo_eet.tp2 da main (quem junta o ramo e gente; o 2850 com a rodada 7 em 0)
#   3 poe por cima, de uma vez, os que a copia ainda nao tem
#   4 fonte das telas igual ao do projeto; menu conferido; textos aplicados e conferidos de novo; grafia do override; fonte velho na copia = nenhum
# So cria ~/.cache/eet-por-cima/zero-pronta com tudo em 0. Rodar de novo retoma. Desfazer: apagar a marca (e a COPIA-antes volta os de POR_CIMA).
set -u
{
[ $# = 2 ] && [[ $(realpath "$1") == */Jogos/_prova-* ]] || { echo "uso: fechar_zero.sh ~/Jogos/_prova-X TUDO.txt"; exit 2; }
F=$(cd "$(dirname "$0")" && pwd); G=${FECHAR_FERRAMENTAS:-$F}; N=${FECHAR_MODS:-$F/../mods}; M=$N/univo_eet; C=$(realpath "$1"); T=$2; MARCA=${FECHAR_MARCA:-$HOME/.cache/eet-por-cima/zero-pronta}; P=${FECHAR_PAUSA:-10}
parou() { echo "$(date +%T) PAROU: $*"; exit 1; }
POR_CIMA="2850 2860 2865 2870 2880 2890 2900 2910 2920 2930 2940 2950 2960 2970 2980 2985 3000 3010"
falta() { for n in $POR_CIMA; do grep -qi "^~univo_eet/univo_eet.tp2~ #0 #$n " "$C/WeiDU.log" || echo "$n"; done; }
echo "$(date +%T) espera a montagem"
until grep -qE '^([0-9:]{8} )?FIM saida|PAROU|montagem saida [1-9]' "$T" 2>/dev/null; do sleep "$P"; done
grep -qE 'PAROU|(FIM|montagem) saida [1-9]' "$T" && { echo "a montagem parou"; exit 3; }
echo "$(date +%T) espera na main: $POR_CIMA"
for n in $POR_CIMA; do until grep -q "DESIGNATED $n " "$M/univo_eet.tp2"; do sleep "$P"; done; done
if [ -n "$(falta)" ]; then bash "$G/por_por_cima.sh" "$C" $(falta) || echo "$(date +%T) por_por_cima reprovou leitura: ver acima"; fi   # numa chamada so: ela recusa a segunda, porque a COPIA-antes ja existe
[ -z "$(falta)" ] || parou "nao entrou: $(falta | tr '\n' ' ')"
for l in m_uvtale.lua m_uvapar.lua; do
  a=$(find "$M/lib" "$N/univo_aparencia" -iname "$l" 2>/dev/null | head -1); b=$(find "$C/override" -iname "$l" | head -1)
  [ -n "$a" ] && [ -n "$b" ] || parou "nao achei $l (fonte '$a', copia '$b')"
  cmp -s "$a" "$b" || parou "$l da copia e diferente do fonte"
done
python3 "$G/iwd2_ui.py" conferir "$C" || parou "o menu nao confere"
python3 "$G/corrigir_textos.py" "$C" --aplicar || parou "os textos nao entraram"
python3 "$G/corrigir_textos.py" "$C" --conferir || parou "os textos nao conferem"
# sem a grafia que o motor pede, cada arquivo custa uma varredura da pasta inteira: a tela de criacao levou 8 s em vez de 2 (01/01/2027)
python3 "${FECHAR_GRAFIA:-$HOME/Projetos/univo-core/entregas-eet/grafia_override.py}" "$C" --aplicar | tail -n 1; [ "${PIPESTATUS[0]}" = 0 ] || parou "a grafia do override"
v=$(LC_ALL=C diff -rq "$M" "$C/univo_eet" | grep '^Files ' | grep -v '\.md '); [ -z "$v" ] || { echo "$v"; parou "fonte velho na copia (componente instalado antes do conserto)"; }
echo "FIM saida 0" > "$MARCA"; echo "$(date +%T) FIM: marca criada"; exit 0   # a linha e o que o regras_depois_da_leva.sh espera, e a hora dela separa clone limpo de sujo
}

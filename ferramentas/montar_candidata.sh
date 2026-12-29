#!/bin/bash
# Depois do refazer_interface.sh ("TUDO saida 0"): leva a COPIA ate a candidata inteira e confere, sem mao no meio.
# montar_candidata.sh COPIA [COMPONENTE...]     componentes novos do univo_eet (ex.: 1270 1280); depois sub-racas (P84), pintura de item (P127) e de bolsa (P198), textos (P19) e as conferencias de leitura.
# Pode repetir: cada passo reinstala por cima. ESPERA=ARQ: aguarda a ultima linha desse arquivo dizer "TUDO saida 0" (ate 2 h; "PAROU" desiste).
# DESDE=textos: os mods ja estao postos; refaz so textos, guia, grafia e conferencias.
# Saida 0 = tudo instalado; as conferencias que falharem saem listadas no fim (resultado em Q, padrao ~/.cache/eet-candidata) e a saida e 1.
set -u
tudo() {
F=$(cd "$(dirname "$0")" && pwd); C=$(realpath "$1"); shift
[[ $C == */Jogos/_prova-* ]] || { echo "so numa copia _prova-*"; exit 2; }
E=$HOME/Projetos/univo-core/entregas-eet; export Q=${Q:-$HOME/.cache/eet-candidata}
if [ -n "${ESPERA:-}" ]; then
  for _ in $(seq 720); do tail -n 1 "$ESPERA" | grep -q 'TUDO saida 0' && break; tail -n 1 "$ESPERA" | grep -q '^PAROU' && break; sleep 10; done
  tail -n 1 "$ESPERA" | grep -q 'TUDO saida 0' || { echo "PAROU: a montagem de antes nao acabou certa"; exit 1; }
fi
p() { echo "$(date +%T) $1"; shift; "$@" || { echo "PAROU saida $?"; exit 1; }; }
mod() { (cd "$C" && ./weidu "$1/$1.tp2" --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 0 --force-install 0 </dev/null) > "$HOME/.cache/eet-audit/weidu-$(basename "$C")-$1.log" 2>&1; }
# com a grafia do motor o WeiDU nao acha TRIGGER.IDS e rele a pasta de 55 mil nomes a cada consulta: 1 roteiro levava 25 a 45 s, contra 1,2 s (univo-core, 26/12). Volta aqui, refaz no fim
p "grafia: de volta a do WeiDU enquanto monta" python3 "$E/grafia_override.py" "$C" --desfazer
if [ "${DESDE:-}" != textos ]; then
[ $# = 0 ] || p "univo_eet $*" bash "$F/instalar_na_prova.sh" "$C" "$@"
# ja postas e com os mesmos arquivos: nao reinstala. Reinstalar no meio da pilha repoe tudo o que veio depois (so o 1250 sao 11 mil arquivos), ~23 min por rodada (25/12)
if grep -qi '^~univo_subracas/univo_subracas.tp2~ #0 #0 ' "$C/WeiDU.log" && diff -rq -x backup "$E/univo_subracas" "$C/univo_subracas" > /dev/null; then
  echo "$(date +%T) sub-racas: iguais, ficam como estao"
else
  p "sub-racas, arquivos" cp -r "$E/univo_subracas" "$C/"
  p "sub-racas" mod univo_subracas
fi
p "pintura de item, gerar" python3 "$E/gerar_pintura_item.py" montar "$C"
p "pintura de item" mod univo_item
p "pintura de bolsa, gerar" python3 "$E/gerar_pintura_bolsa.py" montar "$C"
p "pintura de bolsa" mod univo_bolsa
# a pasta na copia diz que ela ja os teve; o refazer_candidata.sh os tira antes de mexer na interface (28/12)
if [ -d "$C/univo_modelos" ] && ! grep -qi '^~univo_modelos/univo_modelos.tp2~ #0 #0 ' "$C/WeiDU.log"; then
  p "16 corpos (P104)" python3 "$E/modelos_por_cima.py" instalar "$C" --aplicar
fi
fi
for _ in $(seq 180); do pgrep -x weidu > /dev/null || break; sleep 5; done # o corrigir_textos.py recusa com WeiDU de outra sessao aberto (parou a de 25/12, 21h53)
p "textos" python3 "$F/corrigir_textos.py" "$C" --aplicar
p "guia de missoes (P184), com os numeros de texto desta montagem" python3 "$F/missoes.py" "$C" --aplicar
p "grafia do override (P197), sempre o ultimo: o WeiDU regrava na grafia do mod" python3 "$E/grafia_override.py" "$C" --aplicar
echo "$(date +%T) INSTALADO"
# o jogo tem de chegar ao menu: em 26/12 todas as leituras deram 0 numa candidata que parava num erro de Lua antes dele
mkdir -p "$Q"; "$HOME/.cache/eet-vaga.sh" python3 "$F/foto_jogo.py" "$C" "$Q/abre" $(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import foto_jogo; print(foto_jogo.MENU)' "$F") foto:menu > "$Q/abre.txt" 2>&1; abre=$?
echo "abre: saida $abre"
[ "${SEM_LEITURA:-0}" = 0 ] || { echo "sem leitura: quem fecha a leva le"; exit $abre; }
JOGO=$C bash "$F/provar_final.sh" leitura; r=$?; [ $abre = 0 ] || r=1
python3 "$E/gerar_pintura_bolsa.py" conferir "$C" || r=1
echo "$(date +%T) TUDO saida $r"; exit $r
}
tudo "$@"

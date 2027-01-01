#!/bin/bash
# testar_tudo.sh - TODOS os testes da versao final sem ninguem por perto (pedido do Rafael, 24/12/2026).
# Ordem: testes dos scripts, leituras, provas em jogo que faltam (tres copias ao mesmo tempo, repetindo o que falhar uma vez), campanhas, auditoria.
# Uso: bash ferramentas/testar_tudo.sh              roda aqui (~40 min se o jogo mudou; poucos minutos se nao mudou)
#      bash ferramentas/testar_tudo.sh --fundo      o mesmo, fora do terminal (unidade eet-testes)
#      bash ferramentas/testar_tudo.sh --se-mudou   sai na hora se todas as provas ja valem para o jogo de agora (o timer da madrugada usa este)
#      bash ferramentas/testar_tudo.sh --ver        o ultimo resultado
# So mexe nas copias _prova-final-m, -n e -o. Resultado em ~/.cache/eet-final/TUDO.txt e um aviso na tela. Saida 0 = tudo passou.
set -u
cd "$(dirname "$0")/.." || exit 2
Q=$HOME/.cache/eet-final; T=$Q/TUDO.txt; JOGO=$HOME/Jogos/EET-iwd/eet; LETRAS="m n o"; mkdir -p "$Q"
copia() { echo "$HOME/Jogos/_prova-final-$1"; }
case "${1:-}" in
--ver) cat "$T"; exit ;;
--fundo) exec systemd-run --user --collect --quiet --unit=eet-testes --setenv=PATH="$PATH" /usr/bin/bash "$PWD/ferramentas/testar_tudo.sh" ;;
--se-mudou|"") ;;
*) sed -n 2,9p "$0"; exit 2 ;;
esac
exec 9> "$Q/tudo.trava"; flock -n 9 || { echo "ja ha um teste geral rodando"; exit 0; }
faltam() { COPIA=$(copia m) bash ferramentas/provar_final.sh jogo lista; }
espera_livre() { # filas antigas e o jogo aberto pelo Rafael: espera ate 12 h, nunca fecha nada dele
  local fim=$((SECONDS + 43200)) p c dele
  while [ $SECONDS -lt $fim ]; do
    dele=0; for p in $(pgrep -x BaldursGateII); do c=$(readlink "/proc/$p/cwd"); case "$c" in */_prova*) ;; *) dele=1 ;; esac; done
    systemctl --user --quiet is-active eet-bat-m eet-bat-n eet-bat-o && dele=1
    [ $dele = 0 ] && return 0; sleep 30; done; return 1; }
[ -d "$JOGO" ] || { echo "sem o jogo em $JOGO"; exit 2; }
[ "${1:-}" = --se-mudou ] && [ -z "$(faltam)" ] && bash ferramentas/provar_final.sh pesadas falta > /dev/null && { echo "nada mudou: todas as provas valem"; exit 0; }
ruim=0; : > "$T.novo"
diz() { echo "$(date +%H:%M) $*" | tee -a "$T.novo"; }
passo() { local n=$1 s; shift; "$@" > "$Q/tudo-$n.txt" 2>&1; s=$?; [ $s = 0 ] && diz "$n: passou" || { diz "$n: FALHOU (saida $s; $Q/tudo-$n.txt)"; ruim=1; }; return $s; }
espera_livre || { diz "maquina ocupada por 12 h: nada foi testado"; mv "$T.novo" "$T"; exit 2; }
# prazo 900 s: test_classes_do_livro levou 223 com a maquina cheia. Pelo pytest, que roda os dois estilos: "python3 arquivo" saia 0 sem executar nada em 395 dos 529 (01/01/2027). Arquivo sem teste nenhum sai 5 e reprova. Cada um com a sua pasta temporaria: juntos, um apagava a do outro
testes() { mkdir -p "$Q/testes-tmp"; printf '%s\n' ferramentas/test_*.py | xargs -P 4 -I{} sh -c 'n=$(basename "$1"); timeout 900 python3 -m pytest -q -p no:cacheprovider --basetemp "$2/testes-tmp/$n" "$1" >"$2/teste-$n.txt" 2>&1 || { echo "falhou: $1"; exit 1; }' _ {} "$Q"; }
passo testes-dos-scripts testes
passo leituras bash ferramentas/provar_final.sh leitura
for vez in 1 2; do
  lista=$(faltam | tr ' ' '\n' | grep -vx quadros); [ -n "$lista" ] || break
  i=0; declare -A fila=()
  for x in $lista; do set -- $LETRAS; shift $((i % 3)); fila[$1]+=" $x"; i=$((i + 1)); done
  for c in $LETRAS; do
    [ -n "${fila[$c]:-}" ] || continue
    if [ -d "$(copia $c)" ]; then python3 ferramentas/igualar_copia.py "$JOGO" "$(copia $c)" --aplicar >> "$Q/tudo-copias.txt" 2>&1
    else COPIA=$(copia $c) bash ferramentas/provar_final.sh copiar >> "$Q/tudo-copias.txt" 2>&1; fi || { diz "copia $c: FALHOU"; ruim=1; continue; }
    COPIA=$(copia $c) bash ferramentas/provar_final.sh jogo ${fila[$c]} > "$Q/tudo-fila-$c.txt" 2>&1 &
  done; wait
  diz "provas em jogo, rodada $vez: $(echo $lista | wc -w) pedidas, ainda faltam: $(faltam)"
done
if faltam | grep -qw quadros; then # mede quadros por segundo: sozinha, com a maquina livre
  python3 ferramentas/igualar_copia.py "$JOGO" "$(copia m)" --aplicar >> "$Q/tudo-copias.txt" 2>&1
  passo quadros env COPIA="$(copia m)" bash ferramentas/provar_final.sh jogo quadros
fi
if espera_livre; then passo campanhas bash ferramentas/provar_final.sh jogo campanhas
  # a conta da equipe com itens leva a maquina inteira: so se ainda nao vale para o jogo de agora, e por ultimo
  bash ferramentas/provar_final.sh pesadas falta > /dev/null || passo pesadas bash ferramentas/provar_final.sh pesadas
else diz "campanhas e pesadas: SEM PROVA, maquina ocupada por 12 h"; ruim=1; fi
resto=$(faltam); [ -z "$resto" ] && diz "provas em jogo: todas valem" || { diz "provas em jogo que NAO passaram: $resto"; ruim=1; }
passo auditoria python3 ferramentas/auditar_tudo.py
[ $ruim = 0 ] && diz "RESULTADO: tudo passou" || diz "RESULTADO: ha falha (linhas acima)"
mv "$T.novo" "$T"
notify-send -a "Baldur's Gate (EET)" "Testes do jogo" "$(tail -1 "$T")" 2>/dev/null
exit $ruim

#!/bin/bash
# leva_na_copia.sh COPIA [--aplicar] - a proxima leva numa copia ja fechada (02/01/2027): vozes do Desperados, textos tardios e os componentes que faltam (fechar_zero.sh, com as leituras).
# Sem --aplicar diz o que faria. Rodar por systemd-run (20 a 40 min). A COPIA-antes, que o por_por_cima.sh cria no meio, ja tem as vozes e os textos; para tirar estes: ./weidu --uninstall das vozes e textos_tardios.py --desfazer.
# Marca: ~/.cache/eet-por-cima/leva-pronta (LEVA_MARCA=). Ultima linha: "FIM leva-na-copia saida N". Nao escreve o "FIM leva" que a conta pesada espera: isso e depois do Luth e de ler as leituras.
set -u
{
F=$(cd "$(dirname "$0")" && pwd); C=$(realpath "${1:?COPIA}"); V=${LEVA_VOZES:-$HOME/Jogos/EET/_instaladores/vozes-desperados/vozes_desperados}; export FECHAR_MARCA=${LEVA_MARCA:-$HOME/.cache/eet-por-cima/leva-pronta}
fim() { echo "$(date +%T) FIM leva-na-copia saida $1${2:+: $2}"; exit "$1"; }
[[ $C == */Jogos/_prova-* && -f $C/WeiDU.log ]] || fim 2 "so em copia _prova-*"
[ ! -e "$C-antes" ] || fim 2 "$C-antes ja existe: renomear antes"
[ -f "$V/vozes_desperados.tp2" ] || fim 2 "falta $V"
tem_vozes() { grep -qi '^~vozes_desperados/' "$C/WeiDU.log"; }
if [ "${2:-}" != --aplicar ]; then tem_vozes && echo "vozes: ja tem" || echo "vozes: a instalar"; python3 "$F/textos_tardios.py" "$C"; fim 0 simulacao; fi
pgrep -af "provar_|foto_jogo|weidu " | grep -qF "$(basename "$C") " && fim 1 "ha prova ou montagem usando $C"
rm -f "$FECHAR_MARCA"
if ! tem_vozes; then
  cp -r "$V" "$C/" || fim 1 "copiar as vozes"
  (cd "$C" && ./weidu vozes_desperados/vozes_desperados.tp2 --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 1 --force-install 0 </dev/null) > "$HOME/.cache/eet-audit/weidu-vozes.log" 2>&1 || fim 1 "weidu das vozes: ver ~/.cache/eet-audit/weidu-vozes.log"
fi
python3 "$F/vozes_desperados.py" --conferir "$C" || fim 1 "as vozes nao conferem"
python3 "$F/textos_tardios.py" "$C" --aplicar || fim 1 "textos tardios"
T=$(mktemp); echo "FIM saida 0" > "$T"
bash "$F/fechar_zero.sh" "$C" "$T"; r=$?; rm -f "$T"
python3 "$F/textos_tardios.py" "$C" --conferir || r=1
fim $r
}

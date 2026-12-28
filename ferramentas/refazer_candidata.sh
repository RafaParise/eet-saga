#!/bin/bash
# Candidata pronta que precisa de interface nova: tira os mods de cima, refaz a interface com os componentes novos do univo_eet e monta de novo ate as conferencias.
# refazer_candidata.sh COPIA [COMPONENTE...]     (~1 h 30; em systemd-run). ESPERA=UNIDADE: aguarda essa unidade do systemd acabar. EXIGE="ARQ|TEXTO": so parte se ARQ tiver uma linha que seja TEXTO.
# SO_DE_CIMA=1: os COMPONENTES sao novos e do fim da pilha (2020, 2030...): nao toca na interface nem nos outros do univo_eet; so tira e repoe os cinco mods de cima (28/12).
# Os de cima (sub-racas, pintura de item e de bolsa) saem antes: com eles postos o WeiDU os repunha a cada passo. O montar_candidata.sh os poe de volta. Saida: a dele.
set -u
tudo() { # numa funcao o bash le o arquivo inteiro antes: editar com ele rodando nao estraga
F=$(cd "$(dirname "$0")" && pwd); C=$(realpath "$1"); shift
[[ $C == */Jogos/_prova-* ]] || { echo "so numa copia _prova-*"; exit 2; }
while [ -n "${ESPERA:-}" ] && systemctl --user is-active -q "$ESPERA"; do sleep 10; done
if [ -n "${EXIGE:-}" ] && ! grep -qxF "${EXIGE#*|}" "${EXIGE%%|*}"; then echo "PAROU: falta '${EXIGE#*|}' em ${EXIGE%%|*}"; exit 1; fi
# com a grafia do motor cada roteiro que o WeiDU repoe leva 25 a 45 s em vez de 1,2 (27/12: 5 min e ainda na bolsa). O montar_candidata.sh a refaz no fim
echo "$(date +%T) grafia: de volta a do WeiDU enquanto monta"
python3 "$HOME/Projetos/univo-core/entregas-eet/grafia_override.py" "$C" --desfazer || { echo "PAROU: a grafia nao voltou"; exit 1; }
# banterpack e mapa-mundi perdiam os textos ao serem repostos (28/12)
python3 "$F/textos_convertidos.py" "$C" || { echo "PAROU: textos convertidos"; exit 1; }
python3 "$F/acentos_dobrados.py" "$C" --aplicar || { echo "PAROU: acentos"; exit 1; }
# os do univo_eet que ficaram por cima da pintura e da bolsa saem primeiro; os outros, so antes das sub-racas. A lista fica em postos.txt, e o refazer_interface.sh os repoe
bash "$F/instalar_na_prova.sh" "$C" --tirar --de-cima || { echo "PAROU: os de cima nao sairam"; exit 1; }
for m in univo_municao univo_modelos univo_bolsa univo_item univo_subracas; do # os 16 corpos ficam por cima da bolsa: saem primeiro (28/12)
  # com o 1250 por cima, tirar as sub-racas repunha 11 mil arquivos, ~20 min (26/12)
  [ $m != univo_subracas ] || [ "${SO_DE_CIMA:-0}" = 1 ] || bash "$F/instalar_na_prova.sh" "$C" --tirar || { echo "PAROU: o univo_eet nao saiu"; exit 1; }
  grep -qi "^~$m/$m.tp2~ #0 #0 " "$C/WeiDU.log" || continue
  echo "$(date +%T) tirar $m"
  (cd "$C" && ./weidu "$m/$m.tp2" --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 0 --force-uninstall 0 </dev/null) > "$HOME/.cache/eet-audit/weidu-$(basename "$C")-tirar-$m.log" 2>&1
  ! grep -qi "^~$m/$m.tp2~ #0 #0 " "$C/WeiDU.log" || { echo "PAROU: o $m nao saiu"; exit 1; }
done
if [ "${SO_DE_CIMA:-0}" = 1 ]; then  # o que o --de-cima tirou volta junto dos novos
  set -- $(cat "$C/univo_eet/postos.txt" 2>/dev/null) "$@"; bash "$F/instalar_na_prova.sh" "$C" "$@" || { echo "PAROU: univo_eet $*"; exit 1; }
  rm -f "$C/univo_eet/postos.txt"; exec bash "$F/montar_candidata.sh" "$C"
fi
L=$HOME/.cache/eet-refazer-$(basename "$C").out
bash "$F/refazer_interface.sh" "$C" "$@" 2>&1 | tee "$L"
tail -n 1 "$L" | grep -q 'TUDO saida 0' || { echo "PAROU: a interface nao acabou certa"; exit 1; }
exec bash "$F/montar_candidata.sh" "$C"
}
tudo "$@"

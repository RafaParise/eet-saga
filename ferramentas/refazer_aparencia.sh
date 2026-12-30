#!/bin/bash
# Refaz os corpos e os quatro componentes do univo_aparencia NA ORDEM: tira 3, 2, 1 e 0 de uma vez; corpos; poe 0, 1, 2, 3 (o 3 e sempre o ultimo).
# refazer_aparencia.sh COPIA [--sem-corpos]   (em systemd-run, sem limite de tempo: cortar o WeiDU no meio estraga a copia). Saida 0 = tudo instalado e conferido.
# O univo_modelos exige o UVCORPO.spl do 3: sem ele o WeiDU nao o devolve (30/12, a copia ficou com um componente a menos e calada). Por isso ele volta por ultimo, se estava la.
# Tirar um componente do meio da pilha remonta TODOS os que vieram depois (144 em 30/12, mais de meia hora): por isso os quatro saem numa chamada so do WeiDU, e nao um de cada vez.
set -e
cd "$(dirname "$0")"
C=$(realpath "$1"); [[ $(basename "$C") == _prova* ]] || { echo "so numa copia _prova*"; exit 2; }
posto() { grep -qiE "^~univo_aparencia/univo_aparencia.tp2~ #0 #$1 " "$C/WeiDU.log"; }
modelos() { grep -qiE '^~univo_modelos/univo_modelos.tp2~ #0 #0 ' "$C/WeiDU.log"; }
tinha=; if modelos; then tinha=1; fi
fora=(); for n in 3 2 1 0; do if posto $n; then fora+=(--force-uninstall $n); fi; done
echo "$(date +%T) tirar ${fora[*]}"
[ ${#fora[@]} -eq 0 ] || (cd "$C" && ./weidu univo_aparencia/univo_aparencia.tp2 --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 0 "${fora[@]}" </dev/null) > "${TIRAR_LOG:-/dev/null}" 2>&1 || true
for n in 3 2 1 0; do if posto $n; then echo "nao tirou o $n"; exit 1; fi; done
[ "${2:-}" = --sem-corpos ] || { echo "$(date +%T) corpos"; python3 gerar_corpos.py montar "$C" "$C"; }
for x in aparencias tintas racas corpo_fica; do echo "$(date +%T) $x"; python3 gerar_$x.py instalar "$C" --aplicar; done
for x in aparencias tintas racas corpo_fica; do python3 gerar_$x.py conferir "$C"; done
if [ -n "$tinha" ] && ! modelos; then
  echo "$(date +%T) modelos"
  (cd "$C" && ./weidu univo_modelos/univo_modelos.tp2 --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 0 --force-install 0 </dev/null) > "${MODELOS_LOG:-/dev/null}" 2>&1 || true
  modelos || { echo "o univo_modelos nao voltou"; exit 1; }
fi
echo "$(date +%T) TUDO NO LUGAR"

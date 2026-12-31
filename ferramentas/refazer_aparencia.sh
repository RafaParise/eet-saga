#!/bin/bash
# Refaz os corpos e os quatro componentes do univo_aparencia NA ORDEM: tira 3, 2, 1 e 0 de uma vez; corpos; poe 0, 1, 2, 3 (o 3 e sempre o ultimo).
# refazer_aparencia.sh COPIA --so-tirar: so tira os quatro. ANTES de gerar o 2190: com ela por baixo, o numero das linhas do splprot cresce a cada volta (leva 18c, 31/12). Diz quem caiu junto (DEVOLVER da volta).
# refazer_aparencia.sh COPIA [--sem-corpos]   (em systemd-run, sem limite de tempo: cortar o WeiDU no meio estraga a copia). Saida 0 = tudo instalado e conferido.
# Quem depende dela cai junto e o WeiDU nao devolve (30/12: o univo_modelos quer o UVCORPO.spl do 3; o 2320 do univo_eet quer o UVOESC.spl do 2). Por isso o que havia e anotado antes e o que
# faltar no fim volta por ultimo, na ordem do log; faltando um, reprova. Se a queda foi numa rodada anterior: DEVOLVER="mod.tp2:numero ..." diz o que ja nao esta no log.
# Tirar um componente do meio da pilha remonta TODOS os que vieram depois (144 em 30/12, mais de meia hora): por isso os quatro saem numa chamada so do WeiDU, e nao um de cada vez.
set -e
cd "$(dirname "$0")"
C=$(realpath "$1"); [[ $(basename "$C") == _prova* ]] || { echo "so numa copia _prova*"; exit 2; }
posto() { grep -aqiE "^~univo_aparencia/univo_aparencia.tp2~ #0 #$1 " "$C/WeiDU.log"; }
# -a: o log tem nome de componente em latin-1, e sem ele o grep cala como se fosse binario
outros() { LC_ALL=C grep -a '^~' "$C/WeiDU.log" | LC_ALL=C grep -avi '^~univo_aparencia/' | LC_ALL=C sed -E 's/^~([^~]+)~ #([0-9]+) #([0-9]+).*/\L\1\E \2 \3/'; }
tinha=$(outros; for x in $DEVOLVER; do echo "${x%:*} 0 ${x##*:}"; done)
python3 gerar_corpo_fica.py cabe "$C" || { echo "nada foi tirado"; exit 1; }  # antes das horas de retirada (30/12: a leva 17 tem exatamente os 14 estados)
python3 linhas_fixas.py reservar "$C" --aplicar  # a linha do splprot que o 3 criou sai do meio: sem a vaga, "nivel > n" vira "nivel <= n" (30/12)
fora=(); for n in 3 2 1 0; do if posto $n; then fora+=(--force-uninstall $n); fi; done
echo "$(date +%T) tirar ${fora[*]}"
[ ${#fora[@]} -eq 0 ] || (cd "$C" && ./weidu univo_aparencia/univo_aparencia.tp2 --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 0 "${fora[@]}" </dev/null) > "${TIRAR_LOG:-/dev/null}" 2>&1 || true
for n in 3 2 1 0; do if posto $n; then echo "nao tirou o $n"; exit 1; fi; done
if [ "${2:-}" = --so-tirar ]; then echo "tirada; caiu junto: $(grep -vxFf <(outros) <<< "$tinha" | tr '\n' ';')"; exit 0; fi
[ "${2:-}" = --sem-corpos ] || { echo "$(date +%T) corpos"; python3 gerar_corpos.py montar "$C" "$C"; }
for x in aparencias tintas racas corpo_fica; do echo "$(date +%T) $x"; python3 gerar_$x.py instalar "$C" --aplicar; done
for x in aparencias tintas racas corpo_fica; do python3 gerar_$x.py conferir "$C"; done
falta() { grep -vxFf <(outros) <<< "$tinha" || true; }
while read -r tp lingua num <&3; do
  [ -n "$tp" ] || continue
  f=$(cd "$C" && find . -maxdepth 2 -ipath "./$tp" | head -1); [ -n "$f" ] || { echo "nao achei o $tp"; exit 1; }
  echo "$(date +%T) devolve ${f#./} $num"
  if [ "$tp" = univo_modelos/univo_modelos.tp2 ]; then  # leva a lista INTEIRA da janela: o pacote velho por cima tirava dela os corpos novos (30/12). Montar de novo, com estas ferramentas
    m() { EET_FERRAMENTAS="$PWD" python3 "${EET_MODELOS:-$HOME/Projetos/univo-core/entregas-eet/modelos_por_cima.py}" "$@"; }
    m montar "$C" && m instalar "$C" --aplicar && m conferir "$C" || { echo "o univo_modelos nao voltou certo"; exit 1; }
    continue
  fi
  (cd "$C" && ./weidu "${f#./}" --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language "$lingua" --force-install "$num" </dev/null) >> "${DEVOLVER_LOG:-/dev/null}" 2>&1 || true
done 3< <(falta)
resto=$(falta); [ -z "$resto" ] || { echo "nao voltou: $resto"; exit 1; }
python3 linhas_fixas.py conferir "$C" || { echo "o splprot saiu do lugar"; exit 1; }
if grep -aqi '^~univo_municao/' "$C/WeiDU.log"; then echo "AVISO: a municao foi feita para os corpos de antes: refazer (pacote_da_municao.py) antes de olhar arma na mao"; fi
echo "$(date +%T) TUDO NO LUGAR"

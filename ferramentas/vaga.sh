#!/bin/bash
# vaga.sh COMANDO...: roda uma prova que abre o jogo, com no maximo 3 partidas na maquina, 2 com a troca quase cheia (todas as sessoes; ~/.cache/eet-vaga.sh aponta para ca).
# Reserva de verdade (25/12: a versao que so contava deixou 5 entrarem juntas): 3 lugares por flock e uma porta unica, que so abre para o
# proximo quando a partida de quem entrou ja aparece. Quem abre o jogo sem passar por aqui continua contado pelo pgrep. Sem vaga em 3 h (EET_VAGA_ESPERA, em segundos): saida 3, a prova NAO aconteceu (31/12: com 8 na fila, 50 min era pouco).
# Prova que ja esta dentro de uma vaga (EET_VAGA_DENTRO) nao pede outra: roda direto.
# O corpo fica entre chaves: o bash le tudo antes de comecar, e editar com gente na fila nao a estraga (01/01/2027: tres esperas rodaram um pedaco de comentario). Mesmo assim, gravar em arquivo novo e trocar com mv.
{
case "${1:-}" in ""|-*) echo "uso: vaga.sh COMANDO...   ('${1:-}' nao e comando; nada entrou na fila)"; exit 2;; esac
[ -z "${EET_VAGA_DENTRO:-}" ] || exec "$@"
export EET_VAGA_DENTRO=1
L=${EET_VAGA_DIR:-$HOME/.cache/eet-vaga}; J=${EET_VAGA_JOGO:-BaldursGateII}; P=${EET_VAGA_PAUSA:-5}; mkdir -p "$L"; T=${EET_VAGA_ESPERA:-10800}; fim=$((SECONDS+T))
partidas() { pgrep -xc "$J"; }
instalando() { pgrep -xc "${EET_VAGA_WEIDU:-weidu}"; } # cada WeiDU conta como uma partida (28/12: 3 partidas e um WeiDU de 633 MB encheram a memoria e a troca)
M=${EET_VAGA_MEMINFO:-/proc/meminfo}
memoria() { awk '/^MemAvailable/{exit !($2>2300000)}' "$M"; }
limite() { awk '/^SwapTotal/{t=$2} /^SwapFree/{l=$2} END{print (t>0 && l<500000) ? 2 : 3}' "$M"; } # 30/12, pedido dele: 28 processos mortos por falta de memoria em 7 dias, com a troca cheia. Quem ja entrou fica
tv() { ls "${EET_VAGA_REDE:-/sys/class/net}" | grep -q '^p2p-wl'; } # o Rafael com a TV sem fio ligada nesta maquina: o video dela sai do mesmo chip que as fotos das provas (29/12, pedido do a12)
if tv; then echo "TV sem fio ligada: espera desde $(date +%T)"; ate=$((SECONDS+${EET_VAGA_TV:-21600})); while tv && [ $SECONDS -lt $ate ]; do sleep "$P"; done; tv && { echo "TV ligada ha 6 h: sem vaga"; exit 3; }; fim=$((SECONDS+T)); fi
sleep $((P*2)) # solta a vaga para as outras sessoes entre uma prova e outra
exec 8>"$L/porta"
flock -w "$T" 8 || { echo "sem vaga em $((T/60)) min"; exit 3; }
lugar=
while [ $SECONDS -lt $fim ]; do
  if [ $(($(partidas)+$(instalando))) -lt $(limite) ] && memoria; then
    for i in 1 2 3; do exec 9>"$L/lugar$i"; flock -n 9 && { lugar=$i; break; }; done
    [ -n "$lugar" ] && break
  fi
  sleep "$P"
done
[ -n "$lugar" ] || { echo "sem vaga em $((T/60)) min"; exit 3; }
antes=$(partidas); echo "vaga as $(date +%T)"
"$@" 8>&- 9>&- & f=$!
trap 'kill $f 2>/dev/null' TERM INT
for _ in $(seq 12); do [ "$(partidas)" -gt "$antes" ] && break; kill -0 $f 2>/dev/null || break; sleep "$P"; done
flock -u 8; exec 8>&-
wait $f; s=$?; echo "saida $s as $(date +%T)"; exit $s
}

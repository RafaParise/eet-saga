#!/bin/bash
# onde_demora.sh COPIA DESTINO PASSOS...: abre o jogo pelo foto_jogo.py e, assim que a foto "antes" sai, tira a pilha do jogo a cada 0,3 s
# por 12 s. O resumo diz em que funcao do motor (ou biblioteca nossa) ele passou o tempo. PASSOS tem de ter "foto:antes" logo antes do clique lento.
# Nasceu da demora da tela de criacao (01/01/2027: 2 s na final, mais de 9 na copia nova). Pede vaga: ~/.cache/eet-vaga.sh bash ferramentas/onde_demora.sh ...
[ $# -ge 3 ] || { echo "uso: onde_demora.sh COPIA DESTINO PASSOS..."; exit 2; }
cd "$(dirname "$0")/.." || exit 2
C=$(realpath "$1"); D=$2; shift 2; mkdir -p "$D"; rm -f "$D"/antes.png "$D"/pilha-*.txt
python3 ferramentas/foto_jogo.py "$C" "$D" --sem-depuracao "$@" > "$D/foto.txt" 2>&1 & f=$!
while kill -0 $f 2>/dev/null && [ ! -s "$D/antes.png" ]; do sleep 0.1; done
[ -s "$D/antes.png" ] || { echo "a foto 'antes' nao saiu:"; tail -n 5 "$D/foto.txt"; exit 2; }
p=; for q in $(pgrep -x BaldursGateII); do [ "$(readlink /proc/$q/cwd)" = "$C" ] && p=$q; done
[ -n "$p" ] || { echo "nao achei o jogo desta copia"; wait $f; exit 2; }
t0=$(date +%s%N); n=0
while kill -0 $p 2>/dev/null && [ $(( ($(date +%s%N)-t0)/1000000 )) -lt 12000 ]; do
  n=$((n+1)); ms=$(( ($(date +%s%N)-t0)/1000000 ))
  eu-stack -1 -p $p > "$D/pilha-$(printf %05d $ms).txt" 2>/dev/null; sleep 0.3
done
wait $f
echo "$n pilhas; funcoes do fio principal (quantas pilhas passaram por cada uma):"
cat "$D"/pilha-*.txt | sed 's/^#[0-9]* *0x[0-9a-f]* *//' | sort | uniq -c | sort -rn | head -n 45

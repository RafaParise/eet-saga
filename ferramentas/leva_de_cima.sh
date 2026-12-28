#!/bin/bash
# leva_de_cima.sh DESTINO COMPONENTE... - leva curta: clona a versao final e poe componentes NOVOS do fim da pilha (2020, 2030...), sem desmontar os de baixo. Interface e pilha do meio ficam como estao.
# DE= de onde clona (padrao ~/Jogos/EET-iwd/eet; so le). Quem muda componente do meio ou de baixo usa o montar_leva.sh (~3 h).
# Passos: folga de disco, sem WeiDU nem falta de memoria; clone; refazer_candidata.sh com SO_DE_CIMA=1; depois_da_leva.sh (textos, municao, leituras); o que mudou contra DE. Em systemd-run.
# Saida 0 = "FIM saida 0": posta e com as leituras em 0. Desfazer: apagar DESTINO.
set -u
{
cd "$(dirname "$0")/.." || exit 2
C=$1; shift; DE=$(realpath "${DE:-$HOME/Jogos/EET-iwd/eet}"); N=$(basename "$C"); export Q=${Q:-$HOME/.cache/eet-$N}
[[ $C == "$HOME"/Jogos/_prova-* && $# -gt 0 ]] || { sed -n 2,5p "$0"; exit 2; }
[ ! -e "$C" ] || { echo "PAROU: $C ja existe"; exit 2; }
calmo=0; for _ in $(seq 1080); do
  if ! pgrep -x weidu > /dev/null && [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -ge 2500 ] && bash ferramentas/folga_disco.sh > /dev/null; then calmo=$((calmo + 1)); else calmo=0; fi
  [ $calmo -lt 3 ] || break; sleep 10; done
[ $calmo -ge 3 ] || { echo "PAROU: 3 h sem folga de disco, de memoria ou com WeiDU de outra sessao"; exit 1; }
mkdir -p "$Q"; echo "$(date +%T) clone de $DE"; cp -a --reflink=always "$DE" "$C" || exit 2
SO_DE_CIMA=1 bash ferramentas/refazer_candidata.sh "$C" "$@"; m=$?; echo "$(date +%T) MONTAGEM saida $m (1 com INSTALADO = leitura a olhar; a municao ainda nao entrou)"
for n in "$@"; do grep -qi "^~univo_eet/univo_eet.tp2~ #0 #$n " "$C/WeiDU.log" || { echo "FIM saida 1: falta o $n"; exit 1; }; done
Q=$Q/depois bash ferramentas/depois_da_leva.sh "$C"; d=$?
python3 ferramentas/comparar_copias.py "$DE" "$C" > "$Q/comparar.txt" 2>&1; python3 ferramentas/textos_da_base.py "$DE" "$C" > "$Q/textos.txt" 2>&1; tail -n 2 "$Q/comparar.txt" "$Q/textos.txt" | cut -c1-200
diff <(grep -oiE '^~[^~]+~ #[0-9]+ #[0-9]+' "$DE/WeiDU.log" | tr a-z A-Z | sort) <(grep -oiE '^~[^~]+~ #[0-9]+ #[0-9]+' "$C/WeiDU.log" | tr a-z A-Z | sort) | grep '^[<>]'
echo "$(date +%T) FIM saida $d"; exit $d
}

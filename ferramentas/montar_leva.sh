#!/bin/bash
# montar_leva.sh [--simular] COMPONENTE... - monta a leva seguinte inteira em ~/Jogos/_prova-congelada, a partir de DE (padrao ~/Jogos/_prova-1980), e audita (congelar.sh).
# COMPONENTE: os de baixo da pilha (antes do 975) que mudaram na fonte, ex.: 690 830 850 910. Os outros o congelar.sh repoe sozinho, ja com a fonte nova.
# Antes: leva resultados velhos deste projeto para o SSD Kodak (um .tar por pasta, comparado arquivo a arquivo antes de sair daqui) ate haver 25 GB, e espera nenhum WeiDU aberto e 2,5 GB de RAM.
# Desfazer: apagar a _prova-congelada; voltar uma pasta: tar -xf SSD/NOME.tar -C ~/.cache. ~3 h, em systemd-run. Saida 0 = "FIM saida 0" do congelar.sh.
set -u
{
cd "$(dirname "$0")/.." || exit 2
sim=0; [ "${1:-}" = --simular ] && { sim=1; shift; }
SSD=${SSD:-/run/media/$USER/KODAK-DADOS/parise-backups/eet/resultados-velhos}; B=${B:-$HOME/.cache}
VELHOS=${VELHOS:-eet-candidata-antes-1300 eet-candidata-antes-1320 eet-cong-jogo eet-final-ANTES-troca eet-faixa-b eet-p104}
livre() { df --output=avail -BG "$HOME" | tail -1 | tr -dc 0-9; }
echo "$(date +%T) livres: $(livre) GB"
for d in $VELHOS; do
  [ "$(livre)" -lt "${ALVO:-25}" ] || break
  [ -d "$B/$d" ] || continue
  [ $sim = 0 ] || { echo "levaria $d ($(du -sm "$B/$d" | cut -f1) MB)"; continue; }
  mkdir -p "$SSD" || { echo "PAROU: SSD Kodak fora"; exit 1; }
  [ ! -e "$SSD/$d.tar" ] || { echo "PAROU: $SSD/$d.tar ja existe"; exit 1; }
  tar -cf "$SSD/$d.tar" -C "$B" "$d" && sync -f "$SSD/$d.tar" && tar -df "$SSD/$d.tar" -C "$B" || { echo "PAROU: a copia de $d nao confere; nada saiu daqui"; exit 1; }
  rm -rf -- "${B:?}/$d"; echo "$(date +%T) $d no SSD, conferida; livres: $(livre) GB"
done
[ $sim = 0 ] || { echo "montaria de ${DE:-$HOME/Jogos/_prova-1980} com: $*"; exit 0; }
[ "${SO_ESPACO:-0}" = 0 ] || exit 0
# o df nao conta os metadados do btrfs: com ~80 copias eles passam de 60 GB (DUP), e sem bloco livre a pasta pessoal inteira pode virar so leitura (28/12)
meta=$(btrfs filesystem usage -b "$HOME" 2>/dev/null | awk '/Device unallocated/{u=$3} /^Metadata,/{gsub(/[^0-9 ]/," "); m=$1-$2} END{printf "%d", (u/2+m)/1e9}')
[ "${meta:-0}" -ge "${META:-8}" ] || { echo "PAROU: so ${meta:-?} GB de folga para metadados (pede ${META:-8}): apagar copias _prova-* velhas"; exit 1; }
calmo=0; for _ in $(seq 1080); do
  if ! pgrep -x weidu > /dev/null && [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -ge 2500 ]; then calmo=$((calmo + 1)); else calmo=0; fi
  [ $calmo -lt 6 ] || break; sleep 10; done
[ $calmo -ge 6 ] || { echo "PAROU: 3 h sem folga de memoria ou com WeiDU de outra sessao"; exit 1; }
export DE=${DE:-$HOME/Jogos/_prova-1980} Q=${Q:-$HOME/.cache/eet-leva}
bash ferramentas/congelar.sh "$@"; exit $?
}

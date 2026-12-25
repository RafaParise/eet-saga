#!/bin/bash
# vigiar_instalacao.sh BASE [--trocar]: vigia a unidade da base (nome da pasta em minusculas: eet-saga, eet-iwd) ate ela acabar, falhar ou ficar 30 min sem gravar registro (22/12/2026).
# --trocar: antes, espera o proximo "ok:" (divisa entre passos), para o instalador e recomeca, para ele ler a lista nova de componentes.
# Roda fora da conversa:  systemd-run --user --unit=eet-vigia --collect (ver memoria/ESTADO.md). Resultado: BASE/vigia.out, ultima linha
# TERMINOU ou NAO TERMINOU. So le e reinicia essa unidade; nunca mata WeiDU.
B=${1:?falta a BASE}; U=$(basename "$B" | tr A-Z a-z); O=$B/instalar.out; P=$(cd "$(dirname "$0")/.." && pwd)
exec >>"$B/vigia.out" 2>&1
echo "== $(date '+%F %T') vigia ligada ${2:-}"
fim() { echo "$(date '+%F %T') $1"; grep '^== \|ok:\|PAROU' "$O" | tail -4 | cut -c1-300; df -h --output=avail "$B" | tail -1
  if grep -q "Pronto ate 'continuidade'" "$O"; then R=TERMINOU; else R="NAO TERMINOU"; fi; echo "$R"
  notify-send "$U: $R" "$1" 2>/dev/null; [ "$R" = TERMINOU ]; exit; }
if [ "${2:-}" = --trocar ]; then
  n=$(grep -c 'ok: ' "$O")
  while [ "$(grep -c 'ok: ' "$O")" = "$n" ]; do
    systemctl --user is-active -q "$U" || fim "a unidade parou sozinha antes da troca"; sleep 0.5; done
  if pgrep -x weidu >/dev/null; then echo "WeiDU ja aberto: NAO troquei; a lista em uso e a velha"
  else
    systemctl --user stop "$U"; sleep 2; echo "$(date +%T) trocado depois de: $(grep 'ok: ' "$O" | tail -1)"
    systemd-run --user --unit="$U" --collect -p WorkingDirectory="$P" -E PATH="$PATH" -E DISPLAY="$DISPLAY" -E WAYLAND_DISPLAY="$WAYLAND_DISPLAY" \
      -E XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" -p StandardOutput=append:"$O" -p StandardError=append:"$O" \
      /usr/bin/python3 -u ferramentas/instalar_mods.py --base "$B" --idioma pt_BR --minimo-gb 6 --aplicar
    sleep 20
  fi
fi
while systemctl --user is-active -q "$U"; do
  f=$(ls -t "$B"/weidu-mods-*.log "$B"/teste-mods-*.log "$O" | head -1); i=$(( $(date +%s) - $(stat -c %Y "$f") ))
  [ $i -gt 1800 ] && fim "SEM CRESCER ha $i s: $f (a unidade segue ativa)"; sleep 20
done
fim "a unidade $U acabou"

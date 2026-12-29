#!/bin/bash
# congelar.sh [COMPONENTE...] - a versao final sai daqui: copia nova da candidata, montada INTEIRA de novo (interface, todos os componentes, textos, grafia) e auditada.
# So anda se ~/Jogos/_prova-congelada nao existir e o folga_disco.sh deixar. ~1 h 30, em systemd-run. Saida 0 = tudo posto e nenhuma leitura reprovada.
# Desfazer: apagar a _prova-congelada; a candidata nao e tocada.
set -u
{
cd "$(dirname "$0")/.." || exit 2
export DE=${DE:-$HOME/Jogos/_prova-iwd2ui}; C=$HOME/Jogos/_prova-congelada; export Q=${Q:-$HOME/.cache/eet-congelada}; E=$HOME/Projetos/univo-core/entregas-eet
retomar=${RETOMAR:-0}  # RETOMAR=1: a copia parou depois dos componentes de baixo e foi acertada a mao; segue dali
[ $retomar = 1 ] || [ ! -e "$C" ] || { echo "PAROU: $C ja existe"; exit 2; }
bash ferramentas/folga_disco.sh || { echo "PAROU: falta disco"; exit 2; }
pgrep -af "provar_|foto_jogo|weidu " | grep -qF "$(basename "$DE")" && { echo "PAROU: ainda ha prova ou montagem usando $DE"; exit 1; }
antes=$(grep -c '^~' "$DE/WeiDU.log"); mkdir -p "$Q"; rm -f "$Q"/*.saida
[ $retomar = 1 ] || { echo "$(date +%T) copia"; cp -a --reflink=always "$DE" "$C" || exit 2; }
if [ $retomar = 1 ]; then bash ferramentas/refazer_interface.sh "$C" --so-de-cima "$@" && bash ferramentas/montar_candidata.sh "$C"; m=$?
else bash ferramentas/refazer_candidata.sh "$C" "$@"; m=$?; fi; echo "$(date +%T) MONTAGEM saida $m"
python3 ferramentas/conferir_passagens.py "$C" > "$Q/passagens-fim.txt" 2>&1; p=$?
python3 "$E/salvaguarda_bhaal.py" medir "$C" > "$Q/salvaguarda-fim.txt" 2>&1; s=$?
agora=$(grep -c '^~' "$C/WeiDU.log"); novos=0
for n in "$@"; do grep -qiE "^~univo_eet/univo_eet.tp2~ #0 #$n " "$C/WeiDU.log" && novos=$((novos + 1)) || echo "FALTA o $n"; done
diff <(grep -oiE '^~[^~]+~ #[0-9]+ #[0-9]+' "$DE/WeiDU.log" | tr a-z A-Z | sort) <(grep -oiE '^~[^~]+~ #[0-9]+ #[0-9]+' "$C/WeiDU.log" | tr a-z A-Z | sort) > "$Q/componentes.diff"
sumiu=$(grep -c '^<' "$Q/componentes.diff"); l=$(ls "$Q"/*.saida 2>/dev/null | wc -l)
r=$(for f in "$Q"/*.saida; do [ "$(cat "$f")" = 0 ] || basename "$f" .saida; done | tr '\n' ' ')
echo "COMPONENTES $antes antes, $agora agora, $sumiu sumiram, novos $novos de $#; LEITURAS $l; PASSAGENS $p; SALVAGUARDA $s"
echo "REPROVADAS: $r"
[ $m = 0 ] && [ $p = 0 ] && [ $s = 0 ] && [ "$sumiu" = 0 ] && [ $novos = $# ] && [ "$l" -gt 50 ] && [ -z "$r" ]; f=$?
echo "$(date +%T) FIM saida $f"; exit $f
}

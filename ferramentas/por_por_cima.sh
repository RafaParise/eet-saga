#!/bin/bash
# por_por_cima.sh COPIA COMPONENTE... - poe componentes do univo_eet POR CIMA de uma montagem pronta e audita. So para quem nao precisa vir antes do 1690 nem da pintura: tirar o 1690 reporia a pintura (~36 min).
# Guarda antes uma copia instantanea (COPIA-antes) e copia so o tp2, os textos e os lib/ do git que mudaram: os lib/ gerados na montagem ficam. ~20 min, em systemd-run. Saida 0 = instalado, sem aviso, e auditoria em 0.
# `modelos` no lugar de um numero = os 16 corpos do parise-linux (P104, modelos_por_cima.py, componente proprio univo_modelos #0; pede os numeros 235 a 250 no docs/modelos-marca.json).
# Desfazer: apagar a COPIA e renomear a COPIA-antes.
set -u
{
F=$(cd "$(dirname "$0")" && pwd); C=$(realpath "$1"); shift; E=$HOME/Projetos/univo-core/entregas-eet; M=$F/../mods/univo_eet; A=$HOME/.cache/eet-audit; export Q=${Q:-$HOME/.cache/eet-por-cima}
[[ $C == */Jogos/_prova-* && $# -gt 0 ]] || { echo "uso: por_por_cima.sh ~/Jogos/_prova-X COMPONENTE..."; exit 2; }
pgrep -af "provar_|foto_jogo|weidu " | grep -qF "$(basename "$C") " && { echo "PAROU: ha prova ou montagem usando $C"; exit 1; }
[ ! -e "$C/override/M_UVREF.lua" ] || { echo "PAROU: sobra de prova em $C"; exit 1; }
[ ! -e "$C-antes" ] || { echo "PAROU: $C-antes ja existe"; exit 2; }
mkdir -p "$Q"; rm -f "$Q"/*.saida
echo "$(date +%T) copia de seguranca"; cp -a --reflink=always "$C" "$C-antes" || exit 2
antes=$(grep -c '^~' "$C/WeiDU.log")
cp "$M/univo_eet.tp2" "$C/univo_eet/" && cp "$M/tra/pt_br/setup.tra" "$C/univo_eet/tra/pt_br/" || exit 2
cp -r --update=none "$M/lib/." "$C/univo_eet/lib/" || exit 2   # o que a copia nunca teve: roteiro .baf e lib chamada por outra lib nao aparecem no tp2 (02/01/2027, o 2930 parou por isso)
for n in "$@"; do for l in $(sed -n "/^BEGIN .*DESIGNATED $n /,/^BEGIN /p" "$M/univo_eet.tp2" | sed '1!{/^BEGIN /d}' | grep -oE '^INCLUDE ~univo_eet/lib/[^~]+' | sed 's/.*lib.//'); do cp "$M/lib/$l" "$C/univo_eet/lib/" || exit 2; done; done
python3 "$E/grafia_override.py" "$C" --desfazer | tail -1
for n in "$@"; do
  if [ "$n" = modelos ]; then python3 "$E/modelos_por_cima.py" instalar "$C" --aplicar || { echo "PAROU nos modelos"; exit 1; }; continue; fi
  # componente cuja lista nasce da copia, na hora: a mesma linha do instalar_na_prova.sh
  g=$(grep -E "^ +([0-9]+\|)*$n(\|[0-9]+)*\) (rm -rf -- .* montar |python3 .*olhos_dos_seis.py\" gerar )" "$F/instalar_na_prova.sh" | sed -E 's/^ *[0-9|]+\) //; s/;;.*//'); [ -z "$g" ] || { AQUI=$F/..; eval "$g"; }
  L=$A/weidu-$(basename "$C")-$n.log
  (cd "$C" && ./weidu univo_eet/univo_eet.tp2 --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 0 --force-install "$n" </dev/null) > "$L" 2>&1; r=$?
  grep -E "ERROR|Fatal|WARN|PARSE|SUCCESS" "$L" | cut -c1-200 | head -5
  { [ $r = 0 ] && ! grep -qE "PARSE ERROR|WARNING" "$L" && grep -qi "^~univo_eet/univo_eet.tp2~ #0 #$n " "$C/WeiDU.log"; } || { echo "PAROU no $n (weidu $r, $L)"; exit 1; }
done
python3 "$E/grafia_override.py" "$C" --aplicar | tail -1
echo "COMPONENTES $antes antes, $(grep -c '^~' "$C/WeiDU.log") agora"
ruim=0
case " $* " in *" modelos "*) python3 "$E/modelos_por_cima.py" conferir "$C" || ruim=1 ;; esac
"$HOME/.cache/eet-vaga.sh" python3 "$F/foto_jogo.py" "$C" "$Q/abre" $(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import foto_jogo; print(foto_jogo.MENU)' "$F") foto:menu > "$Q/abre.txt" 2>&1 || ruim=1; echo "abre: ruim $ruim"
# as leituras julgam tambem os textos: sem isto biografias, titulos, itens da equipe e textos saiam vermelhas so porque o fechar_zero.sh aplicava depois (02/01/2027)
python3 "$F/corrigir_textos.py" "$C" --aplicar > "$Q/textos-aplicar.txt" 2>&1 || { ruim=1; echo "textos: nao entraram, ver $Q/textos-aplicar.txt"; }
JOGO=$C bash "$F/provar_final.sh" leitura > "$Q/leitura.txt" 2>&1 || ruim=1
for x in "interface python3 $F/iwd2_ui.py conferir" "bolsa python3 $E/gerar_pintura_bolsa.py conferir" "passagens-fim python3 $F/conferir_passagens.py" "salvaguarda-fim python3 $E/salvaguarda_bhaal.py medir"; do
  IFS=' ' read -r n py resto <<< "$x"; prog=${resto%.py*}.py; ${py} "$prog" ${resto#"$prog"} "$C" > "$Q/$n.txt" 2>&1; s=$?; echo $s > "$Q/$n.saida"; [ $s = 0 ] || ruim=1; done
echo "LEITURAS $(ls "$Q"/*.saida | wc -l); REPROVADAS: $(for f in "$Q"/*.saida; do [ "$(cat "$f")" = 0 ] || basename "$f" .saida; done | tr '\n' ' ')"
echo "$(date +%T) FIM saida $ruim"; exit $ruim
}

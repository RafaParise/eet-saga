#!/bin/bash
# fechar_montagem.sh NOVA REFERENCIA PASTA_LEITURAS PLACAR... - junta num placar so o que vale para a montagem NOVA, depois de componente por cima (27/12/2026). So le os jogos; escreve no DESTINO.
#   NOVA            a montagem pronta (ex.: ~/Jogos/_prova-congelada)         REFERENCIA   copia intacta em que provas passaram; varias separadas por virgula
#   PASTA_LEITURAS  a da ultima auditoria da NOVA (Q do por_por_cima.sh); as leituras nao herdam por escopo: tem de ter rodado nela, todas em 0
#   PLACAR...       pastas com as provas em partida (NOME.saida, .txt e .digital)
#   DESTINO         variavel; padrao ~/.cache/eet-cong-final, refeita do zero (a anterior vira DESTINO.HORA)
# Os arquivos do ACRESCENTA (variavel) tem de so acrescentar em relacao a REFERENCIA: e a prova dos motivos de docs/escopo-motivos.json.
# Saida 0 = nada falta e o trocar_final.py aceita este placar (Q=DESTINO); 1 = ha o que repetir, com os nomes; 2 = falta dado.
set -uf  # -f: o * do ACRESCENTA vai inteiro ao python
[ $# -ge 4 ] || { sed -n 2,8p "$0"; exit 2; }
F=$(cd "$(dirname "$0")" && pwd); N=$(realpath "$1"); L=$(realpath "$3"); IFS=, read -ra R <<< "${2//\~\//$HOME/}"; shift 3  # o til depois da virgula o shell nao expande
D=${DESTINO:-$HOME/.cache/eet-cong-final}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
[ -f "$N/WeiDU.log" ] && (set +f; ls "$L"/*.saida) > /dev/null 2>&1 || { echo "falta a montagem, a referencia ou as leituras"; exit 2; }
[ "$L" -nt "$N/WeiDU.log" ] || { echo "PAROU: as leituras sao de antes da ultima instalacao"; exit 2; }
set +f; for f in "$L"/*.saida; do [ "$(cat "$f")" = 0 ] || { echo "PAROU: leitura $(basename "$f" .saida) nao esta em 0"; exit 1; }; done; set -f
p=(); for x in "$@"; do p+=(--placar "$x"); done
for x in "${R[@]}"; do [ -f "$x/WeiDU.log" ] || { echo "falta a referencia $x"; exit 2; }; p+=(--referencia "$x"); done
# shellcheck disable=SC2086
{ s=0; for x in "${R[@]}"; do echo "== de $(basename "$x")"; python3 "$F/so_acrescenta.py" "$x" "$N" ${ACRESCENTA:-chitin.key animate.ids uvcorpo.spl m_uvapad.lua m_uvmarc.lua uvf*.bam} || s=1; done; exit $s; } > "$T/acrescenta" & a=$!
python3 "$F/vale_por_escopo.py" "$N" "${p[@]}" --aplicar "$T/placar" > "$T/escopo" & b=$!
wait $a; ra=$?; wait $b; rb=$?
cat "$T/acrescenta" "$T/escopo"
[ $ra = 0 ] || { echo "PAROU: algum arquivo nao so acrescentou: os motivos escritos nao valem"; exit $ra; }
[ -d "$T/placar" ] || { echo "PAROU: nenhuma prova valeu"; exit 1; }
[ ! -e "$D" ] || mv "$D" "$D.$(date +%Y%m%d-%H%M%S)"
cp -r "$T/placar" "$D" && { set +f; cp "$L"/*.saida "$L"/*.txt "$D/"; } || exit 2
falta=$(JOGO=$N COPIA=$N Q=$D bash "$F/provar_final.sh" jogo lista) || exit 2
echo "PLACAR $D; falta: ${falta:-nada}"
# as leituras sao refeitas na NOVA e entram acima: "REPETIR" delas nao conta (27/12: 170 em 0 e saia 1)
sobra=$(grep '^REPETIR' "$T/escopo" | sed 's/^REPETIR \([^:]*\):.*/\1/' | while read -r n; do [ -f "$L/$n.saida" ] || echo "$n"; done)
[ -z "$sobra" ] || echo "a repetir, fora das leituras:" $sobra
[ -z "$falta" ] && [ -z "$sobra" ] && [ $rb -le 1 ]

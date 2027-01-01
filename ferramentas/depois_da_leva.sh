#!/bin/bash
# depois_da_leva.sh COPIA - o que vem depois do "FIM saida 0" da leva, numa rodada so e com uma linha por passo: textos que esperavam a montagem, municao por ultimo, conferencias, leituras de novo.
# So numa _prova-*. Para no primeiro passo ruim. Detalhes em Q (~/.cache/eet-depois). Rodar em systemd-run (~40 min). Nunca toca no jogo instalado. Saida 0 = pronta para as partidas.
# Textos: as linhas de proxima_montagem do correcoes_tlk.json passam para trocas (ate a troca da versao final, o jogo instalado reprova nelas: e esperado). Desfazer: git checkout traducao/correcoes_tlk.json; municao: weidu --force-uninstall 0.
set -u
{
cd "$(dirname "$0")/.." || exit 2
C=$(realpath "$1"); E=$HOME/Projetos/univo-core/entregas-eet; export Q=${Q:-$HOME/.cache/eet-depois}; mkdir -p "$Q"
[[ $C == */Jogos/_prova-* ]] || { echo "so numa copia _prova-*"; exit 2; }
fim() { echo "$(date +%T) FIM saida $1${2:+: $2}"; exit "$1"; }
p() { local n=$1; shift; "$@" > "$Q/$n.txt" 2>&1 </dev/null; local s=$?; echo $s > "$Q/$n.passo"; echo "$(date +%T) $n: saida $s"; return $s; }
# so o WeiDU que trabalha NESTA copia: o de outra sessao, noutra pasta, nao atrapalha (30/12: o do nucleo fez a leva 15 esperar a toa)
weidu_aqui() { local x; for x in $(pgrep -x weidu); do [ "$(readlink "/proc/$x/cwd")" = "$C" ] && return 0; done; return 1; }
for _ in $(seq "${ESPERAS:-180}"); do weidu_aqui || break; sleep 5; done; ! weidu_aqui || fim 1 "WeiDU aberto nesta copia"
[ -z "${SO_A_ESPERA:-}" ] || fim 0 "so a espera (teste)"
python3 - <<'PY' || fim 1 "lista de textos"
import json
from pathlib import Path
p = Path("traducao/correcoes_tlk.json"); d = json.loads(p.read_text(encoding="utf-8"))
ja = {x[0] for x in d["trocas"]}; n = [x for x in d["proxima_montagem"] if x[0] not in ja]
d["trocas"] += n; d["proxima_montagem"] = []
if n:
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(n), "textos passaram para trocas")
PY
p textos python3 ferramentas/corrigir_textos.py "$C" --aplicar || fim 1 textos
p textos-conferir python3 ferramentas/corrigir_textos.py "$C" --conferir || fim 1 textos-conferir
# a tabela de que livro e cada anotacao nasce no 1760, antes de o 2010 escrever as dele (28/12: 7 avisos no livro errado)
if ! python3 ferramentas/livros_da_saga.py "$C" --conferir > /dev/null 2>&1; then
  p livros python3 ferramentas/livros_da_saga.py "$C" --montar "$C/univo_eet/livros" && cp "$C/univo_eet/livros/m_uvlivd.lua" "$(find "$C/override" -maxdepth 1 -iname m_uvlivd.lua)" || fim 1 livros
fi
if ! grep -qi '^~univo_municao/' "$C/WeiDU.log"; then
  rm -rf "$Q/pacote"; p municao-gerar python3 "$E/pacote_da_municao.py" "$C" "$Q/pacote" || fim 1 municao-gerar
  mkdir -p "$C/univo_municao" && cp -r "$Q/pacote/." mods/univo_municao/univo_municao.tp2 "$C/univo_municao/" || fim 1 "copia do pacote"
  p municao bash -c 'cd "$1" && ./weidu univo_municao/univo_municao.tp2 --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --force-install 0' m "$C" || fim 1 municao
  grep -qi '^~univo_municao/' "$C/WeiDU.log" && ! grep -q 'WARNING\|ERROR' "$Q/municao.txt" || fim 1 "municao com aviso ou fora do log"
fi
# o WeiDU, ao repor os componentes de baixo, devolve o retrato velho a quem ja tinha o novo (29/12: 959 fichas)
p retratos-da-base python3 ferramentas/retratos_da_base.py "$C" --base "$HOME/Jogos/EET-iwd/eet" --aplicar || fim 1 retratos-da-base
p retratos-dos-seis python3 ferramentas/retratos_da_equipe.py --ligar "$C" || fim 1 retratos-dos-seis  # P373: cada tamanho com o seu enquadramento
p retratos-dos-recrutaveis python3 ferramentas/retratos_recrutaveis.py --ligar "$C" || fim 1 retratos-dos-recrutaveis  # P419: depois de tudo que grava ficha
p guia-de-missoes python3 ferramentas/missoes.py "$C" --aplicar || fim 1 guia-de-missoes  # P184: os numeros de texto mudam a cada passada (01/01/2027)
p grafia python3 "$E/grafia_override.py" "$C" --aplicar || fim 1 grafia  # o WeiDU regrava na grafia do mod
p conf-municao python3 "$E/conferir_municao.py" "$C" & p conf-gemeas python3 "$E/conferir_gemeas.py" "$C" & p conf-p26 python3 "$E/conferir_p26.py" "$C" & wait
p conf-teto python3 "$E/conferir_teto_arremesso.py" "$C" & p conf-arremesso python3 ferramentas/arremesso_variantes.py "$C" --conferir & p conf-linhas python3 ferramentas/linhas_fixas.py conferir "$C" & wait
python3 -c 'import struct,sys
from pathlib import Path
o={x.name.lower():x for x in Path(sys.argv[1],"override").iterdir()}
v=[struct.unpack_from("<I",o[f"uvj{n}.itm"].read_bytes(),0x34)[0] for n in (465,466)]
print("martelos do Norte:",v); sys.exit(v!=[30,52])' "$C" || fim 1 "preco dos martelos"
for n in conf-municao conf-gemeas conf-p26 conf-teto conf-arremesso conf-linhas; do tail -1 "$Q/$n.txt" | cut -c1-160 | sed "s/^/  $n: /"; [ "$(cat "$Q/$n.passo")" = 0 ] || ruins="${ruins:-} $n"; done
[ -z "${ruins:-}" ] || fim 1 "reprovou:$ruins"
export Q=$Q/leitura; mkdir -p "$Q"; rm -f "$Q"/*.saida
# 3 nucleos: com os 8, em 28/12 a carga foi a 160 e o sistema matou processos por falta de memoria
JOGO=$C taskset -c 0-2 bash ferramentas/provar_final.sh leitura > "$Q/../leituras.txt" 2>&1; s=$?
echo "$(date +%T) leituras $(ls "$Q"/*.saida | wc -l); reprovadas: $(for f in "$Q"/*.saida; do [ "$(cat "$f")" = 0 ] || basename "$f" .saida; done | tr '\n' ' ')"
fim $s
}

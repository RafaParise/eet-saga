#!/bin/bash
# conferir_casos.sh - prova que recebe um caso que nao existe tem de recusar (saida 2, "caso que nao existe"), sem erro do Python e sem passar. Nao abre o jogo.
# Uso: bash conferir_casos.sh PASTA_FERRAMENTAS PASTA_PROVAS PROGRAMA...   Saida 0 = todos recusam; 1 = algum nao.
export PYTHONDONTWRITEBYTECODE=1
F=$(cd "$1" && pwd) && E=$(cd "$2" && pwd) || { echo "uso: bash $0 PASTA_FERRAMENTAS PASTA_PROVAS PROGRAMA..."; exit 2; }; shift 2
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; ruim=0; mkdir -p "$t/_prova-vazia" "$t/destino"
for p in "$@"; do
  d=$E; [ -f "$d/$p.py" ] || d=$F; f="$d/$p.py"
  [ -f "$f" ] || { echo "REPROVADO $p: nao achei $p.py"; ruim=1; continue; }
  extra=""; grep -q '"--base",.*required=True' "$f" && extra="--base $t/x"; grep -q '"--equipe",.*required=True' "$f" && extra="$extra --equipe $t/y"
  out=$(cd "$d" && PYTHONPATH="$F:$E" timeout 60 python3 "$p.py" "$t/_prova-vazia" "$t/destino" --so-comparar --casos nada $extra 2>&1); s=$?
  if [ $s = 2 ] && grep -q "caso que nao existe" <<<"$out" && ! grep -q Traceback <<<"$out"; then echo "ok $p"
  else echo "REPROVADO $p (saida $s): $(tail -n 1 <<<"$out" | cut -c1-120)"; ruim=1; fi
done
exit $ruim

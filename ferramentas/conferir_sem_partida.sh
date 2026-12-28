#!/bin/bash
# conferir_sem_partida.sh - prova em partida rodada com --so-comparar e destino vazio tem de dizer SEM PROVA e sair 2, sem erro do Python. Nao abre o jogo.
# Uso: bash conferir_sem_partida.sh PASTA_FERRAMENTAS PASTA_PROVAS [PROGRAMA...]   sem PROGRAMA = a lista inteira abaixo. Saida 0 = todos; 1 = algum nao.
export PYTHONDONTWRITEBYTECODE=1
F=$(cd "$1" && pwd) && E=$(cd "$2" && pwd) || { echo "uso: bash $0 PASTA_FERRAMENTAS PASTA_PROVAS [PROGRAMA...]"; exit 2; }; shift 2
TODOS="provar_bau_luth provar_cais provar_captura_morto provar_convidado_luta provar_desarme provar_divida_interface provar_ida_ao_vale provar_interface_conversa provar_invento_jan provar_loja_convidado provar_luth_1281 provar_morte_convidado provar_morto_na_viagem provar_prisao_candlekeep provar_sequencia provar_captura_convidado provar_neera_sai provar_descanso provar_mapa_no_save provar_p174 provar_avisos provar_classes provar_convite_tela provar_desarme_jogos provar_desarme_magia provar_dois_convidados provar_fimdovale provar_hla provar_mina provar_opcoes provar_racas provar_resgate_dynaheir provar_retratos_convidado provar_saida_convidado provar_sequenciadores provar_telas_convidado"
[ $# -gt 0 ] || set -- $TODOS
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; ruim=0
for p in "$@"; do
  d=$E; [ -f "$d/$p.py" ] || d=$F; f="$d/$p.py"
  [ -f "$f" ] || { echo "REPROVADO $p: nao achei $p.py"; ruim=1; continue; }
  rm -rf "$t/_prova-vazia" "$t/destino"; mkdir -p "$t/_prova-vazia" "$t/destino"; extra=""
  grep -q '"--base",.*required=True' "$f" && extra="--base $t/x"
  grep -q '"--equipe",.*required=True' "$f" && extra="$extra --equipe $t/y"
  out=$(cd "$d" && PYTHONPATH="$F:$E" timeout 60 python3 "$p.py" "$t/_prova-vazia" "$t/destino" --so-comparar $extra 2>&1); s=$?
  if [ $s = 2 ] && grep -q "SEM PROVA" <<<"$out" && ! grep -q Traceback <<<"$out"; then echo "ok $p"
  else echo "REPROVADO $p (saida $s): $(tail -n 1 <<<"$out" | cut -c1-120)"; ruim=1; fi
done
exit $ruim

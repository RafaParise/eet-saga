#!/bin/bash
# as leituras dos 24 criterios do corte da versao 1 (docs/CRITERIOS-VERSAO-1.md), tres por vez, na COPIA dada (so le). Ja medida nao repete: apagar o placar.txt para refazer
J=$1; D=$HOME/.cache/uvtel-eet/criterios; E=$HOME/Projetos/univo-core/entregas-eet
cd "$HOME/Projetos/Enhanced Edition Trilogy (EET)" || exit 2
export PYTHONDONTWRITEBYTECODE=1; touch "$D/placar.txt"; sed -i "/^fim/d" "$D/placar.txt"
N=0
r() { local n=$1 t=$SECONDS; shift; grep -q "^$n saida" "$D/placar.txt" && return
  while [ "$(jobs -rp | wc -l)" -ge 3 ]; do wait -n; done; um "$n" "$@" & }
um() { local n=$1 t=$SECONDS; shift; timeout 1500 "$@" > "$D/$n.txt" 2>&1 </dev/null; echo "$n saida $? ($((SECONDS-t)) s)" >> "$D/placar.txt"; }
F=ferramentas
r corrigir_textos python3 $F/corrigir_textos.py "$J" --conferir
r grafia_tlk python3 $E/grafia_tlk.py "$J" --instalado
r fichas_classes python3 $F/fichas_classes.py
r classes_do_livro python3 $F/classes_do_livro.py conferir "$J"
r auditar_progressao python3 $F/auditar_progressao.py "$J"
r auditar_feiticos python3 $F/auditar_feiticos.py "$J"
r magias_livro python3 $F/magias_livro.py "$J"
r magias_que_valem python3 $F/magias_que_valem.py "$J"
r bugs python3 $F/bugs_conhecidos.py conferir "$J"
r juiz_racas python3 $F/juiz_racas.py "$J"
r juiz_classes python3 $F/juiz_classes.py "$J"
r equipe_de_seis python3 $F/equipe_de_seis.py "$J"
r equilibrio_de_itens python3 $F/equilibrio_de_itens.py "$J"
r armas_fora_da_curva python3 $F/armas_fora_da_curva.py "$J"
r equipe_de_itens python3 $F/equipe_de_itens.py "$J"
r arma_que_fere python3 $E/arma_que_fere.py "$J"
r regras_livro python3 $F/regras_livro.py "$J"
r regras_mesa python3 $F/regras_mesa.py
r conferir_componentes python3 $F/conferir_componentes.py "$J"
r texto_do_jogo python3 $F/texto_do_jogo.py "$J" "$D/texto"
wait
r portas_do_mau python3 $F/portas_do_mau.py "$D/texto"
r conta_do_mau python3 $F/conta_do_mau.py "$J" "$D/texto"
r atos_morais python3 $F/atos_morais.py "$J" "$D/texto"
wait; echo "fim 0" >> "$D/placar.txt"

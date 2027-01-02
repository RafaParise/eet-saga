#!/bin/bash
# P55: todas as conferencias da versao final num comando. As que so leem rodam no jogo instalado; as que jogam, numa COPIA instantanea dele, uma por vez.
# Uso: bash ferramentas/provar_final.sh leitura | jogo [NOME...] | jogo campanhas | resumo
#   bash ferramentas/provar_final.sh pesadas [MOMENTO...|falta]   a conta longa (equipe_de_itens), por momento da saga; uma vez, na versao final; falta = so diz os momentos que nao valem para o jogo de agora (saida 1 se houver)
#   bash ferramentas/provar_final.sh pesadas gemea PASTA [DE]   o JOGO tem o mod do Luth, que a conta longa recusa: passa a valer a da PASTA, igual a ele sem o Luth (DE = pasta de resultados ja medidos nela)
#   COPIA (padrao ~/Jogos/_prova-final) tem de ser tirada depois da ultima instalacao: cp -a --reflink=always ~/Jogos/EET-iwd/eet ~/Jogos/_prova-final
#   bash ferramentas/provar_final.sh copiar          tira a COPIA (que nao pode existir) e guarda a impressao digital do jogo (caminho, tamanho e data de cada arquivo)
#   bash ferramentas/provar_final.sh vale NOME...    0 = a prova passou numa copia IDENTICA ao jogo de agora (Rafael, 23/12/2026: copia identica vale como pronto)
#   bash ferramentas/provar_final.sh jogo faltam     so as provas que ainda nao valem para o jogo de agora
# Antes de cada partida espera a maquina ter folga (2 GB de memoria e carga abaixo do numero de nucleos, ate 10 min); saida 2 (a partida nao acabou = sem prova) repete ate 3 vezes.
# Resultado de cada prova em ~/.cache/eet-final/NOME.txt e NOME.saida (0 = passou). Saida 0 = tudo o que foi pedido passou.
set -u
{  # o bash le o bloco inteiro antes de rodar: em 26/12 uma edicao com ele rodando deu erro de sintaxe no fim da bateria
cd "$(dirname "$0")/.." || exit 2
JOGO=${JOGO:-$HOME/Jogos/EET-iwd/eet}; COPIA=${COPIA:-$HOME/Jogos/_prova-final}; Q=${Q:-$HOME/.cache/eet-final}; BASE=$HOME/.cache/eet-prova-volta/base
mkdir -p "$Q"; ruim=0; MOMENTOS="7 10 12 16 20 30"
# P168: anota que arquivos do jogo cada prova abre (abriu.so da telemetria), para dizer por qual prova passou cada componente
ABRIU=$HOME/.cache/eet-p168
# as leituras entram uma por nucleo: soltas todas juntas com o PC cheio, 26 de 60 estouraram os 15 min sem terem rodado (26/12, carga 160). O prazo so conta depois de entrar, e quem estoura tenta mais uma vez
MODO=${1:-}; LUGARES=$(mktemp -u); mkfifo "$LUGARES" && exec 7<>"$LUGARES" && rm -f "$LUGARES"; for _ in $(seq "$(nproc)"); do echo >&7; done
r() { local n=$1 s k _l; shift; mkdir -p "$ABRIU/abertos/$n"; echo 125 > "$Q/$n.saida"; read -r _l <&7
  for k in 1 2; do UVABRIU_SO="$ABRIU/abriu.so${BIBLIOTECAS:+ $BIBLIOTECAS}" UVABRIU=$ABRIU/abertos/$n ${VAGA:-} timeout ${PRAZO:-900} "$@" > "$Q/$n.txt" 2>&1 </dev/null 7>&-; s=$?; [ $s = 124 ] && [ "$MODO" = leitura ] || break; done
  # partida que passa sem escrever nada nao jogou: em 26/12 a saidas-jogo recebeu um caso que nao existe e "passou" em 3 s
  [ "$MODO" = jogo ] && [ $s = 0 ] && ! grep -vE "^(vaga as|saida [0-9]+ as) " "$Q/$n.txt" | grep -q "[^[:space:]]" && { echo "sem prova: saiu 0 sem escrever nada" > "$Q/$n.txt"; s=2; }
  echo >&7; echo $s > "$Q/$n.saida"; echo "$n: saida $s"; [ $s = 0 ] || ruim=1; }
# maquina cheia faz a partida perder os cliques (23/12: 3 provas "falharam" com carga 39 e a troca cheia)
folga() { for _ in $(seq 60); do
    awk -v n="$(nproc)" -v l="$(cut -d' ' -f1 /proc/loadavg)" '/^MemAvailable/ {exit !($2 > 2000000 && l < n)}' /proc/meminfo && return; sleep 10; done; echo "sem folga em 10 min: vai assim mesmo"; }
rj() { local antes=$ruim k; for k in 1 2 3; do ruim=$antes; folga; r "$@"; case $(cat "$Q/$1.saida") in 2|3|124) ;; *) return 0 ;; esac; done; }
F=ferramentas; E=$HOME/Projetos/univo-core/entregas-eet
# ui.menu entra pelo conteudo, sem data: as provas o trocam e devolvem byte a byte
digital() { (cd "$1" && { find . -type f ! -iname '*.log' ! -path ./override/ui.menu -printf '%P %s %T@\n' | LC_ALL=C sort; sha256sum override/ui.menu; } | sha256sum | cut -d' ' -f1); }
# a pesada vale se cada momento e a soma deles sairam 0 com a impressao digital do jogo de AGORA: nao rodada, estourada ou de antes da ultima instalacao reprova (EET, 01/01/2027)
# O mod do Luth mistura as armas dos jogos, e o equipe_de_itens.py recusa copia com ele; a versao final o tem. Entao a conta vale pela GEMEA (EET e telemetria, 02/01/2027):
# os dois WeiDU.log iguais, na mesma ordem, fora as linhas do univo_vidente, e a impressao digital da gemea como ela esta AGORA (por isso ela nao pode ser apagada). Limite: isto NAO mede as armas que o Luth devolve
com_luth() { grep -qi '^~univo_vidente/' "$1/WeiDU.log" 2>/dev/null; }
partes() { tr -d '\r' < "$1/WeiDU.log" 2>/dev/null | LC_ALL=C grep -a '^~' | LC_ALL=C grep -avi '^~univo_vidente/'; }  # -a: o registro tem acento em latin-1, e sem isto o grep omite essas linhas
medido() { local g; com_luth "$JOGO" || { echo "$JOGO"; return 0; }  # a pasta em que a conta longa se faz; saida 1 = nao ha, e diz por que
  g=${1:-$(cat "$Q/equipe-de-itens.gemea" 2>/dev/null)}
  [ -n "$g" ] || { echo "o jogo tem o mod do Luth e falta dizer a gemea sem ele: provar_final.sh pesadas gemea PASTA"; return 1; }
  [ -d "$g/override" ] || { echo "a gemea $g nao existe mais"; return 1; }
  ! com_luth "$g" || { echo "a gemea $g tambem tem o mod do Luth"; return 1; }
  [ -n "$(partes "$g")" ] && [ "$(partes "$g")" = "$(partes "$JOGO")" ] || { echo "a gemea $g nao e este jogo sem o Luth: componentes diferentes, ou noutra ordem"; return 1; }
  echo "$g"; }
pesadas_faltam() { local agora m s falta=0 onde; tem 2610 || return 1; onde=$(medido) || { echo "equipe-de-itens: $onde"; return 0; }
  [ "$onde" = "$JOGO" ] || echo "equipe-de-itens: o numero vem da gemea $onde (este jogo sem o mod do Luth); nao mede as armas do Luth"
  agora=$(digital "$onde")
  for m in $MOMENTOS; do s=$(cat "$Q/equipe-de-itens-$m.saida" 2>/dev/null || echo 125)
    if [ "$s" != 0 ]; then echo "equipe-de-itens: SEM RESULTADO no momento $m (saida $s; 124 = o prazo acabou, 125 = nao rodou): provar_final.sh pesadas $m"; falta=1
    elif [ "$(cat "$Q/equipe-de-itens-$m.digital" 2>/dev/null)" != "$agora" ]; then echo "equipe-de-itens: o momento $m rodou noutra montagem, ou antes da ultima instalacao: provar_final.sh pesadas $m"; falta=1; fi; done
  s=$(cat "$Q/equipe-de-itens.saida" 2>/dev/null || echo 125)
  [ $falta = 1 ] || { [ "$s" = 0 ] && [ "$(cat "$Q/equipe-de-itens.digital" 2>/dev/null)" = "$agora" ]; } || { echo "equipe-de-itens: a soma dos momentos nao vale (saida $s): ver $Q/equipe-de-itens.txt"; falta=1; }
  [ $falta = 1 ]; }
tem() { grep -qi "^~univo_eet/univo_eet.tp2~ #0 #$1 " "$JOGO/WeiDU.log"; }  # portao de componente novo so vale para o jogo que o tem: a candidata congelada em 25/12 nao tem o 1180
case "${1:-}" in
leitura)
  r fichas python3 $F/auditar_fichas.py "$JOGO" & r oficio python3 $F/gerar_objetos.py "$JOGO" --conferir & r racas-tabela python3 $F/conferir_racas.py "$JOGO" &
  r vozes python3 $F/vozes_jogador.py --conferir "$JOGO" & r vozes-iwd2 python3 $F/vozes_iwd2.py --conferir "$JOGO" & r vozes-desperados python3 $F/vozes_desperados.py --conferir "$JOGO" &
  r retratos-dos-seis python3 $F/retratos_da_equipe.py --conferir-jogo "$JOGO" & r retratos-dos-recrutaveis python3 $F/retratos_recrutaveis.py --conferir "$JOGO" & r retratos python3 $F/retratos.py "$JOGO" --conferir & r vozes-feitico python3 $F/vozes_feitico.py "$JOGO" --conferir &
  r arsenal python3 $F/conferir_arsenal.py "$JOGO" & r universo python3 $F/universo.py "$JOGO" --conferir & r defeitos python3 $F/defeitos.py "$JOGO" --conferir & r magias python3 $F/conferir_magias.py "$JOGO" & r kits-iwd2 python3 $F/kits_iwd2.py "$JOGO" & r recrutas python3 $F/medir_recrutaveis.py "$JOGO" & r unicos python3 $F/gerar_unicos.py "$JOGO" --conferir & r lojas python3 $F/lojas_itens.py "$JOGO" --conferir & r mapa-leitura python3 $F/mapa.py "$JOGO" --conferir &
  r campos python3 $F/campos_fichas.py "$JOGO" --conferir & r missoes-fim python3 $F/missoes_sem_fim.py "$JOGO" & r textos python3 $F/corrigir_textos.py "$JOGO" --conferir & r remocoes-texto python3 $F/remocoes_no_texto.py "$JOGO" & r ingles python3 $F/achar_ingles.py "$JOGO" & r iwd2 python3 $F/traduzir_local.py "$JOGO" conferir & r wiki python3 $F/fichas_wiki.py "$JOGO" --conferir & r itens-iwd python3 $F/itens_do_iwd.py "$JOGO" --conferir & r criaturas-iwd python3 $F/criaturas_originais.py "$JOGO" --conferir & r acertos python3 $F/acertos_fichas.py "$JOGO" --conferir & r corpos-racas python3 $F/corpos_racas.py "$JOGO" & r nomes python3 $F/nomes.py "$JOGO" --conferir & r sons python3 $F/sons_que_faltam.py "$JOGO" & r telas-iwd2 python3 $F/iwd2_ui.py conferir "$JOGO" & r corpo-volta python3 $F/gerar_corpo_fica.py conferir "$JOGO" & r referencias python3 $F/referencias.py "$JOGO" --conferir & r flecha python3 $F/flecha_na_corda.py "$JOGO" & r mao python3 $F/mao_e_arma.py "$JOGO" --originais "Baldur's Gate Enhanced Edition" "Baldur's Gate II Enhanced Edition" "Icewind Dale Enhanced Edition" --motivos docs/mao-e-arma-motivos.json --processos 6 & wait
  # componentes 977 a 1160 (25/12): estavam so no roteiro, e a troca passaria sem eles
  r alto-nivel python3 $F/alto_nivel.py "$JOGO" & r golpes python3 $F/golpes_variados.py "$JOGO" & r itens-texto python3 $F/auditar_itens_texto.py "$JOGO" & r habilidades python3 $F/habilidades_originais.py "$JOGO" & r aihonen python3 $F/conferir_aihonen.py "$JOGO" & r cancoes-leitura python3 $F/conferir_cancoes.py "$JOGO" & r ocultos python3 $F/gerar_ocultos.py "$JOGO" --conferir & r tinta-itens python3 $F/aceita_tinta.py "$JOGO" --originais "Baldur's Gate Enhanced Edition" "Baldur's Gate II Enhanced Edition" "Icewind Dale Enhanced Edition" & r cor-figura python3 $F/cor_e_figura.py "$JOGO" --ferramentas ferramentas --motivos docs/p129-motivos.json --originais "Baldur's Gate Enhanced Edition" "Baldur's Gate II Enhanced Edition" "Icewind Dale Enhanced Edition" & r bonecos python3 $F/cobertura_bonecos.py "$JOGO" --motivos docs/cobertura-motivos.json --originais "Baldur's Gate Enhanced Edition" "Baldur's Gate II Enhanced Edition" "Icewind Dale Enhanced Edition" & r missoes python3 $F/missoes.py "$JOGO" --conferir & r pasta python3 $F/conferir_pasta.py "$JOGO" & if tem 1180; then r inacabados python3 $F/itens_inacabados.py "$JOGO" & fi; if tem 1200; then r gigantes python3 $F/bonecos_gigantes.py conferir "$JOGO" & fi; if tem 1250; then r dificuldade python3 $F/gerar_dificuldade.py conferir "$JOGO" & fi; if tem 1260; then r presos python3 $F/itens_presos.py "$JOGO" & fi; if tem 1270; then r decididos python3 $F/decidir_itens.py "$JOGO" --lista "$Q/itens-decididos.tsv" & fi; if tem 1300; then r nome-bolsa python3 $F/nome_bolsa.py "$JOGO" & fi; if tem 1410; then r baus python3 $F/baus_originais.py "$JOGO" & fi; if tem 1400; then r poderes python3 $F/poderes_de_classe.py --jogo "$JOGO" & r manual python3 $F/manual_dos_kits.py --jogo "$JOGO" & fi; if tem 1420; then r diario python3 $F/diario_fechado.py "$JOGO" & r boo python3 $F/boo_volta.py "$JOGO" & r saidas python3 $F/gerar_saidas.py conferir "$JOGO" & r foruns python3 $F/conferir_foruns.py "$JOGO" & r blocos python3 $F/blocos_perdidos.py "$JOGO" --ler "$HOME/.cache/eet-p87/p87.json" --motivos $F/../docs/blocos-motivos.json & r historia python3 $F/historia_intacta.py x x --ler "$HOME/.cache/eet-p87/p87.json" --motivos $F/../docs/historia-motivos.json & fi; if tem 1290; then r faixas python3 $F/faixas_certas.py "$JOGO" & r bhaal python3 $F/poderes_bhaal.py "$JOGO" & fi; if tem 1370; then r fontes python3 $F/fontes_classes.py "$JOGO" & fi; if tem 1490; then r sequenciador-linhas python3 $F/provar_sequenciadores.py "$JOGO" --linhas & fi; if tem 1570; then r contagens python3 $F/contagens_de_mortes.py "$JOGO" --conferir & fi; if tem 1530; then r sem-versao python3 $E/sem_versao.py "$JOGO" --leva 1 & fi; if tem 1560; then r sem-versao-2 python3 $E/sem_versao.py "$JOGO" --leva 2 & fi; if tem 1580; then r sem-versao-3 python3 $E/sem_versao.py "$JOGO" --leva 3 & fi; if tem 1910; then r sem-versao-4 python3 $E/sem_versao.py "$JOGO" --leva 4 & fi; r conhecidos python3 $F/bugs_conhecidos.py conferir "$JOGO" & r templos-iwd python3 $F/templos_iwd.py "$JOGO" & r salvaguarda python3 $E/salvaguarda_bhaal.py medir "$JOGO" & r feiticos-iguais python3 $F/feiticos_iguais.py --jogo "$JOGO" & if tem 1640; then r magos python3 $E/encapuzados.py medir "$JOGO" & fi; r restos-relatos python3 $F/restos_relatos.py "$JOGO" & r sorteio python3 $F/sorteio_sem_fim.py "$JOGO" & r efeitos-fecham python3 $F/efeitos_que_fecham.py "$JOGO" & if tem 1660; then r bandos python3 $E/encontros_montar.py conferir "$JOGO" & fi; if tem 1760; then r livros-saga python3 $F/livros_da_saga.py "$JOGO" --conferir & fi; if tem 1730; then r regras-livro python3 $F/regras_livro.py "$JOGO" & fi; if tem 1710; then r passagens python3 $F/conferir_passagens.py "$JOGO" & r conversas-familiar python3 $E/conversas_do_familiar.py "$JOGO" & fi; r combinacoes python3 $E/combinacoes_de_mods.py "$JOGO" & if tem 1390; then r livros python3 $F/livros_classes.py "$JOGO" & fi; r mapas python3 $F/mapas_inteiros.py "$JOGO" & if tem 1930; then r morte-subita python3 $F/chefes_morte_subita.py "$JOGO" & fi; wait
  # os poderes das fichas (29/12): os outros conferidores aceitam o poder novo porque este prova que ele esta no jogo igual ao da ficha
  tem 2190 && { r classes-livro python3 $F/classes_do_livro.py conferir "$JOGO" & }
  tem 2240 && { r cores-da-fala python3 $F/cores_da_fala.py "$JOGO" & }
  tem 2230 && { r poderes-texto python3 $F/poderes_com_texto.py conferir "$JOGO" & }
  tem 2250 && { r barreira-muda python3 $F/barreira_muda.py "$JOGO" & }
  tem 2270 && { r cadencia-de-longe python3 $F/cadencia_de_longe.py "$JOGO" & }
  tem 2280 && { r forca-de-longe python3 $F/forca_de_longe.py "$JOGO" & }
  tem 2290 && { r magias-que-valem python3 $F/conferir_magias_que_valem.py "$JOGO" & }
  tem 2300 && { r ca-como-o-texto python3 $F/ca_como_o_texto.py "$JOGO" & }
  tem 2330 && { r arremesso-de-perto python3 $F/arremesso_de_perto.py "$JOGO" & }
  tem 2340 && { r desenhos-do-iwd python3 $F/desenhos_do_iwd.py conferir "$JOGO" & }
  tem 2320 && { r brilho-das-magias python3 $F/brilho_das_magias.py conferir "$JOGO" & }
  tem 2350 && { r so-de-depuracao python3 $F/so_de_depuracao.py "$JOGO" & }
  tem 2370 && { r voo-do-arremesso python3 $F/voo_do_arremesso.py "$JOGO" & }
  tem 2375 && { r golpes-no-arremesso python3 $F/golpes_no_arremesso.py "$JOGO" & }
  tem 2380 && { r gestos python3 $F/gestos.py conferir "$JOGO" & }
  tem 2380 && { r gestos-conjurar python3 $F/gestos_de_conjurar.py conferir "$JOGO" & }
  tem 2380 && { r acoes-e-movimentos python3 $F/acoes_e_movimentos.py conferir "$JOGO" & }
  tem 2390 && { r defesa-por-tipo python3 $F/defesa_por_tipo.py "$JOGO" & }
  tem 2400 && { r pressa-do-livro python3 $F/pressa_do_livro.py "$JOGO" & }
  tem 2410 && { r sem-versao-5 python3 $E/sem_versao.py "$JOGO" --leva 5 & }
  tem 2420 && { r equilibrio-de-itens python3 $F/equilibrio_de_itens.py "$JOGO" & }
  tem 2430 && { r vender-o-resto python3 $F/vender_o_resto.py "$JOGO" & }
  tem 2450 && { r poderes-atribuiveis python3 $E/poderes_atribuiveis.py "$JOGO" & }
  tem 2460 && { r racas-dominadas python3 $F/juiz_racas.py "$JOGO" & }
  tem 2460 && { r sub-racas-texto python3 $F/auditar_subracas.py "$JOGO" & }  # 01/01/2027: estava fora das leituras, e a leva 21 reprovava sem ninguem ver
  tem 2460 && { r racas-tracos python3 $F/racas_tracos.py "$JOGO" & }
  tem 2470 && { r preconceito python3 $F/preconceito.py "$JOGO" --conferir & }
  tem 2480 && { r gesto-deslocado python3 $F/animacoes_originais.py "$JOGO" --gesto & }
  tem 2490 && { r itens-de-usar python3 $F/itens_de_usar_decididos.py "$JOGO" & }
  tem 2500 && { r poderes-de-criaturas python3 $F/poderes_de_criaturas.py "$JOGO" --achados & }
  tem 2510 && { r so-uma-classe python3 $F/so_uma_classe.py "$JOGO" & }
  tem 2520 && { r registro-primeiro python3 $F/registro_primeiro.py "$JOGO" & }
  tem 2530 && { r fala-uma-vez python3 $HOME/Projetos/univo-core/entregas-eet/gerar_fala_uma_vez.py "$JOGO" --instalado & }
  tem 2540 && { r equipe-de-racas python3 $F/equipe_de_racas.py "$JOGO" & }
  tem 2570 && { r descanso python3 $F/descanso_variado.py conferir "$JOGO" & }
  tem 2580 && { r forca-duas-maos python3 $F/forca_duas_maos.py "$JOGO" & }
  tem 2600 && { r forca-no-arremesso python3 $F/forca_no_arremesso.py "$JOGO" & }
  tem 2610 && { r itens-inflados python3 $F/itens_inflados.py "$JOGO" & }
  tem 2630 && { r algoz python3 $F/algoz_iwd2.py "$JOGO" & }
  tem 2640 && { r golens python3 $F/golens.py "$JOGO" & }
  tem 2650 && { r mesmo-corpo python3 $F/mesmo_corpo.py "$JOGO" --conferir & }
  tem 2740 && { r poderes-dos-seis python3 $F/poderes_dos_seis.py "$JOGO" & }  # P370 e P378
  tem 2720 && { r titulos python3 $F/titulos_na_ficha.py "$JOGO" --conferir & }  # P385 a P388: P385 P386 P387 P388
  tem 2730 && { r toques-na-ficha python3 $F/toques_na_ficha.py "$JOGO" & }  # P385 P386 P387 P388
  tem 2745 && { r magias-resgatadas python3 $F/gerar_magias_resgatadas.py "$JOGO" --conferir & }  # P392
  tem 2760 && { r modelos-unidos python3 $F/modelos_unidos.py conferir "$JOGO" & }  # P393
  tem 2700 && { r olhos-no-jogo python3 $F/olhos_dos_seis.py conferir "$JOGO" & }  # P369
  tem 2750 && { r um-feitico-de-cada python3 $F/enxuga.py conferir "$JOGO" & r feiticos-repetidos python3 $F/feiticos_repetidos.py "$JOGO" & }  # P389 e P392
  tem 2770 && { r um-item-de-cada python3 $F/enxuga_itens.py conferir "$JOGO" & }  # P394
  tem 2780 && { r efeitos-enxutos python3 $F/enxuga_efeitos.py conferir "$JOGO" & r efeitos-certos python3 $F/efeitos_certos.py "$JOGO" & }  # P391
  tem 2790 && { r estados-certos python3 $F/estados_certos.py conferir "$JOGO" & }  # P391
  tem 2800 && { r consertos-guia python3 $F/consertos_guia.py "$JOGO" & r textos-de-todos python3 $F/consertos_textos.py "$JOGO" & }  # P391 e P154
  tem 2820 && { r prazos-originais python3 $F/prazos_originais.py "$JOGO" & }  # P154
  tem 2840 && r missoes-gemeas python3 $F/missoes_gemeas.py "$JOGO" &
  tem 2870 && { r pacotes-de-resistencia python3 $F/pacotes_de_resistencia.py "$JOGO" & r um-pacote-por-traco python3 $F/enxuga_pacotes.py conferir "$JOGO" & }  # P390
  tem 2850 && r entrega-esquecida python3 $F/entrega_esquecida.py "$JOGO" &
  tem 2860 && r regras-iguais python3 $F/regras_iguais.py "$JOGO" &
  tem 2880 && r sem-flecha python3 $F/sem_flecha.py "$JOGO" &
  tem 2890 && r acertos-tardios python3 $F/acertos_tardios.py "$JOGO" &  # P138 e P139
  tem 2930 && r armas-fracas python3 $F/armas_fracas.py "$JOGO" &  # P309
  tem 2900 && r vale-levanta python3 $F/vale_levanta.py "$JOGO" &  # P283
  tem 2910 && r oswald-voa python3 $F/oswald_voa.py "$JOGO" &  # P411
  tem 1970 && r por-cima python3 $F/por_cima.py "$JOGO" &  # P89, P289 e P401: vale com ou sem o 2920
  tem 2190 && r entregas-certas python3 $F/entregas_certas.py "$JOGO" &  # P319 e P389: quem entra ja no nivel; vale com ou sem o 2940
  tem 2960 && r copias-da-conversa python3 $F/copias_da_conversa.py "$JOGO" &  # P82: o companheiro que entra na conversa repete a resposta consertada
  tem 2970 && r usos-uma-vez python3 $F/usos_uma_vez.py "$JOGO" &  # P51: sair e voltar nao soma uso de poder
  r seis-acolitos python3 $F/seis_acolitos.py "$JOGO" &  # P31 e P87: vale com ou sem o 2950
  r acertos-da-zero python3 $F/acertos_da_zero.py "$JOGO" &  # P138, P84, P319: vale com ou sem o 2865
  tem 2830 && { r feiticos-originais python3 $F/feiticos_originais.py "$JOGO" & r furia-animal python3 $F/furia_animal.py "$JOGO" & }  # P398 a P400
  r itens-sem-espaco python3 $F/itens_sem_espaco.py "$JOGO" --original "Baldur's Gate Enhanced Edition" --original "Baldur's Gate II Enhanced Edition" --original "Icewind Dale Enhanced Edition" &  # 01/01/2027: item que nenhum espaco do corpo aponta nao cai
  r cores-que-fecham python3 $F/cores_que_fecham.py "$JOGO" &
  r biografias-no-jogo python3 $F/biografias_no_jogo.py "$JOGO" &  # P384: sem portao de componente, porque a falta dele e o defeito
  tem 2660 && { r itens-da-equipe python3 $F/itens_da_equipe_certos.py "$JOGO" & r monte-da-equipe python3 $F/monte_da_equipe.py "$JOGO" --instalado & }  # P379 a P382
  tem 2680 && { r corpos-restantes python3 $F/corpos_restantes.py "$JOGO" --conferir & }
  tem 2670 && { r itens-de-autor python3 $E/itens_de_autor_certos.py "$JOGO" & }
  tem 2590 && { r itens-iwd2-texto python3 $E/gerar_itens_iwd2.py "$JOGO" --salvamentos --instalado & }
  tem 2590 && { r grafia python3 $E/grafia_tlk.py "$JOGO" --instalado & }
  tem 2620 && { r bandos-equilibrados python3 $E/bandos_equilibrados.py conferir "$JOGO" & }
  tem 2420 && { r armas-fora-da-curva python3 $F/armas_fora_da_curva.py "$JOGO" & }
  tem 2260 && { r poderes-vazios python3 $F/poderes_vazios.py "$JOGO" & }
  # os criterios da versao 1 que nenhuma bateria media (docs/CRITERIOS-VERSAO-1.md; 01/01/2027): a final podia sair 0 com eles em 1. Cobra a lista: test_criterios_na_bateria.py
  r fichas-sem-defeito python3 $F/fichas_classes.py & r progressao-tabelas python3 $F/auditar_progressao.py "$JOGO" & r feiticos-inteiros python3 $F/auditar_feiticos.py "$JOGO" & r regras-mesa python3 $F/regras_mesa.py &
  r componentes-efeito python3 $F/conferir_componentes.py "$JOGO" & r arma-que-fere python3 $E/arma_que_fere.py "$JOGO" &  # a segunda leva 2 min
  tem 2190 && { r classes-dominadas python3 $F/juiz_classes.py "$JOGO" & r equipe-de-seis python3 $F/equipe_de_seis.py "$JOGO" & }
  tem 2290 && { r magias-dominadas python3 $F/magias_que_valem.py "$JOGO" & }  # nao e a magias-que-valem de cima, que so olha as protecoes de fogo e frio
  tem 2200 && { r texto-do-jogo python3 $F/texto_do_jogo.py "$JOGO" "$Q/texto"; r portas-do-mau python3 $F/portas_do_mau.py "$Q/texto"; r conta-do-mau python3 $F/conta_do_mau.py "$JOGO" "$Q/texto"; r atos-morais python3 $F/atos_morais.py "$JOGO" "$Q/texto"; } &  # ~3 min: as tres leem o texto da primeira
  wait
  cat "$Q"/{seis-acolitos,vozes-desperados,copias-da-conversa,entregas-certas,usos-uma-vez,armas-fracas,fichas,itens-sem-espaco,cores-que-fecham,olhos-no-jogo,biografias-no-jogo,retratos-dos-seis,retratos-dos-recrutaveis,oficio,racas-tabela,vozes,vozes-iwd2,retratos,vozes-feitico,lojas,arsenal,mapa-leitura,universo,unicos,recrutas,magias,defeitos,campos,missoes-fim,textos,remocoes-texto,ingles,iwd2,wiki,itens-iwd,kits-iwd2,criaturas-iwd,acertos,corpos-racas,nomes,sons,telas-iwd2,corpo-volta,referencias,flecha,mao,alto-nivel,golpes,itens-texto,habilidades,aihonen,cancoes-leitura,ocultos,tinta-itens,cor-figura,bonecos,missoes,pasta,inacabados,gigantes,presos,decididos,faixas,nome-bolsa,bhaal,fontes,livros,baus,diario,boo,saidas,foruns,blocos,historia,poderes,dificuldade,manual,combinacoes,mapas,efeitos-fecham,fala-uma-vez,equipe-de-racas,descanso,forca-duas-maos,forca-no-arremesso,fichas-sem-defeito,progressao-tabelas,feiticos-inteiros,regras-mesa,componentes-efeito,arma-que-fere}.saida $(tem 1490 && echo "$Q/sequenciador-linhas.saida") $(tem 2460 && echo "$Q/sub-racas-texto.saida") $(tem 1530 && echo "$Q/sem-versao.saida") $(tem 1560 && echo "$Q/sem-versao-2.saida") $(tem 1580 && echo "$Q/sem-versao-3.saida") $(tem 1910 && echo "$Q/sem-versao-4.saida") $(tem 2190 && echo "$Q/classes-livro.saida") $(tem 2240 && echo "$Q/cores-da-fala.saida") $(tem 2230 && echo "$Q/poderes-texto.saida") $(tem 2250 && echo "$Q/barreira-muda.saida") $(tem 2260 && echo "$Q/poderes-vazios.saida") $(tem 2270 && echo "$Q/cadencia-de-longe.saida") $(tem 2280 && echo "$Q/forca-de-longe.saida") $(tem 2290 && echo "$Q/magias-que-valem.saida") $(tem 2300 && echo "$Q/ca-como-o-texto.saida") $(tem 2320 && echo "$Q/brilho-das-magias.saida") $(tem 2350 && echo "$Q/so-de-depuracao.saida") $(tem 2330 && echo "$Q/arremesso-de-perto.saida") $(tem 2370 && echo "$Q/voo-do-arremesso.saida") $(tem 2375 && echo "$Q/golpes-no-arremesso.saida") $(tem 2720 && echo "$Q/titulos.saida") $(tem 2730 && echo "$Q/toques-na-ficha.saida") $(tem 2740 && echo "$Q/poderes-dos-seis.saida") $(tem 2745 && echo "$Q/magias-resgatadas.saida") $(tem 2760 && echo "$Q/modelos-unidos.saida") $(tem 2780 && echo "$Q/efeitos-enxutos.saida" "$Q/efeitos-certos.saida") $(tem 2790 && echo "$Q/estados-certos.saida") $(tem 2820 && echo "$Q/prazos-originais.saida") $(tem 2800 && echo "$Q/consertos-guia.saida" "$Q/textos-de-todos.saida") $(tem 2830 && echo "$Q/feiticos-originais.saida" "$Q/furia-animal.saida") $(tem 2380 && echo "$Q/gestos.saida" "$Q/gestos-conjurar.saida" "$Q/acoes-e-movimentos.saida") $(tem 2390 && echo "$Q/defesa-por-tipo.saida") $(tem 2400 && echo "$Q/pressa-do-livro.saida") $(tem 2410 && echo "$Q/sem-versao-5.saida") $(tem 2420 && echo "$Q/equilibrio-de-itens.saida" "$Q/armas-fora-da-curva.saida") $(tem 2430 && echo "$Q/vender-o-resto.saida") $(tem 2450 && echo "$Q/poderes-atribuiveis.saida") $(tem 2460 && echo "$Q/racas-dominadas.saida" "$Q/racas-tracos.saida") $(tem 2470 && echo "$Q/preconceito.saida") $(tem 2480 && echo "$Q/gesto-deslocado.saida") $(tem 2490 && echo "$Q/itens-de-usar.saida") $(tem 2500 && echo "$Q/poderes-de-criaturas.saida") $(tem 2510 && echo "$Q/so-uma-classe.saida") $(tem 2520 && echo "$Q/registro-primeiro.saida") $(tem 2340 && echo "$Q/desenhos-do-iwd.saida") $(tem 1930 && echo "$Q/morte-subita.saida") "$Q"/{conhecidos,templos-iwd,salvaguarda,feiticos-iguais,restos-relatos,sorteio}.saida $(tem 1640 && echo "$Q/magos.saida") $(tem 1660 && echo "$Q/bandos.saida") $(tem 1710 && echo "$Q/passagens.saida" "$Q/conversas-familiar.saida") $(tem 1730 && echo "$Q/regras-livro.saida") $(tem 1760 && echo "$Q/livros-saga.saida") $(tem 1570 && echo "$Q/contagens.saida") $(tem 2610 && echo "$Q/itens-inflados.saida") $(tem 2630 && echo "$Q/algoz.saida") $(tem 2590 && echo "$Q/itens-iwd2-texto.saida") $(tem 2590 && echo "$Q/grafia.saida") $(tem 2620 && echo "$Q/bandos-equilibrados.saida") $(tem 2640 && echo "$Q/golens.saida") $(tem 2650 && echo "$Q/mesmo-corpo.saida") $(tem 2840 && echo "$Q/missoes-gemeas.saida") $(tem 2850 && echo "$Q/entrega-esquecida.saida") $(tem 2860 && echo "$Q/regras-iguais.saida") $(tem 2870 && echo "$Q/pacotes-de-resistencia.saida" "$Q/um-pacote-por-traco.saida") $(tem 2750 && echo "$Q/um-feitico-de-cada.saida" "$Q/feiticos-repetidos.saida") $(tem 2770 && echo "$Q/um-item-de-cada.saida") $(tem 2680 && echo "$Q/corpos-restantes.saida") $(tem 2670 && echo "$Q/itens-de-autor.saida") $(tem 2660 && echo "$Q/itens-da-equipe.saida" "$Q/monte-da-equipe.saida") $(tem 2880 && echo "$Q/sem-flecha.saida") $(tem 2890 && echo "$Q/acertos-tardios.saida") $(tem 2900 && echo "$Q/vale-levanta.saida") $(tem 2910 && echo "$Q/oswald-voa.saida") $(tem 1970 && echo "$Q/por-cima.saida") $(tem 2190 && echo "$Q/classes-dominadas.saida" "$Q/equipe-de-seis.saida") $(tem 2290 && echo "$Q/magias-dominadas.saida") $(tem 2200 && echo "$Q/texto-do-jogo.saida" "$Q/portas-do-mau.saida" "$Q/conta-do-mau.saida" "$Q/atos-morais.saida") "$Q/acertos-da-zero.saida" | grep -qv '^0$' && ruim=1 ;;
jogo)
  shift; [ "${1:-}" = campanhas ] && { mkdir -p "$Q/campanhas"; timeout 3700 python3 $F/provar_save_inicial.py "$JOGO" "$Q/campanhas" --juntos 1 > "$Q/campanhas.txt" 2>&1; echo $? > "$Q/campanhas.saida"; echo "campanhas: saida $(cat "$Q/campanhas.saida")"; exit "$(cat "$Q/campanhas.saida")"; }  # so abre o jogo: roda no instalado. 28/12: a provar_campanhas.py esperava o save do 1o instante, que o 1210 desligou; ~30 min, acima do limite do r()
  [[ $(basename "$COPIA") == _prova* && -d $COPIA ]] || { echo "falta a copia $COPIA"; exit 2; }
  EQ=$(find "$HOME/Jogos/_saves-do-windows" -type d -path '*Morte De Gorion*/000000007-(Rafael Parise)-Pr*' | sort | head -1)
  # as bibliotecas do jogo de verdade (convidados e desarme): sem elas o P23 deu 0 na prova e falhou no jogo (27/12)
  VAGA=$HOME/.cache/eet-vaga.sh  # a fila de 3 partidas da maquina, por fora do prazo de 15 min; 3 = sem vaga, tenta de novo
  BIBLIOTECAS=$(env -u LD_PRELOAD python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import crash_eet; print(crash_eet.com_convidados(sys.argv[2]).get("LD_PRELOAD", ""))' "$F" "$COPIA" | tail -1); [ "${1:-}" = lista ] || echo "bibliotecas: ${BIBLIOTECAS:-nenhuma}"  # a lista e lida pelo trocar_final.py: so nomes
  TODAS="mapa racas paladino importado kits-jogo dominios subraca hla objetos classes unidas pericias tela cancelar arma reforma lote dispensados passagem semkit familiar convite compra soltos guia avisos viagem viagem2 vale2 fossos fimdovale trono arca volta falas espera magia_iwd edicao som quadros surtos formas progressao duplas corpos racas-jogo corpo-fica estalagem depois porta cancoes aprender recrutaveis-nivel rupert mira golpes-jogo arco criaturas-jogo magias-novas ocultos-jogo cria-cores cria-grupo cria-manto6 cria-manto7 cria-manto8 justica opcoes estresse-itens"
  tem 1180 && TODAS="$TODAS inacabados-jogo"
  tem 1320 && TODAS="$TODAS bhaal-jogo"; tem 1330 && TODAS="$TODAS sarevok"; tem 1340 && TODAS="$TODAS alma"; tem 1370 && TODAS="$TODAS kits-livro"; tem 1380 && TODAS="$TODAS druida"; tem 1390 && TODAS="$TODAS aura"; tem 1420 && TODAS="$TODAS devolvidos"
  # 26/12: P35, P169, P175 e P180, que so tinham sido vistos em jogo na copia de quem escreveu
  tem 2000 && TODAS="$TODAS compra-arremesso1 compra-arremesso2 luta-arremesso"
  tem 1650 && TODAS="$TODAS saida-convidado"  # 27/12: o convidado sai pelo botao da ficha; estava fora da lista
  tem 1310 && TODAS="$TODAS chefes-iwd"; tem 1440 && TODAS="$TODAS boo-jogo"; tem 1460 && TODAS="$TODAS foruns-jogo"; tem 1490 && TODAS="$TODAS sequenciadores"; tem 1510 && TODAS="$TODAS saidas-jogo"
  tem 2660 && TODAS="$TODAS fossos-equipe monte-jogo itens-equipe-jogo"
  tem 2700 && TODAS="$TODAS olhos-jogo"  # P369
  TODAS="$TODAS biografia biografia-tela biografia-area biografia-bg2 biografia-iwd1 biografia-iwd2 biografia-trono biografia-fossos"  # P384
  if [ "${1:-}" = lista ]; then # so diz os nomes das que ainda nao valem
    agora=$(digital "$JOGO"); l=""
    for n in $TODAS; do [ "$(cat "$Q/$n.saida" 2>/dev/null)" = 0 ] && [ "$(cat "$Q/$n.digital" 2>/dev/null)" = "$agora" ] || l="$l $n"; done
    echo $l; exit 0
  fi
  if [ "${1:-}" = faltam ]; then
    agora=$(digital "$JOGO"); set --
    for n in $TODAS; do [ "$(cat "$Q/$n.saida" 2>/dev/null)" = 0 ] && [ "$(cat "$Q/$n.digital" 2>/dev/null)" = "$agora" ] || set -- "$@" "$n"; done
    echo "faltam: $*"; [ $# -gt 0 ] || exit 0
  fi
  [ $# -gt 0 ] || set -- $TODAS
  for n in "$@"; do digital "$COPIA" > "$Q/$n.digital"; case $n in
    racas) rj racas python3 $F/provar_racas.py "$COPIA" "$Q/racas" --sem-depuracao ;;
    bhaal-jogo) rj bhaal-jogo python3 $F/provar_bhaal.py "$COPIA" "$Q/bhaal-jogo" --base "$BASE" ;;
    alma) rj alma python3 $F/provar_alma.py "$COPIA" "$Q/alma" --base "$BASE" ;;
    sarevok) rj sarevok python3 $F/provar_gatilhos_iwd.py "$COPIA" "$Q/sarevok" --casos sarevok,sarevok-imoen,sarevok-morta ;;
    chefes-iwd) rj chefes-iwd python3 $F/provar_gatilhos_iwd.py "$COPIA" "$Q/chefes-iwd" --casos trolls,purvis,vaarglan,malavon,templo ;;
    boo-jogo) rj boo-jogo python3 $F/provar_boo.py "$COPIA" "$Q/boo-jogo" --juntos 2 ;;
    foruns-jogo) rj foruns-jogo python3 $F/provar_foruns.py "$COPIA" "$Q/foruns-jogo" --juntos 2 ;;
    sequenciadores) rj sequenciadores python3 $F/provar_sequenciadores.py "$COPIA" "$Q/sequenciadores" --equipe "$EQ" ;;
    saidas-jogo) rj saidas-jogo python3 $HOME/Projetos/univo-core/entregas-eet/provar_saidas.py "$COPIA" "$Q/saidas-jogo" --casos mkhiin-depois,prazo-depois ;;  # 6 a 10 min: r() corta em 15
    aura) rj aura python3 $F/provar_aura.py "$COPIA" "$Q/aura" --base "$BASE" --equipe "$EQ" ;;
    devolvidos) rj devolvidos python3 $F/provar_devolvidos.py "$COPIA" "$Q/devolvidos" ;;
    druida) rj druida python3 $F/provar_druida.py "$COPIA" "$Q/druida" --base "$BASE" --equipe "$EQ" ;;
    kits-livro) rj kits-livro python3 $F/provar_kits_livro.py "$COPIA" "$Q/kits-livro" --base "$BASE" --equipe "$EQ" --sem-depuracao ;;
    subraca) rj subraca python3 $F/provar_subraca.py "$COPIA" "$Q/subraca" ;;
    mapa) rj mapa python3 $F/provar_mapa.py "$COPIA" "$Q/mapa" --base "$BASE" ;;
    hla) rj hla python3 $F/provar_hla.py "$COPIA" "$Q/hla" --base "$BASE" --equipe "$EQ" ;;
    objetos) rj objetos python3 $F/provar_objetos.py "$COPIA" "$Q/objetos" --base "$BASE" ;;
    classes) rj classes python3 $F/provar_classes.py "$COPIA" "$Q/classes" --base "$BASE" --equipe "$EQ" --sem-depuracao ;;
    unidas|pericias|tela|cancelar|arma) rj "$n" env COPIA="$COPIA" SAIDA="$Q/$n" bash $F/provas_dupla.sh "$n" ;;
    reforma) rj reforma env COPIA="$COPIA" SAIDA="$Q/reforma" bash $F/provar_reforma_equipes.sh ;;
    lote) rj lote python3 $F/provar_lote.py "$COPIA" "$Q/lote" ;;
    dispensados) rj dispensados python3 $F/provar_lote.py "$COPIA" "$Q/dispensados" --dispensados ;;
    passagem) rj passagem python3 $F/provar_passagem.py "$COPIA" "$Q/passagem" --base "$BASE" --equipe "$EQ" ;;
    semkit) rj semkit python3 $F/provar_dupla.py "$COPIA" "$Q/semkit" --base "$BASE" --equipe "$EQ" --sem-kit ;;
    familiar) rj familiar python3 $F/provar_familiar.py "$COPIA" "$Q/familiar" --base "$BASE" --equipe "$EQ" ;;
    convite) rj convite python3 $F/provar_convite.py "$COPIA" "$Q/convite" --base "$BASE" --equipe "$EQ" ;;
    compra|vale2|guia|avisos|viagem|fimdovale|trono|arca|volta|falas|espera|magia_iwd|edicao) rj "$n" python3 "$F/provar_$n.py" "$COPIA" "$Q/$n" --base "$BASE" --equipe "$EQ" ;;
    som) rj som python3 $F/provar_vozes.py "$COPIA" "$Q/som" --base "$BASE" --equipe "$EQ" ;;
    quadros) rj quadros python3 $F/medir_quadros.py "$COPIA" "$Q/quadros" --base "$BASE" --equipe "$EQ" --minimo 25 ;;
    viagem2) rj viagem2 python3 $F/provar_viagem.py "$COPIA" "$Q/viagem2" --base "$BASE" --equipe "$EQ" --segunda ;;
    fossos) rj fossos python3 $F/provar_fossos.py "$COPIA" "$Q/fossos" ;;
    surtos) rj surtos python3 $F/provar_surtos.py "$COPIA" "$Q/surtos" --base "$BASE" --equipe "$EQ" ;;
    formas) rj formas python3 $F/provar_surtos.py "$COPIA" "$Q/formas" --base "$BASE" --equipe "$EQ" --formas ;;
    progressao) rj progressao python3 $F/provar_progressao.py "$COPIA" "$Q/progressao" --base "$BASE" --equipe "$EQ" ;;
    duplas) rj duplas python3 $F/provar_duplas_todas.py "$COPIA" "$Q/duplas" --base "$BASE" --equipe "$EQ" ;;
    saida-convidado) rj saida-convidado python3 $F/provar_saida_convidado.py "$COPIA" "$Q/saida-convidado" --base "$BASE" --equipe "$EQ" ;;
    importado) rj importado python3 $F/provar_importado.py "$COPIA" "$Q/importado" ;;
    paladino) rj paladino python3 $F/provar_paladino.py "$COPIA" "$Q/paladino" --base "$BASE" --equipe "$EQ" ;;
    kits-jogo) rj kits-jogo python3 $F/provar_kits_jogo.py "$COPIA" "$Q/kits-jogo" --base "$BASE" --equipe "$EQ" ;;
    dominios) rj dominios python3 $F/provar_dominios_jogo.py "$COPIA" "$Q/dominios" --base "$BASE" --equipe "$EQ" ;;
    corpos) rj corpos python3 $F/provar_corpos.py "$COPIA" "$Q/corpos" --base "$BASE" --equipe "$EQ" ;;
    racas-jogo) rj racas-jogo python3 $F/provar_racas_novas.py "$COPIA" "$Q/racas-jogo" --base "$BASE" --equipe "$EQ" ;;
    estalagem) rj estalagem bash -c "bash $F/prova_criacao_iwd2.sh '$COPIA' p25 estalagem && python3 $F/provar_estalagem.py '$COPIA' && python3 $F/provar_estalagem.py '$COPIA' --recrutar" ;;
    depois) rj depois python3 $F/provar_depois.py "$COPIA" "$Q/depois" ;;
    cancoes) rj cancoes python3 $F/provar_cancoes.py "$COPIA" "$Q/cancoes" --base "$BASE" ;;
    inacabados-jogo) rj inacabados-jogo python3 $F/provar_inacabados.py "$COPIA" "$Q/inacabados-jogo" --base "$BASE" ;;
    # P93, P102, P103, P105, P113, P114, P118, P128, P131, P132, P149, P155, P158 (25/12): so rodavam na copia de montagem
    desenvolvedor) folga; timeout 1800 python3 $F/provar_uma_hora.py "$COPIA" "$Q/desenvolvedor" --base "$BASE" --equipe "$EQ" --minutos 16 --desenvolvedor > "$Q/desenvolvedor.txt" 2>&1; echo $? > "$Q/desenvolvedor.saida"; echo "desenvolvedor: saida $(cat "$Q/desenvolvedor.saida")"  # P159, ~18 min: fora do "faltam"
          [ "$(cat "$Q/desenvolvedor.saida")" = 0 ] || ruim=1 ;;
    estresse-itens) rj estresse-itens python3 $F/provar_estresse_itens.py "$COPIA" "$Q/estresse-itens" ;;  # P167
    opcoes) rj opcoes python3 $F/provar_opcoes.py "$COPIA" "$Q/opcoes" ;;  # P157
    justica) rj justica python3 $F/provar_justica.py "$COPIA" "$Q/justica" --base "$BASE" --equipe "$EQ" ;;  # P170
    rupert|mira) rj "$n" python3 "$F/provar_$n.py" "$COPIA" "$Q/$n" ;;
    golpes-jogo) rj golpes-jogo python3 $F/provar_golpes.py "$COPIA" "$Q/golpes-jogo" --base "$BASE" --equipe "$EQ" ;;
    arco) rj arco python3 $F/provar_golpes.py "$COPIA" "$Q/arco" --base "$BASE" --equipe "$EQ" --arco ;;
    criaturas-jogo) rj criaturas-jogo python3 $F/provar_criaturas_iwd.py "$COPIA" "$Q/criaturas-jogo" --base "$BASE" ;;
    magias-novas) rj magias-novas python3 $F/provar_magias_novas.py "$COPIA" "$Q/magias-novas" --base "$BASE" --equipe "$EQ" ;;
    ocultos-jogo) rj ocultos-jogo python3 $F/provar_ocultos.py "$COPIA" "$Q/ocultos-jogo" --base "$BASE" --equipe "$EQ" ;;
    cria-cores|cria-grupo|cria-manto[678]) rj "$n" bash $F/prova_criacao_iwd2.sh "$COPIA" "final-$n" "${n#cria-}" ;;
    porta|aprender) rj "$n" python3 "$F/provar_$n.py" "$COPIA" "$Q/$n" --base "$BASE" --equipe "$EQ" ;;
    # ~25 min, acima do limite de r(). A pasta leva a impressao digital: a fila nao repete grupo que ja deu 0, e o 0 de outra copia nao serve
    recrutaveis-nivel) folga; bash $F/provar_recrutaveis_fila.sh "$COPIA" "$Q/$n/$(cut -c1-12 "$Q/$n.digital")" > "$Q/$n.txt" 2>&1; echo $? > "$Q/$n.saida"; echo "$n: saida $(cat "$Q/$n.saida")"; [ "$(cat "$Q/$n.saida")" = 0 ] || ruim=1 ;;
    corpo-fica) rj corpo-fica python3 $F/provar_corpo_fica.py "$COPIA" "$Q/corpo-fica" --base "$BASE" --equipe "$HOME/.cache/eet-racas-equipe" ;;
    fossos-equipe) rj fossos-equipe python3 $F/provar_fossos_da_equipe.py "$COPIA" "$Q/fossos-equipe" ;;
    monte-jogo) rj monte-jogo python3 $F/provar_monte_da_equipe.py "$COPIA" "$Q/monte-jogo" ;;
    itens-equipe-jogo) rj itens-equipe-jogo python3 $F/provar_itens_da_equipe.py "$COPIA" "$Q/itens-equipe-jogo" ;;
    biografia) rj biografia python3 $F/provar_biografia.py "$COPIA" "$Q/biografia" ;;  # P384: a lista e quem sai da equipe
    biografia-area|biografia-bg2|biografia-iwd[12]|biografia-trono|biografia-fossos) rj "$n" python3 $F/provar_biografia_viagem.py "$COPIA" "$Q/$n" "${n#biografia-}" ;;  # P384: mudar de area, carregar e as passagens
    olhos-jogo) rj olhos-jogo python3 $F/provar_olhos.py "$COPIA" "$Q/olhos-jogo" ;;  # P369: com e sem a biblioteca, os seis na mochila
    biografia-tela) rj biografia-tela python3 $F/provar_biografia_na_tela.py "$COPIA" "$Q/biografia-tela" ;;  # P384: os seis criados clicando, em tres campanhas
    luta-arremesso) rj luta-arremesso python3 $F/provar_arremesso_luta.py "$COPIA" "$Q/luta-arremesso" --base "$BASE" --equipe "$EQ" ;;
    soltos) rj soltos python3 $F/provar_compra.py "$COPIA" "$Q/soltos" --base "$BASE" --soltos ;;
    compra-arremesso1|compra-arremesso2) rj "$n" python3 $F/provar_compra.py "$COPIA" "$Q/$n" --base "$BASE" --arremesso "${n#compra-arremesso}" ;;
    hora) folga; timeout 5400 python3 $F/provar_uma_hora.py "$COPIA" "$Q/hora" --base "$BASE" --equipe "$EQ" > "$Q/hora.txt" 2>&1; echo $? > "$Q/hora.saida"; echo "hora: saida $(cat "$Q/hora.saida")"  # ~65 min: fora do "faltam"
          [ "$(cat "$Q/hora.saida")" = 0 ] || ruim=1 ;;
    *) echo "prova desconhecida: $n"; exit 2 ;; esac; done ;;
copiar)
  [[ $(basename "$COPIA") == _prova* && ! -e $COPIA ]] || { echo "a copia $COPIA ja existe ou nao se chama _prova*"; exit 2; }
  cp -a --reflink=always "$JOGO" "$COPIA" || exit 2
  a=$(digital "$JOGO"); b=$(digital "$COPIA")
  [ "$a" = "$b" ] || { echo "a copia saiu diferente do jogo"; exit 1; }
  echo "$a" > "$COPIA.digital"; echo "copia identica: $COPIA $a" ;;
digital)
  [ -d "${2:-}" ] || exit 2; digital "$2" ;;  # a impressao digital de uma pasta de jogo
vale)
  shift; [ $# -gt 0 ] || exit 2
  agora=$(digital "$JOGO")
  for n in "$@"; do
    if [ "$(cat "$Q/$n.saida" 2>/dev/null)" = 0 ] && [ "$(cat "$Q/$n.digital" 2>/dev/null)" = "$agora" ]; then echo "$n: vale"
    else echo "$n: NAO vale (falhou, ou o jogo mudou depois da prova)"; ruim=1; fi; done ;;
resumo)
  # a pesada tem modo proprio: sem ela rodada neste jogo, o resumo reprova em vez de calar
  pesadas_faltam && ruim=1
  tem 2610 && [ ! -e "$Q/equipe-de-itens.saida" ] && echo 125 > "$Q/equipe-de-itens.saida"
  # P168: por qual prova passou cada componente; so aqui, porque le o placar das partidas (5 s)
  r cobertura python3 $F/cobertura_componentes.py "$JOGO" --abertos "$ABRIU/abertos" --placar "$Q" --motivos docs/componentes-motivos.json --conferir
  for f in "$Q"/*.saida; do echo "$(basename "$f" .saida): $(cat "$f")"; done; grep -hv '^0$' "$Q"/*.saida >/dev/null && ruim=1 ;;
pesadas)
  # P309 e P321: que arma, item ou estilo e obrigatorio ou morto. Fora das leituras, que se repetem a cada montagem: uma vez, na versao final, sem partida ao lado. Uma parte por momento da saga, todas juntas;
  # 2 vagas cada = 12, os lugares que a bateria ja usa nesta maquina. So a ultima julga: "morto" e o que nao serve em momento NENHUM, e uma parte sozinha acusaria a toa. Com numeros, refaz so esses momentos
  # prazo por momento = o dobro do mais lento, medido em 01/01/2027, 18h40, neste PC (12 lugares, os seis juntos e uma partida ao lado): 7 e 12, 19 min; 10, 22; 30, 27; 20, 34; 16, 38. Ao todo 38 min e 4,7 GB de memoria no pico
  shift; [ "${1:-}" != falta ] || { pesadas_faltam && exit 1; exit 0; }
  if [ "${1:-}" = gemea ]; then [ -n "${2:-}" ] || exit 2
    com_luth "$JOGO" || { echo "este jogo nao tem o mod do Luth: a conta se faz nele mesmo"; exit 2; }
    onde=$(medido "$2") || { echo "equipe-de-itens: $onde"; exit 1; }
    if [ -n "${3:-}" ]; then ls "$3"/equipe-de-itens*.digital > /dev/null 2>&1 || { echo "sem resultados em $3"; exit 2; }
      rm -f -- "$Q"/equipe-de-itens.* "$Q"/equipe-de-itens-*; cp -- "$3"/equipe-de-itens* "$Q"/; fi
    readlink -f "$onde" > "$Q/equipe-de-itens.gemea"; pesadas_faltam && exit 1; exit 0; fi
  onde=$(medido) || { echo "equipe-de-itens: $onde"; exit 1; }
  mkdir -p "$Q/itens"; rm -f -- "$Q/equipe-de-itens.saida" "$Q/equipe-de-itens.digital"; antes=$(digital "$onde")
  for m in ${*:-$MOMENTOS}; do rm -f -- "$Q/itens/$m.conta"; echo "$antes" > "$Q/equipe-de-itens-$m.digital"; EET_VAGAS=2 PRAZO=${PRAZO_ITENS:-4800} r "equipe-de-itens-$m" python3 $F/equipe_de_itens.py "$onde" --momentos "$m" --guardar "$Q/itens/$m.conta" & done; wait
  r equipe-de-itens python3 $F/equipe_de_itens.py --juntar $(printf "$Q/itens/%s.conta " $MOMENTOS); digital "$onde" > "$Q/equipe-de-itens.digital"; cat "$Q/equipe-de-itens.txt"
  pesadas_faltam && ruim=1 ;;  # momento guardado de outra montagem, ou instalacao no meio da conta
*) sed -n 2,9p "$0"; exit 2 ;;
esac
exit $ruim
exit
}

#!/bin/bash
# Reinstala componentes do univo_eet numa COPIA de prova (~/Jogos/_prova-*), nunca na versao final.
# Uso: bash ferramentas/instalar_na_prova.sh ~/Jogos/_prova-fichas 650 660
#      bash ferramentas/instalar_na_prova.sh COPIA --tirar     tira todos os do ORDEM e guarda a lista em COPIA/univo_eet/postos.txt (refazer_interface.sh)
set -u
tudo() {  # numa funcao o bash le o arquivo inteiro antes: editar com ele rodando nao estraga mais a copia (25/12)
C=$(realpath "$1"); shift
case "$C" in */Jogos/_prova-*) ;; *) echo "so em copia _prova-*"; exit 2;; esac
AQUI=$(cd "$(dirname "$0")/.." && pwd)
# com a grafia do motor o WeiDU varre o override inteiro a cada arquivo: 95% do tempo e do sistema (2630: 14 min; 30/12). O proprio registro diz se ela esta posta
if [ -e "$C/.grafia-override.json" ]; then python3 "$HOME/Projetos/univo-core/entregas-eet/grafia_override.py" "$C" --desfazer | tail -1; [ ! -e "$C/.grafia-override.json" ] || { echo "PAROU: a grafia nao voltou"; exit 1; }; echo "AVISO: no fim, grafia_override.py $C --aplicar"; fi
W() { (cd "$C" && ./weidu univo_eet/univo_eet.tp2 --game . --noautoupdate --no-exit-pause --skip-at-view --use-lang pt_BR --language 0 "$@" </dev/null); }
posto() { grep -qi "^~univo_eet/univo_eet.tp2~ #0 #$1 " "$C/WeiDU.log"; }
# Cada um destes le o que o anterior JA instalou: um por chamada, nesta ordem (25/12: 975 e 980 na mesma chamada davam 21 magias a menos).
# Pedir um refaz tambem os que vem depois dele: o --force-install deixa no lugar velho o que ja estava posto, e o 985 ficava ANTES do 977 (25/12).
ORDEM="975 977 980 985 990 995 1000 1010 1020 1030 1040 1050 1060 1070 1080 1090 1100 1110 1120 1130 1140 1150 1170 1175 1180 1190 1210 1230 1240 1260 1270 1280 1370 1290 1300 1350 1250 1200 1160 1310 1320 1330 1340 1380 1390 1400 1410 1420 1430 1440 1450 1460 1470 1480 1490 1510 1530 1540 1570 1560 1590 1600 1630 1550 1580 1620 1680 1360 1650 1640 1660 1720 1610 1700 1710 1730 1740 1750 1760 1770 1780 1790 1810 1820 1830 1800 1840 1850 1860 1870 1880 1890 1900 1910 1920 1930 1940 1950 1960 1980 1970 2000 1990 2010 2020 2030 2035 2060 2070 2080 2100 2110 2120 2130 2140 2150 2160 2170 2180 2190 2210 2220 2200 2240 2260 2270 2280 2290 2300 2310 2330 2230 2250 2340 2320 2350 2360 2370 2375 2380 2390 2400 2410 2420 2430 2440 2450 2460 2470 2480 2490 2500 2510 2520 2530 2540 2550 2560 2640 2650 2680 2570 2580 2600 2610 2670 2660 2630 2590 2620 2690 2700 2710 2720 2730 2740 2745 2748 2760 2750 2770 2780 2790 2800 2810 2820 2830 2840 2850 2860 2865 2870 2880 2890 2900 2910 2920 2930 2940 2950 2960 2970 2980 2985 3000 3010 1690"  # 1690 fecha os roteiros. 1610 depois de todos os que mexem em ficha: elas saem do jogo como ele esta na hora. 1360 logo antes: le o UVFBB do 990, as cancoes do 1100 e as conversas ja mexidas (26/12: antes de todos, parou a montagem)
if [ "${1:-}" = --tirar ]; then
  fora=(); lista=$(cat "$C/univo_eet/postos.txt" 2>/dev/null)
  # --tirar --de-cima: so os postos DEPOIS da pintura de item e da bolsa. Tirar a pintura com eles por cima repunha os ~20, duas vezes (13 min cada, 27/12); tirar os de baixo com a pintura posta a repunha (19 min)
  topo=0; [ "${2:-}" = --de-cima ] && topo=$(grep -niE "^~univo_(item|bolsa)/univo_(item|bolsa).tp2~ #0 #0 " "$C/WeiDU.log" | head -1 | cut -d: -f1)
  [ "${2:-}" != --de-cima ] || [ -n "$topo" ] || { echo "sem pintura nem bolsa: nada por cima"; exit 0; }
  acima() { [ "$(grep -niE "^~univo_eet/univo_eet.tp2~ #0 #$1 " "$C/WeiDU.log" | tail -1 | cut -d: -f1)" -gt "$topo" ]; }
  for n in $ORDEM; do posto $n && acima $n && { fora+=(--force-uninstall "$n"); lista+=" $n"; }; done
  echo $lista > "$C/univo_eet/postos.txt"  # antes de tirar: se cair no meio, a proxima vez ainda sabe o que repor
  [ ${#fora[@]} -eq 0 ] || W "${fora[@]}" > ~/.cache/eet-audit/weidu-$(basename "$C")-tirar.log 2>&1
  for n in $ORDEM; do posto $n && [[ " ${fora[*]-} " == *" $n "* ]] && { echo "nao tirou o $n"; exit 1; }; done
  echo "tirados:$lista"; exit 0
fi
em_ordem=(); resto=(); tirar=()
for n in $ORDEM; do if [[ " $* " == *" $n "* ]] || { [ ${#em_ordem[@]} -gt 0 ] && posto $n; }; then em_ordem+=("$n"); posto $n && tirar+=(--force-uninstall "$n"); fi; done
for n in "$@"; do [[ " $ORDEM " == *" $n "* ]] || resto+=("$n"); done
mkdir -p "$C/univo_eet" ~/.cache/eet-audit
# a copia com as racas novas leva a reserva das linhas do splprot escrita nos pacotes dela; a pasta nova por cima a apagava, e tirar a aparencia do meio trocava "nivel > n" por "nivel <= n" (30/12)
reserva=0; grep -qs "reserva das linhas fixas do splprot" "$C/univo_aparencia/dados/fica/fica.tpa" && reserva=1
cp -r "$AQUI/mods/univo_eet/." "$C/univo_eet/"
[ $reserva = 0 ] || python3 "$AQUI/ferramentas/linhas_fixas.py" reservar "$C" --aplicar || { echo "PAROU: a reserva do splprot"; exit 1; }
instala() {
  local L r args=(); L=~/.cache/eet-audit/weidu-$(basename "$C")-$1.log
  for n in "$@"; do args+=(--force-install "$n"); done
  W "${args[@]}" > "$L" 2>&1; r=$?
  grep -nE "ERROR|Fatal|WARN|SUCCESS|PARSE|near line" "$L" | cut -c1-250 | head -20; echo "weidu $r ($L)"
  # o WeiDU adivinha uma acao mal escrita e diz SUCCESSFULLY INSTALLED assim mesmo: o 1430 mexia no Zorl em vez da Brandi (26/12)
  grep -q "PARSE ERROR" "$L" && { echo "roteiro ou conversa mal escrita: ver $L"; return 1; }
  python3 "$AQUI/ferramentas/textos_convertidos.py" "$C" --conferir || { echo "um mod perdeu os textos ao ser reposto"; return 1; }
  return $r
}
# repor os de baixo devolve ao ingles duas descricoes que o 970 procura em portugues, e ele sai "com avisos" (28 e 29/12: parou a leva duas vezes). So esse aviso, sozinho: voltam da base e segue
baixo() {
  instala "$@"; local r=$? L=~/.cache/eet-audit/weidu-$(basename "$C")-$1.log
  [ $r = 3 ] && [ -d "${DE:-}" ] && [ "$(grep 'INSTALLED WITH WARNINGS' "$L" | grep -vc 'Kits do Icewind Dale 2:')" = 0 ] || return $r
  python3 "$AQUI/ferramentas/textos_da_base.py" "$DE" "$C" --sem-os-de-cima --voltar 284388,284400 --aplicar
}
# repor um componente de baixo (690, 830...) tira e repoe os mods acima dele e desfaz o que os nossos scripts gravaram por cima: refaz aqui, antes do 975 em diante (28/12)
[ ${#resto[@]} -eq 0 ] || { baixo "${resto[@]}" && bash "$AQUI/ferramentas/ajustes_da_pilha.sh" "$C"; } || exit 1
# o que e de outro mod nosso e estava por cima volta sozinho, ou nao volta: em 31/12 tirar o 2190 derrubou a aparencia, que cita um item dele (UVSS01A), e a leva ia seguir sem os corpos
alheios() { LC_ALL=C grep -a '^~' "$C/WeiDU.log" | LC_ALL=C grep -avi '^~univo_eet/' | LC_ALL=C sed -E 's/^(~[^~]+~ #[0-9]+ #[0-9]+).*/\L\1/' | sort; }
antes=$(alheios)
[ ${#tirar[@]} -eq 0 ] || W "${tirar[@]}" > ~/.cache/eet-audit/weidu-$(basename "$C")-tirar.log 2>&1 || { echo "nao tirou: ${tirar[*]}"; exit 1; }
cairam=$(comm -23 <(echo "$antes") <(alheios)); [ -z "$cairam" ] || { echo "PAROU: ao tirar, cairam: $cairam"; echo "por o que falta deles antes de seguir (aparencia: refazer_aparencia.sh)"; exit 1; }
for n in ${em_ordem[@]+"${em_ordem[@]}"}; do
  case $n in  # os numeros livres e os pares valem so para esta instalacao: geram-se na hora, com ele e os de depois ja tirados
    975) python3 "$AQUI/ferramentas/gerar_magias_iwd2.py" "$C" || exit 2;;
    977) python3 "$AQUI/ferramentas/gerar_ocultos.py" "$C" || exit 2;;
    1080) rm -rf -- "$C/univo_eet/chapeu"; python3 "$AQUI/ferramentas/chapeu_antigo.py" "$C" "$C/univo_eet/chapeu" || exit 2;;
    2710) rm -rf -- "$C/univo_eet/salvaguarda_fim"; mkdir -p "$C/univo_eet/salvaguarda_fim"; python3 "$HOME/Projetos/univo-core/entregas-eet/salvaguarda_bhaal.py" montar "$C" "$C/univo_eet/salvaguarda_fim" || exit 2;;
    2720) python3 "$AQUI/ferramentas/titulos_na_ficha.py" "$C" --saida "$C/univo_eet/lib/titulos.lua" || exit 2;;  # os numeros dos nomes mudam a cada montagem
    2760) rm -rf -- "$C/univo_eet/modelos"; python3 "$AQUI/ferramentas/modelos_unidos.py" montar "$C" "$C/univo_eet/modelos" || exit 2;;
    2745) python3 "$AQUI/ferramentas/gerar_magias_resgatadas.py" "$C" || exit 2;;
    2748) mkdir -p "$C/univo_eet/brilho_resgatadas"; python3 "$AQUI/ferramentas/brilho_das_magias.py" montar "$C" "$C/univo_eet/brilho_resgatadas" --faltam || exit 2
          rm -rf -- "$C/univo_eet/mao_resgatadas"; if [ -f "$C/override/uvusar.txt" ]; then python3 "$AQUI/ferramentas/usadas.py" faltam "$C" "$C/univo_eet/mao_resgatadas" || exit 2; fi;;
    2880) rm -rf -- "$C/univo_eet/sem_flecha"; python3 "$AQUI/ferramentas/sem_flecha.py" montar "$C" "$C/univo_eet/sem_flecha" || exit 2;;
    2890) rm -rf -- "$C/univo_eet/acertos_tardios"; python3 "$AQUI/ferramentas/acertos_tardios.py" montar "$C" "$C/univo_eet/acertos_tardios" || exit 2;;
    2920) rm -rf -- "$C/univo_eet/por_cima"; python3 "$AQUI/ferramentas/por_cima.py" montar "$C" "$C/univo_eet/por_cima" || exit 2;;
    2940) rm -rf -- "$C/univo_eet/entregas_certas"; python3 "$AQUI/ferramentas/entregas_certas.py" montar "$C" "$C/univo_eet/entregas_certas" || exit 2;;
    2780) mkdir -p "$C/univo_eet/enxuga_efeitos"; python3 "$AQUI/ferramentas/enxuga_efeitos.py" montar "$C" "$C/univo_eet/enxuga_efeitos" || exit 2;;
    2790) rm -rf -- "$C/univo_eet/estados"; mkdir -p "$C/univo_eet/estados"; python3 "$AQUI/ferramentas/estados_certos.py" montar "$C" "$C/univo_eet/estados" || exit 2;;
    2750) rm -rf -- "$C/univo_eet/enxuga"; mkdir -p "$C/univo_eet/enxuga"; python3 "$AQUI/ferramentas/enxuga.py" montar "$C" "$C/univo_eet/enxuga" || exit 2;;
    2870) python3 "$AQUI/ferramentas/enxuga_pacotes.py" gerar "$C" "$C/univo_eet/enxuga_pacotes" || exit 2;;
    2770) rm -rf -- "$C/univo_eet/enxuga_itens"; mkdir -p "$C/univo_eet/enxuga_itens"; python3 "$AQUI/ferramentas/enxuga_itens.py" montar "$C" "$C/univo_eet/enxuga_itens" || exit 2;;
    2700|2980) python3 "$AQUI/ferramentas/olhos_dos_seis.py" gerar "$C" --mod "$C/univo_eet" || exit 2;;
    2660) python3 "$AQUI/ferramentas/gerar_itens_da_equipe.py" "$C" --mod "$C/univo_eet" || exit 2;;
    1070) python3 "$AQUI/ferramentas/gerar_flecha.py" "$C" "$C/univo_eet/flecha" || exit 2;;
    1060) python3 "$AQUI/ferramentas/estocada_antiga.py" "$C" "$C/univo_eet/estocada" || exit 2;;
    1110) rm -rf -- "$C/univo_eet/icones"; python3 "$AQUI/ferramentas/icones_certos.py" "$C" "$C/univo_eet/icones" --originais "$AQUI/Baldur's Gate Enhanced Edition" "$AQUI/Baldur's Gate II Enhanced Edition" "$AQUI/Icewind Dale Enhanced Edition" || exit 2;;
    1120) python3 "$AQUI/ferramentas/cursor_iwd2.py" "$C/univo_eet/cursor" || exit 2;;
    1130) rm -rf -- "$C/univo_eet/elmos"; python3 "$AQUI/ferramentas/elmos_iguais.py" "$C" "$C/univo_eet/elmos" || exit 2;;
    1450) rm -rf -- "$C/univo_eet/saidas"; python3 "$AQUI/ferramentas/gerar_saidas.py" montar "$C" "$C/univo_eet/saidas" 1450 || exit 2;;
    1540) rm -rf -- "$C/univo_eet/encontros"; python3 "$AQUI/ferramentas/gerar_saidas.py" montar "$C" "$C/univo_eet/encontros" 1540 || exit 2;;
    1360) python3 "$AQUI/ferramentas/gerar_talentos.py" mod "$C" || exit 2;;
    1250) python3 "$AQUI/ferramentas/gerar_dificuldade.py" montar "$C" || exit 2;;
    1200) rm -rf -- "$C/univo_eet/gigantes" "$C/univo_eet/gigantes-letras.json"; python3 "$AQUI/ferramentas/bonecos_gigantes.py" montar "$C" "$C/univo_eet/gigantes" --tph "$C/univo_eet/lib/gigantes.tph" || exit 2;;
    1160) python3 "$AQUI/ferramentas/aceita_tinta.py" "$C" --itens "$C/univo_eet/aceita-tinta.json" > /dev/null
      python3 "$AQUI/ferramentas/tinta_inicial.py" "$C" --fichas "$C/univo_eet/aceita-tinta.json" --saida "$C/univo_eet/lib/tinta_inicial.tph" || exit 2;;
    1640) rm -rf -- "$C/univo_eet/encapuzados"; mkdir -p "$C/univo_eet/encapuzados"; python3 "$HOME/Projetos/univo-core/entregas-eet/encapuzados.py" montar "$C" "$C/univo_eet/encapuzados" || exit 2;;
    1660) rm -rf -- "$C/univo_eet/bandos"; python3 "$HOME/Projetos/univo-core/entregas-eet/encontros_montar.py" montar "$C" "$C/univo_eet/bandos" || exit 2;;
    1720) rm -rf -- "$C/univo_eet/emboscadas"; python3 "$HOME/Projetos/univo-core/entregas-eet/emboscadas_montar.py" montar "$C" "$C/univo_eet/emboscadas" || exit 2;;
    2570) rm -rf -- "$C/univo_eet/descanso"; python3 "$AQUI/ferramentas/descanso_variado.py" montar "$C" "$C/univo_eet/descanso" || exit 2;;
    2590) rm -rf -- "$C/univo_eet/itens_iwd2"; python3 "$HOME/Projetos/univo-core/entregas-eet/gerar_itens_iwd2.py" "$C" --salvamentos --saida "$C/univo_eet/itens_iwd2" || exit 2;;
    2620) rm -rf -- "$C/univo_eet/bandos_equilibrados"; python3 "$HOME/Projetos/univo-core/entregas-eet/bandos_equilibrados.py" montar "$C" "$C/univo_eet/bandos_equilibrados" || exit 2;;
    1760) rm -rf -- "$C/univo_eet/livros"; python3 "$AQUI/ferramentas/livros_da_saga.py" "$C" --montar "$C/univo_eet/livros" || exit 2;;
    1800) rm -rf -- "$C/univo_eet/desarme"; python3 "$AQUI/ferramentas/desarme.py" montar "$C" "$C/univo_eet/desarme" || exit 2;;
    2060) rm -rf -- "$C/univo_eet/protagonista"; python3 "$AQUI/ferramentas/conversa_ao_protagonista.py" montar "$C" "$C/univo_eet/protagonista" || exit 2;;
    2080) rm -rf -- "$C/univo_eet/martelo2m"; python3 "$AQUI/ferramentas/boneco_martelo2m.py" montar "$C" "$C/univo_eet/martelo2m" --tph "$C/univo_eet/lib/martelo2m.tph" || exit 2;;
    2100) rm -rf -- "$C/univo_eet/bastarda2m"; python3 "$AQUI/ferramentas/bastarda2m.py" montar "$C" "$C/univo_eet/bastarda2m" --tph "$C/univo_eet/lib/bastarda2m.tph" || exit 2;;
    2110) rm -rf -- "$C/univo_eet/dado_grande"; python3 "$AQUI/ferramentas/dado_grande.py" montar "$C" "$C/univo_eet/dado_grande" --tph "$C/univo_eet/lib/dado_grande.tph" || exit 2;;
    2150) rm -rf -- "$C/univo_eet/pericias"; python3 "$AQUI/ferramentas/itens_historia.py" "$C" --montar "$C/univo_eet/pericias/uvhistor.txt" || exit 2;;
    2450) python3 "$HOME/Projetos/univo-core/entregas-eet/poderes_atribuiveis.py" "$C" --consertos "$C/univo_eet/lib/poderes_atribuiveis.tph" > /dev/null; [ $? -lt 2 ] || exit 2;;  # 1 = ha o que consertar, que e o esperado aqui
    2470) python3 "$AQUI/ferramentas/preconceito.py" "$C" --gerar "$C/univo_eet/lib" || exit 2;;
    2520) mkdir -p "$C/univo_eet/registro"; python3 "$HOME/Projetos/univo-core/entregas-eet/gerar_registro_primeiro.py" "$C" --saida "$C/univo_eet/registro/registro_primeiro.d" || exit 2;;
    2530) mkdir -p "$C/univo_eet/falas"; python3 "$HOME/Projetos/univo-core/entregas-eet/gerar_fala_uma_vez.py" "$C" --saida "$C/univo_eet/falas" || exit 2;;
    2865) rm -rf -- "$C/univo_eet/acertos_da_zero"; python3 "$AQUI/ferramentas/acertos_da_zero.py" montar "$C" "$C/univo_eet/acertos_da_zero" || exit 2;;
    2190) rm -rf -- "$C/univo_eet/classes"; python3 "$AQUI/ferramentas/classes_do_livro.py" montar "$C" "$C/univo_eet/classes" || exit 2;;
    2230) rm -rf -- "$C/univo_eet/poderes"; python3 "$AQUI/ferramentas/poderes_com_texto.py" montar "$C" "$C/univo_eet/poderes" || exit 2;;
    2250) rm -rf -- "$C/univo_eet/barreira"; python3 "$AQUI/ferramentas/barreira_muda.py" montar "$C" "$C/univo_eet/barreira/barreira.tph" || exit 2;;
    2340) rm -rf -- "$C/univo_eet/desenhos"; python3 "$AQUI/ferramentas/desenhos_do_iwd.py" montar "$C" "$C/univo_eet/desenhos" || exit 2;;
    2380) rm -rf -- "$C/univo_eet/gestos"; python3 "$AQUI/ferramentas/gestos.py" montar "$C" "$C/univo_eet/gestos" || exit 2;;
    2320) rm -rf -- "$C/univo_eet/brilho"; python3 "$AQUI/ferramentas/brilho_das_magias.py" montar "$C" "$C/univo_eet/brilho" || exit 2;;
    1870) python3 "$AQUI/ferramentas/guardas_das_fadas.py" "$C" "$AQUI/mods/univo_eet/lib/encanto_das_fadas.tph" "$C/univo_eet/lib/encanto_das_fadas.tph" || exit 2;;
    1610) rm -rf -- "$C/univo_eet/salvaguarda"; mkdir -p "$C/univo_eet/salvaguarda"; python3 "$HOME/Projetos/univo-core/entregas-eet/salvaguarda_bhaal.py" montar "$C" "$C/univo_eet/salvaguarda" || exit 2;;
    980) python3 "$AQUI/ferramentas/kits_iwd2.py" "$C" --dominios "$C/univo_eet/lib/dominios_dados.tpa" || exit 2;;
  esac
  instala $n || exit 1
done
}
tudo "$@"; exit

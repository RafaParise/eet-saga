#!/bin/bash
# passada_por_cima.sh COPIA COMPONENTE... [--aplicar] - poe os componentes que faltam numa montagem ja pronta (tira e repoe o 1690), e depois textos, retratos, grafia, conferencias e leituras, tudo numa rodada.
# Sem --aplicar so mostra o que faria. Rodar em systemd-run. Nao cria copia; por que nao o por_por_cima.sh: ele recusa quando a COPIA-antes ja existe e nao tira o 1690.
# Desfazer: weidu --force-uninstall dos mesmos numeros, ou voltar a COPIA-antes. Saida 0 = tudo posto e toda leitura em 0; 1 = parou ou reprovou; 2 = uso
set -u
{
F=$(cd "$(dirname "$0")" && pwd); aplicar=0; n=()
for a in "$@"; do case $a in --aplicar) aplicar=1;; *) n+=("$a");; esac; done
[ ${#n[@]} -ge 2 ] && C=$(realpath "${n[0]}") && [[ $C == */Jogos/_prova-* && -f $C/WeiDU.log ]] || { sed -n 2,4p "$0"; exit 2; }
n=("${n[@]:1}")
for x in "${n[@]}"; do [[ $x =~ ^[0-9]+$ ]] && grep -q "DESIGNATED $x " "$F/../mods/univo_eet/univo_eet.tp2" && grep -q "^ORDEM=.* $x " "$F/instalar_na_prova.sh" || { echo "$x: nao esta no mod ou na ORDEM"; exit 2; }; done
pgrep -af "provar_|foto_jogo|weidu " | grep -qF "$(basename "$C") " && { echo "PAROU: ha prova ou montagem usando $C"; exit 1; }
echo "$(date +%T) em $C: ${n[*]}"; [ $aplicar = 1 ] || { echo "simulacao: falta --aplicar"; exit 0; }
bash "$F/instalar_na_prova.sh" "$C" "${n[@]}"; s=$?; echo "$(date +%T) instalacao saida $s"; [ $s = 0 ] || { echo "FIM saida 1"; exit 1; }
for x in "${n[@]}" 1690; do grep -qi "^~univo_eet/univo_eet.tp2~ #0 #$x " "$C/WeiDU.log" || { echo "nao ficou o $x"; echo "FIM saida 1"; exit 1; }; done
bash "$F/depois_da_leva.sh" "$C"; exit $?
}

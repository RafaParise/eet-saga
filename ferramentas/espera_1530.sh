#!/bin/bash
# espera a leitura do 1530 e solta a bateria de jogo. Vale se a unica reprovada for a sem-versao, e so pelos 10 arquivos da 2a leva (1560), que ainda nao esta instalada
L=~/.cache/eet-audit; C=~/Jogos/_prova-iwd2ui; E=~/Projetos/univo-core/entregas-eet; Q=~/.cache/eet-candidata
for _ in $(seq 720); do grep -q '^FIM' $L/candidata-1530.log && break; sleep 10; done
ruins=$(sed -n '/INSTALADO/,$p' $L/candidata-1530.log | grep -E '^[a-z0-9-]+: saida [1-9]' | cut -d: -f1 | grep -vxE 'sem-versao|poderes')
# poderes: reprovou pelo item 8 do 1530 (Disparo Anunciado), que ganhou motivo depois da leitura: mede de novo aqui
python3 ferramentas/poderes_de_classe.py --jogo $C > $Q/poderes.txt 2>&1 || ruins="$ruins poderes"
python3 $E/gerar_pintura_bolsa.py conferir $C > /dev/null || ruins="$ruins bolsa"
grep -q '^FIM' $L/candidata-1530.log || ruins="$ruins sem-fim"
[ -f $Q/sem-versao.txt ] || ruins="$ruins sem-versao-nao-rodou"
grep -qiE 'taerom|ohngncap|ohnmeret|edwin|mage10d|mazzyx|minscx|minvsed|ohhmaz|ohhval|valvsed|valygx|gpmage1|magehigh|ohrmage1|negob|neguard|rsgob|archstun|Traceback' $Q/sem-versao.txt && ruins="$ruins sem-versao-1a-leva"
if [ -n "${ruins// /}" ]; then echo "PAROU: reprovou:" $ruins > $L/jogo-1530.log; exit 1; fi
COPIA=$C JOGO=$C Q=$Q bash ferramentas/provar_final.sh jogo saidas-jogo chefes-iwd boo-jogo foruns-jogo sequenciadores alma volta viagem fimdovale passagem > $L/jogo-1530.log 2>&1; echo "FIM saida $?" >> $L/jogo-1530.log

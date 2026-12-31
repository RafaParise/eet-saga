#!/bin/bash
# Prova clicando das telas de criacao do IWD2 (P83) numa copia: prova_criacao_iwd2.sh JOGO PASTA MODO. Fotos e folha.png em ~/Jogos/_fotos-provas/PASTA.
# MODO: prontos (lista de importar) | nomes RACA CLASSE KIT... (numeros das linhas, de 1 em diante; ver o case). Ate 3 rodadas juntas, cada uma na sua pasta.
set -e
cd "$(dirname "$0")"
J=$1; D=~/Jogos/_fotos-provas/$2; M=$3
rm -rf "$D"; mkdir -p "$D"
# pontos na tela de 800x600 do IWD2 -> ponto na foto de 1280x720; w = dentro da janela GUICG; l N = linha N da coluna de botoes da janela
c() { echo "clique:$(python3 -c "print(f'{160+1.2*($1):.0f},{1.2*($2):.0f}')") espera:${3:-1}"; }
w() { c "$1+252" "$2+61" "${3:-1}"; }
l() { w 148 "52+35.2*($1-0.5)" "${2:-1}"; }
f() { echo "foto:$1"; }
PRONTO="$(w 284 501 1.5)"
passo() { c 400 "129+35*($1-1)" 1.5; }
# CAMPANHA=bp1 ou bp2: a mesma criacao nos Fossos Negros (a cena de abertura e mais longa)
NOVO="$(python3 - "${CAMPANHA:-}" <<'P'
import sys
import foto_jogo as f
escolhe = f" {f.campanha(sys.argv[1])} foto:campanha" if sys.argv[1] else ""
print(f"{f.MENU}{escolhe} clique:390,315 espera:4 clique:390,315 espera:7")
P
)"
CENA="espera:4 tecla:Escape espera:4 tecla:Escape espera:6"; [ -z "${CAMPANHA:-}" ] || CENA="espera:4 tecla:Escape espera:5 tecla:Escape espera:5 tecla:Escape espera:22"
# o bp2 comeca com mais XP: o guerreiro tem 7 pontos de pericia e nao 4, e com ponto sobrando o PRONTO nao abre (25/12)
# o bp2 abre com conversas em serie e cai na arena: as fotos jogo, inventario e ficha saem na conversa; a prova dele e a janela e a ficha avulsa
SOBRA=""; [ "${CAMPANHA:-}" != bp2 ] || SOBRA="$(w 248 181) $(w 248 181) $(w 248 218) $(w 248 218)"
ate() { echo "${3-$NOVO} $(passo 1) $(w 148 128) $PRONTO $PRONTO $(passo 2) $(l ${2:-1}) $PRONTO $(passo 3) $(l $1) $PRONTO"; }  # genero, retrato, raca, classe
# a janela de aparencia, em pontos dela (1024x768): a x y [espera] ; cor PARTE(1 a 7) LINHA COLUNA da grade ; modelo LINHA
a() { echo "clique:$(python3 -c "print(f'{160+.9375*($1):.0f},{.9375*($2):.0f}')") espera:${3:-0.7}"; }
cor() { a "347+93*($1-1)+45" 360; a "347+26*($3-.5)" "402+23*($2-.5)"; }
modelo() { a 150 "152+34*($1-.5)"; }
ENTRA() { echo "$(a 696 720 1.5) $(l 2) $PRONTO $(passo 8) texto:$1 espera:0.6 $(c 460 268 1.5) $(c 705 562 2) $(c 536 562 1) $CENA $(f jogo) tecla:i espera:2 $(f inventario)"; }
SALVA="tecla:q espera:3 saves:save,1"
VESTE="tecla:i espera:1 console:1 espera:0.7 console:2 espera:1 tecla:Escape espera:3 $(f vestido) tecla:i espera:2 $(f inventario2) tecla:i espera:1 $SALVA"
MANTO="--console C:Eval('GiveItemCreate(\"CLCK15\",Player1,1,0,0)') --console C:Eval('ActionOverride(Player1,XEquipItem(\"CLCK15\",Player1,SLOT_ARMOR,EQUIP))')"
case $M in
  cores) P="$(ate 1) $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $(w 248 108) $PRONTO $(passo 6) $(w 248 108) $(w 248 108) $(w 248 144) $(w 248 144) $PRONTO $(passo 7) $(f janela) $(cor 1 5 3) $(cor 3 7 20) $(cor 5 9 9) $(f pintado) \
     $(modelo 4) $(f modelo) $(ENTRA Prova) $(c 273 212 1.5) $(f janela2) $(modelo 3) $(cor 3 3 4) $(f janela3) $(a 696 720 1) $(f inventario2) tecla:i espera:3 $(f jogo2) tecla:i espera:2 $(f inventario3) tecla:i espera:1 $SALVA";;
  corpo[1-7]) P="$(ate 1 ${M#corpo}) $(f raca) $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $(w 248 108) $PRONTO $(passo 6) $(w 248 108) $(w 248 108) $(w 248 144) $(w 248 144) $PRONTO $(passo 7) $(modelo 8) $(cor 3 8 10) $(f janela) $(ENTRA Prova) $VESTE $MANTO";;
  cria-*) # P112: cria-R-C-S-LETRAS = raca da linha R, classe da linha C, sexo m|f; LETRAS: g p (patrulheiro) l (ladrao) m (mago) x (xama) c (clerigo) e u (classe unica, tem a tela de kit)
    IFS=- read -r _ R C S K <<<"$M"; if [ "$R" -gt 10 ]; then LR="$(echo "$(w 148 200)" | sed 's/clique/desce/') $(w 148 "405-35.2*(19-$R)")"; else LR="$(l "$R")"; fi
    n() { local i; for ((i = 0; i < $1; i++)); do w "$2" "$3" 0.35; done; }
    P="$NOVO $(passo 1) $(w 148 "$([ "$S" = f ] && echo 324 || echo 128)") $(f genero) $PRONTO $PRONTO $(passo 2) $LR $(f raca) $PRONTO $(passo 3) $(l "$C") $(f classe) $PRONTO"
    [[ $K = *u* ]] && P+=" $(f kit) $PRONTO"
    P+=" $(passo 4) $(l 1) $PRONTO $(passo 5) $(w 248 108) $(f atributos) $PRONTO $(passo 6)"
    P+=" $(n 2 248 108) $(n 2 248 144) $(n 2 248 181) $(n 2 248 218)"
    [[ $K = *l* ]] && P+=" $(n 10 248 340) $(n 10 248 377)"
    P+=" $(f pericias) $PRONTO"
    [[ $K = *p* ]] && P+=" $(l 3) $(f inimigo) $PRONTO"  # o inimigo racial vem DEPOIS das pericias (passo 25 -> 10; visto nas fotos de 30/12, 22h22)
    [[ $K = *[mx]* ]] && P+=" $(w 148 453) $(f aprender) $PRONTO"
    [[ $K = *m* ]] && P+=" $(n 5 41 118) $(f memo_mago) $PRONTO"
    [[ $K = *c* ]] && P+=" $(n 6 41 118) $(f memo_clerigo) $PRONTO"
    P+=" $(f passo7) $(passo 7) $(f janela) $(ENTRA Prova) tecla:i espera:1 tecla:r espera:2.5 $(f ficha) tecla:r espera:1 $SALVA";;
  raca*-*) # P111: racaR-C = a raca da linha R (8 orc ... 16 ogro mago) na classe da linha C da lista JA filtrada; entra no jogo, abre a ficha e salva
    R=${M#raca}; C=${R#*-}; R=${R%-*}; if [ "$R" -gt 10 ]; then LR="$(echo "$(w 148 200)" | sed 's/clique/desce/') $(w 148 "405-35.2*(19-$R)")"; else LR="$(l "$R")"; fi
    P="$NOVO $(passo 1) $(w 148 128) $PRONTO $PRONTO $(passo 2) $LR $(f raca) $PRONTO $(passo 3) $(f classes) $(l "$C") $(f classe) $PRONTO $PRONTO $(passo 4) $(f tendencias) $(l 1) $PRONTO $(passo 5) $(w 248 108) $(f atributos) $PRONTO $(passo 6) \
     $(w 248 108) $(w 248 108) $(w 248 144) $(w 248 144) $SOBRA $(f pericias) $PRONTO $(passo 7) $(f janela) $(ENTRA Prova) tecla:i espera:1 tecla:r espera:2.5 $(f ficha) tecla:r espera:1 $SALVA";;
  manto[678]) P="$(ate 6) $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $PRONTO $(passo 6) $(w 248 108) $PRONTO $(w 148 453) $PRONTO $(f antes) $(w 41 118) $PRONTO $(passo 7) $(modelo ${M#manto}) $(cor 3 8 10) $(f janela) $(ENTRA Prova) $VESTE $MANTO";;
  fim) P="$(ate 1) $PRONTO $(passo 4) $(l 1) $(f tendencia) $PRONTO $(passo 5) $(w 248 108) $(f atributos) $PRONTO $(passo 6) $(w 248 108) $(w 248 108) $(w 248 144) $(w 248 144) $(f pericias) $PRONTO $(f passo7) $(passo 7) $(f cor) \
     clique:832,551 espera:1.5 $(f som) $(l 2) $PRONTO $(f passo8) $(passo 8) $(f nome0) texto:Prova espera:0.6 $(c 460 268 1.5) $(f completo) $(c 262 562 1.5) $(f bio) $PRONTO $(c 705 562 2) $(f dificuldade)";;
  maga) P="$(ate 6) $(f kits) $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $PRONTO $(passo 6) $(w 248 108) $(f pericias) $PRONTO $(f aprender) $(w 41 118) $(f aprender1) $(w 148 453) $(f auto) $PRONTO $(f memo) $(w 41 118) $(f memo1) \
     $(echo "$(w 41 118)" | sed 's/clique/direito/') $(f memo2)";;
  oculto) # P155: escolhe o ULTIMO feitico de 1o nivel da grade (26 a mostra: a Transformacao Drow, numero 49), memoriza, entra e lanca pelo livro no proprio retrato
    P="$(ate 6) $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $PRONTO $(passo 6) $(w 248 108) $PRONTO $(w 84 290) $(f escolhido) $(w 41 118) $(f aprender) $PRONTO $(f memo) $(w 84 118) $(f memorizado) $PRONTO $(passo 7) $(f janela) $(ENTRA Prova) tecla:i espera:2 \
     clique:485,556 espera:1.5 $(f livro) clique:190,556 espera:1.5 $(f mira) clique:790,555 espera:6 $(f lancado) $SALVA";;
  estalagem) # P25: jogo NOVO, e os tres andares da Estalagem do Braco Amigo; quem espera la se confere no save (provar_estalagem.py)
    sala() { echo "console:$1 espera:9 $(f "sala$1")"; }
    P="--console game:SelectAll()C:MoveToArea('BG2301') --console game:SelectAll()C:MoveToArea('BG2302') --console game:SelectAll()C:MoveToArea('BG2303') $(ate 1) $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $(w 248 108) $PRONTO $(passo 6) \
     $(w 248 108) $(w 248 108) $(w 248 144) $(w 248 144) $PRONTO $(passo 7) $(ENTRA Prova) tecla:i espera:1 $(sala 1) $(sala 2) $(sala 3) $SALVA";;
  ladrao) P="$(ate 7) $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $PRONTO $(passo 6) $(w 248 108) $(w 248 340) $(w 248 340) $(w 267 340) $(f ladrao)";;
  mateiro) P="$(ate 2) $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $PRONTO $(passo 6) $(f mateiro) $(l 3) $(f mateiro1)";;
  equipe) P="$NOVO $(c 93 562 1.5) clique:640,435 espera:2 $(f equipe) $(c 540 562 2) $(f equipe1)";;
  grupo) # P103: dois guerreiros criados do zero na mesma equipe, o classico do BG1 e o novo, com cores diferentes
    um() { echo "$(a "$1" "$2" 4) $(ate 1 1 '') $PRONTO $(passo 4) $(l 1) $PRONTO $(passo 5) $(w 248 108) $PRONTO $(passo 6) $(w 248 108) $(w 248 108) $(w 248 144) $(w 248 144) $PRONTO $(passo 7) $(modelo "$3") $(cor 3 "$4" 10) $(f "janela$5") \
      $(a 696 720 1.5) $(l 2) $PRONTO $(passo 8) texto:$5 espera:0.6 $(c 460 268 1.5) $(c 705 562 3)"; }
    P="$NOVO $(c 536 562 3) $(um 305 200 4 3 Velho) $(um 305 387 3 8 Novo) $(f equipe) $(a 350 734 3) $(f dificuldade) $(c 536 562 1) espera:4 tecla:Escape espera:4 tecla:Escape espera:7 $(f jogo) tecla:i espera:2 $(f inventario) tecla:i espera:1 $SALVA";;
  prontos) P="$NOVO $(f pagina) $(c 93 562 1.5) $(f escolha) clique:640,435 espera:2 $(f lista) $(c 400 235) $(f lista3)";;
  guerreiro) P="$NOVO $(passo 1) $(f genero0) $(w 148 128) $(f genero) $PRONTO $(f retrato) $(w 273 220) $(f retrato2) $PRONTO $(f passo2) $(passo 2) $(f raca) $(l 1) $(f raca1) $PRONTO $(f passo3) $(passo 3) $(l 1) $(f classe) $PRONTO $(f kit) $PRONTO $(f passo4)";;
  *) echo "modo desconhecido"; exit 2;;
esac
timeout -k 5 900 python3 foto_jogo.py "$J" "$D" $P | tail -1
grep -iE "string not found|attempt to|bad argument|invalid token|nao veio|error" "$D/jogo.log" | sort | uniq -c | head || true
python3 - "$D" $P <<'P'
import sys
from pathlib import Path
from PIL import Image, ImageDraw
d = sys.argv[1]
ns = [a[5:] for a in sys.argv[2:] if a.startswith("foto:") and Path(f"{d}/{a[5:]}.png").is_file()]
if not ns:
    sys.exit("nenhuma foto")
o = Image.new("RGB", (1920, 540 * ((len(ns) + 1) // 2)))
for i, n in enumerate(ns):
    im = Image.open(f"{d}/{n}.png").convert("RGB").resize((960, 540), 1)
    ImageDraw.Draw(im).text((4, 4), n, fill="yellow")
    o.paste(im, (i % 2 * 960, i // 2 * 540))
o.save(f"{d}/folha.png")
print(f"{d}/folha.png:", *ns)
if {"jogo", "inventario"} <= set(ns):  # a tela nao mudou com a tecla do inventario: a criacao travou antes (bp2, 25/12, saia 0)
    a, b = (Image.open(f"{d}/{n}.png").convert("RGB") for n in ("jogo", "inventario"))
    if a.tobytes() == b.tobytes():
        sys.exit("NAO CHEGOU AO JOGO LIVRE: as fotos jogo e inventario sao iguais (criacao travada ou conversa aberta); veja a folha")
P

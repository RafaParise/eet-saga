# Luth e Bodil Hornraven: a cena do parentesco (P286, P362)

Parentesco aprovado pelo Rafael em 01/01/2027: Bodil é sobrinha-bisneta do Luth. **TEXTO ABAIXO: ESPERA A LEITURA DELE. Nada disto está no jogo.**

## O que a cena é
- Opcional. Só com a Bodil viva na equipe, depois da volta do Icewind Dale 1, quando o jogador fala DE NOVO com o velho Luth junto ao fogo. Acontece uma vez.
- Quem responde é a Bodil. Não muda fala aprovada, biografia, página do diário, item, bônus nem a consequência de atacar o Luth.
- O diário aprovado já termina com "ele ainda olhava para o fogo, como quem não disse tudo". A cena é o que faltava dizer.

## A cena
1. *Luth não olha para você. Olha para a mulher de pele vermelha atrás de você.* Guardei as coisas de vocês atrás da lareira. O elmo com os chifres eu guardei por último. Fiquei muito tempo com ele nas mãos.
   - (Bodil) É um elmo. Fui eu que fiz. / (Bodil) Não mexa no que é meu. / (Bodil) *Não responder.*
2. Meu irmão ficou no Norte quando eu parti. Teve um filho, e o filho teve uma filha. Deram a ela o nome de Gunnhild. Gunnhild Hornraven.
   - (Bodil) Era o nome da minha mãe. / (Bodil) Cale a boca, velho.
3. Eu andava longe, à procura de um ano. Quando a notícia me alcançou, já era velha. Diziam só que os orcs tinham descido, e que ela não estava entre os mortos. Subi a serra. A neve já tinha coberto tudo.
   - (Bodil) Ela morreu no dia em que eu nasci. / (Bodil) Ela não esperou você.
4. *O fogo estala. Ele demora a falar.* Fiquei para guardar uma cidade, e ela caiu. Saí para procurar vocês, e perdi os meus. Não lhe peço nada. Só achei que alguém devia lhe dizer que ela foi procurada.
   - (Bodil) Você sabia disto antes de nos mandar para lá. / (Bodil) Chegou tarde.
5. (sabia antes) Soube quando vi os chifres e ouvi o sobrenome. Calei porque você podia ficar por minha causa, ou ir por minha causa. Tinha de ser por eles.
6. (chegou tarde) Cheguei. É o que eu faço.
7. Não sei como se chama o que somos um do outro. A palavra é comprida, e eu não a mereço.
   - (Bodil) Então não use. / (Bodil) Hornraven serve. / (Bodil) Não sou humana, velho. Não me chame assim.
8. (então não use) Está bem.
9. (Hornraven serve) Serve. *Pela primeira vez, ele quase sorri.*
10. (não sou humana) Não chamei. Chamei de Hornraven.
11. (fim, sempre) *Bodil põe mais lenha no fogo e se senta. Nenhum dos dois diz mais nada, e nenhum dos dois se levanta.*

## As datas
| Quem | Nasceu por volta de | De onde vem |
|---|---|---|
| Luth | 1241 | uns quarenta anos em 1281, `FALAS-LUTH.md` |
| O irmão, mais novo | 1250 | nosso |
| O filho dele | 1280 | nosso |
| Gunnhild | 1312 | nosso; o nome é da biografia da Bodil |
| Bodil | 1340 | passou dos 26 pouco antes do Baldur's Gate; conta nossa |

O sobrenome desce pelos homens até Gunnhild. Ele só soube do sumiço, nunca do cativeiro: se soubesse e calasse, seria cúmplice.

## Para quem montar, depois do sim dele
- MEDIDO em partida pela pc-linux (01/01/2027, `provar_bodil_na_conversa.py`, na `_prova-leva20`, seis momentos de seis): a condição abaixo acha a Bodil viva, em sexto, como protagonista e a 736 px (mais longe do que se fica do Luth na sala da BG1001); não acha morta, com a equipe sem ela, nem noutra área. 236 é o SPECIFIC que o 2740 dá só a ela: a cena entra depois dele. Não usar `[PC.0.0.0.236]`, que só acha de perto, nem a marca `UVSEIS`, que vale com ela morta ou noutra área.

```
OR(6)
Specifics(Player1,236)
Specifics(Player2,236)
Specifics(Player3,236)
Specifics(Player4,236)
Specifics(Player5,236)
Specifics(Player6,236)
OR(2)
!Specifics(Player1,236)
IsValidForPartyDialogue(Player1)
OR(2)
!Specifics(Player2,236)
IsValidForPartyDialogue(Player2)
OR(2)
!Specifics(Player3,236)
IsValidForPartyDialogue(Player3)
OR(2)
!Specifics(Player4,236)
IsValidForPartyDialogue(Player4)
OR(2)
!Specifics(Player5,236)
IsValidForPartyDialogue(Player5)
OR(2)
!Specifics(Player6,236)
IsValidForPartyDialogue(Player6)
```
- CONFERIR: se o velho Luth ainda está junto ao fogo depois da volta, e se ele aceita uma segunda conversa.
- Provar em partida: com ela, sem ela, com ela morta, com o protagonista sendo ela, e a cena uma vez só.

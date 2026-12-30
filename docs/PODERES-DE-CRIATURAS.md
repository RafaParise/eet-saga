# Os poderes que as criaturas usam (P315)

Gerado por `ferramentas/poderes_de_criaturas.py JOGO --md docs/PODERES-DE-CRIATURAS.md`. Entram os da ficha, os que o roteiro lança, os do golpe de um item e os que outro poder aplica.

**2257 poderes**: 445 são magias que o jogador também lança (fonte: o livro da magia, em docs/MAGIAS-LIVRO.md); 532 têm o nome de uma magia e são comparados com ela; 1280 são próprios do jogo e ficam com o número do arquivo original.

Duração em rodadas de 6 segundos; tempo de lançar em décimos de rodada; alcance em pés do motor. "Resist." diz se a resistência à magia vale contra o poder.

## Diferenças que ficam, e por quê

1. é o pacote do lançador, não a magia: guarda os feitiços e os solta juntos; quem escolhe um a um é o jogador, a inteligência dos magos traz a lista pronta (mod SCS)
2. a Contingência de um inimigo só, já com o feitiço dentro (mod SCS)
3. engrenagem do SCS: tira a invisibilidade ou mostra a armadura que já está em efeito; o nome é o do que o jogador vê acontecer
4. peça de outra magia do SCS (a imagem do Enganar, a invisibilidade já lançada antes da luta, a Parada do Tempo de Rilifane): dura o que a magia de fora manda
5. Bola de Fogo de cena, sem dano: Dragonspear, conversa e entrada
6. só o clarão, usado em cena; o dano ou a confusão vem do roteiro
7. Porta Dimensional de quem foge em cena (Garock, Sendai): o roteiro leva a pessoa
8. morte de cena: só os filmes do jogo (Vampiros, Magos Encapuzados, Simyaz) a lançam, e nunca na equipe
9. morte de cena: sonho, escravos de Ust Natha, Marlowe em si mesmo e o contrato rompido com o demônio; não é ataque de luta
10. o olhar de Demogorgon, Príncipe dos Demônios, no fundo da Fortaleza do Vigia: número do jogo original, e só ele usa
11. psiônica do neothelid e dos devoradores: não é magia, e a resistência à magia não vale contra ela; o salvamento vale
12. Melissan, a última luta: número do jogo original; metade do dano com salvamento
13. teia de aranha de verdade, não a magia: a resistência à magia não corta fio; o salvamento vale
14. sopro do lobo do inverno, com nome trocado; o componente 2500 dá o nome certo
15. faísca de mefite (1d4): número do jogo original, que não dá salvamento
16. duas magias diferentes com o mesmo nome em português: esta é a do Icewind Dale, com o efeito dela
17. magia de toque: põe a mão carregada na criatura, e o efeito está no golpe
18. chama os monstros pelo jeito antigo do motor (efeito 127), que dá no mesmo
19. a Mortalha de Fogo do Icewind Dale queima até o alvo passar no salvamento: o tempo escrito é só o limite
20. a do jogador é uma nuvem que repete a cada rodada; a dos inimigos acerta uma vez e dura as 4 rodadas de uma vez
21. poder do Cajado dos Magos, não a magia: dura o que o texto do cajado diz
22. Animar os Mortos do kobold Lyksum: o esqueleto fica as 8 horas que o texto diz, mais que a luta
23. o Glabrezu chamado por chefe fica até o fim da luta; a magia do jogador o chama por menos tempo
24. o Horror que vem do sangue de Bhaal: 3 rodadas, como no original (docs/PODERES-DE-BHAAL.md)
25. poder nato mais curto que a magia de mesmo nome: número do jogo original, e a favor da equipe
26. o troll caído, na própria criatura: 20 segundos são o prazo que os roteiros dão para queimá-lo; mudar um só quebra a regeneração
27. os 2 segundos são o atraso do clarão antes de expulsar, não uma duração
28. enfraquecimento de história (Bodhi e os elfos de Suldanessellar): vale até a cena acabar
29. Esfera Cromática: a cor muda com o nível, e cada cor tem o seu salvamento; a do nível alto não dá salvamento contra o dano, igual à do jogador

## Um por um

| Poder | Arquivo | Quem usa | Nível | Escola | Tempo | Alcance | Salvamento | Resist. | Efeito | Fonte | Nota |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Abençoar | bdcaela5 | bdcaela2, bdcaela3 e mais 1 | 1 | invocação | 1 | 40 | não | sim | efeito 130 6 rod. | igual a sppr101 |  |
| Abençoar | sppr101 | 11elytha, 12nolan e mais 701 | 1 | invocação | 9 | 40 | não | sim | efeito 130 6 rod. | a própria magia |  |
| Abrir | spwi207 | 41mystic, aerbod01 e mais 18 | 2 | transmutação | 1 | 20 | não | sim | efeito 125 | a própria magia |  |
| Abrir Portal | iwin228 | 00sabisw, 00sglb e mais 1 | 1 | encantamento | 0 | 100 | não | não | efeito 177 0.5 rod. | arquivo do jogo |  |
| Absorver Vida | spcl102 | bdabibla, bdabigre e mais 124 | 1 | necromancia | 1 | 30 | não | sim | efeito 146 | arquivo do jogo |  |
| Absorção de Feitiço | spin710 | bazdra02, bazdra03 e mais 9 | 6 | abjuração | 6 | 1 | não | não | efeito 233 54 rod. | igual a spwi618 |  |
| Absorção de Feitiço | spwi618 | 63orricf, 64orrich e mais 92 | 6 | abjuração | 6 | 1 | não | não | efeito 233 60 rod. | a própria magia |  |
| Absorção de Feitiço | spwi802 | amelm01, fciwdelm e mais 1 | 8 | abjuração | 6 | 1 | não | sim | efeito 233 48 rod. | a própria magia |  |
| Absorção de Feitiço (lançado anteriormente) | dwsw618 | bodtan, c6elven2 e mais 20 | 6 | abjuração | 6 | 1 | não | não | efeito 233 60 rod. | arquivo do jogo |  |
| Absorção de Feitiço Menor | spra302 | bpbrng01, bpbwar01 e mais 38 | 3 | abjuração | 3 | 1 | não | não | efeito 233 60 rod. | igual a spwi318 |  |
| Absorção de Feitiço Menor | spwi318 | aerie10, aerie11 e mais 456 | 3 | abjuração | 3 | 1 | não | não | efeito 233 60 rod. | a própria magia |  |
| Absorção de Feitiço Menor (lançado anteriormente) | dwsw318 | amcst04, amtmag01 e mais 169 | 3 | abjuração | 3 | 1 | não | não | efeito 233 60 rod. | arquivo do jogo |  |
| Aceleração | spin828 | fwlilcor, hurgisf e mais 6 | 1 | transmutação | 3 | 15 | não | sim | velocidade 23 rod.; efeito 93 23 rod. | igual a spwi305 |  |
| Aceleração | spra301 | bpbrng01, bpbwar01 e mais 38 | 3 | transmutação | 3 | 15 | não | sim | velocidade 23 rod.; efeito 93 23 rod. | igual a spwi305 |  |
| Aceleração | spwi305 | 11elytha, 41mystic e mais 478 | 3 | transmutação | 3 | 15 | não | sim | velocidade 23 rod.; efeito 93 23 rod. | a própria magia |  |
| Aceleração de Golem | spin978 | clgol01, golcla01 e mais 8 | 3 | - | 1 | 15 | não | sim | velocidade 3 rod. | arquivo do jogo |  |
| Aceleração (lançado anteriormente) | dwsw305 | alai, angelo e mais 53 | 3 | transmutação | 3 | 15 | não | sim | velocidade 23 rod.; efeito 93 23 rod. | arquivo do jogo |  |
| Aceleração Melhorada | dw#wish2 | dw#wish2 | 6 | transmutação | 5 | 40 | não | sim | velocidade 23 rod. | igual a spwi613 |  |
| Aceleração Melhorada | spwi613 | 50limha, 51harsho e mais 158 | 6 | transmutação | 3 | 40 | não | sim | velocidade 23 rod. | a própria magia |  |
| Aceleração Melhorada (lançado anteriormente) | dwsw613 | amarch01, amcarras e mais 32 | 6 | transmutação | 3 | 40 | não | sim | velocidade 23 rod. | arquivo do jogo |  |
| Achar Armadilhas | sppr205 | aerbod01, aerie e mais 141 | 2 | adivinhação | 5 | 1 | não | sim | efeito 150; efeito 146 1 rod.; efeito 146 2 rod.; efeito 146 3 rod.; efeito 146 4 rod.; efeito 146 5 rod.; ... | a própria magia |  |
| Achar Armadilhas | sppr205d | aerbod01, aerie e mais 145 | 2 | adivinhação | 0 | 1 | não | sim | efeito 150 3.33333 rod. | igual a sppr205 |  |
| Adaga de Gelo | iwwi122 | 41nick, 41ondabo e mais 15 | 1 | evocação | 1 | 100 | não | não | efeito 333; dano 5d4 | igual a spwi122 |  ABERTO: SEM RM: dano |
| Adaga de Gelo | spwi122 | bdtarget | 1 | evocação | 1 | 100 | não | sim | efeito 333; dano 5d4 | a própria magia |  |
| Afinidade com Animais | idin999 | albion, cdyucham e mais 15 | 1 | evocação | 0 | 1 | não | sim | efeito 111 280 rod. | arquivo do jogo |  |
| Afinidade com Animais | iwin999 | 60pbsorc | 1 | evocação | 0 | 1 | não | sim | efeito 111 280 rod. | arquivo do jogo |  |
| Afogar | ohbdrown | ohbewwei | 1 | - | 0 | 30 | Morte -2 | não | matar | arquivo do jogo |  |
| Ajudar | sppr201 | 20malarh, 20orcshm e mais 203 | 2 | necromancia | 5 | 1 | não | sim | efeito 129 21 rod. | a própria magia |  |
| Alquimia | spcl918 | ohbbclt4, ohbbslay | 1 | transmutação | 0 | 1 | não | não | efeito 122 | arquivo do jogo |  |
| Amaldiçoado | dw#damn | 51harsho, 61izbela e mais 43 | 1 | geral | 0 | 0 | não | não | efeito 232 | arquivo do jogo |  |
| Amigos | spwi107 | amelm01, bdadoy e mais 26 | 1 | encantamento | 1 | 1 | não | sim | efeito 6 24 rod. | a própria magia |  |
| Animar os Mortos | bplyksum | bpllyrk | 3 | necromancia | 5 | 20 | não | sim | efeito 177 1666.5 rod. | igual a sppr301 | 22 |
| Animar os Mortos | dwap301 | ar18prie, arnwar10 e mais 73 | 3 | necromancia | 9 | 30 | não | sim | efeito 177 400 rod. | igual a sppr301 |  |
| Animar os Mortos | dwaw501 | amlich01, arnwar06 e mais 48 | 5 | necromancia | 9 | 30 | não | não | efeito 177 400 rod. | igual a sppr301 |  |
| Animar os Mortos | spcl106 | ohbgit01, simmeon | 3 | necromancia | 5 | 30 | não | sim | efeito 177 400 rod. | igual a sppr301 |  |
| Animar os Mortos | spin169 | demosum1, gorwom03 e mais 1 | 1 | necromancia | 9 | 30 | não | não | efeito 177 400 rod.; efeito 172; efeito 171 5 rod. | igual a sppr301 |  |
| Animar os Mortos | sppr301 | aerbod01, aerie e mais 253 | 3 | necromancia | 9 | 30 | não | sim | efeito 177 400 rod. | a própria magia |  |
| Animar os Mortos | spwi501 | 00sabisw, 41abishw e mais 266 | 5 | necromancia | 9 | 30 | não | não | efeito 177 400 rod. | a própria magia |  |
| Antifrangador | spwi989 | thalan | 1 | - | 9 | 10 | não | não | só desenho e som | a própria magia |  |
| Aperto Chocante | spwi115 | 11oswald, 21elfmge e mais 41 | 1 | transmutação | 1 | 1 | não | sim | efeito 326; efeito 111 20 rod. | a própria magia |  |
| Aprisionamento | ohbdemi3 | ohbdli01, ohbdli02 | 1 | abjuração | 1 | 10 | não | não | efeito 177; labirinto 1200 rod. | igual a spwi910 |  |
| Aprisionamento | spwi910 | amelm01, amlich01 e mais 55 | 9 | abjuração | 9 | 1 | não | não | efeito 326 0.333333 rod.; efeito 177 0.333333 rod.; aprisionar 0.333333 rod. | a própria magia |  |
| Areia Escaldante de Dragão Amarelo | spin595 | dragyell | 1 | - | 3 | 30 | Sopro; Sopro -6 | não | dano 24d4+12; cegueira 5 rod. | arquivo do jogo |  |
| Arma de Sopro | bdwyrmb | bdwyrml1, bdwyrmli e mais 1 | 1 | geral | 2 | 15 | Sopro | não | dano 4d8+6 | arquivo do jogo |  |
| Arma Encantada | spwi417 | amelm01, bdangath e mais 8 | 4 | encantamento | 4 | 1 | não | sim | efeito 345 100 rod. | a própria magia |  |
| Armadilha | bdstonec | bdtarget | 1 | - | 0 | 300 | não | não | matar | arquivo do jogo |  |
| Armadilha | spin627 | gorgoli | 1 | - | 0 | 8 | não | não | matar | arquivo do jogo |  |
| Armadilha | spwi023 | chwraith, telslav | 0 | - | 0 | 20 | não | não | matar | arquivo do jogo |  |
| Armadilha armada | spin136 | bdassn01, bdccrec1 e mais 57 | 1 | - | 3 | 50 | não | não | só desenho e som | arquivo do jogo |  |
| Armadilha da Caveira | spin564 | gorsku01, hgsku01 | 3 | necromancia | 0 | 15 | Feitiço | sim | dano 20d6 | igual a spwi313 |  |
| Armadilha da Caveira | spwi313 | 41necrom, 41rnecro e mais 166 | 3 | necromancia | 4 | 30 | Feitiço | sim | dano 20d6 | a própria magia |  |
| Armadilha de Feitiço | spwi902 | 50limha, 62saabl1 e mais 77 | 9 | abjuração | 9 | 1 | não | não | efeito 282 18 rod.; efeito 259 18 rod. | a própria magia |  |
| Armadilha de Feitiço | staf11 | chevil09, hllayen | 9 | abjuração | 9 | 1 | não | não | efeito 259 400 rod.; efeito 282 400 rod. | igual a spwi902 | 21 |
| Armadilha de Feitiço (lançado anteriormente) | dwsw902 | amlich01, bazdra01 e mais 44 | 9 | abjuração | 9 | 1 | não | não | efeito 282 18 rod.; efeito 259 18 rod. | arquivo do jogo |  |
| Armadilha: Flecha | spwi005 | 40betbor, bdtarget | 0 | - | 1 | 30 | não | não | dano 2d6 | arquivo do jogo |  |
| Armadilha: Flecha de Dissipação | spwi010 | ohbmer02, ohbmer03 e mais 3 | 0 | - | 1 | 40 | não | não | efeito 146; efeito 177; dano 1d6; dissipar | arquivo do jogo |  |
| Armadilha: Flecha de Fogo | spwi011 | bdtarget | 0 | - | 1 | 40 | Feitiço | sim | dano 1d6 | arquivo do jogo |  |
| Armadura | dw#mgsee | aasim, acolyte1 e mais 942 | 1 | invocação | 9 | 1 | não | não | efeito 193 1 rod. | igual a spwi102 | 3 |
| Armadura | spwi102 | 00jabir, 00nur e mais 271 | 1 | invocação | 9 | 1 | não | sim | armadura 450 rod.; efeito 282 450 rod. | a própria magia |  |
| Armadura de Fé | sppr111 | 11elytha, 12nolan e mais 660 | 1 | abjuração | 1 | 1 | não | sim | efeito 30 23 rod.; efeito 29 23 rod.; efeito 28 23 rod.; efeito 27 23 rod.; efeito 31 23 rod.; efeito 86 23 rod.; ... | a própria magia |  |
| Armadura de Fé (lançado anteriormente) | dwsp111 | aasim, acolyte1 e mais 263 | 1 | abjuração | 1 | 1 | não | sim | efeito 30 23 rod.; efeito 29 23 rod.; efeito 28 23 rod.; efeito 27 23 rod.; efeito 31 23 rod.; efeito 86 23 rod.; ... | arquivo do jogo |  |
| Armadura Espiritual | spwi414 | 41necrom, 41nick e mais 177 | 4 | necromancia | 3 | 1 | não | sim | armadura 100 rod.; efeito 282 100 rod.; efeito 37 100 rod.; efeito 148 100 rod. | a própria magia |  |
| Armadura Espiritual (lançado anteriormente) | dwsw414 | arnwar06, bpwylli2 e mais 31 | 4 | necromancia | 3 | 1 | não | sim | armadura 100 rod.; efeito 282 100 rod.; efeito 37 100 rod.; efeito 148 100 rod. | arquivo do jogo |  |
| Armadura Fantasma | spwi317 | 20orcshm, 20orcshv e mais 195 | 3 | invocação | 1 | 1 | não | sim | armadura 50 rod.; efeito 282 50 rod. | a própria magia |  |
| Armadura Fantasma (lançado anteriormente) | dwsw317 | arkion, bayard e mais 68 | 3 | invocação | 1 | 1 | não | sim | armadura 50 rod.; efeito 282 50 rod. | arquivo do jogo |  |
| Armadura (lançado anteriormente) | dwsw102 | alai, amtmag01 e mais 91 | 1 | invocação | 9 | 1 | não | sim | armadura 450 rod.; efeito 282 450 rod. | arquivo do jogo |  |
| Armar Armadilha | spcl412 | bdassn01, bdccrec1 e mais 56 | 4 | - | 0 | 1 | não | não | efeito 146; efeito 252 | arquivo do jogo |  |
| Armar Armadilha de Espetos | spcl910 | ohbbclt4, ohbbslay e mais 4 | 9 | - | 0 | 1 | não | não | efeito 146; efeito 252 | arquivo do jogo |  |
| Armar Armadilha de Tempo | spcl912 | ohbell04, ohbell05 e mais 1 | 9 | - | 0 | 1 | não | não | efeito 146; efeito 252 | arquivo do jogo |  |
| Armar Armadilha Explosiva | spcl911 | ohbbclt4, ohbbslay e mais 3 | 9 | - | 0 | 1 | não | não | efeito 146; efeito 252 | arquivo do jogo |  |
| Armar Armadilhas | spin400 | bddrowas, bddrowf2 e mais 2 | 1 | - | 0 | 15 | não | não | dano 2d6 | arquivo do jogo |  |
| Assassinato | spcl916 | chalcy02, gorsta07 e mais 29 | 1 | transmutação | 0 | 1 | não | não | efeito 282 1 rod. | arquivo do jogo |  |
| Assustar | spwi125 | a, amelm01 e mais 150 | 1 | ilusão | 1 | 30 | Feitiço -6 | sim | medo 3 rod. | a própria magia |  |
| Ataque Balístico | spin911 | damind1, damind2 e mais 20 | 1 | - | 0 | 10 | não | não | efeito 172; efeito 171 2 rod.; dano 5d12 | arquivo do jogo |  |
| Ataque de Feitiço | spwi321 | aerie10, aerie11 e mais 382 | 3 | abjuração | 3 | 25 | não | não | efeito 221 | a própria magia |  |
| Ataque de Furacão | spcl900 | abazigal, alufie01 e mais 188 | 1 | - | 0 | 1 | não | não | efeito 1 1 rod.; efeito 282 1 rod.; dano a mais 1 rod.; acerto 1 rod.; efeito 317 1 rod. | arquivo do jogo |  |
| Ataque de Furacão Maior | spcl901 | alufie01, amcapt01 e mais 186 | 1 | - | 0 | 1 | não | não | efeito 1 1 rod.; efeito 282 1 rod.; efeito 317 1 rod. | arquivo do jogo |  |
| Ataque de Tigre | balth04 | balth | 6 | - | 0 | 1 | não | não | efeito 301 1 rod.; efeito 248 2 rod. | arquivo do jogo |  |
| Ataque Poderoso | spcl906 | alufie01, amcapt01 e mais 189 | 1 | - | 0 | 1 | não | não | efeito 249 2 rod.; efeito 248 2 rod.; efeito 282 2 rod. | arquivo do jogo |  |
| Atentado de Bolas de Neve de Snilloc | idwi220 | dlbnegrd, dlfznbne e mais 11 | 2 | evocação | 2 | 40 | Feitiço | sim | dano 3d3; dano 2d3 | arquivo do jogo |  |
| Atentado de Bolas de Neve de Snilloc | iwwi220 | 30orcwd, 41nick e mais 14 | 2 | evocação | 2 | 40 | Feitiço | sim | dano 3d8; dano 2d8 | arquivo do jogo |  |
| Atividade Melhorada | dw#qalac | amlich01, amsaemon e mais 64 | 9 | - | 9 | 1 | não | não | efeito 282 2 rod.; efeito 188 2 rod.; efeito 189 2 rod. | igual a spwi921 |  |
| Atividade Melhorada | spwi921 | ohb3iren, ohbbael e mais 31 | 9 | - | 9 | 1 | não | não | efeito 282 2 rod.; efeito 188 2 rod. | a própria magia |  |
| Atração Magnética | spin854 | ppinvi01 | 0 | - | 0 | 100 | não | não | efeito 177 0.5 rod.; efeito 282 0.5 rod. | arquivo do jogo |  |
| Aura Cativante | bdneraur | bdnereid, bdpwater | 1 | encantamento | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| Aura de Chamas | idin989 | shikata | 1 | geral | 0 | 100 | não | não | efeito 272 | arquivo do jogo |  |
| Aura de Desespero | spcl103 | bdabibla, bdabigre e mais 161 | 2 | invocação | 0 | 40 | não | sim | efeito 326; dano a mais 10 rod.; medo 10 rod.; armadura 10 rod.; efeito 278 10 rod. | arquivo do jogo |  |
| Aura de Desespero | uvd031 | bdabibla, bdabigre e mais 161 | 2 | invocação | 0 | 100 | não | sim | dano a mais 10 rod.; medo 10 rod.; armadura 10 rod.; efeito 278 10 rod. | arquivo do jogo |  |
| Aura de Fogo | idin996 | msmsalf, rldsalfi e mais 6 | 1 | geral | 0 | 100 | não | não | efeito 272 | arquivo do jogo |  |
| Aura de Fogo | iwin996 | 41sdsal, 41sssal e mais 1 | 1 | geral | 0 | 100 | não | não | efeito 272 | arquivo do jogo |  |
| Aura de Frio | idin995 | frostsal, invissal e mais 5 | 1 | geral | 0 | 100 | não | não | efeito 272 | arquivo do jogo |  |
| Aura de Medo | bdaurafe | bdbelhif, bdbonefi e mais 4 | 1 | - | 0 | 30 | Varinha -3 | não | medo 3 rod. | arquivo do jogo |  |
| Aura de Medo | dw#licfi | amlich01, cedelich e mais 24 | 9 | - | 1 | 30 | Feitiço | não | medo 2 rod. | arquivo do jogo |  |
| Aura de Medo | ohbdfa1 | ohbdev01, ohbdev02 e mais 10 | 1 | - | 0 | 30 | Varinha -3 | não | efeito 177 0.166667 rod.; medo 3 rod.; efeito 106 3 rod. | arquivo do jogo |  |
| Aura de Morte Flamejante | balaura | dembal01, dembal02 e mais 17 | 7 | evocação | 3 | 6 | não | não | dano 4d6 | igual a sppr730 |  |
| Aura de Morte Flamejante | sppr730 | chgood09, demogor2 e mais 13 | 7 | evocação | 4 | 40 | não | sim | efeito 30 10 rod.; efeito 272 10 rod.; efeito 84 10 rod.; efeito 233 10 rod.; armadura 10 rod.; efeito 120 10 rod.; ... | a própria magia |  |
| Aura de Morte Flamejante (lançado anteriormente) | dwsp730 | chgood09, hgber01 e mais 2 | 7 | evocação | 4 | 40 | não | sim | efeito 30 10 rod.; efeito 272 10 rod.; efeito 84 10 rod.; efeito 233 10 rod.; armadura 10 rod.; efeito 120 10 rod.; ... | arquivo do jogo |  |
| Aura Sagrada | iwpr801 | 63madan, 63madan2 e mais 1 | 8 | abjuração | 7 | 15 | não | sim | armadura 30 rod.; resistência à magia 30 rod.; efeito 325 30 rod.; imunidade 30 rod.; efeito 232 30 rod. | igual a sppr745 |  |
| Aura Sombria | dw#darkl | shadel | 9 | necromancia | 3 | 1 | não | não | efeito 233 10 rod.; drenar nível 10 rod. | arquivo do jogo |  |
| Ação Livre | sppr403 | 20sabrin, 40odea e mais 330 | 4 | abjuração | 7 | 1 | não | sim | efeito 146; efeito 233 400 rod.; imunidade 400 rod.; efeito 163 | a própria magia |  |
| Ação Livre (lançado anteriormente) | dwsp403 | ammajira, amtcle01 e mais 134 | 4 | abjuração | 5 | 1 | não | sim | efeito 146; efeito 233 30 rod.; imunidade 30 rod.; efeito 163 | arquivo do jogo |  |
| Banimento Menor | iwwi524 | 60ccabal, 60ytprie e mais 11 | 5 | abjuração | 1 | 100 | Feitiço | não | efeito 177 | arquivo do jogo |  |
| Barreira de Lâminas | spin159 | demosum1, gorwom03 e mais 1 | 1 | evocação | 9 | 1 | não | sim | efeito 233 10 rod.; efeito 177 10 rod.; efeito 172; efeito 171 | igual a sppr603 |  |
| Barreira de Lâminas | sppr603 | 11elytha, 11koluhm e mais 241 | 6 | evocação | 9 | 1 | não | sim | efeito 233 10 rod.; efeito 177 10 rod. | a própria magia |  |
| Barreira de Lâminas | sppr603d | 11elytha, 11koluhm e mais 244 | 6 | evocação | 9 | 6 | Feitiço | não | dano 8d8 | igual a sppr603 |  |
| Barreira de Lâminas | sppr698 | bazliz01, bazliz02 e mais 60 | 6 | evocação | 9 | 1 | não | sim | efeito 233 10 rod.; efeito 177 10 rod. | a própria magia |  |
| Barreira de Lâminas | sppr698d | bazliz01, bazliz02 e mais 60 | 6 | evocação | 0 | 4 | Feitiço | não | dano 6d8 | igual a sppr603 |  |
| Barreira de Lâminas (lançado anteriormente) | dwsp603 | ammajira, ar18prie e mais 64 | 6 | evocação | 9 | 1 | não | sim | efeito 233 10 rod.; efeito 177 10 rod. | arquivo do jogo |  |
| Barreira Inercial | spin546 | ohbarzol, ohbbrvgr e mais 13 | 3 | abjuração | 0 | 1 | não | não | efeito 83 50 rod.; efeito 156 50 rod.; efeito 27 50 rod. | arquivo do jogo |  |
| Bastão Mágico | spwi216 | jemby, xzar e mais 2 | 2 | evocação | 2 | 1 | não | sim | efeito 111 23 rod. | a própria magia |  |
| Batida de Asas | spin695 | bazdra02, bazdra03 e mais 21 | 0 | - | 1 | 30 | Feitiço -10 | não | efeito 177 0.333333 rod.; dano 1d8+12; sono 0.5 rod. | arquivo do jogo |  |
| Beber Sangue | ohhdrain | ohhex10, ohhex11 e mais 5 | 1 | - | 0 | 2 | Morte; Morte +3; Morte +6 | sim | efeito 177 2 rod.; efeito 177 1 rod.; efeito 177; efeito 165 0.333333 rod. | arquivo do jogo |  |
| Beijo | ohbskiss | ohbdem04 | 1 | - | 1 | 1 | não | não | drenar nível | arquivo do jogo |  |
| Beijo Asfixiante | bdnerkis | bdnereid, bdpwater | 1 | - | 1 | 1 | Sopro -2 | não | matar | arquivo do jogo |  |
| Bela Cegante | bdbbeaut | bdnymp01, bdnymp02 | 1 | - | 0 | 1 | Feitiço | sim | cegueira 3 rod. | arquivo do jogo |  |
| Beleza da Natureza | sppr704 | amelm01, bpapple e mais 18 | 7 | ilusão | 6 | 1 | Feitiço +3 | sim | matar; cegueira 3.57914e+08 rod. | a própria magia |  |
| Bola de Fogo | bdkorlas | bdkorlas | 3 | evocação | 0 | 60 | não | não | só desenho e som | igual a spwi304 | 6 |
| Bola de Fogo | blun26fb | gorgua01, gorgua03 | 3 | evocação | 3 | 40 | Feitiço | sim | dano 5d6 | igual a spwi304 |  |
| Bola de Fogo | idwi304b | skelblaz | 3 | evocação | 3 | 40 | Feitiço | sim | dano 2d6; dano 1d6 | igual a spwi304 |  |
| Bola de Fogo | ohbwi304 | ohbdev01 | 1 | evocação | 1 | 40 | Feitiço | sim | dano 10d6 | igual a spwi304 |  |
| Bola de Fogo | spin137 | dempit, dempit01 e mais 4 | 1 | evocação | 1 | 40 | Feitiço | sim | dano 20d6; efeito 172; efeito 171 | igual a spwi304 |  |
| Bola de Fogo | spin701 | deathk, deathkni e mais 10 | 3 | evocação | 1 | 40 | Feitiço | sim | dano 20d6 | igual a spwi304 |  |
| Bola de Fogo | spwi304 | 11elytha, 21elfmge e mais 411 | 3 | evocação | 3 | 40 | Feitiço | sim | dano 10d6 | a própria magia |  |
| Bola de Fogo | spwi957 | deathk1 | 3 | evocação | 3 | 60 | Feitiço | sim | dano 20d6 | a própria magia |  |
| Bola de Fogo | uvmenc12 | c6eric, c6eric3 | 3 | evocação | 3 | 40 | Feitiço | sim | dano 10d6 | igual a spwi304 |  |
| Bola de Fogo de Explosão Retardada | spwi712 | 61izbela, amelm01 e mais 45 | 7 | evocação | 7 | 40 | Feitiço | sim | dano 15d6 | a própria magia |  |
| Bola de Magma | spin539 | gorsku01, hgsku01 | 2 | evocação | 1 | 15 | Sopro -1 | não | dano 4d10; efeito 165 0.166667 rod. | arquivo do jogo |  |
| Bola de Magma | spin930 | bpmpic01, elemep05 e mais 3 | 2 | evocação | 1 | 15 | não | não | dano 1d6 | arquivo do jogo |  |
| Bola de Névoa | spin929 | ar18fam, fammist e mais 3 | 2 | - | 1 | 50 | Sopro | sim | cegueira 1.66667 rod.; dano 1d4+1 | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: cegueira 10 s |
| Bola Suja | spin931 | mepsmo01, mepsmo02 e mais 2 | 2 | - | 1 | 50 | não | sim | dano 1d4; cegueira 1.66667 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: cegueira 10 s |
| Bolas de Neve de Snilloc | spwi204 | aerie10, aerie11 e mais 109 | 2 | evocação | 2 | 40 | não | sim | efeito 326 | a própria magia |  |
| Boo Volta para Casa | wwboo | minsc10, minsc12 e mais 3 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| Bênção de Lathander | spcl741 | bdff1000, bdff1001 e mais 4 | 4 | invocação | 3 | 1 | não | sim | efeito 282 20 rod.; salvamento 20 rod.; efeito 34 20 rod.; efeito 35 20 rod.; efeito 36 20 rod.; efeito 37 20 rod.; ... | arquivo do jogo |  |
| Bênção de Selûne | spwi954 | dradee, dradee2 | 8 | abjuração | 0 | 1 | não | sim | efeito 102 20 rod.; efeito 155 20 rod.; armadura 20 rod. | a própria magia |  |
| Bênção do Saber | spin664 | badluck | 1 | - | 0 | 1 | não | não | efeito 21; salvamento; efeito 34; efeito 35; efeito 36; efeito 37 | arquivo do jogo |  |
| Cacodemônio | spwi707 | 51harsho, 61izbela e mais 28 | 7 | invocação | 9 | 35 | não | não | efeito 177 15 rod.; efeito 326; efeito 146 | a própria magia |  |
| Cadeia de Contingência | dw#cc0 | cowenf02, cutammag e mais 3 | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc11 | lavok01, mage18c e mais 3 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc12 | dw#lich2, dw#lich7 e mais 2 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc13 | amlich01 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc14 | bazeye02, cederil e mais 7 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc15 | amfaheed, chsam01 e mais 10 | 1 | geral | 0 | 9 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc16 | chsam02, magcle20 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc17 | fsmage04, suraam e mais 1 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc18 | bazeye01, beheld01 e mais 5 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc19 | celich, dw#lich4 e mais 10 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc20 | bazdra01, c6harp e mais 7 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc21 | dw#eldo2, dw#eldo4 e mais 4 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc22 | firlch01, hlshang e mais 4 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc23 | amsaemon, c6harp e mais 8 | 1 | geral | 0 | 14 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc24 | bazdra01, cowenf02 e mais 3 | 1 | geral | 0 | 6 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc25 | amfaheed, chevil09 e mais 10 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc26 | celich, cowenf2 e mais 7 | 1 | geral | 0 | 6 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc27 | mage20, ohdchan1 e mais 3 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc28 | hgskl03, illasera e mais 1 | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc29 | dw#lich7 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc3 | amsaemon, dw#eldo3 e mais 6 | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc4 | hllayen, l-mage02 e mais 6 | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc5 | dw#lich3, dw#lich6 e mais 1 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc6 | alhel, demosum4 e mais 1 | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc7 | cedelich, dw#lich1 e mais 3 | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc8 | grvlch01 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | dw#cc9 | dw#drctc, hgskl03 e mais 5 | 1 | geral | 0 | 7 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi908 |  |
| Cadeia de Contingência | spwi908 | amelm01, bdcoldh e mais 31 | 9 | evocação | 9 | 1 | não | não | efeito 234 | a própria magia |  |
| Cadeia de Raios | spwi615 | 53golimh, 53malavo e mais 241 | 6 | evocação | 5 | 40 | Feitiço | sim | dano 10d6 | a própria magia |  |
| Campo Antimagia | iwwi601 | 61izbela, 63isarn e mais 1 | 6 | abjuração | 1 | 1 | não | não | dissipar; calar feitiços 140 rod.; efeito 102 140 rod. | arquivo do jogo |  |
| Campo de Teletransporte | spwi421 | amelm01, arnfgt06 e mais 194 | 4 | transmutação | 4 | 40 | não | não | efeito 222 | a própria magia |  |
| Canção da Morte | spin680 | hspectr1, hspectr2 e mais 1 | 1 | - | 2 | 40 | Feitiço | sim | medo 10 rod.; efeito 106 10 rod. | arquivo do jogo |  |
| Caos | spdr501 | aasim, acolyte1 e mais 289 | 5 | encantamento | 5 | 35 | Feitiço -4 | sim | efeito 326; confusão 8 rod. | igual a spwi508 |  |
| Caos | spin674 | hgmis02, mistho01 | 5 | encantamento | 4 | 30 | Feitiço -4 | sim | confusão 5 rod. | igual a spwi508 |  |
| Caos | spwi508 | 50limha2, 61izbel2 e mais 442 | 5 | encantamento | 5 | 35 | Feitiço -4 | sim | efeito 326; confusão 8 rod. | a própria magia |  |
| Caos | uvd033 | aasim, acolyte1 e mais 289 | 5 | encantamento | 0 | 100 | Feitiço -4 | sim | confusão 8 rod. | igual a spwi508 |  |
| Caos | uvd058 | 50limha2, 61izbel2 e mais 442 | 5 | encantamento | 0 | 100 | Feitiço -4 | sim | confusão 8 rod. | igual a spwi508 |  |
| Caos da Batalha | ohtmps2 | kpchap01 | 1 | invocação | 1 | 40 | não | não | efeito 146 | arquivo do jogo |  |
| Capa de Medo | sppr416 | 41lysara, 41oria e mais 208 | 4 | invocação | 6 | 1 | Feitiço | sim | medo 4 rod. | a própria magia |  |
| Carapaça da Tempestade | iwpr323 | 40ilium | 3 | abjuração | 6 | 1 | não | sim | efeito 28 10 rod.; efeito 29 10 rod.; efeito 30 10 rod. | igual a sppr327 |  |
| Carapaça da Tempestade | sppr327 | cernd10, cernd12 e mais 19 | 3 | abjuração | 6 | 1 | não | sim | efeito 28 10 rod.; efeito 29 10 rod.; efeito 30 10 rod. | a própria magia |  |
| Carga Estática | effsc | 53golimh, 60heart e mais 3 | 5 | transmutação | 10 | 100 | Feitiço | não | dano 16d8 | igual a sppr419 |  |
| Carga Estática | iwpr523 | 53golimh, 60heart e mais 3 | 5 | transmutação | 10 | 100 | não | sim | efeito 333 | igual a sppr419 |  |
| Carga Estática | sppr419 | amaran, cechal02 e mais 24 | 4 | transmutação | 9 | 30 | não | sim | efeito 333 | a própria magia |  |
| Carne para Pedra | spin984 | beheld01, behhiv01 e mais 24 | 1 | transmutação | 0 | 50 | Feitiço | sim | efeito 172; efeito 171 1.33333 rod.; pedra; resistência à magia 0.5 rod. | igual a spwi604 |  |
| Carne para Pedra | spwi604 | 25spell, 53imphra e mais 214 | 6 | transmutação | 6 | 50 | Feitiço | sim | pedra | a própria magia |  |
| Casco de Tartaruga | iwpr222 | 40odea, 53dropr e mais 17 | 2 | abjuração | 2 | 100 | não | sim | efeito 126 10 rod.; efeito 120 10 rod.; imunidade 10 rod.; calar feitiços 10 rod.; efeito 185 10 rod.; efeito 102 10 rod. | igual a sppr334 |  |
| Castigar | spcl909 | alufie01, amcapt01 e mais 141 | 1 | - | 0 | 1 | não | não | efeito 282 2 rod.; efeito 301 1 rod.; efeito 248 2 rod.; efeito 249 2 rod. | arquivo do jogo |  |
| Castigo Divino | ohddivrt | ohdddolr, ohddixth | 9 | necromancia | 8 | 1 | Feitiço -4; Feitiço -6 | sim | dano 4d10; sono 0.5 rod. | arquivo do jogo |  |
| Causar Doença | ohbcdis | ohbcel01, ohbcel02 e mais 2 | 1 | necromancia | 1 | 1 | Morte -4 | sim | doença 20 rod. | igual a sppr320 | 25 |
| Causar Doença | sppr320 | anomen10, anomen12 e mais 78 | 3 | abjuração | 9 | 1 | Feitiço | sim | doença 400 rod. | a própria magia |  |
| Causar Ferimentos Críticos | sppr510 | 41lysara, 41sgmum e mais 45 | 5 | necromancia | 8 | 1 | não | sim | efeito 326; efeito 111 2 rod. | a própria magia |  |
| Causar Ferimentos Críticos | sppr524 | aerie10, aerie11 e mais 17 | 5 | necromancia | 8 | 1 | Feitiço | sim | dano+27 | a própria magia |  |
| Causar Ferimentos Leves | sppr114 | anomen10, anomen12 e mais 29 | 1 | necromancia | 5 | 1 | Feitiço | sim | dano+8 | a própria magia |  |
| Causar Ferimentos Leves em Massa | sppr523 | viconi11, viconi13 e mais 2 | 5 | necromancia | 5 | 1 | Feitiço | sim | dano 1d8+20 | a própria magia |  |
| Causar Ferimentos Moderados | sppr218 | anomen10, anomen12 e mais 23 | 2 | necromancia | 5 | 1 | Feitiço | sim | dano+11 | a própria magia |  |
| Causar Ferimentos Médios | sppr328 | anomen10, anomen12 e mais 18 | 3 | necromancia | 5 | 1 | Feitiço | sim | dano+14 | a própria magia |  |
| Causar Ferimentos Sérios | ohbdcsw | ohbdem03 | 1 | necromancia | 1 | 0 | não | sim | dano+17 | igual a sppr414 |  |
| Causar Ferimentos Sérios | spin551 | behhiv01, gorwom05 e mais 1 | 1 | necromancia | 0 | 40 | não | sim | efeito 172; efeito 171 1.33333 rod.; dano 5d8 | igual a sppr414 |  |
| Causar Ferimentos Sérios | spin986 | bazgau01, bdgauth e mais 28 | 1 | necromancia | 0 | 40 | não | sim | efeito 172; efeito 171 1.33333 rod.; dano+17 | igual a sppr414 |  |
| Causar Ferimentos Sérios | sppr414 | 20emma, 20kris e mais 83 | 4 | necromancia | 7 | 1 | não | não | efeito 326; efeito 111 2 rod. | a própria magia |  |
| Causar Ferimentos Sérios | sppr428 | aerie10, aerie11 e mais 31 | 4 | necromancia | 7 | 1 | Feitiço | sim | dano+17 | a própria magia |  |
| Cegueira | spdm101 | ohbdmnk1, ohbdmnk2 e mais 43 | 1 | ilusão | 2 | 30 | Feitiço | sim | cegueira 100 rod. | igual a spwi106 |  |
| Cegueira | spwi106 | 12caball, 41ondabo e mais 375 | 1 | ilusão | 2 | 30 | Feitiço | sim | cegueira 100 rod. | a própria magia |  |
| Centelhas Lunares | iwpr226 | 20emma | 1 | evocação | 0 | 12 | Feitiço | não | efeito 165 0.166667 rod.; dano 4d4 | arquivo do jogo |  |
| Chamado Harpista | spja01 | jahei12b, jahei14 e mais 9 | 5 | necromancia | 9 | 30 | não | não | efeito 326 | arquivo do jogo |  |
| Chamar Espírito | sppr550 | bdmkhi7 | 5 | necromancia | 9 | 30 | não | não | efeito 326 | a própria magia |  |
| Chamar Horda Negra | spin534 | sendark | 9 | - | 16 | 50 | não | sim | efeito 177 | arquivo do jogo |  |
| Chamar Kahrk | dw#kahrk | carsa | 1 | geral | 0 | 0 | não | não | efeito 177 | arquivo do jogo |  |
| Chamar Serpe | spwi619 | 60ccabal, 61izbela e mais 17 | 6 | invocação | 9 | 30 | não | não | efeito 177 20 rod. | a própria magia |  |
| Chamas do Inferno | bdbelblz | bdbelhif | 1 | evocação | 1 | 40 | Sopro | sim | dano 10d6 | arquivo do jogo |  |
| Cheiro Repugnante | bdghastn | bdghastg | 1 | - | 0 | 30 | Sopro | não | efeito 278 2 rod. | arquivo do jogo |  |
| Chicote de Ego | spin909 | bddarskh, bdneothe e mais 5 | 1 | - | 0 | 10 | Morte | não | efeito 172; efeito 171 2 rod.; atordoar 4 rod. | arquivo do jogo |  |
| Chicote de Proteções de Khelben | spwi705 | aerie10, aerie11 e mais 133 | 7 | abjuração | 7 | 20 | não | não | efeito 230; efeito 233 1.16667 rod.; efeito 230 1.16667 rod.; efeito 177 1.16667 rod.; efeito 230 2.16667 rod.; efeito 177 2.16667 rod. | a própria magia |  |
| Chute sem Sombra! | balth09 | balth | 2 | - | 1 | 3 | não | não | sono 0.666667 rod.; dano 4d8; efeito 235 0.5 rod. | arquivo do jogo |  |
| Chuva de Cinzas | spin560 | golbur01 | 1 | evocação | 0 | 50 | não | sim | efeito 172; efeito 171 6 rod.; dano 4d10; acerto 5 rod.; efeito 15 5 rod. | arquivo do jogo |  |
| Chuva de Meteoros | spwi911 | 61prisi1, 62redwi3 e mais 51 | 9 | evocação | 9 | 50 | não | sim | dano 4d10; efeito 177 10 rod. | a própria magia |  |
| Clareza Espiritual | sppr350 | bdmkhi7, bdogre05 e mais 3 | 3 | abjuração | 9 | 40 | não | sim | efeito 146; moral 0.166667 rod. | a própria magia |  |
| Clarividência | spwi301 | amelm01, e35 e mais 5 | 3 | adivinhação | 3 | 1 | não | sim | efeito 117 | a própria magia |  |
| Cola de Mímico | spin914 | bdmimic, c#ebg1bd e mais 8 | 1 | - | 0 | 8 | Sopro | não | paralisar 5 rod. | arquivo do jogo |  |
| Cometa | spwi925 | 61prisi1, 65iytxm e mais 80 | 9 | - | 3 | 50 | Morte | sim | dano 10d10; sono 3 rod.; efeito 177 0.333333 rod. | a própria magia |  |
| Concha Divina | iwpr609 | 53dropr, 60ojaiha e mais 5 | 3 | abjuração | 9 | 1 | não | sim | armadura 50 rod.; efeito 29 50 rod.; efeito 30 50 rod.; efeito 28 50 rod.; efeito 27 50 rod.; efeito 325 50 rod.; ... | arquivo do jogo |  |
| Cone de Frio | dw#chrco | gorchr | 5 | evocação | 5 | 12 | Feitiço | sim | dano 15d4+10 | igual a spwi503 |  |
| Cone de Frio | spcryo01 | elemcryo, finsol03 | 5 | evocação | 5 | 12 | Feitiço | sim | dano 20d4+20 | igual a spwi503 |  |
| Cone de Frio | spin145 | golice01 | 1 | evocação | 0 | 12 | Feitiço | sim | efeito 172; efeito 171 3 rod.; dano 20d4+20 | igual a spwi503 |  |
| Cone de Frio | spin179 | behdir01, firmon03 | 1 | evocação | 0 | 12 | Feitiço | sim | efeito 172; efeito 171 1.33333 rod.; dano 20d4+20 | igual a spwi503 |  |
| Cone de Frio | spwi503 | 11elytha, 41ondabo e mais 267 | 5 | evocação | 5 | 12 | Feitiço | sim | dano 20d4+20 | a própria magia |  |
| Cone de Frio de Dragoa Prateada | spin833 | dragsilv, ohdddolr e mais 2 | 1 | - | 3 | 320 | Sopro | não | dano 24d10+12 | arquivo do jogo |  |
| Confusão | spin158 | demgla01, demglab e mais 19 | 1 | encantamento | 4 | 35 | Feitiço -2 | sim | confusão 8 rod.; efeito 172; efeito 171 | igual a sppr709 |  |
| Confusão | spin704 | hgnymph | 7 | encantamento | 7 | 45 | Feitiço -2 | sim | confusão 20 rod. | igual a sppr709 |  |
| Confusão | spin839 | bdumber1, dw#kpum1 e mais 19 | 4 | encantamento | 1 | 35 | Feitiço | sim | confusão 7.5 rod. | igual a sppr709 |  ABERTO: DURACAO QUEBRADA: confusão 45 s |
| Confusão | sppr709 | amelm01, anomen10 e mais 58 | 7 | encantamento | 7 | 45 | Feitiço -2 | sim | confusão 10 rod. | a própria magia |  |
| Confusão | spwi401 | 11elytha, 41mystic e mais 391 | 4 | encantamento | 4 | 35 | Feitiço -2 | sim | confusão 8 rod. | a própria magia |  |
| Conhecer Alinhamento | sppr209 | aerbod01, aerie e mais 154 | 2 | adivinhação | 9 | 20 | Feitiço | sim | efeito 115 | a própria magia |  |
| Conhecer Alinhamento | spwi208 | 11elytha, 50limha e mais 31 | 2 | adivinhação | 9 | 30 | Feitiço | sim | efeito 115 5 rod. | a própria magia |  |
| Conjurar Animais | dwap604 | cefgt04, drshnl01 e mais 1 | 6 | invocação | 9 | 30 | não | sim | efeito 177 40 rod. | igual a sppr604 |  |
| Conjurar Animais | sppr604 | 62saralo, 67toral e mais 100 | 6 | invocação | 9 | 30 | não | sim | efeito 177 40 rod. | a própria magia |  |
| Conjurar Elemental da Terra | dwap702 | cefald01, drshnl01 e mais 1 | 7 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | igual a sppr702 |  |
| Conjurar Elemental da Terra | dwaw622 | dw#lich1, mage18e e mais 8 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | igual a sppr702 |  |
| Conjurar Elemental da Terra | sppr702 | amelm01, bazliz01 e mais 27 | 7 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | a própria magia |  |
| Conjurar Elemental da Terra | spwi622 | 61izbel2, 61izbela e mais 33 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | a própria magia |  |
| Conjurar Elemental da Terra Menor | spwi521 | 61izbel2, 61izbela e mais 54 | 5 | invocação | 9 | 20 | não | sim | efeito 331 200 rod. | a própria magia |  |
| Conjurar Elemental da Água | spwi633 | alhel, cowenf02 e mais 12 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | a própria magia |  |
| Conjurar Elemental da Água Menor | spwi526 | andris, breg01 e mais 26 | 5 | invocação | 9 | 20 | não | sim | efeito 331 200 rod. | a própria magia |  |
| Conjurar Elemental do Ar | dwaw621 | breg01, cowenf1 e mais 9 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | igual a spwi621 |  |
| Conjurar Elemental do Ar | spwi621 | 53myrvek, 61izbela e mais 35 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | a própria magia |  |
| Conjurar Elemental do Ar Menor | spwi520 | 61izbel2, 61izbela e mais 55 | 5 | invocação | 9 | 20 | não | sim | efeito 331 200 rod. | a própria magia |  |
| Conjurar Elemental do Fogo | dwap605 | amaran, archdr e mais 6 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | igual a sppr605 |  |
| Conjurar Elemental do Fogo | dwaw620 | cowenf02, dcowl1 e mais 10 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | igual a sppr605 |  |
| Conjurar Elemental do Fogo | sppr605 | amaran, amelm01 e mais 48 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | a própria magia |  |
| Conjurar Elemental do Fogo | spwi620 | 00jabir, 00nur e mais 39 | 6 | invocação | 9 | 35 | não | não | efeito 177 200 rod. | a própria magia |  |
| Conjurar Elemental do Fogo Menor | spwi516 | 61izbel2, 61izbela e mais 50 | 5 | invocação | 9 | 20 | não | sim | efeito 331 200 rod. | a própria magia |  |
| Consagração de Cavaleiro | spin678 | anomen10, anomen12 e mais 4 | 0 | - | 1 | 40 | não | não | efeito 103; efeito 57; efeito 49 | arquivo do jogo |  |
| Constrição pela Cauda | bdwyrmt | bdwyrml1, bdwyrmli e mais 1 | 1 | evocação | 0 | 5 | não | não | teia 3 rod.; dano 1d8; dano 1d8 1 rod.; dano 1d8 2 rod. | arquivo do jogo |  |
| Contenção de Energia | ohbconte | ohbdrag1 | 1 | abjuração | 1 | 1 | não | não | efeito 30 5 rod.; efeito 84 5 rod.; efeito 28 5 rod.; efeito 85 5 rod.; efeito 29 5 rod.; efeito 31 5 rod. | arquivo do jogo |  |
| Contingência | dw#andri | andris | 4 | transmutação | 2 | 400 | não | sim | teleportar | igual a spwi617 | 2 |
| Contingência | spwi617 | aerie10, aerie11 e mais 73 | 6 | evocação | 9 | 40 | não | não | efeito 234 | a própria magia |  |
| Controlar Corpo | spin503 | bdneothe | 1 | encantamento | 0 | 40 | Morte -2 | sim | prender 10 rod. | arquivo do jogo |  |
| Controlar Mortos-vivos | spwi720 | amlich01, arnfgt06 e mais 20 | 7 | necromancia | 7 | 40 | Feitiço | sim | efeito 326; efeito 241 26 rod.; efeito 177 26 rod.; efeito 177; efeito 177 0.166667 rod. | a própria magia |  |
| Controlar Mortos-vivos | uvd062 | amlich01, arnfgt06 e mais 20 | 7 | necromancia | 0 | 100 | Feitiço | sim | efeito 241 26 rod.; efeito 177 26 rod.; efeito 177; efeito 177 0.166667 rod. | igual a spwi720 |  |
| Contágio | iwpr315 | 41bishop, 51zama e mais 20 | 3 | necromancia | 10 | 1 | não | sim | efeito 111 500 rod. | igual a spwi409 | 17 |
| Contágio | spwi409 | 20dereth, 20emma e mais 31 | 4 | necromancia | 4 | 30 | Feitiço | não | doença | a própria magia |  |
| Convocar Homens-lagarto | idpr398 | highsumm | 3 | invocação | 3 | 20 | não | não | invocar | arquivo do jogo |  |
| Convocar Raios | dw#ichar | ichary | 3 | transmutação | 9 | 80 | Feitiço | sim | dano 2d8 | igual a sppr302 |  |
| Convocar Raios | sppr302 | 20dereth, 30orctru e mais 139 | 3 | transmutação | 9 | 80 | Feitiço | sim | dano 22d8 | a própria magia |  |
| Convocar Seres do Bosque | dwap410 | cechalle, dgdru01 e mais 6 | 4 | invocação | 7 | 25 | não | não | efeito 177 30 rod. | igual a sppr410 |  |
| Convocar Seres do Bosque | sppr410 | amelm01, bdccsol5 e mais 43 | 4 | invocação | 7 | 25 | não | não | efeito 177 30 rod. | a própria magia |  |
| Convocar Sombra | spwi525 | amlich01, bazeye02 e mais 42 | 5 | necromancia | 5 | 20 | não | sim | efeito 331 21 rod. | a própria magia |  |
| Convocar Trolls | idpr399 | highsumm | 3 | invocação | 3 | 20 | não | não | invocar | arquivo do jogo |  |
| Corpo de Ferro | spwi814 | senlich | 8 | transmutação | 8 | 1 | não | sim | efeito 111 20 rod. | a própria magia |  |
| Cortar Tendão | iwin278 | 63isarn, 63isarn2 | 1 | transmutação | 0 | 1 | não | não | efeito 248 | arquivo do jogo |  |
| Crescimento de Espinhos | sppr324 | cernd10, cernd12 e mais 19 | 3 | transmutação | 6 | 100 | não | sim | dano 1d4 | a própria magia |  |
| Crescimento de Plantas | spin688 | bazdra03, dragblac e mais 3 | 1 | transmutação | 7 | 120 | Feitiço -10 | sim | efeito 126 1 rod.; armadura 1 rod.; efeito 154 1 rod. | arquivo do jogo |  |
| Criar Colegas Brilhantes | spin829 | jan10, jan11 e mais 3 | 1 | evocação | 9 | 1 | não | não | efeito 122 | arquivo do jogo |  |
| Criar Flechas Envenenadas | spin116 | amelm01, bdcarlin e mais 6 | 1 | - | 0 | 1 | não | não | efeito 122 | arquivo do jogo |  |
| Criar Sombras | spin687 | dragshad, ohryxtra e mais 1 | 4 | ilusão | 4 | 1 | não | sim | invisível 23 rod.; efeito 326 22.5 rod. | arquivo do jogo |  |
| Cristais de Sal | spin934 | elemep03, mepsal01 e mais 1 | 2 | - | 1 | 15 | Sopro | sim | dano 1d4; atordoar 2 rod. | arquivo do jogo |  |
| Cura Completa | spin746 | 00bashsh, 00jabir e mais 5683 | 0 | necromancia | 1 | 1 | não | não | efeito 146; curar+100 | arquivo do jogo |  |
| Cura em Massa | sppr514 | 61raksha, 61yaprie e mais 190 | 5 | necromancia | 5 | 20 | não | não | curar 1d8+20; efeito 146; efeito 326 | a própria magia |  |
| Curar | devaheal | ohbcel01, ohbcel02 e mais 2 | 6 | necromancia | 1 | 0 | não | não | curar+100; efeito 146 | igual a sppr607 |  |
| Curar | senspihe | senspi01 | 6 | necromancia | 0 | 0 | não | não | curar+100; efeito 146 | igual a sppr607 |  |
| Curar | spin173 | finsol04 | 1 | necromancia | 9 | 0 | não | não | curar+100; efeito 146; efeito 172; efeito 171 5 rod. | igual a sppr607 |  |
| Curar | spin679 | lavok01, mel01 e mais 1 | 6 | necromancia | 9 | 0 | não | não | curar+100; efeito 146 | igual a sppr607 |  |
| Curar | sppr607 | 11elytha, 12nolan e mais 300 | 6 | necromancia | 9 | 0 | não | não | curar+100; efeito 146; efeito 326 | a própria magia |  |
| Curar Doença | cdiplcd | 20kntvir, 20kris e mais 126 | 1 | abjuração | 1 | 1 | não | não | efeito 146 | igual a sppr317 |  |
| Curar Doença | sppr317 | 12nolan, 53ginafd e mais 344 | 3 | abjuração | 1 | 1 | não | não | efeito 146 | a própria magia |  |
| Curar Ferimentos Críticos | bdcaela3 | bdcaela2, bdcaela3 e mais 1 | 1 | necromancia | 1 | 0 | não | não | curar+27; efeito 146 | igual a sppr502 |  |
| Curar Ferimentos Críticos | spin161 | demsuc01, gorsuc01 e mais 2 | 1 | necromancia | 8 | 0 | não | não | curar+27; efeito 146; efeito 172; efeito 171 | igual a sppr502 |  |
| Curar Ferimentos Críticos | sppr502 | 11elytha, 12nolan e mais 378 | 5 | necromancia | 8 | 0 | não | não | curar+27; efeito 146; efeito 326 | a própria magia |  |
| Curar Ferimentos Leves | spin101 | amelm01, bdadoy e mais 28 | 1 | necromancia | 1 | 0 | não | não | curar+8; efeito 146 | igual a sppr103 |  |
| Curar Ferimentos Leves | sppr103 | 11denham, 11elytha e mais 488 | 1 | necromancia | 5 | 0 | não | não | curar+8; efeito 146; efeito 326 | a própria magia |  |
| Curar Ferimentos Moderados | sppr215 | 11elytha, 12nolan e mais 159 | 2 | necromancia | 5 | 0 | não | não | curar+11; efeito 146; efeito 326 | a própria magia |  |
| Curar Ferimentos Médios | sppr315 | 11denham, 11elytha e mais 414 | 3 | necromancia | 5 | 0 | não | não | curar+14; efeito 146; efeito 326 | a própria magia |  |
| Curar Ferimentos Sérios | spin958 | gormind, mindul01 e mais 4 | 1 | - | 1 | 0 | não | não | efeito 172; efeito 171 2 rod.; curar+25; efeito 146 | igual a sppr401 |  |
| Curar Ferimentos Sérios | sppr401 | 11denham, 11elytha e mais 388 | 4 | necromancia | 7 | 0 | não | não | curar+17; efeito 146; efeito 326 | a própria magia |  |
| Curar pelas Mãos | spcl211 | ajantd, alex e mais 69 | 1 | necromancia | 1 | 0 | não | não | curar+100 | arquivo do jogo |  |
| Curar pelas Mãos | spcl815 | 25spell, abisred1 e mais 2463 | 1 | necromancia | 1 | 0 | não | não | curar+40 | arquivo do jogo |  |
| Curar pelas Mãos | spin109 | ajanti, ajanti4 e mais 42 | 1 | necromancia | 1 | 0 | não | não | curar+40 | arquivo do jogo |  |
| Curar pelas Mãos | spin176 | gorgua01, gorgua03 | 1 | necromancia | 3 | 0 | não | não | efeito 146; moral; curar+100; efeito 172; efeito 171 166.667 rod. | arquivo do jogo |  |
| Curar pelas Mãos | spin773 | gith03, ohgith03 | 1 | invocação | 0 | 0 | não | não | curar+22 | arquivo do jogo |  |
| Curar pelas Mãos | spin827 | fwlilcor, mazzy11 e mais 4 | 1 | - | 1 | 0 | não | não | curar+40 | arquivo do jogo |  |
| Cuspe de Lava | iwwi089 | 61mepla1, 61meplav e mais 4 | 1 | evocação | 0 | 40 | não | sim | dano 1d6; efeito 326 | arquivo do jogo |  |
| Cuspe de Pedra | spin941 | bdmepe01, bdmepsue e mais 4 | 2 | - | 1 | 50 | não | não | dano 1d6 | arquivo do jogo |  |
| Cuspe Venenoso | bdvenoms | bdnereid, bdpwater | 1 | - | 1 | 20 | Morte | não | veneno 6 rod.; cegueira 6 rod.; dano+1 | arquivo do jogo |  |
| Círculo de Ossos | sppr323 | anomen10, anomen12 e mais 46 | 3 | necromancia | 3 | 1 | não | não | efeito 176 3 rod.; imunidade 3 rod.; efeito 177 3 rod. | a própria magia |  |
| Círculo de Ossos (lançado anteriormente) | dwsp323 | bassil, braiwa3 e mais 23 | 3 | necromancia | 3 | 1 | não | não | efeito 176 3 rod.; imunidade 3 rod.; efeito 177 3 rod. | arquivo do jogo |  |
| Dardos de Osso | iwwi618 | 61izbela | 6 | necromancia | 5 | 1 | não | sim | efeito 111 5 rod. | igual a spwi627 |  |
| Dedo da Morte | sppr708 | amelm01, bazliz01 e mais 54 | 7 | necromancia | 3 | 40 | Feitiço -2 | sim | matar; dano 2d8+20 | a própria magia |  |
| Dedo da Morte | spwi713 | 11elytha, 12nolan e mais 274 | 7 | necromancia | 5 | 40 | Feitiço -2 | sim | matar; dano 2d8+1 | a própria magia |  |
| Dedos Congelantes | iwpr117 | 20orcshm, 20orcshv e mais 28 | 1 | transmutação | 1 | 5 | Sopro; Varinha | sim | efeito 165 0.166667 rod.; dano 1d3+10; lentidão 2.33333 rod. | arquivo do jogo |  |
| Defesa Farpada | bdbarbde | bdhamatu | 1 | - | 0 | 32767 | não | não | dano 1d8+6 | arquivo do jogo |  |
| Desabamento | ohrrock | ohrscave, ohryxtra | 1 | - | 3 | 50 | não | não | dano 2d10 | arquivo do jogo |  |
| Desacelerar Veneno | spin102 | amelm01, bdadoy e mais 35 | 1 | necromancia | 1 | 1 | não | sim | efeito 146 | igual a sppr212 |  |
| Desacelerar Veneno | sppr212 | 12nolan, 40rangrc e mais 270 | 2 | necromancia | 1 | 1 | não | sim | efeito 329; efeito 146 | a própria magia |  |
| Descansar | dw#wish6 | dw#wish6 | 6 | transmutação | 5 | 40 | não | não | efeito 316 | arquivo do jogo |  |
| Desejo | 1tarsp | baelot7, baeloth | 0 | abjuração | 1 | 1 | não | não | efeito 261 | igual a spwi919 |  |
| Desejo | dw#wisg1 | dw#lich3, dw#lich6 e mais 6 | 9 | - | 5 | 1 | não | não | efeito 177 10 rod. | igual a spwi919 |  |
| Desejo | dw#wisg2 | dw#lich3, dw#lich6 e mais 6 | 9 | - | 5 | 1 | não | não | efeito 177 10 rod. | igual a spwi919 |  |
| Desejo | dw#wisg3 | dw#lich3, dw#lich6 e mais 6 | 9 | - | 5 | 1 | não | não | efeito 177 10 rod. | igual a spwi919 |  |
| Desejo | dw#wisg4 | dw#lich3, dw#lich6 e mais 6 | 9 | - | 5 | 1 | não | não | efeito 177 10 rod. | igual a spwi919 |  |
| Desejo | dw#wisg5 | dw#lich3, dw#lich6 e mais 6 | 9 | - | 5 | 1 | não | não | efeito 177 10 rod. | igual a spwi919 |  |
| Desejo | dw#wisg6 | dw#lich3, dw#lich6 e mais 6 | 9 | - | 5 | 1 | não | não | efeito 177 10 rod. | igual a spwi919 |  |
| Desejo | dw#wisg7 | dw#lich3, dw#lich6 e mais 6 | 9 | - | 5 | 1 | não | não | efeito 177 10 rod. | igual a spwi919 |  |
| Desejo | ohnwish | ohnszass | 1 | - | 1 | 1 | não | não | invocar 10 rod. | igual a spwi919 |  |
| Desejo | spwi919 | dw#lich3, dw#lich6 e mais 8 | 9 | - | 5 | 1 | não | não | efeito 177 10 rod. | a própria magia |  |
| Desejo: Inimigos no Auge | dw#wish7 | dw#wish7 | 9 | - | 5 | 10 | não | não | Força 4 rod.; efeito 15 4 rod.; efeito 10 4 rod.; efeito 19 4 rod.; efeito 49 4 rod.; efeito 6 4 rod. | arquivo do jogo |  |
| Desespero sem Boo | wwnoboo | minsc10, minsc12 e mais 3 | 1 | - | 0 | 0 | não | não | acerto; Força; armadura; efeito 122; efeito 208 | arquivo do jogo |  |
| Desintegrar | spin542 | ohbarzol, ohbbrvgr e mais 13 | 6 | transmutação | 0 | 40 | Morte | não | desintegrar | igual a spwi616 |  ABERTO: SEM RM: desintegrar |
| Desintegrar | spin552 | behhiv01, gorwom05 e mais 1 | 1 | transmutação | 0 | 40 | Feitiço -4 | sim | efeito 172; efeito 171 1.33333 rod.; desintegrar | igual a spwi616 |  |
| Desintegrar | spin782 | ohbmnd02, suavatar | 1 | adivinhação | 1 | 100 | não | não | desintegrar | igual a spwi616 | 9 |
| Desintegrar | spin793 | dadrow5 | 1 | adivinhação | 1 | 100 | não | não | desintegrar | igual a spwi616 | 9 |
| Desintegrar | spin982 | beheld01, behobs01 e mais 21 | 1 | transmutação | 0 | 40 | Feitiço | sim | efeito 172; efeito 171 1.33333 rod.; desintegrar | igual a spwi616 |  |
| Desintegrar | spwi056 | m05spir1 | 6 | transmutação | 3 | 40 | não | sim | desintegrar | igual a spwi616 | 8 |
| Desintegrar | spwi616 | 25spell, 51harsho e mais 139 | 6 | transmutação | 6 | 40 | Feitiço | sim | desintegrar | a própria magia |  |
| Desintegração em Massa | spin805 | dedsmug | 1 | adivinhação | 6 | 40 | não | não | efeito 220; desintegrar | arquivo do jogo |  |
| Deslocamento | bddisplc | bddispbe, bddispbp | 1 | ilusão | 0 | 1 | não | não | efeito 159 1 rod. | arquivo do jogo |  |
| Despertar da Estase | spin873 | wizeye | 0 | - | 0 | 1 | não | não | efeito 146 | arquivo do jogo |  |
| Destruir o Mal | cdiplse | 20kntvir, 20kris e mais 126 | 1 | - | 0 | 100 | não | sim | dano 11d6 | arquivo do jogo |  |
| Destruição | iwpr717 | 60iselor, 60ojaiha e mais 3 | 7 | necromancia | 10 | 1 | não | sim | efeito 111 500 rod. | igual a sppr735 | 17 |
| Destruição Rastejante | sppr717 | 20dereth, 40ilium e mais 51 | 7 | invocação | 5 | 160 | não | sim | efeito 272 3 rod.; efeito 146; efeito 146 1 rod.; efeito 146 2 rod.; efeito 233 3 rod. | a própria magia |  |
| Desunião de Mordenkainen | dw#soldi | finsol04 | 8 | abjuração | 5 | 140 | não | não | dissipar; efeito 221 | arquivo do jogo |  |
| Desvio de Feitiço | spwi701 | 25spell, 50limha e mais 237 | 7 | abjuração | 7 | 1 | não | não | efeito 233 60 rod.; efeito 200 60 rod. | a própria magia |  |
| Desvio de Feitiço (lançado anteriormente) | dwsw701 | alhel, amarch01 e mais 83 | 7 | abjuração | 7 | 1 | não | não | efeito 233 60 rod.; efeito 200 60 rod. | arquivo do jogo |  |
| Desvio de Feitiço Menor | spin920 | bazdra02, behspe01 e mais 2 | 5 | abjuração | 1 | 1 | não | sim | efeito 233 15 rod.; efeito 200 15 rod. | igual a spwi522 |  |
| Desvio de Feitiço Menor | spwi522 | aerie10, aerie11 e mais 259 | 5 | abjuração | 4 | 1 | não | não | efeito 233 60 rod.; efeito 200 60 rod. | a própria magia |  |
| Desvio de Feitiço Menor (lançado anteriormente) | dwsw522 | amfaheed, ar18mage e mais 60 | 5 | abjuração | 5 | 1 | não | não | efeito 233 60 rod.; efeito 200 60 rod. | arquivo do jogo |  |
| Detectar Ilusões | spwi322 | amelm01, bpalueno e mais 15 | 3 | adivinhação | 3 | 40 | não | não | efeito 220; efeito 221 | a própria magia |  |
| Detectar Invisibilidade | ohdpotn1 | ohdwntrb | 1 | adivinhação | 0 | 1000 | não | não | efeito 146 | igual a spwi203 |  |
| Detectar Invisibilidade | spwi203 | 30orcwd, 41mystic e mais 356 | 2 | adivinhação | 2 | 1 | não | não | efeito 146; efeito 326 | a própria magia |  |
| Detectar o Bem | ohbdetg | ohbgit01 | 1 | - | 1 | 1 | não | não | efeito 115 | arquivo do jogo |  |
| Detectar o Mal | spcl212 | 20kntvir, 20kris e mais 128 | 1 | adivinhação | 1 | 5 | não | sim | efeito 115; efeito 172; efeito 171 | igual a sppr104 |  |
| Detectar o Mal | spin120 | ajanti, ajanti4 e mais 41 | 1 | adivinhação | 1 | 5 | não | sim | efeito 115 | igual a sppr104 |  |
| Detectar o Mal | sppr104 | aerbod01, aerie e mais 171 | 1 | adivinhação | 2 | 5 | não | sim | efeito 115; efeito 326 | a própria magia |  |
| Detectar o Mal | spwi202 | amelm01, bdikros e mais 6 | 2 | adivinhação | 2 | 5 | não | sim | efeito 115; efeito 326 | a própria magia |  |
| Deterioração Dolorosa | sppr610 | 20dereth, 20malarh e mais 56 | 6 | transmutação | 1 | 20 | Morte -2 | sim | lentidão 2 rod.; veneno 8.33333 rod. | a própria magia |  |
| Detonar | spin912 | damind1, damind2 e mais 18 | 1 | - | 0 | 40 | não | não | efeito 172; efeito 171 2 rod.; dano 5d6 | arquivo do jogo |  |
| Detonação Psíquica | dw#detun | damind1, damind2 e mais 16 | 1 | - | 3 | 40 | não | não | matar; efeito 146 | arquivo do jogo |  |
| Devorador de Almas | iwwi619 | 61izbela, 61prisi1 e mais 3 | 6 | necromancia | 5 | 100 | não | sim | dano 3d8; efeito 326 | igual a spwi628 |  |
| Devorar o Cérebro | spin780 | ohbmnd01, suavatar | 1 | adivinhação | 1 | 100 | não | não | matar | arquivo do jogo |  |
| Diminuir Resistência | spwi514 | 53malavo, 53myrvek e mais 70 | 5 | abjuração | 5 | 40 | não | não | resistência à magia 20 rod. | a própria magia |  |
| Diminuir Resistência ao Fogo | spin682 | dragred, dragyell e mais 3 | 1 | - | 1 | 50 | Feitiço -3 | não | efeito 30 6 rod. | arquivo do jogo |  |
| Diminuir Resistência Elétrica | spin532 | dragblue, dragpurp | 1 | - | 1 | 50 | Feitiço -3 | não | efeito 29 6 rod. | arquivo do jogo |  |
| Diminuir Velocidade | spin164 | gorgua01, gorgua03 | 1 | transmutação | 3 | 25 | Feitiço -4 | sim | lentidão 10 rod.; armadura 10 rod.; acerto 10 rod.; efeito 172; efeito 171 | igual a spwi312 |  |
| Diminuir Velocidade | spin983 | bazgau01, bdgauth e mais 31 | 1 | transmutação | 0 | 25 | Feitiço -4 | sim | efeito 172; efeito 171 1.33333 rod.; lentidão 7.5 rod.; armadura 7.5 rod.; acerto 7.5 rod. | igual a spwi312 |  ABERTO: DURACAO QUEBRADA: lentidão 45 s |
| Diminuir Velocidade | spwi312 | 41mystic, 41zack e mais 486 | 3 | transmutação | 3 | 25 | Feitiço -4 | sim | lentidão 10 rod.; armadura 10 rod.; acerto 10 rod. | a própria magia |  |
| Disjunção Psiônica | spin182 | udmaster | 1 | abjuração | 0 | 40 | não | não | efeito 326; efeito 172; efeito 171 20 rod.; efeito 146; dissipar; efeito 177; ... | arquivo do jogo |  |
| Disjunção Psiônica | uvd038 | udmaster | 1 | abjuração | 0 | 100 | não | não | efeito 146; dissipar; efeito 177; efeito 123 | arquivo do jogo |  |
| Disparo Anunciado | spcl121 | alufie02, bdabis1d e mais 511 | 1 | - | 0 | 1 | não | não | efeito 249 1.66667 rod. | arquivo do jogo |  |
| Disparo da Águia: Bala de Funda | eyeeglm5 | eyeegl01 | 1 | evocação | 1 | 100 | não | não | dano 1d8+3 | arquivo do jogo |  |
| Disparo da Águia: Dardo | eyeeglm6 | eyeegl01 | 1 | evocação | 1 | 100 | não | não | dano 1d8+3 | arquivo do jogo |  |
| Disparo da Águia: Flecha | eyeeglm1 | eyeegl01 | 1 | evocação | 1 | 100 | não | não | dano 1d8+3 | arquivo do jogo |  |
| Disparo da Águia: Flecha Elétrica | eyeeglm7 | eyeegl01 | 1 | evocação | 1 | 100 | não | não | dano 1d8; dano 1d8+3 | arquivo do jogo |  |
| Disparo da Águia: Flecha Flamejante | eyeeglm3 | eyeegl01 | 1 | evocação | 1 | 100 | Feitiço | não | dano 1d8; dano 1d6 | arquivo do jogo |  |
| Disparo da Águia: Virote | eyeeglm2 | eyeegl01 | 1 | evocação | 1 | 100 | não | não | dano 1d8+3 | arquivo do jogo |  |
| Disparo da Águia: Virote Elétrico | eyeeglm4 | eyeegl01 | 1 | evocação | 1 | 100 | não | não | dano 1d8; dano+3 | arquivo do jogo |  |
| Dispensar Criatura | spin846 | sahbeh02 | 1 | - | 0 | 100 | não | não | efeito 168 0.166667 rod. | igual a spwi966 |  |
| Dispensar Criatura | spwi966 | bdnuber, bdnuber1 e mais 1 | 1 | - | 2 | 30 | não | não | efeito 168 0.333333 rod. | a própria magia |  |
| Dispensar Criatura | spwi984 | doomsa, spbear1 e mais 51 | 1 | - | 0 | 100 | não | não | efeito 168 0.333333 rod. | a própria magia |  |
| Dispensar Criatura | spwi985 | avaricem, battho e mais 17 | 1 | - | 0 | 100 | não | não | efeito 168 0.333333 rod. | a própria magia |  |
| Dissipar e Curar | bpdispel | renfeld | 1 | - | 0 | 40 | não | não | dissipar; efeito 177; efeito 146; efeito 26; moral; efeito 221 | arquivo do jogo |  |
| Dissipar Invisibilidade | ohdxdis | ohdxach2 | 3 | abjuração | 8 | 1 | não | não | efeito 146 | igual a sppr309 |  |
| Dissipar Invisibilidade | sppr309 | 41bishop, 53dropr e mais 508 | 3 | abjuração | 8 | 1 | não | não | efeito 146 | a própria magia |  |
| Dissipar Magia | effdm1 | 51barud, 52barud e mais 8 | 3 | abjuração | 3 | 100 | Feitiço | sim | dissipar; efeito 123 | igual a sppr303 |  |
| Dissipar Magia | effdm2 | 53golimh, 60jeszra | 3 | abjuração | 3 | 100 | Feitiço | sim | dissipar; efeito 123 | igual a sppr303 |  |
| Dissipar Magia | iwin199 | 53golimh | 1 | abjuração | 1 | 100 | não | não | efeito 326 | igual a sppr303 |  |
| Dissipar Magia | spcl231 | bdasha03, bdbfor13 e mais 17 | 1 | abjuração | 1 | 40 | não | não | efeito 326; efeito 146; dissipar; efeito 177 | igual a sppr303 |  |
| Dissipar Magia | spin112 | amelm01, fciwdelm e mais 4 | 1 | abjuração | 4 | 30 | não | não | efeito 146; efeito 177; dissipar | igual a sppr303 |  |
| Dissipar Magia | spin866 | udphae01 | 3 | abjuração | 3 | 40 | Feitiço | não | efeito 146; dissipar; efeito 177 | igual a sppr303 |  |
| Dissipar Magia | sppr303 | 12nolan, 20emma e mais 281 | 3 | abjuração | 6 | 40 | não | não | efeito 326; efeito 146; efeito 177; dissipar; efeito 123 | a própria magia |  |
| Dissipar Magia | spwi326 | 11elytha, 50limha e mais 51 | 3 | abjuração | 3 | 40 | não | não | efeito 326; efeito 146; dissipar; efeito 177; efeito 123 | a própria magia |  |
| Dissipar Magia | uvd032 | bdasha03, bdbfor13 e mais 17 | 1 | abjuração | 0 | 100 | não | não | efeito 146; dissipar; efeito 177 | igual a sppr303 |  |
| Dissipar Magia | uvd045 | 12nolan, 20emma e mais 281 | 3 | abjuração | 0 | 100 | não | não | efeito 146; efeito 177; dissipar; efeito 123 | igual a sppr303 |  |
| Dissipar Magia | uvd056 | 11elytha, 50limha e mais 51 | 3 | abjuração | 0 | 100 | não | não | efeito 146; dissipar; efeito 177; efeito 123 | igual a sppr303 |  |
| Dissipar por Completo | bddispel | bdcoldh, bdzhadro | 3 | abjuração | 5 | 40 | não | não | efeito 146; dissipar; efeito 177 | arquivo do jogo |  |
| Doença Profana | spin149 | demgla01, demglab e mais 21 | 1 | necromancia | 3 | 25 | Feitiço | sim | efeito 325 4 rod.; acerto 4 rod.; dano 19d4; efeito 172; efeito 171 | igual a sppr314 |  |
| Doença Profana | sppr314 | 00sglb, 30gobsh1 e mais 276 | 3 | necromancia | 3 | 25 | Feitiço | sim | efeito 325 4 rod.; acerto 4 rod.; dano 19d4 | a própria magia |  |
| Dominar em Massa | iwin220 | 53elderb | 1 | encantamento | 9 | 100 | Feitiço | sim | efeito 241 15 rod. | arquivo do jogo |  |
| Dominação | demochm | demogor2, ohb5bhal | 5 | encantamento | 5 | 40 | não | não | encantar 400 rod. | igual a spwi506 | 10 |
| Dominação | spin140 | dembal01, dembal02 e mais 18 | 1 | encantamento | 5 | 40 | Feitiço -2 | sim | encantar 8 rod.; efeito 172; efeito 171 | igual a spwi506 |  |
| Dominação | spin883 | bdtsolak, bodhi2 e mais 91 | 1 | encantamento | 0 | 40 | Feitiço -2 | sim | efeito 172; efeito 171 1 rod.; encantar 8 rod. | igual a spwi506 |  |
| Dominação | spin910 | bdneothe, jangit02 e mais 1 | 1 | - | 0 | 35 | Feitiço | não | encantar 20 rod. | igual a spwi506 | 11 ABERTO: FORTE: encantar dura 120 s, a magia de 48 a 48 s |
| Dominação | spin985 | beheld01, behhiv01 e mais 21 | 1 | encantamento | 0 | 40 | Feitiço -2 | sim | efeito 172; efeito 171 1.33333 rod.; encantar 7.5 rod. | igual a spwi506 |  ABERTO: DURACAO QUEBRADA: encantar 45 s |
| Dominação | spwi506 | 20emma, 25spell e mais 298 | 5 | encantamento | 5 | 40 | Feitiço -2 | sim | encantar 8 rod. | a própria magia |  |
| Dominação Mental | sppr405 | aasim, aerie e mais 189 | 4 | encantamento | 4 | 40 | Feitiço -2 | sim | encantar 8 rod. | a própria magia |  |
| Dominação Mental | uvfada2 | hgnymph, nymphsu e mais 3 | 4 | encantamento | 4 | 40 | Feitiço -2 | sim | encantar 8 rod. | igual a sppr405 |  |
| Dominação Psiônica | spin975 | bddarskh, damind1 e mais 22 | 1 | - | 0 | 50 | Feitiço -2 | não | efeito 172; efeito 171 2 rod.; encantar 7.5 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: encantar 45 s |
| Dormir | spwi116 | 11phaen, 12phaen e mais 320 | 1 | encantamento | 1 | 90 | Morte -3 | sim | efeito 326; sono 100 rod. | a própria magia |  |
| Dormir | uvd053 | 11phaen, 12phaen e mais 320 | 1 | encantamento | 0 | 100 | Morte -3 | sim | sono 100 rod. | igual a spwi116 |  |
| Drenagem de Nível | spin666 | sahzom01 | 1 | - | 1 | 30 | Morte | não | drenar nível | arquivo do jogo |  |
| Drenagem de Nível | spin878 | sendark | 6 | geral | 1 | 40 | Sopro | não | cegueira 1 rod.; drenar nível | arquivo do jogo |  |
| Drenagem de Vida | ohbldrai | ohbdrag1, ohbdrag2 e mais 1 | 1 | - | 1 | 30 | não | não | dano 1d16 | arquivo do jogo |  |
| Drenagem de Vida | spin545 | gorgit, gorgith2 | 1 | necromancia | 0 | 10 | não | não | efeito 146 | arquivo do jogo |  |
| Drenagem Menor de Larloch | spin104 | amelm01, bdccarc1 e mais 21 | 1 | necromancia | 1 | 90 | não | sim | efeito 146 | igual a spwi119 |  |
| Drenagem Menor de Larloch | spwi119 | 12caball, 41necrom e mais 282 | 1 | necromancia | 1 | 90 | não | sim | efeito 146 | a própria magia |  |
| Drenar Vida | bdshsdl1 | bdshsoul | 1 | necromancia | 1 | 30 | não | sim | efeito 146 | arquivo do jogo |  |
| Dreno de Energia | spwi914 | amelm01, bpalueno e mais 10 | 9 | necromancia | 3 | 1 | não | não | drenar nível | a própria magia |  |
| Dreno de Energia | spwi928 | kirinh | 0 | necromancia | 1 | 1 | Feitiço -4 | sim | efeito 10 50 rod.; efeito 15 50 rod.; salvamento 50 rod.; efeito 34 50 rod.; efeito 35 50 rod.; efeito 36 50 rod.; ... | a própria magia |  |
| Dreno Psíquico | spin802 | ohdddolr, ohddixth | 1 | adivinhação | 1 | 100 | não | não | sono 1.5 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: sono 9 s |
| Dweomer Descuidado de Nahal | dw#nahal | kruin | 1 | evocação | 5 | 20 | não | não | efeito 280 | igual a spwi124 |  |
| Dweomer Descuidado de Nahal | spwi124 | b, bdadoy e mais 18 | 1 | evocação | 5 | 20 | não | não | efeito 214; efeito 280 | a própria magia |  |
| Emaranhado de Teias | spin143 | spidgi, spidgi01 e mais 9 | 1 | - | 0 | 40 | Sopro | não | efeito 172; efeito 171 2 rod.; teia 2 rod. | arquivo do jogo |  |
| Emaranhado de Teias | spin683 | spidfgsu | 3 | - | 2 | 40 | Feitiço -2 | sim | teia 2 rod. | arquivo do jogo |  |
| Emaranhar | sppr105 | 20dereth, 20malarp e mais 177 | 1 | transmutação | 4 | 120 | Feitiço +3 | sim | efeito 126 1.5 rod.; armadura 1.5 rod.; efeito 154 1.5 rod. | a própria magia |  |
| Embaçar | spdm102 | ohbdmnk1, ohbdmnk2 e mais 43 | 2 | ilusão | 2 | 1 | não | sim | armadura 44 rod.; salvamento 44 rod.; efeito 34 44 rod.; efeito 35 44 rod.; efeito 36 44 rod.; efeito 37 44 rod. | igual a spwi201 |  |
| Embaçar | spin166 | gorgua02 | 1 | ilusão | 2 | 1 | não | sim | armadura 44 rod.; salvamento 44 rod.; efeito 34 44 rod.; efeito 35 44 rod.; efeito 36 44 rod.; efeito 37 44 rod.; ... | igual a spwi201 |  |
| Embaçar | spin183 | dagith2, gith01 e mais 7 | 1 | ilusão | 0 | 1 | não | não | efeito 172; efeito 171 3 rod.; armadura 44 rod.; salvamento 44 rod.; efeito 34 44 rod.; efeito 35 44 rod.; ... | igual a spwi201 |  |
| Embaçar | spin943 | bpmpar01, mepair01 | 2 | ilusão | 1 | 1 | não | sim | armadura 17.5 rod.; salvamento 17.5 rod.; efeito 34 17.5 rod.; efeito 35 17.5 rod.; efeito 36 17.5 rod.; efeito 37 17.5 rod. | igual a spwi201 |  |
| Embaçar | spwi201 | 11elytha, 11oswald e mais 456 | 2 | ilusão | 2 | 1 | não | sim | armadura 44 rod.; salvamento 44 rod.; efeito 34 44 rod.; efeito 35 44 rod.; efeito 36 44 rod.; efeito 37 44 rod. | a própria magia |  |
| Emoção | spwi411 | 00sgfyr, 00sglb e mais 321 | 4 | encantamento | 4 | 50 | Feitiço | sim | efeito 106 22 rod.; efeito 146; moral; imunidade 22 rod. | a própria magia |  |
| Emoção: Coragem | spwi426 | aerie10, aerie11 e mais 11 | 4 | encantamento | 4 | 50 | não | sim | acerto 50 rod.; dano a mais 50 rod.; efeito 18 50 rod.; moral 50 rod.; efeito 161 | a própria magia |  |
| Emoção: Esperança | iwwi421 | 60ytsorc, 61izbel2 e mais 9 | 4 | encantamento | 4 | 50 | não | sim | efeito 325 5 rod.; moral; acerto 5 rod.; dano a mais 5 rod.; efeito 90 5 rod.; efeito 92 5 rod.; ... | igual a spwi427 |  ABERTO: FRACO: acerto dura 30 s, a magia de 300 a 300 s; FRACO: dano a mais dura 30 s, a magia de 300 a 300 s; FRACO: 325 dura 30 s, a magia de 300 a 300 s |
| Emoção: Medo | spwi428 | bazeye01, bdcarlin e mais 20 | 4 | encantamento | 4 | 50 | Feitiço | sim | medo 5 rod. | a própria magia |  |
| Encantamento Terrível | spwi316 | 11phaen, 12phaen e mais 290 | 3 | encantamento | 3 | 35 | Feitiço | sim | encantar 5 rod. | a própria magia |  |
| Encantamento Terrível | spwi943 | islsir | 3 | encantamento | 1 | 35 | Feitiço | sim | encantar 20 rod. | a própria magia |  |
| Encantamento Terrível | uvfada1 | dryadha, hamasu e mais 4 | 3 | encantamento | 3 | 35 | Feitiço | sim | encantar 5 rod. | igual a sppr982 |  |
| Encantar Animal | spcl311 | bdhamadc, bdhamadr e mais 13 | 1 | encantamento | 1 | 1 | Feitiço | sim | encantar 20 rod. | arquivo do jogo |  |
| Encantar Animal | spin108 | alyth, amelm01 e mais 5 | 1 | encantamento | 1 | 1 | Feitiço | sim | encantar 20 rod. | arquivo do jogo |  |
| Encantar Pessoa | bdhamadc | bdhamadc, bdhamadr | 1 | encantamento | 1 | 60 | Feitiço -3 | sim | encantar 5 rod. | igual a spwi104 |  |
| Encantar Pessoa | bgwi930 | kirinh | 0 | encantamento | 1 | 50 | Feitiço -4 | sim | encantar 20 rod. | igual a spwi104 |  ABERTO: FORTE: encantar dura 120 s, a magia de 30 a 30 s |
| Encantar Pessoa | spin119 | amelm01, fciwdelm e mais 6 | 1 | encantamento | 1 | 1 | Feitiço +2 | sim | encantar 16.6667 rod. | igual a spwi104 |  ABERTO: FORTE: encantar dura 100 s, a magia de 30 a 30 s; DURACAO QUEBRADA: encantar 100 s |
| Encantar Pessoa | spin558 | bderinye, bdillaru e mais 3 | 1 | encantamento | 1 | 50 | Feitiço -5 | sim | encantar 20 rod.; efeito 172; efeito 171 | igual a spwi104 |  ABERTO: FORTE: encantar dura 120 s, a magia de 30 a 30 s |
| Encantar Pessoa | spin980 | bazgau01, bdgauth e mais 28 | 1 | encantamento | 0 | 60 | Feitiço +3 | sim | efeito 172; efeito 171 1.33333 rod.; encantar 16.6667 rod. | igual a spwi104 |  ABERTO: FORTE: encantar dura 100 s, a magia de 30 a 30 s; DURACAO QUEBRADA: encantar 100 s |
| Encantar Pessoa | spwi104 | 00sabisw, 00sglb e mais 450 | 1 | encantamento | 1 | 60 | Feitiço +3 | sim | encantar 5 rod. | a própria magia |  |
| Encantar Pessoa | spwi929 | bderinye, bdillaru e mais 9 | 0 | encantamento | 1 | 50 | Feitiço | sim | encantar 20 rod. | a própria magia |  |
| Encantar Pessoa | spwi930 | demsuc01, goralu01 e mais 5 | 0 | encantamento | 1 | 50 | Feitiço -8 | sim | encantar 20 rod.; efeito 37 1.66667 rod. | a própria magia |  |
| Encantar Pessoa | uvfada3 | hgnymph | 0 | encantamento | 3 | 40 | Feitiço -2 | sim | encantar 10 rod.; efeito 37 1.66667 rod.; resistência à magia 1.66667 rod. | igual a spwi104 |  ABERTO: SEM TEXTO |
| Encantar Pessoa ou Mamífero | sppr204 | 20dereth, 20malarh e mais 184 | 2 | encantamento | 5 | 25 | Feitiço +3 | sim | encantar 10 rod. | a própria magia |  |
| Encanto em Massa | spin165 | gorgua01, gorgua03 | 1 | encantamento | 3 | 35 | Feitiço | sim | encantar 5 rod.; efeito 172; efeito 171 | arquivo do jogo |  |
| Encontrar Demônio Serviçal | spwi123 | amelm01, bdangath e mais 6 | 1 | invocação | 9 | 20 | não | não | efeito 177 | a própria magia |  |
| Enervação | spin178 | behdir01, firmon03 | 1 | transmutação | 0 | 40 | Morte | sim | efeito 172; efeito 171 1.33333 rod.; matar | arquivo do jogo |  |
| Enfurecer | spcl321 | alufie01, amcapt01 e mais 716 | 1 | - | 0 | 1 | não | não | efeito 146 10 rod.; imunidade 10 rod.; efeito 282 10 rod.; efeito 106 10 rod.; efeito 146; moral 10 rod.; ... | arquivo do jogo |  |
| Enganar | spwi607 | 25spell, amelm01 e mais 149 | 6 | ilusão | 1 | 1 | não | sim | efeito 233 20 rod.; efeito 236 20 rod.; invisível 20 rod.; efeito 326 20 rod.; efeito 326 | a própria magia |  |
| Envenenar Arma | iwin231 | 60vifan1, 63isarn e mais 1 | 1 | transmutação | 0 | 1 | não | não | efeito 248 | arquivo do jogo |  |
| Envenenar Arma | spcl423 | bdabibla, bdabigre e mais 250 | 1 | - | 0 | 1 | não | não | efeito 248 5 rod.; efeito 249 5 rod.; efeito 282 5 rod. | arquivo do jogo |  |
| Envolver | ohbenvlp | ohbewwei | 1 | - | 0 | 60 | não | não | efeito 177 0.166667 rod.; paralisar 2 rod. | arquivo do jogo |  |
| Erguer-se como Aparição | bdcarlin | bdcarlin | 1 | - | 1 | 1 | não | não | substituir | arquivo do jogo |  |
| Erguer-se como Esqueleto | dw#angsk | galdor | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Erguer-se como Esqueleto | dw#diask | dw#diarm | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Erguer-se como Esqueleto | dw#semsk | semaj | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Erguer-se como Esqueleto | dw#tazsk | tazok2 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Errar Magia | sppr310 | 20emma, 41zack e mais 210 | 3 | evocação | 2 | 50 | não | não | só desenho e som | a própria magia |  |
| Escrever Pergaminhos | spcl919 | ohbbclt4, ohbbslay | 1 | transmutação | 0 | 1 | não | não | efeito 122 | arquivo do jogo |  |
| Escudo | spwi114 | 00jabir, 00nur e mais 733 | 1 | evocação | 1 | 1 | não | sim | armadura 50 rod.; efeito 282 50 rod. | a própria magia |  |
| Escudo Antimagia | spwi630 | firmag01 | 6 | abjuração | 1 | 1 | não | não | efeito 177; dissipar; efeito 123; calar feitiços 200 rod.; efeito 102 200 rod. | a própria magia |  |
| Escudo das Tempestades | spcl721 | bparty5_, bpbpre01 e mais 5 | 3 | abjuração | 3 | 1 | não | sim | efeito 83 20 rod.; efeito 156 20 rod.; efeito 28 20 rod.; efeito 29 20 rod.; efeito 30 20 rod.; efeito 84 20 rod.; ... | arquivo do jogo |  |
| Escudo de Feitiço | iwpr219 | 41cathin, 41rshamf e mais 18 | 2 | abjuração | 2 | 100 | não | sim | efeito 37 5 rod.; efeito 35 5 rod.; efeito 34 5 rod. | igual a spwi519 | 16 |
| Escudo de Feitiço | spwi519 | 11elytha, 50limha e mais 138 | 5 | abjuração | 8 | 1 | não | não | efeito 226 60 rod. | a própria magia |  |
| Escudo de Fogo (Azul) | spcryod | elemcryo, elemhydr e mais 1 | 4 | evocação | 3 | 6 | não | não | dano 1d12+8 | igual a spwi403 |  |
| Escudo de Fogo (Azul) | spwi403 | 41ondabo, 41sdji e mais 225 | 4 | evocação | 4 | 1 | não | sim | efeito 28 23 rod.; efeito 272 23 rod.; efeito 85 23 rod.; efeito 233 23 rod.; efeito 177 23 rod. | a própria magia |  |
| Escudo de Fogo (Azul) | uvmenc33 | baelot7, baeloth | 4 | evocação | 4 | 1 | não | sim | efeito 28 13 rod.; efeito 85 13 rod.; efeito 232 13 rod. | igual a spwi403 |  |
| Escudo de Fogo (Azul) (lançado anteriormente) | dwsw403 | dadrow16, gaal01 e mais 14 | 4 | evocação | 4 | 1 | não | sim | efeito 28 23 rod.; efeito 272 23 rod.; efeito 85 23 rod.; efeito 233 23 rod.; efeito 177 23 rod. | arquivo do jogo |  |
| Escudo de Fogo do Balor | spin644 | balor01, telbal2 | 4 | evocação | 4 | 40 | não | não | efeito 232 | arquivo do jogo |  |
| Escudo de Fogo (Vermelho) | spwi418 | 00jabir, 00nur e mais 270 | 4 | evocação | 4 | 40 | não | sim | efeito 30 23 rod.; efeito 272 23 rod.; efeito 84 23 rod.; efeito 233 23 rod.; efeito 177 23 rod. | a própria magia |  |
| Escudo de Fogo (Vermelho) (lançado anteriormente) | dwsw418 | arntra02, bently e mais 30 | 4 | evocação | 4 | 40 | não | sim | efeito 30 23 rod.; efeito 272 23 rod.; efeito 84 23 rod.; efeito 233 23 rod.; efeito 177 23 rod. | arquivo do jogo |  |
| Escudo de Lathander | iwpr514 | 61yaprie, 61yasumm | 5 | invocação | 8 | 1 | não | sim | efeito 27 2 rod.; efeito 28 2 rod.; efeito 29 2 rod.; efeito 30 2 rod.; efeito 31 2 rod.; efeito 88 2 rod.; ... | igual a sppr520 | 16 |
| Escudo de Lathander | sppr520 | aerie, aerie10 e mais 8 | 5 | invocação | 8 | 1 | não | sim | imunidade 2 rod. | a própria magia |  |
| Escudo do Caos | spwi222 | b, bpalueno e mais 24 | 2 | abjuração | 2 | 0 | não | não | efeito 281 45 rod. | a própria magia |  |
| Escudo do Caos Melhorado | spwi723 | b, bpalueno e mais 25 | 7 | abjuração | 7 | 0 | não | não | efeito 281 100 rod. | a própria magia |  |
| Escudo do Caos Melhorado (lançado anteriormente) | dwsw723 | kruin | 7 | abjuração | 7 | 0 | não | não | efeito 281 100 rod. | arquivo do jogo |  |
| Escudo dos Arcontes | sppr701 | 67toral, amelm01 e mais 96 | 7 | abjuração | 1 | 1 | não | não | efeito 233 60 rod. | a própria magia |  |
| Escudo dos Arcontes (lançado anteriormente) | dwsp701 | ammajira, chgood09 e mais 25 | 7 | abjuração | 9 | 1 | não | não | efeito 233 60 rod. | arquivo do jogo |  |
| Escudo Entrópico | sppr615 | ammajira, anomen10 e mais 108 | 6 | abjuração | 9 | 30 | não | sim | armadura 20 rod.; efeito 27 20 rod.; efeito 28 20 rod.; efeito 29 20 rod.; efeito 30 20 rod.; efeito 325 20 rod.; ... | a própria magia |  |
| Escudo Entrópico (lançado anteriormente) | dwsp615 | ammajira, ar18prie e mais 93 | 6 | abjuração | 9 | 30 | não | sim | armadura 20 rod.; efeito 27 20 rod.; efeito 28 20 rod.; efeito 29 20 rod.; efeito 30 20 rod.; efeito 325 20 rod.; ... | arquivo do jogo |  |
| Escudo (lançado anteriormente) | dwsw114 | alhel, amarch01 e mais 393 | 1 | evocação | 1 | 1 | não | sim | armadura 50 rod.; efeito 282 50 rod. | arquivo do jogo |  |
| Escuridão Abissal | ibodhi2 | c6bodhi, chevil08 | 0 | ilusão | 0 | 160 | Feitiço -4 | sim | cegueira 100 rod. | arquivo do jogo |  |
| Escuridão, Raio de 4,5 metros | spwi228 | baelot7, baeloth e mais 17 | 2 | transmutação | 2 | 30 | não | sim | cegueira 1 rod. | a própria magia |  |
| Escuridão, Raio de 4,5 metros | uvdesc | baelot7, baeloth e mais 10 | 1 | transmutação | 2 | 30 | não | sim | cegueira 1 rod. | igual a spwi228 |  |
| Escuridão, Raio de 5 m | ohrdark | ohrshad1, ohrshad2 e mais 2 | 1 | invocação | 2 | 30 | não | sim | cegueira 20 rod. | arquivo do jogo |  |
| Esfera Congelante de Otiluke | idwi612 | dlsgem, ilair e mais 1 | 6 | evocação | 6 | 40 | Feitiço | não | dano 2d6+3 | igual a spwi626 |  ABERTO: SEM RM: dano |
| Esfera Congelante de Otiluke | iwwi612 | 61izbela, 63mourn | 6 | evocação | 6 | 40 | Feitiço | não | dano 20d6+3 | igual a spwi626 |  ABERTO: SEM RM: dano |
| Esfera Congelante de Otiluke | spwi626 | amlich01, arnfgt06 e mais 46 | 6 | evocação | 6 | 30 | Feitiço | sim | dano 20d4+40 | a própria magia |  |
| Esfera Cromática | spdr101 | aasim, acolyte1 e mais 290 | 1 | evocação | 1 | 90 | Feitiço +6 | sim | dano 2d8; matar | igual a spwi118 | 29 |
| Esfera Cromática | spwi118 | 11oswald, 12caball e mais 583 | 1 | evocação | 1 | 90 | Feitiço +6 | sim | dano 2d8; matar | a própria magia |  |
| Esfera de Caos | spwi711 | 61izbel2, aerie12 e mais 55 | 7 | transmutação | 7 | 40 | Feitiço | sim | confusão 1.5 rod.; dano 3d6+6; paralisar 1.5 rod.; desintegrar; curar+20; sono 1.5 rod.; ... | a própria magia |  |
| Esfera Resistente de Otiluke | spwi413 | 61izbel2, 61izbela e mais 20 | 4 | transmutação | 4 | 40 | Feitiço | sim | efeito 326; efeito 146 | a própria magia |  |
| Esfera Resistente de Otiluke | uvmenc31 | baelot7, baeloth | 4 | transmutação | 4 | 40 | Feitiço | sim | efeito 326; efeito 146 | igual a spwi413 |  |
| Esfera Solar Cáustica | sppr614 | 53dridpr, 53driprh e mais 45 | 6 | evocação | 6 | 1 | não | não | efeito 326; efeito 111 2.5 rod. | a própria magia |  |
| Esfera Vitriólica | iwwi424 | 50limha2, 53imphra e mais 15 | 4 | invocação | 4 | 100 | não | sim | dano 12d4; efeito 146; efeito 146 1 rod. | igual a spwi431 |  |
| Esfera Vitriólica | spwi431 | arnwar06, bdzaviak e mais 75 | 4 | invocação | 4 | 100 | não | sim | efeito 326; dano 12d4; dano 10d4 1 rod.; dano 8d4 2 rod.; dano 6d4 3 rod.; dano 4d4 4 rod.; ... | a própria magia |  |
| Espada Certeira | spcl731 | bdcrucm7 | 4 | evocação | 3 | 1 | não | sim | efeito 326; efeito 111 20 rod. | arquivo do jogo |  |
| Espada de Mordenkainen | spwi716 | 60ytsorc, 61izbela e mais 60 | 7 | evocação | 7 | 1 | não | não | efeito 177 20 rod. | a própria magia |  |
| Espada de Selûne | spwi952 | dradee, dradee2 | 5 | invocação | 2 | 1 | não | sim | efeito 326; efeito 111 25 rod. | a própria magia |  |
| Espelho de Oposição | dw#nyopp | hgnya01 | 8 | ilusão | 9 | 25 | não | não | efeito 236 | arquivo do jogo |  |
| Espelho Físico | sppr525 | aerie, aerie10 e mais 70 | 5 | transmutação | 6 | 1 | não | sim | efeito 233 9 rod.; efeito 197 9 rod. | a própria magia |  |
| Espelho Físico | sppr613 | 62saralo, 67toral e mais 104 | 6 | transmutação | 6 | 1 | não | sim | efeito 197 9 rod.; efeito 233 9 rod. | a própria magia |  |
| Espelho Físico (lançado anteriormente) | dwsp525 | amaran, ammajira e mais 46 | 5 | transmutação | 5 | 1 | não | sim | efeito 233 9 rod.; efeito 197 9 rod. | arquivo do jogo |  |
| Esporos Alucinógenos | bdmycsp1 | bddyingm, bdmyc01 e mais 5 | 1 | - | 1 | 30 | Morte | sim | confusão 6 rod. | arquivo do jogo |  |
| Esporos de Micônida | idin990 | cymycon, myc8013 e mais 5 | 1 | geral | 0 | 100 | Morte | sim | atordoar 4 rod.; medo 5 rod.; fúria 5 rod. | arquivo do jogo |  |
| Esporos de Micônida | iwin990 | 53rndmyc | 1 | geral | 0 | 100 | Morte | sim | atordoar 6 rod.; medo 7.5 rod.; fúria 7.5 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: medo 45 s |
| Esporos Tranquilizantes | bdmycsp2 | bddyingm, bdmyc01 e mais 4 | 1 | - | 1 | 30 | Morte | sim | enfraquecer a mente 6 rod. | arquivo do jogo |  |
| Espreitador | dwap738 | gdruid, hgnya01 | 7 | invocação | 9 | 100 | não | sim | efeito 331 400 rod. | igual a sppr738 |  |
| Espreitador | sppr738 | gdruid, hgnya01 | 7 | invocação | 9 | 100 | não | sim | efeito 331 400 rod. | a própria magia |  |
| Espreitador Invisível | spwi601 | 60ytsorc, 61izbela e mais 111 | 6 | invocação | 9 | 40 | não | não | efeito 177 450 rod. | a própria magia |  |
| Espírito Guardião | sppr150 | bdmkhi7, bdogre05 e mais 3 | 1 | abjuração | 1 | 1 | não | sim | efeito 346 60 rod.; efeito 219 60 rod. | a própria magia |  |
| Estandarte de Batalha | cdax2h5g | gromg04 | 2 | invocação | 0 | 1 | não | sim | acerto 2 rod.; dano a mais 2 rod. | arquivo do jogo |  |
| Estase Temporal | iwwi081 | 61izbela | 9 | transmutação | 10 | 320 | não | não | efeito 72 | arquivo do jogo |  |
| Etéreo | spwi927 | demsuc01, gorsuc01 e mais 2 | 1 | - | 1 | 1 | não | não | invisível 666.667 rod.; resistência à magia 5 rod.; regenerar 5 rod.; efeito 146; efeito 172; efeito 171 3 rod. | a própria magia |  |
| Evasão | spcl913 | chalcy02, gorsta07 e mais 30 | 1 | transmutação | 0 | 1 | não | não | armadura 3 rod.; salvamento 3 rod.; efeito 34 3 rod.; efeito 35 3 rod.; efeito 36 3 rod.; efeito 37 3 rod. | arquivo do jogo |  |
| Evasão Maior | spcl914 | chalcy02, gorsta07 e mais 28 | 1 | transmutação | 0 | 1 | não | não | armadura 5 rod.; salvamento 5 rod.; efeito 34 5 rod.; efeito 35 5 rod.; efeito 36 5 rod.; efeito 37 5 rod.; ... | arquivo do jogo |  |
| Evitar Morte | spcl917 | ohbbclt1, ohbbclt4 e mais 24 | 1 | transmutação | 0 | 1 | não | não | salvamento 5 rod.; efeito 18 5 rod.; imunidade 5 rod. | arquivo do jogo |  |
| Exaltação | iwpr316 | 41barsha, 41lysara e mais 13 | 3 | abjuração | 10 | 1 | não | sim | imunidade 11.6667 rod. | igual a sppr321 |  |
| Exaltação | ohtyr1 | ohdcru01, ohdcru02 e mais 8 | 1 | abjuração | 1 | 1 | não | sim | efeito 146; efeito 106 10 rod.; moral 10 rod.; imunidade 10 rod. | igual a sppr321 |  |
| Exaltação | sppr321 | aasim, acolyte1 e mais 98 | 3 | abjuração | 9 | 1 | não | sim | efeito 77; efeito 161; efeito 164; efeito 2; efeito 4; efeito 242; ... | a própria magia |  |
| Experimentar Elo | spin504 | bdneothe | 1 | encantamento | 0 | 60 | não | não | curar 2d8+2 | arquivo do jogo |  |
| Explosão do Balor | baldead | dembal01, dembal02 e mais 15 | 4 | evocação | 0 | 0 | Feitiço | não | dano+50 | arquivo do jogo |  |
| Explosão Final | spwi980 | gooddeat, kobswi01 e mais 3 | 1 | - | 0 | 100 | não | não | efeito 168 0.333333 rod.; dano 5d6+5 | a própria magia |  |
| Explosão Kamikaze | spin885 | kobkam01 | 6 | geral | 1 | 40 | Sopro | não | dano 6d10+12 | arquivo do jogo |  |
| Explosão Mental | spin775 | dagith2, gith01 e mais 20 | 1 | invocação | 0 | 100 | Feitiço | não | efeito 172; efeito 171 3 rod.; sono 4.16667 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: sono 25 s |
| Explosão Psiônica | spin834 | golbra01, udgolem | 9 | - | 0 | 20 | Feitiço | não | atordoar 10 rod.; dano 2d8 | arquivo do jogo |  |
| Explosão Psiônica | spin959 | gormind, mindul01 e mais 3 | 1 | - | 0 | 60 | Feitiço -4 | não | efeito 172; efeito 171 2 rod.; atordoar 20 rod. | arquivo do jogo |  |
| Explosão Psiônica | spin974 | bddarskh, damind1 e mais 20 | 1 | - | 0 | 20 | Feitiço | não | efeito 172; efeito 171 2 rod.; atordoar 10 rod. | arquivo do jogo |  |
| Expulsão | dw#adban | dragsilv, udsilver | 9 | abjuração | 1 | 30 | não | não | aprisionar 0.333333 rod. | arquivo do jogo |  |
| Falso Amanhecer | sppr609 | anomen10, anomen12 e mais 25 | 6 | evocação | 9 | 0 | não | não | dano 6d6; efeito 177 2 rod. | a própria magia |  |
| Fedor Nauseante | spin957 | gholor01 | 0 | - | 0 | 30 | não | sim | acerto 1 rod. | arquivo do jogo |  |
| Feitiço da Morte | spin174 | finsol04, gorgua01 e mais 1 | 1 | necromancia | 6 | 50 | não | sim | efeito 326; matar; efeito 177; efeito 172; efeito 171 5 rod. | igual a spwi605 |  |
| Feitiço da Morte | spwi605 | 25spell, 41necrom e mais 320 | 6 | necromancia | 6 | 50 | não | sim | efeito 326; matar; efeito 177 | a própria magia |  |
| Feitiço da Morte | uvd037 | finsol04, gorgua01 e mais 1 | 1 | necromancia | 0 | 100 | não | sim | matar; efeito 177 | igual a spwi605 |  |
| Feitiço da Morte | uvd059 | 25spell, 41necrom e mais 320 | 6 | necromancia | 0 | 100 | não | sim | matar; efeito 177 | igual a spwi605 |  |
| Fender | dw#wish1 | dw#wish1 | 5 | abjuração | 5 | 40 | não | não | efeito 221 | igual a spwi513 |  |
| Fender | spwi513 | 50limha, 53oswald e mais 543 | 5 | abjuração | 5 | 40 | não | não | efeito 221 | a própria magia |  |
| Fender | spwish38 | ohnwish | 5 | abjuração | 0 | 40 | não | não | efeito 221 | igual a spwi513 |  |
| Ferimento Amaldiçoado | dw#curse | arngol01, bpclay e mais 17 | 1 | - | 0 | 30 | não | não | efeito 283 | arquivo do jogo |  |
| Ferimento Amaldiçoado | ohbcwoun | ohbgol01 | 1 | - | 0 | 30 | não | não | efeito 283 | arquivo do jogo |  |
| Ferir | ohbpr608 | ohbcel01, ohbcel02 e mais 1 | 1 | necromancia | 1 | 1 | não | não | efeito 326; efeito 111; efeito 111 2.5 rod. | igual a sppr608 |  |
| Ferir | sppr608 | 60ytprie, 61thoras e mais 91 | 6 | necromancia | 9 | 1 | não | não | efeito 326; efeito 111 2 rod. | a própria magia |  |
| Ferir | sppr649 | anomen10, anomen12 e mais 13 | 6 | necromancia | 9 | 1 | Feitiço | sim | dano+1; dano+2; dano+3; dano+4 | a própria magia |  |
| Ferir | sppr699 | ammajira, arnwar10 e mais 51 | 6 | necromancia | 8 | 0 | não | não | dano+1 | a própria magia |  |
| Filhos da Noite | ohhsumm | ohhex10, ohhex11 e mais 5 | 1 | invocação | 5 | 15 | não | não | invocar 50 rod. | arquivo do jogo |  |
| Flauta Mágica | spcl921 | ohbvog04, ohbvog05 e mais 2 | 1 | transmutação | 0 | 1 | não | não | efeito 177 0.166667 rod. | arquivo do jogo |  |
| Flecha de Fogo | spwi303 | 00jabir, 00nur e mais 327 | 3 | invocação | 3 | 60 | Feitiço | sim | dano 4d6; dano 1d6 | a própria magia |  |
| Flecha Pesada | jwarrow | sarfaki2, sarfakie | 1 | - | 1 | 1 | não | não | dano 1d6+3 | arquivo do jogo |  |
| Flecha Ácida de Melf | spwi211 | 11elytha, 12nolan e mais 739 | 2 | invocação | 2 | 60 | não | sim | dano 2d4; dano 2d4 1 rod.; dano 2d4 2 rod.; dano 2d4 3 rod.; dano 2d4 4 rod.; dano 2d4 5 rod.; ... | a própria magia |  |
| Fogo das Fadas | sppr116 | 11elytha, 12nolan e mais 122 | 1 | transmutação | 4 | 30 | não | não | armadura 200 rod. | a própria magia |  |
| Fogo das Fadas | srffire | 53drwith, 53sorapp | 1 | transmutação | 4 | 30 | não | não | armadura 200 rod. | igual a sppr116 |  |
| Fogo de Mímico | spin567 | gormim03 | 1 | - | 9 | 5 | não | não | dano 3d12 | arquivo do jogo |  |
| Fogo Espiritual | sppr450 | bdmkhi7 | 4 | invocação | 4 | 40 | Feitiço | sim | dano 10d4; efeito 146; efeito 326 | a própria magia |  |
| Fogo Estelar | dw#imsta | elemimix | 0 | - | 1 | 30 | Feitiço -10 | não | efeito 177 0.333333 rod.; dano 1d8+12; sono 0.5 rod. | arquivo do jogo |  |
| Fogo Solar | spwi523 | 25spell, 53imphra e mais 198 | 5 | evocação | 3 | 0 | não | não | efeito 148 | a própria magia |  |
| Fogo Solar | uvmenc03 | bdisabel | 5 | evocação | 3 | 0 | não | não | efeito 148 | igual a spwi523 |  |
| Forma Cromática: Fraca ao Fogo | spin603 | gorchr | 1 | - | 1 | 50 | não | não | efeito 27; efeito 28; efeito 29; efeito 30; efeito 85; efeito 84 | arquivo do jogo |  |
| Forma Cromática: Fraca ao Frio | spin602 | gorchr | 1 | - | 1 | 50 | não | não | efeito 27; efeito 28; efeito 29; efeito 30; efeito 85; efeito 84 | arquivo do jogo |  |
| Forma Cromática: Fraca ao Ácido | spin605 | gorchr | 1 | - | 1 | 50 | não | não | efeito 27; efeito 28; efeito 29; efeito 30; efeito 85; efeito 84 | arquivo do jogo |  |
| Forma Cromática: Fraca à Eletricidade | spin604 | gorchr | 1 | - | 1 | 50 | não | não | efeito 27; efeito 28; efeito 29; efeito 30; efeito 85; efeito 84 | arquivo do jogo |  |
| Forma de Aparição | spwi315 | bdccmag2, bdsoral2 e mais 4 | 3 | ilusão | 1 | 1 | não | sim | calar feitiços 40 rod.; resistência à magia 40 rod.; efeito 120 40 rod. | a própria magia |  |
| Forma de Aranha | spin915 | spbene, spphil e mais 2 | 1 | - | 0 | 1 | não | não | substituir; invocar | arquivo do jogo |  |
| Forma de Demi-lich | spin806 | hlkang | 0 | - | 0 | 1 | não | não | substituir 0.666667 rod. | arquivo do jogo |  |
| Forma de Djinn | spin969 | gasform1 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Dragão Azul | jwsp02 | abazigal | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Efreet Nobre | cdnef2 | cdnefgas | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Efreeti | spin967 | batform1, gasform3 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Guarda Fênix | spwi983 | pheoarch, pheogurd e mais 1 | 1 | - | 0 | 100 | não | não | substituir | a própria magia |  |
| Forma de Homem-lobo | spwi949 | memnis, meym e mais 3 | 1 | - | 0 | 1 | não | não | substituir | a própria magia |  |
| Forma de Lobisomem | bdlon | bdlon | 1 | - | 0 | 1 | não | não | substituir | igual a spwi944 |  |
| Forma de Lobisomem | spwi944 | daese | 1 | - | 0 | 1 | não | não | substituir | a própria magia |  |
| Forma de Lobisomem | spwi948 | delain, durlyl e mais 26 | 1 | - | 0 | 1 | não | não | substituir | a própria magia |  |
| Forma de Lobo | ohwi925 | kaish2 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Lobo | spin876 | rngwlf01 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Loup-garou | spwi945 | mendas, mendas2 e mais 1 | 1 | - | 0 | 1 | não | não | substituir | a própria magia |  |
| Forma de Morcego | spin809 | c6bodhi | 0 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Morcego | spin963 | bodhi, bodtan e mais 80 | 1 | - | 0 | 1 | não | não | substituir 0.166667 rod. | arquivo do jogo |  |
| Forma de Névoa | spin803 | ppjoye | 0 | - | 0 | 1 | não | não | substituir 0.166667 rod. | arquivo do jogo |  |
| Forma de Névoa | spin814 | c6tanov | 0 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Névoa | spin815 | c6del | 0 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Névoa | spin816 | c6valen | 0 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Névoa | spin902 | bodvam02 | 1 | - | 0 | 1 | não | não | substituir 0.166667 rod. | arquivo do jogo |  |
| Forma de Névoa | spin903 | bodvam01 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Névoa | spin904 | lassal02 | 0 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Névoa | spin964 | bodtan, bodvam01 e mais 83 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Névoa | spvamp1 | bpambt1, bpambt2 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Forma de Sombra | spin879 | sendark, shadel | 0 | - | 0 | 100 | não | não | substituir | arquivo do jogo |  |
| Forma de Urso | spin869 | cefald01, cefald02 | 1 | - | 0 | 1 | não | sim | mudar de forma 1666.67 rod.; efeito 208 33.3333 rod.; efeito 82; efeito 326; efeito 111 | arquivo do jogo |  |
| Forma Etérea | bgwi927 | kirinh | 0 | - | 1 | 1 | não | não | invisível 666.667 rod. | arquivo do jogo |  |
| Forma Gasosa | bdgasfor | bdnazram | 1 | transmutação | 0 | 1 | não | não | efeito 53 3 rod.; regenerar 3 rod.; efeito 86 3 rod.; efeito 87 3 rod.; efeito 88 3 rod.; efeito 89 3 rod.; ... | arquivo do jogo |  |
| Forma Gasosa | dvgasfrm | bdefreet, bpal_ata e mais 9 | 1 | - | 0 | 1 | não | não | dissipar; efeito 111 3.33333 rod. | arquivo do jogo |  |
| Forma Gasosa | ohbegasf | ohbdorma | 1 | transmutação | 0 | 1 | não | não | efeito 53 3 rod.; regenerar 3 rod.; efeito 86 3 rod.; efeito 87 3 rod.; efeito 88 3 rod.; efeito 89 3 rod.; ... | arquivo do jogo |  |
| Forma Selvagem - Urso Polar | iwin107 | 20dereth, 20malarh | 1 | geral | 0 | 1 | não | não | mudar de forma 600000 rod.; curar+30; efeito 111 600000 rod. | arquivo do jogo |  |
| Força | iwwi214 | 20malarh, 20orcshm e mais 14 | 2 | transmutação | 9 | 20 | não | sim | Força 2000 rod.; efeito 97 2000 rod.; efeito 282 2000 rod. | igual a spwi214 |  |
| Força | spin826 | fwlilcor, mazzy11 e mais 4 | 1 | transmutação | 2 | 1 | não | sim | Força 30 rod.; efeito 97 30 rod.; acerto 30 rod. | igual a spwi214 | 25 |
| Força | spwi214 | 65worsh4, aerie10 e mais 57 | 2 | transmutação | 9 | 20 | não | sim | Força 2000 rod.; efeito 97 2000 rod.; efeito 282 2000 rod. | a própria magia |  |
| Força do Campeão | sppr507 | 61yaprie, 61yasumm e mais 59 | 5 | transmutação | 2 | 40 | não | sim | Força 60 rod.; efeito 97 60 rod.; efeito 282 60 rod.; acerto 60 rod.; calar feitiços 60 rod. | a própria magia |  |
| Força do Touro | spwi230 | bdtarget | 2 | transmutação | 9 | 1 | não | sim | Força 1500 rod. | a própria magia |  |
| Força Única | iwpr312 | 60abprie, 60hiephe e mais 1 | 3 | transmutação | 3 | 1 | não | sim | Força 10 rod.; efeito 97 10 rod.; efeito 282 10 rod. | igual a sppr312 |  |
| Força Única | sppr312 | 41bishop, 41cathin e mais 219 | 3 | transmutação | 3 | 1 | não | sim | Força 10 rod.; efeito 97 10 rod.; efeito 282 10 rod. | a própria magia |  |
| Fragmento de Gelo | spin936 | bdmepi01, bdmepsui e mais 9 | 2 | - | 1 | 15 | Sopro | sim | dano 2d3 | arquivo do jogo |  |
| Frio da Sepultura | ibodhi4 | c6bodhi, chevil08 | 8 | necromancia | 0 | 40 | Feitiço | sim | dano 16d8 | arquivo do jogo |  |
| Frutas Boas | sppr207 | amelm01, arundel e mais 44 | 2 | evocação | 9 | 1 | não | não | efeito 122 0.166667 rod. | a própria magia |  |
| Fuga Apressada | runrun | bazdra02, botsmith e mais 5 | 1 | - | 0 | 15 | não | não | velocidade 0.5 rod.; efeito 126 0.5 rod. | arquivo do jogo |  |
| Fuga Rápida | spwi109 | garric2, garric4 e mais 3 | 1 | transmutação | 1 | 30 | não | sim | efeito 126 43 rod.; imunidade 43 rod.; efeito 144 43 rod.; calar feitiços 43 rod.; efeito 1 43 rod. | a própria magia |  |
| Furacão | spyanc01 | elemchan, elemyanc e mais 1 | 1 | abjuração | 1 | 30 | Feitiço -10 | não | efeito 177 0.333333 rod.; dano 1d8+12; sono 0.5 rod. | arquivo do jogo |  |
| Furioso(a) | spin117 | amelm01, baronp e mais 33 | 1 | - | 0 | 1 | não | não | imunidade 20 rod.; efeito 146 20 rod.; efeito 282 20 rod.; efeito 106 20 rod.; efeito 146; moral 20 rod.; ... | arquivo do jogo |  |
| Furtividade | spin401 | bdlitla | 1 | - | 1 | 1 | não | sim | invisível 3 rod. | arquivo do jogo |  |
| Fúria Animal | iwpr517 | 20sabrin, 61yaprie e mais 1 | 5 | encantamento | 8 | 1 | não | sim | efeito 333 1 rod.; fúria 15 rod.; efeito 325 15 rod.; efeito 18 15 rod.; Força 15 rod.; efeito 126 15 rod.; ... | igual a sppr522 |  |
| Fúria Animal | sppr522 | cernd10, cernd12 e mais 7 | 5 | encantamento | 8 | 1 | não | sim | efeito 333 1 rod.; fúria 15 rod.; efeito 325 15 rod.; efeito 18 15 rod.; Força 15 rod.; efeito 176 15 rod.; ... | a própria magia |  |
| Fúria Bárbara | spcl152 | 41rbasha, 41rbawar e mais 682 | 1 | - | 0 | 1 | não | não | imunidade 5 rod.; efeito 282 5 rod.; efeito 146; moral 5 rod.; efeito 10 5 rod.; Força 5 rod.; ... | arquivo do jogo |  |
| Fúria de Malavon | idwi707 | malavon | 7 | evocação | 1 | 1 | Feitiço | sim | dano 4d4 0.166667 rod.; dano 3d4 0.166667 rod. | igual a spwi726 |  |
| Fúria de Malavon | iwwi707 | 53malavo, 61izbela e mais 2 | 7 | evocação | 1 | 1 | Feitiço | sim | dano 10d4 0.166667 rod. | igual a spwi726 |  |
| Fúria de Malavon | spwi726 | arnwar05, bazdra01 e mais 14 | 7 | evocação | 1 | 1 | Feitiço | sim | dano 20d4 0.166667 rod. | a própria magia |  |
| Fúria Espiritual | sppr617 | anomen10, anomen12 e mais 5 | 6 | evocação | 2 | 100 | Feitiço | sim | dano 4d10 | a própria magia |  |
| Fúria Virtuosa dos Fiéis | sppr518 | aerie, aerie10 e mais 51 | 5 | encantamento | 8 | 40 | não | não | efeito 146 | a própria magia |  |
| Garra Feral | iwpr217 | 12vghota, 20malara e mais 6 | 2 | transmutação | 5 | 1 | não | sim | efeito 111 10 rod. | igual a sppr217 |  |
| Garra Feral | sppr217 | cechalle, cedruid2 e mais 47 | 2 | transmutação | 5 | 1 | não | sim | efeito 111 10 rod. | a própria magia |  |
| Garra Feral (lançado anteriormente) | dwsp217 | druid3, dw#amara e mais 3 | 2 | transmutação | 5 | 1 | não | sim | efeito 111 10 rod. | arquivo do jogo |  |
| Gatilho de Feitiço | dw#dt1 | dragblue, dragpurp | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#dt4 | bazdra02, dragbrow | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#dt6 | bazdra03 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#dt9 | gorsal | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg0 | dw#thr02, firmag01 e mais 3 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg10 | cederil | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg11 | gorsta06, mage20b e mais 1 | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg12 | bodtan, dw#odam2 e mais 6 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg13 | alhel, dw#lich1 e mais 3 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg15 | amlich01 | 1 | geral | 0 | 12 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg16 | bazeye02, breg01 e mais 4 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg17 | demilich, hgmag01 e mais 3 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg18 | bazdra01, chsam02 e mais 18 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg19 | amsaemon, c6tanov e mais 16 | 1 | geral | 0 | 7 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg2 | firban01, jarlich e mais 1 | 1 | geral | 0 | 12 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg20 | amarch01, amfaheed e mais 18 | 1 | geral | 0 | 6 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg21 | surakmah | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg21b | surakmah | 1 | geral | 0 | 1 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg22 | hllich, mage20 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg22b | hllich, mage20 | 1 | geral | 0 | 2 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg23 | dw#eldo3, dw#talmg e mais 5 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg23b | dw#eldo3, dw#talmg e mais 5 | 1 | geral | 0 | 2 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg25 | c6harp, dw#lich5 e mais 3 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg25b | c6harp, dw#lich5 e mais 3 | 1 | geral | 0 | 2 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg26 | cowenf02, l-mage02 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg3 | fsmage02 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg32 | mage18e, ppdra2 | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg33 | dw#lich2, gorlic01 e mais 2 | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg34 | chsam01, o#hajan e mais 1 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg34b | chsam01, o#hajan e mais 1 | 1 | geral | 0 | 10 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg35 | cowenf2 | 1 | geral | 0 | 12 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg35b | cowenf2 | 1 | geral | 0 | 12 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg36 | dw#lich8, lavok01 e mais 2 | 1 | geral | 0 | 1 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg37 | redrad01 | 1 | geral | 0 | 6 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg37b | redrad01 | 1 | geral | 0 | 6 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg38 | gromg08, illasera e mais 2 | 1 | geral | 0 | 5 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg39 | dw#lich4, hldemi e mais 3 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg39b | dw#lich4, hldemi e mais 3 | 1 | geral | 0 | 3 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg4 | firlch01, hlshade e mais 2 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg40 | chevil09, cowenf3 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg40b | chevil09, cowenf3 | 1 | geral | 0 | 2 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg41 | dw#eldo4, ppsaem3 e mais 1 | 1 | geral | 0 | 15 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg42 | beheld01, bheye e mais 2 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg44 | demosum4, hellslay | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg45 | dw#eldo1 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg49 | sendai8 | 1 | geral | 0 | 26 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg49b | sendai8 | 1 | geral | 0 | 26 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi809 | 1 |
| Gatilho de Feitiço | dw#tg5 | dw#lich9 | 1 | geral | 0 | 12 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg52 | sendai | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg6 | ohdnaima, ppwanev | 1 | geral | 0 | 12 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg7 | bazeye01, fsmage03 e mais 1 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg8 | liia, ohdchan3 e mais 2 | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | dw#tg9 | hlshang, mage18y | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi809 |  |
| Gatilho de Feitiço | spwi809 | amelm01, bdcoldh e mais 35 | 8 | evocação | 9 | 1 | não | não | efeito 257 | a própria magia |  |
| Giro Defensivo | spcl522 | bparty06, ohbjoker | 1 | - | 0 | 1 | não | não | imunidade 4 rod.; armadura 4 rod.; efeito 176 4 rod.; efeito 282 4 rod. | arquivo do jogo |  |
| Giro Ofensivo | spcl521 | bdrhayla, bdwave24 e mais 3 | 1 | - | 0 | 1 | não | não | efeito 1 4 rod.; efeito 126 4 rod.; imunidade 4 rod.; acerto 4 rod.; dano a mais 4 rod.; efeito 250 4 rod.; ... | arquivo do jogo |  |
| Glifo de Proteção | sppr304 | 40odea, 41lysara e mais 196 | 3 | abjuração | 9 | 60 | Feitiço | sim | dano 20d4 | a própria magia |  |
| Globo de Invulnerabilidade | spwi602 | 11elytha, 25spell e mais 239 | 6 | abjuração | 6 | 1 | não | não | efeito 102 20 rod.; efeito 155 20 rod. | a própria magia |  |
| Globo de Invulnerabilidade (lançado anteriormente) | dwsw602 | kruin, ohnrwt2 | 6 | abjuração | 6 | 1 | não | não | efeito 102 20 rod.; efeito 155 20 rod. | arquivo do jogo |  |
| Globo de Invulnerabilidade Menor | spwi406 | 41bishop, 50limha e mais 632 | 4 | abjuração | 4 | 1 | não | não | efeito 102 20 rod.; efeito 155 20 rod. | a própria magia |  |
| Globo de Invulnerabilidade Menor | uvmenc24 | ohrcless | 4 | abjuração | 4 | 1 | não | não | efeito 102 20 rod.; efeito 155 20 rod. | igual a spwi406 |  |
| Globo de Invulnerabilidade Menor (lançado anteriormente) | dwsw406 | alhel, amarch01 e mais 364 | 4 | abjuração | 4 | 1 | não | não | efeito 102 20 rod.; efeito 155 20 rod. | arquivo do jogo |  |
| Globo de Lâminas | sppr725 | 50barsh, 50barshh e mais 43 | 7 | evocação | 9 | 1 | não | sim | efeito 233 10 rod.; efeito 177 10 rod. | a própria magia |  |
| Globo de Lâminas | sppr725d | 50barsh, 50barshh e mais 43 | 7 | evocação | 9 | 6 | Feitiço -2 | não | dano 10d10 | igual a sppr725 |  |
| Globo de Lâminas | spyancd | elemchan, elemyanc e mais 1 | 7 | evocação | 9 | 6 | Feitiço -2 | não | dano 10d10 | igual a sppr725 |  |
| Globo de Lâminas (lançado anteriormente) | dwsp725 | gorcamb3, gorpri1 e mais 9 | 7 | evocação | 9 | 1 | não | sim | efeito 233 10 rod.; efeito 177 10 rod. | arquivo do jogo |  |
| Golpe Arterial | iwin277 | 63isarn, 63isarn2 | 1 | transmutação | 0 | 1 | não | não | efeito 248 | arquivo do jogo |  |
| Golpe Crítico | spcl905 | alufie01, amcapt01 e mais 192 | 1 | - | 0 | 1 | não | não | efeito 282 1 rod.; efeito 301 1 rod. | arquivo do jogo |  |
| Golpe de Asa | abzaway | abazigal | 0 | abjuração | 0 | 20 | Feitiço -10 | não | efeito 235 0.333333 rod.; dano 1d8; sono 0.5 rod. | arquivo do jogo |  |
| Golpe de Asa | bdspl01 | bdtemp3 | 0 | abjuração | 1 | 30 | não | não | efeito 235 0.333333 rod. | arquivo do jogo |  |
| Golpe de Feitiço | spwi903 | amelm01, amlich01 e mais 82 | 9 | transmutação | 1 | 80 | não | não | efeito 221 | a própria magia |  |
| Golpe de Fogo | ohbeflam | ohbdorma | 1 | evocação | 1 | 40 | não | sim | efeito 146 | igual a sppr503 |  |
| Golpe de Fogo | spimix01 | elemimix, elemzaam | 1 | evocação | 0 | 40 | não | sim | efeito 146 | igual a sppr503 |  |
| Golpe de Fogo | spin171 | dw#senyl, gortan3 e mais 1 | 1 | evocação | 8 | 40 | não | sim | efeito 146; efeito 172; efeito 171 5 rod. | igual a sppr503 |  |
| Golpe de Fogo | sppr503 | 11elytha, 12nolan e mais 401 | 5 | evocação | 8 | 40 | não | sim | efeito 146 | a própria magia |  |
| Golpe de Fogo | spwi979 | jondal, watch e mais 2 | 5 | evocação | 0 | 40 | Feitiço | sim | dano 8d8 0.166667 rod. | a própria magia |  |
| Golpe de Fogo Abissal | dw#abyfs | uddemon | 5 | evocação | 8 | 40 | não | não | efeito 146 | arquivo do jogo |  |
| Golpe de Raspão | jwonehit | bazpat01, bazpat02 e mais 1 | 1 | - | 0 | 100 | não | não | dano+1 | arquivo do jogo |  |
| Golpe de Vento | spin643 | gorfan | 0 | abjuração | 1 | 100 | não | não | efeito 177 0.166667 rod.; sono 0.333333 rod.; dano 1d6+6 | arquivo do jogo |  |
| Golpe Estonteante | spcl811 | ammgrd01, ammgrd02 e mais 101 | 1 | - | 0 | 1 | não | não | efeito 248 1 rod.; efeito 282 1 rod. | arquivo do jogo |  |
| Golpe Mortal | spcl902 | gorgit, senani01 e mais 6 | 1 | - | 0 | 1 | não | não | efeito 248 2 rod.; efeito 282 2 rod.; efeito 249 2 rod. | igual a spwi999 |  |
| Golpe Mortal | spwi999 | bdtarget | 3 | - | 1 | 80 | não | não | dano-11 | a própria magia |  |
| Golpe Mortal Maior | spcl903 | gorgit, senani04 e mais 4 | 1 | - | 0 | 1 | não | não | efeito 248 2 rod.; efeito 282 2 rod.; efeito 249 2 rod. | arquivo do jogo |  |
| Golpe Sagrado | sppr313 | 20emma, 41zack e mais 156 | 3 | necromancia | 3 | 25 | Feitiço | sim | cegueira 1 rod.; dano 20d4 | a própria magia |  |
| Gosma Ácida | dw#chrsl | gorchr | 0 | - | 1 | 30 | não | não | dano 14d6; efeito 185 0.166667 rod. | arquivo do jogo |  |
| Graxa | spwi101 | 50limha2, 53mirabe e mais 49 | 1 | invocação | 1 | 30 | Feitiço +2 | sim | graxa 1 rod.; efeito 126 1 rod. | a própria magia |  |
| Graça de Ilmater | sppr329 | aerbod01, aerie e mais 18 | 3 | necromancia | 6 | 30 | não | sim | efeito 326 | a própria magia |  |
| Graça Divina | ohtyr2 | ohdcru01, ohdcru02 e mais 8 | 1 | invocação | 1 | 1 | não | não | dano a mais 2 rod.; acerto 2 rod. | arquivo do jogo |  |
| Graça Felina | iwwi223 | 00jabir, 00nur e mais 13 | 2 | transmutação | 2 | 1 | não | sim | efeito 15 1000 rod. | igual a spwi225 |  |
| Graça Felina | spwi225 | imoen10, imoen15 e mais 6 | 2 | transmutação | 2 | 1 | não | sim | efeito 15 1000 rod. | a própria magia |  |
| Grito | spwi430 | bayard, bpelan e mais 55 | 4 | evocação | 1 | 22 | Feitiço | sim | efeito 165 0.333333 rod.; surdez 9 rod.; dano 4d6 | a própria magia |  |
| Grito Agudo | bdshriek | bdshriek | 1 | - | 1 | 20 | Sopro -2 | sim | efeito 146; efeito 177 3 rod. | arquivo do jogo |  |
| Grito Aterrorizante | iwin226 | 60guardi | 1 | encantamento | 0 | 1 | Feitiço | não | medo 5 rod. | arquivo do jogo |  |
| Grito de Guerra | idin136 | mebding, wvirgin e mais 1 | 1 | geral | 0 | 100 | não | sim | velocidade 3 rod.; efeito 93 3 rod. | arquivo do jogo |  |
| Grito de Guerra | spcl908 | alufie01, amcapt01 e mais 125 | 1 | - | 0 | 40 | Feitiço | não | medo 10 rod. | arquivo do jogo |  |
| Gás de Mane | spin917 | mane, obsdem02 | 1 | - | 0 | 5 | não | não | dano 1d6 | arquivo do jogo |  |
| Harmonia Defensiva | sppr406 | 11elytha, 12nolan e mais 461 | 4 | encantamento | 1 | 15 | não | sim | armadura 6 rod.; efeito 233 6 rod. | a própria magia |  |
| Horror | spin105 | amelm01, bdccarc1 e mais 21 | 1 | necromancia | 1 | 30 | Feitiço | sim | medo 3 rod. | igual a spwi205 | 24 |
| Horror | spwi205 | 00sabisw, 12caball e mais 462 | 2 | necromancia | 2 | 40 | Feitiço | sim | medo 10 rod. | a própria magia |  |
| Horror Errante | spin675 | mistwa01 | 6 | - | 2 | 1 | Feitiço | sim | medo 5 rod.; efeito 106 5 rod. | arquivo do jogo |  |
| Identificar | spwi110 | 11elytha, 50limha e mais 116 | 1 | adivinhação | 1 | 1 | não | sim | efeito 21 | a própria magia |  |
| Imagem de Espelho | ohbwi212 | ohbcel01, ohbcel02 e mais 2 | 1 | ilusão | 1 | 1 | não | sim | efeito 119 23 rod. | igual a spwi212 |  |
| Imagem de Espelho | spdm106 | ohbdmnk1, ohbdmnk2 e mais 42 | 2 | ilusão | 1 | 1 | não | sim | efeito 119 23 rod. | igual a spwi212 |  |
| Imagem de Espelho | spin148 | demgla01, demglab e mais 21 | 1 | ilusão | 1 | 1 | não | sim | efeito 119 23 rod.; efeito 172; efeito 171 | igual a spwi212 |  |
| Imagem de Espelho | spin697 | moondog, ohdcdawg e mais 1 | 2 | ilusão | 1 | 1 | não | sim | efeito 119 15 rod. | igual a spwi212 |  |
| Imagem de Espelho | spwi212 | 00sglb, 11elytha e mais 1096 | 2 | ilusão | 2 | 1 | não | sim | efeito 119 120 rod. | a própria magia |  |
| Imagem de Espelho (lançado anteriormente) | dwsw212 | alai, alhel e mais 502 | 2 | ilusão | 1 | 1 | não | sim | efeito 119 23 rod. | arquivo do jogo |  |
| Imagem Refletida | spwi120 | 10keg6, 11elytha e mais 116 | 1 | ilusão | 1 | 1 | não | sim | efeito 159 23 rod. | a própria magia |  |
| Imbecilidade | spwi509 | 50suoma, 53imphra e mais 147 | 5 | encantamento | 5 | 40 | Feitiço -2 | sim | enfraquecer a mente | a própria magia |  |
| Imobilizar Animal | sppr305 | 40odea, 61raksha e mais 40 | 3 | encantamento | 6 | 35 | Feitiço | sim | prender 40 rod. | a própria magia |  |
| Imobilizar Monstro | spwi507 | 61izbel2, 61izbela e mais 174 | 5 | encantamento | 5 | 40 | Feitiço -2 | sim | prender 20 rod. | a própria magia |  |
| Imobilizar Mortos-vivos | spcl742 | bdakanna, bdasha06 e mais 45 | 3 | necromancia | 3 | 35 | Feitiço | sim | efeito 185 40 rod. | igual a spwi324 |  |
| Imobilizar Mortos-vivos | spwi324 | 61ryhpr1, 61ryhpr2 e mais 100 | 3 | necromancia | 5 | 35 | Feitiço | sim | efeito 185 40 rod. | a própria magia |  |
| Imobilizar Pessoa | spin647 | 61mandal | 2 | - | 0 | 100 | não | não | efeito 146; efeito 177; dissipar | igual a sppr208 |  |
| Imobilizar Pessoa | sppr208 | 11elytha, 11koluhm e mais 725 | 2 | encantamento | 5 | 35 | Feitiço | sim | prender 10 rod. | a própria magia |  |
| Imobilizar Pessoa | spwi306 | 11denham, 11koluhm e mais 367 | 3 | encantamento | 3 | 35 | Feitiço -1 | sim | prender 10 rod. | a própria magia |  |
| Impalar | bdimpale | bdhamatu | 1 | - | 0 | 100 | não | não | efeito 126 2 rod.; efeito 154 2 rod.; dano 2d4; dano 2d4 1 rod. | arquivo do jogo |  |
| Implosão | sppr728 | chgood09, dembal01 e mais 38 | 7 | - | 5 | 40 | Feitiço | não | efeito 269 0.166667 rod.; dano 10d10; efeito 185 1 rod. | a própria magia |  |
| Impulso Para Matar | urgekill | chalrv01 | 8 | - | 2 | 20 | Feitiço -6 | sim | encantar 2 rod. | arquivo do jogo |  |
| Imunidade a Feitiços | spwi510 | aerie10, aerie11 e mais 34 | 5 | abjuração | 0 | 1 | não | sim | efeito 214 | a própria magia |  |
| Imunidade: Abjuração | dw#0d590 | bazdra02, dragblue e mais 2 | 5 | abjuração | 5 | 1 | não | não | proteção 20 rod.; efeito 282 20 rod. | igual a spwi590 |  |
| Imunidade: Abjuração | spwi590 | bazdra01, c6harp e mais 61 | 5 | abjuração | 5 | 1 | não | não | proteção 20 rod.; efeito 282 20 rod. | a própria magia |  |
| Imunidade Absoluta | spwi907 | 53malavo, 60cedra e mais 67 | 9 | abjuração | 1 | 1 | não | sim | efeito 120 4 rod.; efeito 233 4 rod. | a própria magia |  |
| Imunidade: Adivinhação | dw#0d592 | bazdra03, gorsal | 5 | abjuração | 5 | 1 | não | não | proteção 20 rod.; efeito 282 20 rod. | igual a spwi592 |  |
| Imunidade: Adivinhação | spwi592 | bazdra01, bazeye01 e mais 15 | 5 | abjuração | 5 | 1 | não | não | proteção 20 rod.; efeito 282 20 rod. | a própria magia |  |
| Imunidade: Evocação | spwi595 | ohhhafiz, ohhiqbal e mais 2 | 5 | abjuração | 5 | 1 | não | não | proteção 20 rod.; efeito 282 20 rod. | a própria magia |  |
| Incinerador de Agannazar | spwi217 | 00jabir, 00nur e mais 191 | 2 | evocação | 3 | 15 | não | sim | dano 3d6; efeito 165 0.333333 rod. | a própria magia |  |
| Inconsciente | #bdwlfd1 | bdwolfdr | 1 | - | 0 | 30 | não | não | efeito 326 | arquivo do jogo |  |
| Inconsciente | bdwolfd1 | bdwolfdr | 1 | - | 0 | 30 | não | não | efeito 143; sono 3.33333 rod.; efeito 143 3.33333 rod.; curar+100 3.33333 rod.; efeito 146 3.33333 rod. | arquivo do jogo | 26 |
| Infravisão | spwi111 | amelm01, e35 e mais 8 | 1 | transmutação | 1 | 30 | não | sim | efeito 63 2100 rod. | a própria magia |  |
| Inseto Gigante | sppr429 | cernd10, cernd12 e mais 10 | 4 | transmutação | 7 | 30 | não | sim | efeito 331 400 rod. | a própria magia |  |
| Insinuação do Id | spin502 | bddarskh, bdneothe | 1 | - | 0 | 35 | Feitiço | sim | confusão 5 rod. | arquivo do jogo |  |
| Invisibilidade | dw#silin | aasim, aeextort e mais 2929 | 2 | - | 2 | 1 | não | sim | invisível 100 rod. | igual a spwi206 | 4 |
| Invisibilidade | dw#vmhid | bodvam01, bodvam02 e mais 58 | 2 | ilusão | 2 | 1 | não | sim | invisível 1200 rod. | igual a spwi206 |  |
| Invisibilidade | dw#vmmis | bodvam01, bodvam02 e mais 58 | 2 | ilusão | 2 | 1 | não | sim | invisível 1200 rod. | igual a spwi206 |  |
| Invisibilidade | iwin259 | 53dufit2, 61ypblar | 1 | ilusão | 2 | 1 | não | sim | invisível 280 rod. | igual a spwi206 | 25 |
| Invisibilidade | spin118 | amelm01, fciwdelm e mais 17 | 1 | ilusão | 2 | 1 | não | sim | invisível 1200 rod. | igual a spwi206 |  |
| Invisibilidade | spin162 | deriny01, gorbat2 | 1 | ilusão | 2 | 1 | não | sim | efeito 326 1199.5 rod.; invisível 1200 rod.; efeito 326 1200 rod.; efeito 326; efeito 172; efeito 171 | igual a spwi206 |  |
| Invisibilidade | spwi206 | 11elytha, 41nick e mais 370 | 2 | ilusão | 2 | 1 | não | sim | efeito 326 1199.5 rod.; invisível 1200 rod.; efeito 326 1200 rod.; efeito 326 | a própria magia |  |
| Invisibilidade em Massa | spwi721 | 60ytsorc, 61izbel2 e mais 29 | 7 | ilusão | 7 | 35 | não | sim | invisível 20 rod.; efeito 326 20 rod.; efeito 326 19.5 rod.; efeito 326 | a própria magia |  |
| Invisibilidade Melhorada | dw#illin | damind1, damind2 e mais 16 | 4 | ilusão | 4 | 1 | não | sim | invisível 23 rod.; efeito 326 22.5 rod. | igual a spwi405 |  |
| Invisibilidade Melhorada | ohbwi405 | ohbdev01 | 1 | ilusão | 1 | 1 | não | sim | invisível 23 rod.; efeito 326 22.5 rod. | igual a spwi405 |  |
| Invisibilidade Melhorada | spdr401 | gdruid | 4 | ilusão | 4 | 1 | não | sim | invisível 44 rod. | igual a spwi405 |  |
| Invisibilidade Melhorada | spin138 | dbonef01, dempit e mais 13 | 1 | ilusão | 4 | 1 | não | sim | invisível 23 rod.; efeito 326 22.5 rod.; efeito 172; efeito 171 | igual a spwi405 |  |
| Invisibilidade Melhorada | spin544 | bddarskh, damind1 e mais 31 | 1 | ilusão | 0 | 1 | não | não | efeito 172; efeito 171 2 rod.; invisível 23 rod.; efeito 326 22.5 rod. | igual a spwi405 |  |
| Invisibilidade Melhorada | spin698 | moondog, ohdcdawg e mais 2 | 4 | ilusão | 4 | 1 | não | sim | invisível 15 rod.; efeito 69 15 rod. | igual a spwi405 |  |
| Invisibilidade Melhorada | spwi405 | 11elytha, 41nick e mais 393 | 4 | ilusão | 4 | 1 | não | sim | invisível 44 rod.; efeito 326 44 rod.; efeito 326 43.5 rod.; efeito 326 | a própria magia |  |
| Invisibilidade Melhorada | uvmenc32 | baelot7, baeloth | 4 | ilusão | 4 | 1 | não | sim | invisível 13 rod.; efeito 326 13 rod.; efeito 326 12.5 rod.; efeito 326 | igual a spwi405 |  |
| Invisibilidade Melhorada (lançado anteriormente) | dwsw405 | meronia, raelis | 4 | ilusão | 4 | 1 | não | sim | invisível 23 rod.; efeito 326 23 rod.; efeito 326 22.5 rod.; efeito 326 | arquivo do jogo |  |
| Invisibilidade Natural | bdhelcat | bdhelcat | 1 | - | 0 | 1 | não | não | invisível 200 rod. | arquivo do jogo |  |
| Invisibilidade, Raio de 3 m | spwi307 | amelm01, bdidylet e mais 32 | 3 | ilusão | 3 | 1 | não | sim | invisível 1200 rod.; efeito 326 1200 rod.; efeito 326 1199.5 rod.; efeito 326 | a própria magia |  |
| Invocar a Hoste Infernal | spin549 | demogor2, ohb5bhal | 9 | - | 8 | 50 | não | não | efeito 177 400 rod. | arquivo do jogo |  |
| Invocar Aliado da Natureza IX | sppr742 | bdtarget | 7 | invocação | 6 | 100 | não | não | invocar 30 rod. | a própria magia |  |
| Invocar Animal Espiritual | spcl621 | bdchorst, bdcrus12 e mais 6 | 6 | invocação | 0 | 30 | não | não | efeito 214 | arquivo do jogo |  |
| Invocar Aranha | senspisu | senspi01 | 7 | invocação | 0 | 25 | não | não | efeito 177 | arquivo do jogo |  |
| Invocar Carniçal Terrível | bgin115 | bdtiax, merlin e mais 3 | 1 | invocação | 5 | 30 | não | não | invocar 100 rod. | arquivo do jogo |  |
| Invocar Carniçal Terrível | spin115 | amelm01, fciwdelm e mais 1 | 1 | invocação | 5 | 30 | não | não | invocar 100 rod. | arquivo do jogo |  |
| Invocar Coragem | spin676 | fwlilcor, mazzy11 e mais 4 | 1 | - | 2 | 30 | não | sim | moral; efeito 146; imunidade 50 rod.; efeito 282 50 rod.; efeito 106 50 rod.; salvamento 50 rod.; ... | arquivo do jogo |  |
| Invocar Defensor Fantasmagórico | spin204 | bdmkhi7 | 1 | invocação | 5 | 30 | não | sim | efeito 177 10 rod. | arquivo do jogo |  |
| Invocar Deva | spcl923 | bdcccae, hprelate e mais 11 | 1 | invocação | 5 | 40 | não | não | efeito 177 24 rod. | igual a sppr726 |  |
| Invocar Deva | sppr726 | ohbtim05, ohbtimmo | 7 | invocação | 5 | 40 | não | não | efeito 177 24 rod. | a própria magia |  |
| Invocar Deva Caído | spcl935 | gorgit, gorgith2 | 1 | invocação | 5 | 40 | não | não | efeito 177 24 rod. | igual a sppr727 |  |
| Invocar Deva Caído | sppr727 | gorcamb3, gorpri1 e mais 14 | 7 | invocação | 5 | 40 | não | não | efeito 177 24 rod. | a própria magia |  |
| Invocar Djinn | spwi718 | 61izbela, 63orricf e mais 31 | 7 | invocação | 9 | 25 | não | não | efeito 177 20 rod. | a própria magia |  |
| Invocar Efreet | spwi717 | 25spell, 61izbela e mais 33 | 7 | invocação | 9 | 25 | não | não | efeito 177 28 rod. | a própria magia |  |
| Invocar Elemental do Fogo | spin570 | teltan1 | 4 | invocação | 7 | 30 | não | não | efeito 177 33.3333 rod. | arquivo do jogo |  |
| Invocar Fungos | spin730 | icfung02, icfungus | 4 | invocação | 7 | 30 | não | não | efeito 177 33.3333 rod. | arquivo do jogo |  |
| Invocar Glabrezu | idin177 | jklsum | 1 | invocação | 0 | 100 | não | sim | invocar 480 rod. | arquivo do jogo |  |
| Invocar Hakeashar | spwi719 | alhel, amelm01 e mais 35 | 7 | invocação | 9 | 25 | não | não | efeito 177 28 rod. | a própria magia |  |
| Invocar Insetos | spin689 | dragblac, hdragred e mais 1 | 1 | invocação | 9 | 160 | não | sim | efeito 272 3 rod. | igual a sppr319 | 25 |
| Invocar Insetos | sppr319 | amaran, archdr e mais 76 | 3 | invocação | 9 | 60 | Sopro -4 | sim | efeito 272 7 rod.; efeito 233 7 rod.; acerto 7 rod.; armadura 7 rod. | a própria magia |  |
| Invocar Lobo Pavoroso | spin114 | amelm01, cefald01 e mais 7 | 1 | invocação | 5 | 30 | não | não | invocar 100 rod. | arquivo do jogo |  |
| Invocar Monstro IX | iwwi902 | 61izbela, 62mdarf e mais 7 | 9 | invocação | 9 | 100 | não | não | efeito 177 | igual a sppr762 |  |
| Invocar Nishruu | spwi624 | 61izbel2, 61izbela e mais 59 | 6 | invocação | 9 | 25 | não | não | efeito 177 20 rod. | a própria magia |  |
| Invocar Planetariano | spwi923 | alhel, amfaheed e mais 7 | 9 | - | 5 | 40 | não | não | efeito 177 24 rod. | a própria magia |  |
| Invocar Planetariano Sombrio | spwi924 | alhel, amfaheed e mais 75 | 9 | - | 5 | 40 | não | não | efeito 177 24 rod. | a própria magia |  |
| Invocar Rato Doente | spin715 | drshnl01, drshnl21 | 1 | transmutação | 0 | 40 | não | não | invocar; dano+5 | arquivo do jogo |  |
| Invocar Salamandra de Gelo | spin569 | teltan2 | 4 | invocação | 7 | 30 | não | não | efeito 177 33.3333 rod. | arquivo do jogo |  |
| Invocar Sombra | spin880 | shalt01 | 0 | - | 0 | 1 | não | não | efeito 177 | arquivo do jogo |  |
| Invocar Vaca | spwm188 | c#stlmst, elmin1 e mais 3 | 2 | - | 1 | 60 | não | sim | efeito 146; dano 3d10+3 0.166667 rod. | igual a spwi248 |  |
| Invocar Vermes | spwi623 | 61izbela, 61raksha e mais 7 | 6 | invocação | 9 | 25 | não | sim | efeito 177 26.6667 rod. | a própria magia |  |
| Invocar Ínfero | dw#sumf2 | dw#lich3, dw#lich6 e mais 2 | 8 | invocação | 9 | 35 | não | não | efeito 177 15 rod. | igual a spwi807 |  |
| Invocar Ínfero | dw#sumf3 | grvlch01 | 8 | invocação | 9 | 35 | não | não | efeito 177 15 rod. | igual a spwi807 |  |
| Invocar Ínfero | dw#sumfi | amlich01 | 8 | invocação | 9 | 35 | não | não | efeito 177 15 rod. | igual a spwi807 |  |
| Invocar Ínfero | iwwi807 | 51harsho | 8 | invocação | 9 | 35 | não | não | efeito 177 15 rod. | igual a spwi807 |  |
| Invocar Ínfero | spwi807 | amelm01, bpalueno e mais 24 | 8 | invocação | 9 | 35 | não | não | efeito 177 15 rod.; efeito 326; efeito 146 | a própria magia |  |
| Invocação de Animal I | dwap402 | ammajira, archdr e mais 44 | 4 | invocação | 7 | 30 | não | não | efeito 177 30 rod. | igual a sppr402 |  |
| Invocação de Animal I | sppr402 | 20malara, 20rndmal e mais 163 | 4 | invocação | 7 | 30 | não | não | efeito 177 30 rod. | a própria magia |  |
| Invocação de Animal II | dwap501 | amtcler0, bdprst01 e mais 21 | 5 | invocação | 8 | 30 | não | sim | efeito 177 30 rod. | igual a sppr501 |  |
| Invocação de Animal II | sppr501 | 20malarp, 40druidf e mais 140 | 5 | invocação | 8 | 30 | não | sim | efeito 177 30 rod. | a própria magia |  |
| Invocação de Animal III | sppr602 | 20malarh, 40ilium e mais 116 | 6 | invocação | 9 | 120 | não | sim | efeito 177 40 rod. | a própria magia |  |
| Invocação de Elementais | sppr723 | 60iselor, chgood09 e mais 8 | 7 | invocação | 9 | 35 | não | não | efeito 177 10 rod. | a própria magia |  |
| Invocação de Monstro I | spwi309 | alhel, amelm01 e mais 106 | 3 | invocação | 3 | 20 | não | sim | efeito 331 22 rod. | a própria magia |  |
| Invocação de Monstro II | spwi407 | 20orcshm, 20orcshv e mais 166 | 4 | invocação | 4 | 20 | não | sim | efeito 331 23 rod. | a própria magia |  |
| Invocação de Monstro III | spwi504 | 41clerif, 41clerim e mais 134 | 5 | invocação | 5 | 20 | não | não | efeito 331 24 rod. | a própria magia |  |
| Invocação de Monstro IV | spwi610 | amcarras, ceskel01 e mais 25 | 6 | invocação | 6 | 20 | não | sim | efeito 331 25 rod. | a própria magia |  |
| Invocação de Monstro V | spwi724 | alhel, cowenf02 e mais 13 | 7 | invocação | 7 | 20 | não | sim | efeito 331 26 rod. | a própria magia |  |
| Invocação de Monstro VI | spwi819 | dw#talmg, gorcamb2 e mais 7 | 8 | invocação | 8 | 20 | não | sim | efeito 331 27 rod. | a própria magia |  |
| Invocação de Monstro VII | spwi901 | alhel, l-mage02 e mais 8 | 9 | invocação | 9 | 20 | não | sim | efeito 331 28 rod. | a própria magia |  |
| Ira Sanguinária | iwpr415 | 41bishop, 50barsh e mais 14 | 4 | encantamento | 7 | 100 | não | sim | imunidade 20 rod.; fúria 20 rod.; acerto 20 rod.; Força 20 rod.; dano a mais 20 rod.; efeito 18 20 rod.; ... | igual a sppr421 |  |
| Ira Sanguinária | sppr421 | ttbran, viconi11 e mais 6 | 4 | encantamento | 7 | 30 | não | sim | imunidade 20 rod.; efeito 106 20 rod.; efeito 161; moral 20 rod.; fúria 20 rod.; acerto 20 rod.; ... | a própria magia |  |
| Jarro Mágico | ohrmjar | ohrshad1, ohrshad2 e mais 2 | 1 | necromancia | 6 | 30 | Feitiço -2 | sim | efeito 143; encantar 50 rod. | arquivo do jogo |  |
| Jato de Chamas | spin939 | bdmepf01, bdmephit e mais 7 | 2 | evocação | 1 | 15 | Sopro | sim | dano 2d4+1 | arquivo do jogo |  |
| Jato de Cores | spin937 | meprad01, meprad02 e mais 1 | 1 | transmutação | 1 | 30 | Feitiço | sim | efeito 326; sono 5 rod.; efeito 165 0.333333 rod. | igual a spwi105 |  |
| Jato de Cores | spwi105 | 11oswald, 11phaen e mais 127 | 1 | transmutação | 1 | 30 | Feitiço | sim | efeito 326; sono 5 rod.; efeito 165 0.166667 rod. | a própria magia |  |
| Jato de Cores | uvd041 | meprad01, meprad02 e mais 1 | 1 | transmutação | 0 | 100 | Feitiço | sim | sono 5 rod. | igual a spwi105 |  |
| Jato de Cores | uvd052 | 11oswald, 11phaen e mais 127 | 1 | transmutação | 0 | 100 | Feitiço | sim | sono 5 rod. | igual a spwi105 |  |
| Jato de Espinhos | sppr426 | archdr, cefgt04 e mais 18 | 4 | transmutação | 3 | 30 | Morte | sim | dano 2d10 | a própria magia |  |
| Jato de Água | spin926 | elemep02, mepste01 e mais 1 | 2 | - | 1 | 15 | Sopro | sim | dano 1d3; atordoar 1 rod. | arquivo do jogo |  |
| Jato Prismático | spin163 | gorgua01, gorgua03 | 1 | invocação | 7 | 15 | Feitiço; Morte; Petrificação; Varinha | sim | efeito 326; dano+20; dano+40; dano+80; pedra; enfraquecer a mente; ... | igual a spwi714 |  |
| Jato Prismático | spwi714 | 25spell, 61izbela e mais 102 | 7 | invocação | 7 | 15 | Feitiço; Morte; Petrificação; Varinha | sim | efeito 326; dano+20; dano+40; dano+80; pedra; enfraquecer a mente; ... | a própria magia |  |
| Jato Prismático | uvd035 | gorgua01, gorgua03 | 1 | invocação | 0 | 100 | Feitiço; Morte; Petrificação; Varinha | sim | dano+20; dano+40; dano+80; pedra; enfraquecer a mente; desintegrar; ... | igual a spwi714 |  |
| Jato Prismático | uvd060 | 25spell, 61izbela e mais 102 | 7 | invocação | 0 | 100 | Feitiço; Morte; Petrificação; Varinha | sim | dano+20; dano+40; dano+80; pedra; enfraquecer a mente; desintegrar; ... | igual a spwi714 |  |
| Kai | spcl144 | abazigal, akae e mais 645 | 1 | - | 0 | 1 | não | não | efeito 250 1.66667 rod.; efeito 282 1.66667 rod. | arquivo do jogo |  |
| Labirinto | spwi813 | 25spell, 50limha e mais 116 | 8 | invocação | 3 | 3 | não | sim | labirinto 0.666667 rod. | a própria magia |  |
| Labirinto Psiônico | spin774 | damind1, damind2 e mais 41 | 1 | invocação | 0 | 70 | Feitiço -4 | não | efeito 172; efeito 171 3 rod.; labirinto | arquivo do jogo |  |
| Lambida Curativa | spin699 | moondog, ohdcdawg e mais 1 | 1 | necromancia | 1 | 1 | não | sim | efeito 146; curar+20 | arquivo do jogo |  |
| Lamento da Banshee | spin681 | banshe01, bd302ban | 9 | necromancia | 1 | 1 | Morte | sim | matar | igual a spwi913 |  |
| Lamento da Banshee | spwi913 | 25spell, 60atala e mais 37 | 9 | necromancia | 9 | 1 | Morte | sim | matar | a própria magia |  |
| Lamento da Harpia | idin165 | rndhrpc, uvx436 | 1 | geral | 0 | 100 | não | não | efeito 232 | arquivo do jogo |  |
| Lamento da Harpia | idin165x | rndhrpc, uvx436 | 1 | geral | 0 | 1 | Feitiço | sim | medo 5 rod.; atordoar 5 rod. | arquivo do jogo |  |
| Lamento Eterno | idin137 | wvirgin, wvirginn | 1 | geral | 0 | 1 | Feitiço | sim | dano 1d10 | arquivo do jogo |  |
| Lamento Lúgubre | idin134 | wvirgin, wvirginn | 1 | geral | 0 | 1 | Feitiço | sim | atordoar 1 rod.; atordoar 2 rod.; atordoar 3 rod. | arquivo do jogo |  |
| Lança de Alicórnio | iwpr216 | 40druidf, 40odea e mais 11 | 2 | evocação | 5 | 100 | Feitiço | sim | dano 3d6; armadura 3 rod. | igual a sppr216 |  |
| Lança de Alicórnio | sppr216 | amaran, archdr e mais 49 | 2 | evocação | 5 | 100 | Feitiço | sim | dano 3d6; armadura 3 rod. | a própria magia |  |
| Lança de Gelo | idwi318 | adran, dlfznbne e mais 9 | 3 | transmutação | 3 | 100 | Feitiço | sim | atordoar 3 rod.; dano 2d6 | igual a spwi323 |  |
| Lança de Gelo | iwwi318 | 30orcwd, 41ondabo e mais 34 | 3 | transmutação | 3 | 100 | Feitiço | sim | atordoar 3 rod.; dano 5d6 | igual a spwi323 |  |
| Lança de Gelo | spwi323 | alhel, amarch01 e mais 152 | 3 | transmutação | 3 | 100 | Feitiço | sim | atordoar 3 rod.; dano 5d6 | a própria magia |  |
| Lança de Ruptura | iwwi319 | 41zack, 50suoma e mais 13 | 3 | evocação | 3 | 100 | Sopro | não | dano 5d4+30 | igual a spwi327 |  ABERTO: SEM RM: dano |
| Lança de Ruptura | spwi327 | amarch01, amcarras e mais 106 | 3 | evocação | 3 | 100 | Feitiço | sim | dano 5d4+30 | a própria magia |  |
| Laço Elétrico de Gedlee | iwwi227 | 51hstmu, 53golimh e mais 13 | 2 | evocação | 2 | 1 | Feitiço | sim | dano 5d6; atordoar 1 rod. | igual a spwi229 |  ABERTO: SEM RM: dano |
| Lentidão de Golem | spin977 | arghh, bdgolsto e mais 14 | 3 | - | 1 | 30 | Feitiço -4 | sim | lentidão 7.5 rod.; armadura 7.5 rod.; acerto 7.5 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: lentidão 45 s |
| Levantar os Mortos | sppr504 | 61prisi2, aerie e mais 61 | 5 | necromancia | 9 | 30 | não | não | efeito 326 | a própria magia |  |
| Levantar Vários Mortos | sppr729 | ohbtim03, ohbtim04 e mais 5 | 7 | necromancia | 2 | 30 | não | não | efeito 326 | a própria magia |  |
| Liberdade | spwi917 | amelm01, fciwdelm e mais 1 | 9 | abjuração | 9 | 320 | não | não | efeito 212; efeito 146 0.333333 rod. | a própria magia |  |
| Louvação | sppr203 | 12nolan, 20orcshm e mais 332 | 2 | invocação | 9 | 40 | não | não | efeito 146; efeito 176 10 rod. | a própria magia |  |
| Luzes Dançantes | spwi126 | baelot7, baeloth e mais 11 | 1 | transmutação | 1 | 30 | não | não | efeito 177 100 rod. | a própria magia |  |
| Luzes Dançantes | uvdluz | baelot7, baeloth e mais 10 | 1 | transmutação | 1 | 30 | não | não | efeito 177 100 rod. | igual a spwi126 |  |
| Lâmina da Lua | iwpr318 | 60nate, 60nateh e mais 11 | 3 | evocação | 6 | 1 | não | sim | efeito 111 20 rod. | igual a sppr322 |  |
| Lâmina da Lua | sppr322 | cernd10, cernd12 e mais 19 | 3 | evocação | 6 | 1 | não | sim | efeito 111 20 rod. | a própria magia |  |
| Lâmina de Fogo | sppr206 | 20emma, 41bishop e mais 188 | 2 | evocação | 4 | 1 | não | sim | efeito 326; efeito 111 14 rod. | a própria magia |  |
| Lâmina de Fogo (lançado anteriormente) | dwsp206 | druid6a, fahrin e mais 1 | 2 | evocação | 4 | 1 | não | sim | efeito 326; efeito 111 14 rod. | arquivo do jogo |  |
| Lâmina de Força de Mordenkainen | spwi725 | arnfgt06, c6elven2 e mais 16 | 7 | evocação | 7 | 1 | não | sim | efeito 111 20 rod.; acerto 20 rod. | a própria magia |  |
| Lâmina de Força de Mordenkainen (lançado anteriormente) | dwsw725 | arnfgt06, c6elven2 e mais 15 | 7 | evocação | 7 | 1 | não | sim | efeito 111 20 rod.; acerto 20 rod. | arquivo do jogo |  |
| Lâmina de Gelo | iwpr428 | 20sabrin, 40druidm e mais 17 | 4 | evocação | 4 | 1 | não | sim | efeito 111 34 rod. | igual a sppr221 |  |
| Lâmina Fantasma | spwi518 | 61izbel2, 61izbela e mais 20 | 5 | evocação | 5 | 1 | não | sim | efeito 326; efeito 111 23 rod. | a própria magia |  |
| Lâmina Negra do Desastre | spwi915 | 60atala, 63isarn e mais 19 | 9 | evocação | 9 | 1 | não | sim | efeito 326; efeito 111 18 rod. | a própria magia |  |
| Lâminas de Energia | sppr721 | chgood09, gorpri1 e mais 12 | 7 | invocação | 3 | 1 | não | sim | efeito 326; efeito 111 40 rod. | a própria magia |  |
| Lâminas de Energia | spwi920 | amlich01, bazdra01 e mais 62 | 9 | - | 3 | 1 | não | sim | efeito 326; efeito 111 40 rod. | a própria magia |  |
| Lâminas de Energia (lançado anteriormente) | dwsp721 | chgood09, gorpri1 e mais 6 | 7 | invocação | 3 | 1 | não | sim | efeito 326; efeito 111 40 rod. | arquivo do jogo |  |
| Lâminas de Energia (lançado anteriormente) | dwsw920 | amlich01, bazdra01 e mais 40 | 9 | - | 3 | 1 | não | sim | efeito 326; efeito 111 40 rod. | arquivo do jogo |  |
| Magia Virtuosa | sppr513 | 62saralo, 67toral e mais 117 | 5 | transmutação | 9 | 1 | não | sim | Força 20 rod.; efeito 18 20 rod.; efeito 250 20 rod.; efeito 282 20 rod. | a própria magia |  |
| Magia Virtuosa (lançado anteriormente) | dwsp513 | barl, braiwa2 e mais 24 | 5 | transmutação | 9 | 1 | não | sim | Força 20 rod.; efeito 18 20 rod.; efeito 250 20 rod.; efeito 282 20 rod. | arquivo do jogo |  |
| Mais rápido que o olho! | balth08 | balth | 4 | transmutação | 1 | 400 | não | não | teleportar 0.166667 rod. | arquivo do jogo |  |
| Maldição | idpr111 | acolyte, acolyted e mais 18 | 1 | invocação | 10 | 40 | não | sim | acerto 6 rod.; moral 6 rod. | igual a sppr112 |  |
| Maldição | sppr112 | aerbod01, aerie e mais 76 | 1 | invocação | 9 | 40 | não | sim | acerto 6 rod.; moral 6 rod.; efeito 325 6 rod. | a própria magia |  |
| Maldição de Morte | spin813 | kryll | 7 | necromancia | 5 | 40 | não | não | matar | arquivo do jogo |  |
| Maldição de Morte | spin824 | dadrow10, dadrow11 e mais 77 | 7 | necromancia | 5 | 40 | não | não | só desenho e som | arquivo do jogo |  |
| Maldição de Selûne | spwi953 | dradee, dradee2 | 8 | evocação | 3 | 60 | Feitiço | sim | dano 20d6 | a própria magia |  |
| Maldição Debilitante | spin919 | jahei12b, jaheir11 e mais 3 | 0 | - | 3 | 100 | não | não | efeito 208 0.333333 rod.; efeito 18 0.333333 rod.; curar+8; Força 1200 rod.; efeito 10 1200 rod.; efeito 18 1200 rod.; ... | arquivo do jogo |  |
| Maldição Maior | balth07 | balth | 4 | encantamento | 0 | 30 | Feitiço -2 | sim | salvamento 40 rod.; efeito 34 40 rod.; efeito 35 40 rod.; efeito 36 40 rod.; efeito 37 40 rod.; lentidão 2 rod. | igual a spwi412 |  |
| Maldição Maior | spwi412 | 41ondabo, 53majras e mais 287 | 4 | encantamento | 4 | 50 | não | sim | salvamento 40 rod.; efeito 34 40 rod.; efeito 35 40 rod.; efeito 36 40 rod.; efeito 37 40 rod. | a própria magia |  |
| Mancha do Matador | melis03 | finmel01 | 0 | - | 0 | 100 | não | não | efeito 177 400 rod. | arquivo do jogo |  |
| Manto | spwi708 | 50limha, 62saabl1 e mais 161 | 7 | abjuração | 1 | 1 | não | sim | efeito 120 4 rod.; efeito 233 4 rod. | a própria magia |  |
| Manto Melhorado | spwi808 | 25spell, 50limha e mais 146 | 8 | abjuração | 1 | 1 | não | sim | efeito 120 4 rod.; efeito 233 4 rod. | a própria magia |  |
| Martelo Espiritual | spin113 | alynar, amelm01 e mais 32 | 1 | evocação | 1 | 1 | não | sim | efeito 326; efeito 111 23 rod. | igual a sppr213 |  |
| Martelo Espiritual | sppr213 | 41clerif, 41clerim e mais 276 | 2 | evocação | 5 | 1 | não | sim | efeito 326; efeito 111 23 rod. | a própria magia |  |
| Martelo Espiritual (lançado anteriormente) | dwsp213 | acolyte1, acolyte2 e mais 107 | 2 | evocação | 5 | 1 | não | sim | efeito 326; efeito 111 23 rod. | arquivo do jogo |  |
| Matar os Vivos | sppr511 | 50barsh, 50barshh e mais 132 | 5 | necromancia | 1 | 1 | não | não | efeito 326; efeito 111 3 rod. | a própria magia |  |
| Medo | bddragg2 | bdhalat, bdhalat2 e mais 1 | 0 | - | 1 | 320 | Morte -4; Petrificação -4 | sim | efeito 146; efeito 93 | arquivo do jogo |  |
| Medo | ohrfear | ohrshad1, ohrshad2 e mais 2 | 1 | invocação | 4 | 30 | Feitiço | sim | medo 11 rod. | arquivo do jogo |  |
| Medo | spin981 | 61ypblar, 61ypfigr e mais 28 | 1 | encantamento | 0 | 40 | Feitiço | sim | efeito 172; efeito 171 1.33333 rod.; medo 3 rod. | arquivo do jogo |  |
| Medo das Chamas | spin559 | golbur01 | 0 | - | 1 | 320 | Feitiço -4 | sim | medo 4 rod. | arquivo do jogo |  |
| Medo de Demônio | spin890 | dbonef01, deaddem1 e mais 16 | 9 | - | 1 | 30 | Feitiço | não | medo 2 rod. | arquivo do jogo |  |
| Medo de Dragão | ohbdrag2 | ohbdrag1, ohbdrag2 e mais 1 | 1 | - | 1 | 100 | Feitiço | não | medo 10 rod.; efeito 106 10 rod. | arquivo do jogo |  |
| Medo de Dragão | spin895 | bazdra02, bazdra03 e mais 21 | 0 | - | 1 | 320 | Feitiço -4 | não | acerto 10 rod.; medo 10 rod. | arquivo do jogo |  |
| Medo de Vampiro | spin882 | bodvam01, bodvam02 e mais 60 | 1 | - | 1 | 60 | Feitiço -4 | não | efeito 326; efeito 172; efeito 171 2 rod.; medo 2 rod.; acerto 2 rod. | arquivo do jogo |  |
| Medo de Vampiro | uvd040 | bodvam01, bodvam02 e mais 60 | 1 | - | 0 | 100 | Feitiço -4 | não | medo 2 rod.; acerto 2 rod. | arquivo do jogo |  |
| Medo Fantasmagórico | bdgfear | bdettin, bdghostf e mais 4 | 1 | adivinhação | 4 | 30 | Feitiço +2 | sim | medo 7 rod.; efeito 10 7 rod.; Força 7 rod. | arquivo do jogo |  |
| Mente Inviolável | iwpr716 | 63madan, 63madan2 e mais 1 | 7 | abjuração | 10 | 1 | não | sim | imunidade 140 rod. | igual a sppr734 |  |
| Mente Inviolável | sppr734 | ammajira, daqilue e mais 28 | 7 | abjuração | 9 | 30 | não | sim | imunidade 200 rod.; efeito 106 200 rod.; efeito 161; moral 200 rod. | a própria magia |  |
| Mente Inviolável (lançado anteriormente) | dwsp734 | ammajira, daqilue e mais 28 | 7 | abjuração | 9 | 30 | não | sim | imunidade 200 rod.; efeito 106 200 rod.; efeito 161; moral 200 rod. | arquivo do jogo |  |
| Mente Vazia | iwwi804 | 61prisi1 | 8 | abjuração | 10 | 10 | não | sim | imunidade 1200 rod. | igual a spwi801 |  |
| Mente Vazia | spwi801 | 63orricf, 64orrich e mais 2 | 8 | abjuração | 1 | 30 | não | sim | imunidade 1200 rod.; efeito 106 1200 rod.; efeito 161; moral 1200 rod. | a própria magia |  |
| Mente Vazia (lançado anteriormente) | dwsw801 | alhel, amarch01 e mais 104 | 8 | abjuração | 1 | 30 | não | sim | imunidade 1200 rod.; efeito 106 1200 rod.; efeito 161; moral 1200 rod. | arquivo do jogo |  |
| Mesmerismo | spin185 | bodvam01, bodvam02 e mais 58 | 1 | encantamento | 0 | 40 | Feitiço -4 | sim | efeito 172; efeito 171 1 rod.; enfraquecer a mente 8 rod. | arquivo do jogo |  |
| Metamorfose | spwi916 | amelm01, fciwdelm e mais 3 | 9 | transmutação | 9 | 1 | não | não | efeito 146 400 rod.; efeito 171; efeito 172 400 rod. | a própria magia |  |
| Meteoros Miúdos de Melf | dw#eneb | alhel, amcst04 e mais 426 | 3 | evocação | 3 | 1 | não | sim | efeito 111 | igual a spwi325 |  |
| Meteoros Miúdos de Melf | dw#melf | alhel, amcst04 e mais 357 | 3 | evocação | 3 | 1 | não | sim | efeito 111 | igual a spwi325 |  |
| Meteoros Miúdos de Melf | spwi325 | 00jabir, 00nur e mais 52 | 3 | evocação | 3 | 1 | não | sim | efeito 326; efeito 111 | a própria magia |  |
| Monstros das Sombras | spwi432 | arnwar09, jan10 e mais 4 | 4 | ilusão | 4 | 20 | não | sim | efeito 331 20 rod. | a própria magia |  |
| Monstros Meiossombras | ohrdemi | ohrshad1, ohrshad2 e mais 2 | 1 | invocação | 4 | 30 | não | não | efeito 140 0.5 rod.; efeito 177 11 rod. | arquivo do jogo |  |
| Monstros Semi-Sombras | spwi527 | imoen15, imoen211 e mais 2 | 5 | ilusão | 5 | 20 | não | sim | efeito 331 20 rod. | a própria magia |  |
| Mortalha de Fogo | idwi511 | malavon | 5 | evocação | 5 | 100 | Feitiço | sim | efeito 333 500 rod. | igual a spwi524 | 19 |
| Mortalha de Fogo | idwi511x | malavon | 5 | evocação | 5 | 100 | não | sim | dano 1d8 0.5 rod. | igual a spwi524 |  |
| Mortalha de Fogo | idwi511y | malavon | 5 | evocação | 5 | 100 | Feitiço | sim | dano 1d6 0.5 rod.; efeito 146 1.16667 rod. | igual a spwi524 |  |
| Mortalha de Fogo | iwwi511 | 00jabir, 00nur e mais 15 | 5 | evocação | 5 | 100 | Feitiço | sim | efeito 333 500 rod. | igual a spwi524 | 19 |
| Mortalha de Fogo | iwwi511x | 00jabir, 00nur e mais 15 | 5 | evocação | 5 | 100 | não | sim | dano 3d6 0.5 rod. | igual a spwi524 |  |
| Mortalha de Fogo | iwwi511y | 00jabir, 00nur e mais 15 | 5 | evocação | 5 | 100 | Feitiço | sim | dano 1d6 0.5 rod.; efeito 146 1.16667 rod. | igual a spwi524 |  |
| Mortalha de Fogo | spwi524 | 51harsho, amcst04 e mais 61 | 5 | evocação | 5 | 100 | Feitiço | sim | imunidade; efeito 333 0.5 rod.; efeito 333 0.166667 rod.; efeito 333 1.5 rod.; efeito 333 2.5 rod.; efeito 333 3.5 rod.; ... | a própria magia |  |
| Mortalha de Fogo | uvmenc17 | malavon | 5 | evocação | 5 | 100 | Feitiço | sim | efeito 333 500 rod. | igual a spwi524 | 19 |
| Morte do Troll | spin700 | cdtroll2, dgtrol02 e mais 20 | 1 | - | 0 | 1 | não | não | efeito 18; curar+1 | arquivo do jogo |  |
| Morte Súbita | spin781 | suavatar | 1 | adivinhação | 1 | 100 | não | não | efeito 269 0.333333 rod.; matar | arquivo do jogo |  |
| Mudança de Forma | drshnl21 | drshnl11 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Mudança de Forma | spin540 | ysgp04 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Mudança de Forma | spin874 | cefald01, cefald02 e mais 1 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Mudança de Forma: Besouro Broca | cdidrbb | 20dereth, 20malara e mais 74 | 1 | - | 0 | 1 | não | não | efeito 172; efeito 111; efeito 171; curar+12; efeito 326 | arquivo do jogo |  |
| Mudança de Forma: Elemental da Terra | cdidree | 20dereth, 20malarh e mais 21 | 1 | - | 0 | 1 | não | não | efeito 172; efeito 111; efeito 171; curar+12; efeito 326 | arquivo do jogo |  |
| Mudança de Forma: Elemental da Água | cdidrwe | 20dereth, 40odea e mais 3 | 1 | - | 0 | 1 | não | não | efeito 172; efeito 111; efeito 171; curar+12; efeito 326 | arquivo do jogo |  |
| Mudança de Forma: Elemental do Fogo | cdidrfe | 20dereth, 20malara e mais 43 | 1 | - | 0 | 1 | não | não | efeito 172; efeito 111; efeito 171; curar+12; efeito 326 | arquivo do jogo |  |
| Mudança de Forma: Forma Gasosa | dw#vmgas | bodvam01, bodvam02 e mais 58 | 1 | - | 1 | 1 | não | não | efeito 297; mudar de forma 3 rod. | arquivo do jogo |  |
| Mudança de Forma: Forma Natural | bdfinhep | bdesseri, bdhepher e mais 1 | 1 | - | 1 | 1 | não | não | substituir | arquivo do jogo |  |
| Mudança de Forma: Forma Natural | dw#vmnrt | bodvam01, bodvam02 e mais 58 | 1 | - | 0 | 1 | não | não | efeito 297; mudar de forma 600000 rod. | arquivo do jogo |  |
| Mudança de Forma: Forma Natural | ohrshdr | ohryxtra | 1 | invocação | 1 | 1 | não | não | efeito 53 0.833333 rod. | arquivo do jogo |  |
| Mudança de Forma: Forma Natural | spin122 | amelm01, fciwdelm e mais 2 | 1 | - | 0 | 1 | não | não | efeito 146 | arquivo do jogo |  |
| Mudança de Forma: Forma Natural | spin123 | amelm01, fciwdelm e mais 2 | 1 | - | 0 | 1 | não | não | efeito 146 | arquivo do jogo |  |
| Mudança de Forma: Forma Natural | spin124 | amelm01, fciwdelm e mais 2 | 1 | - | 0 | 1 | não | não | efeito 146 | arquivo do jogo |  |
| Mudança de Forma: Forma Natural (Mudança de Forma) | spin150 | amelm01, fciwdelm e mais 3 | 1 | - | 0 | 1 | não | não | efeito 177; efeito 146 | arquivo do jogo |  |
| Mudança de Forma: Forma Natural (Transmutar Lançador) | dwplydr | bazdra02, bazdra03 e mais 15 | 1 | - | 0 | 1 | não | não | efeito 177; efeito 146 | arquivo do jogo |  |
| Mudança de Forma: Forma Natural (Transmutar Lançador) | spwi489 | amelm01, bdangath e mais 50 | 1 | - | 0 | 1 | não | não | efeito 177; efeito 146 | a própria magia |  |
| Mudança de Forma: Homem-lobo Maior | spin155 | bdtarget | 1 | - | 0 | 1 | não | não | efeito 146; efeito 111 | arquivo do jogo |  |
| Mudança de Forma: Lobo | spcl612 | bdccsol5, bdcru08d e mais 9 | 1 | - | 0 | 1 | não | não | efeito 146; efeito 111; efeito 326 | arquivo do jogo |  |
| Mudança de Forma: Lobo | spin110 | amelm01, fciwdelm e mais 2 | 1 | - | 1 | 1 | não | não | efeito 146; efeito 111 | arquivo do jogo |  |
| Mudança de Forma: Lobo da Neve | cdidrww | 20dereth, 20malara e mais 86 | 1 | - | 0 | 1 | não | não | efeito 172; efeito 111; efeito 171; curar+12; efeito 326 | arquivo do jogo |  |
| Mudança de Forma: Rato | dw#vmrat | bodvam01, bodvam02 e mais 58 | 1 | - | 1 | 1 | não | não | efeito 297; mudar de forma 3 rod. | arquivo do jogo |  |
| Mudança de Forma: Urso Marrom | spcl611 | bdccsol5, bdcru08d e mais 9 | 1 | - | 0 | 1 | não | não | efeito 146; efeito 111; efeito 326 | arquivo do jogo |  |
| Mudança de Forma: Urso Marrom | spin107 | amelm01, fciwdelm e mais 2 | 0 | - | 1 | 1 | não | não | efeito 146; efeito 111 | arquivo do jogo |  |
| Mudança de Forma: Urso Negro | spcl613 | bdccsol5, bdcru08d e mais 9 | 1 | - | 0 | 1 | não | não | efeito 146; efeito 111; efeito 326 | arquivo do jogo |  |
| Mudança de Forma: Urso Negro | spin111 | alynar, amelm01 e mais 28 | 1 | - | 1 | 1 | não | não | efeito 146; efeito 111 | arquivo do jogo |  |
| Mudança de Forma: Urso Polar | cdidrpb | 20dereth, 20malara e mais 58 | 1 | - | 0 | 1 | não | não | efeito 172; efeito 111; efeito 171; curar+12; efeito 326 | arquivo do jogo |  |
| Mudança para Matador | ohbbclt4 | ohbbclt4 | 1 | - | 1 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| Mudança para Matador | spin822 | bdcccor, bdschae2 e mais 3 | 1 | - | 1 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| Mudar Frango | spin884 | c#stlmst, elmin1 e mais 3 | 1 | - | 1 | 50 | não | sim | efeito 53 16.5 rod. | arquivo do jogo |  |
| Muralha de Fogo | iwpr427 | 60heart | 4 | evocação | 4 | 100 | Sopro | sim | dano 2d6+20; efeito 326 | igual a sppr528 |  |
| Murchamento Horrendo de Abi-Dalzim | idwi805 | kieran, vaarglan e mais 1 | 8 | necromancia | 8 | 40 | Feitiço | sim | dano 2d8 | igual a spwi812 |  |
| Murchamento Horrendo de Abi-Dalzim | spwi812 | 25spell, 60atala e mais 159 | 8 | necromancia | 8 | 40 | Feitiço | sim | dano 20d8 | a própria magia |  |
| Mão do Assassinato | balth05 | balth | 6 | - | 0 | 1 | não | não | efeito 301 1 rod. | arquivo do jogo |  |
| Mão Esmagadora de Bigby | spwi918 | bazdra01, gorapr e mais 15 | 9 | evocação | 9 | 35 | Morte -4 | sim | efeito 176 0.333333 rod.; efeito 177 0.333333 rod.; efeito 146 0.166667 rod.; dano 2d10 0.166667 rod.; efeito 185 0.166667 rod. | a própria magia |  |
| Mãos Flamejantes | spwi103 | 00jabir, 00nur e mais 290 | 1 | transmutação | 1 | 5 | Feitiço | sim | dano 1d3+20; efeito 165 0.0555556 rod. | a própria magia |  |
| Mãos Flamejantes | uvmenc27 | bptharde, ohbbclt4 e mais 4 | 1 | transmutação | 1 | 5 | Feitiço | sim | dano 1d3+2; efeito 165 0.0555556 rod. | igual a spwi103 |  |
| Neutralizar Veneno | sppr404 | 12nolan, 20sabrin e mais 315 | 4 | necromancia | 7 | 1 | não | sim | efeito 146; curar+10; efeito 326 | a própria magia |  |
| <NO TEXT> | cdlv3na | anomen10, anomen12 e mais 4 | 1 | - | 0 | 1 | não | não | efeito 177 | arquivo do jogo |  |
| <NO TEXT> | cdlv7na | anomen10, anomen12 e mais 4 | 1 | - | 0 | 1 | não | não | efeito 177 | arquivo do jogo |  |
| <NO TEXT> | dw#nprun | bodhi2, c6bodhi e mais 5 | 0 | - | 0 | 0 | não | não | efeito 221 | arquivo do jogo |  |
| <NO TEXT> | dw#proun | drienn, naaman | 0 | - | 0 | 0 | não | sim | efeito 100 100 rod. | arquivo do jogo |  |
| <NO TEXT> | ohnwand1 | ohbszass, ohnszass | 1 | - | 0 | 100 | Feitiço -4 | sim | efeito 146 3.83333 rod.; prender 4 rod.; dano 1d6+1; efeito 146 1 rod. | arquivo do jogo |  |
| <NO TEXT> | ohnwandx | ohbszass, ohnszass | 1 | - | 0 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| <NO TEXT> | ohwi212 | bdguar57, bdguar58 e mais 1 | 2 | ilusão | 1 | 1 | não | sim | efeito 119 | arquivo do jogo |  |
| <NO TEXT> | ohwi311 | bdguar57, bdguar58 e mais 2 | 3 | abjuração | 3 | 1 | não | sim | efeito 83 50 rod.; efeito 156 50 rod. | arquivo do jogo |  |
| <NO TEXT> | ohwi408 | amelm01, jatermin | 4 | transmutação | 1 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| Nuvem Assassina | spin170 | demosum1, gorwom03 e mais 1 | 1 | evocação | 5 | 40 | Morte -4 | sim | efeito 326; dano 1d10; matar; efeito 177 10 rod.; efeito 172; efeito 171 5 rod. | igual a spwi502 |  |
| Nuvem Assassina | spin673 | behgas01 | 5 | evocação | 1 | 40 | Morte -4 | sim | efeito 326; dano 1d10; matar | igual a spwi502 |  |
| Nuvem Assassina | spwi502 | 41oriaes, 61izbel2 e mais 107 | 5 | evocação | 5 | 40 | Morte -4 | sim | efeito 326; dano 1d10; matar; efeito 177 10 rod. | a própria magia |  |
| Nuvem Assassina | uvd036 | demosum1, gorwom03 e mais 1 | 1 | evocação | 0 | 100 | Morte -4 | sim | dano 1d10; matar | igual a spwi502 |  |
| Nuvem Assassina | uvd039 | behgas01 | 5 | evocação | 0 | 100 | Morte -4 | sim | dano 1d10; matar | igual a spwi502 |  |
| Nuvem Assassina | uvd057 | 41oriaes, 61izbel2 e mais 107 | 5 | evocação | 0 | 100 | Morte -4 | sim | dano 1d10; matar | igual a spwi502 |  |
| Nuvem da Decomposição | idin992 | zombiel | 1 | geral | 0 | 1 | Morte | sim | matar; sono 3 rod.; Força 10 rod.; efeito 15 10 rod.; efeito 6 10 rod.; acerto 10 rod.; ... | arquivo do jogo |  |
| Nuvem da Decomposição | iwin992 | 41sfdnd, 62fdnd e mais 1 | 1 | geral | 0 | 1 | Morte | sim | matar; sono 6 rod.; Força 10 rod.; efeito 15 10 rod.; efeito 6 10 rod.; acerto 10 rod.; ... | arquivo do jogo |  |
| Nuvem de Gás | spin979 | golada01, goliro01 e mais 7 | 2 | - | 3 | 20 | Morte -2 | não | veneno 3 rod. | arquivo do jogo |  |
| Nuvem de Morcegos | ibodhi1 | c6bodhi, chevil08 | 7 | invocação | 0 | 160 | não | sim | efeito 272 3 rod.; efeito 146; efeito 146 1 rod.; efeito 146 2 rod.; efeito 233 3 rod. | arquivo do jogo |  |
| Nuvem de Morcegos | spin184 | bodvam01, bodvam02 e mais 58 | 1 | - | 0 | 60 | Sopro -4 | sim | efeito 172; efeito 171 100 rod.; efeito 272 7 rod.; efeito 233 7 rod.; acerto 7 rod.; armadura 7 rod. | arquivo do jogo |  |
| Nuvem de Pestilência | sppr422 | bdcaela2, viconi11 e mais 6 | 4 | transmutação | 7 | 100 | Sopro | sim | Força 10 rod.; efeito 15 10 rod.; dano+3; cegueira 10 rod.; efeito 177 10 rod. | a própria magia |  |
| Nuvem Fedorenta | spin940 | elemep01, mepooz01 | 2 | evocação | 1 | 10 | Morte +2 | sim | sono 1.5 rod. | igual a spwi213 |  ABERTO: DURACAO QUEBRADA: sono 9 s |
| Nuvem Fedorenta | spwi213 | 21elfmge, 21xuki e mais 185 | 2 | evocação | 2 | 40 | Morte +2 | sim | sono 1.5 rod.; efeito 177 10 rod. | a própria magia |  |
| Nuvem Incendiária | spwi810 | 61izbela, amelm01 e mais 50 | 8 | evocação | 2 | 40 | Feitiço | sim | dano 20d4; efeito 177 10 rod. | a própria magia |  |
| Nuvem Ácida de Besouro | spin100 | bdbeetbm, bdbeetmh | 1 | - | 0 | 30 | não | não | dano 3d4; atordoar 5 rod.; surdez 7 rod. | arquivo do jogo |  |
| Nuvem Ácida de Besouro | spin135 | beetbomb, gisbomb e mais 2 | 1 | - | 0 | 100 | não | não | dano 3d4; atordoar 5 rod.; surdez 7 rod. | arquivo do jogo |  |
| Não Detecção | spwi310 | 11elytha, 50limha e mais 36 | 3 | abjuração | 3 | 1 | não | sim | efeito 69 2000 rod. | a própria magia |  |
| Não. Os djinn estão presos por uma maldição eterna, uma magia poderosa que nos impede de desobedecê-lo. Se não fosse essa compulsão, já o teríamos abatido como um touro. | cdhlysy2 | aerbod01, aerie10 e mais 11 | 1 | transmutação | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| Névoa Corrosiva de Malavon | idwi904 | malavon | 9 | evocação | 1 | 40 | não | não | dano 3d8 | igual a spwi937 |  |
| Névoa da Contração | sppr250 | bdmkhi7, bdogre05 e mais 3 | 2 | invocação | 2 | 30 | Morte | sim | dano 1d3; lentidão 1 rod.; efeito 177 10 rod. | a própria magia |  |
| Névoa da Morte | idin971 | rndwwolf, rwtwwolf e mais 3 | 1 | geral | 0 | 5 | Sopro | não | efeito 165 0.166667 rod.; dano 2d4; dano 1d4 | igual a spwi614 | 14 |
| Névoa da Morte | iwin971 | 40rwolfw, 41swtwlf e mais 1 | 1 | geral | 0 | 5 | Sopro | não | efeito 165 0.166667 rod.; dano 5d4; dano 3d4 | igual a spwi614 | 14 |
| Névoa da Morte | spwi614 | 50thvara, 53dropr e mais 72 | 6 | evocação | 6 | 40 | não | sim | dano+8; efeito 177; efeito 177 10 rod. | a própria magia |  |
| Olhar Aterrorizador | bdtgaze | bderinye, bdillaru | 1 | - | 0 | 100 | Varinha | não | medo 3 rod.; efeito 106 3 rod. | arquivo do jogo |  |
| Olhar Aterrorizante | ohbtgaze | ohbdev04 | 1 | - | 0 | 100 | Varinha | não | medo 3 rod.; efeito 106 3 rod. | arquivo do jogo |  |
| Olhar da Confusão | idin994 | cduh8004, rldumbh e mais 5 | 1 | geral | 0 | 100 | não | não | efeito 232 | arquivo do jogo |  |
| Olhar da Confusão | iwin994 | 41sbwht, 41sduhk e mais 6 | 1 | geral | 0 | 100 | não | não | efeito 232 | arquivo do jogo |  |
| Olhar de Cobra | spin784 | ohbmena5, snakeb01 | 1 | - | 1 | 40 | Petrificação | não | doença | arquivo do jogo |  |
| Olhar de Insanidade | insanity | demogor2, ohb5bhal | 8 | encantamento | 4 | 35 | Feitiço; Feitiço -2 | sim | efeito 146; efeito 37 10 rod.; resistência à magia 10 rod. | arquivo do jogo |  |
| Olhar Hipnotizador | beguile | demogor2, ohb5bhal | 6 | - | 3 | 40 | Feitiço -2 | sim | encantar 10 rod.; efeito 37 5 rod.; resistência à magia 5 rod. | arquivo do jogo |  |
| Olhar Mortal | bgin996 | abydem01, demnab02 e mais 6 | 8 | - | 0 | 100 | Morte | sim | prender 5 rod.; substituir 5 rod. | arquivo do jogo |  |
| Olhar Mortal | spin996 | abydem01, demnab01 e mais 10 | 1 | - | 0 | 100 | Morte | sim | prender 5 rod.; dano 1d8; efeito 172; efeito 171 | arquivo do jogo |  |
| Olhos do Carrasco | iwwi910 | 53malavo, 60atala e mais 3 | 9 | adivinhação | 1 | 1 | não | não | efeito 278 10 rod.; efeito 301 10 rod. | igual a spwi935 |  |
| Onda de Choque | ohbbclt0 | ohbbclt3, ohbbclt4 | 1 | - | 1 | 30 | Sopro -6 | não | efeito 235 0.333333 rod.; sono 0.333333 rod. | arquivo do jogo |  |
| Onda de Choque de Abazigal | spin531 | dragblue, dragpurp | 9 | necromancia | 8 | 1 | Feitiço -4 | sim | dano 4d10; sono 0.5 rod. | arquivo do jogo |  |
| Onda Esmagadora | sppr425 | amaran, cefald01 e mais 17 | 4 | evocação | 9 | 100 | Sopro | sim | dano 4d10; atordoar 1 rod.; sono 2 rod. | a própria magia |  |
| Oração | sppr316 | 53ginafd, 61alchem e mais 102 | 3 | invocação | 6 | 40 | não | não | efeito 146 | a própria magia |  |
| Ordem | sppr102 | 00sabisw, 11denham e mais 334 | 1 | encantamento | 1 | 35 | Feitiço | sim | efeito 326; sono 1 rod. | a própria magia |  |
| Ordem | uvd044 | 00sabisw, 11denham e mais 334 | 1 | encantamento | 0 | 100 | Feitiço | sim | sono 1 rod. | igual a sppr102 |  |
| Ordem Maior | sppr512 | 20emma, 53ecktar e mais 160 | 5 | encantamento | 1 | 35 | Feitiço | sim | sono 20 rod. | a própria magia |  |
| Ordens Caóticas | sppr508 | 61yaprie, 61yasumm e mais 139 | 5 | encantamento | 3 | 40 | não | sim | imunidade 200 rod.; efeito 233 200 rod. | a própria magia |  |
| Ordens Caóticas (lançado anteriormente) | dwsp508 | amtcler0, ar18prie e mais 71 | 5 | encantamento | 3 | 40 | não | sim | imunidade 200 rod.; efeito 233 200 rod. | arquivo do jogo |  |
| Oráculo | spwi515 | 11elytha, 50limha e mais 356 | 5 | adivinhação | 5 | 35 | não | não | efeito 220; efeito 177; efeito 221; efeito 146 | a própria magia |  |
| Pacto Sombrio | bdshpact | bdshsoul | 1 | - | 1 | 100 | não | sim | efeito 208; dano 8d3 | arquivo do jogo |  |
| Pacto Sombrio | idin997 | sevsoul, shadsoul e mais 1 | 1 | necromancia | 1 | 100 | não | não | dano 10d2 | arquivo do jogo |  |
| Palavra de Poder, Atordoar | spwi715 | 00sglb, 41glabre e mais 280 | 7 | invocação | 1 | 80 | não | sim | efeito 326; efeito 210 | a própria magia |  |
| Palavra de Poder, Atordoar | uvd061 | 00sglb, 41glabre e mais 280 | 7 | invocação | 0 | 100 | não | não | efeito 326 | igual a spwi715 |  |
| Palavra de Poder, Atordoar | uvd061a | 00sglb, 41glabre e mais 280 | 7 | invocação | 0 | 100 | não | sim | atordoar 9 rod.; atordoar 10 rod.; atordoar 11 rod.; atordoar 12 rod.; atordoar 13 rod.; atordoar 14 rod.; ... | igual a spwi715 |  |
| Palavra de Poder, Atordoar | uvd061b | 00sglb, 41glabre e mais 280 | 7 | invocação | 0 | 100 | não | sim | atordoar 6 rod.; atordoar 7 rod.; atordoar 8 rod. | igual a spwi715 |  |
| Palavra de Poder, Atordoar | uvd061c | 00sglb, 41glabre e mais 280 | 7 | invocação | 0 | 100 | não | sim | atordoar 4 rod. | igual a spwi715 |  |
| Palavra de Poder: Cegar | spwi815 | 41rengar, amelm01 e mais 95 | 8 | invocação | 1 | 80 | não | sim | cegueira 6 rod. | a própria magia |  |
| Palavra de Poder: Dormir | spwi220 | 41mystic, 41necrom e mais 233 | 2 | invocação | 1 | 40 | não | sim | efeito 326; palavra de poder: sono | a própria magia |  |
| Palavra de Poder: Dormir | uvd054 | 41mystic, 41necrom e mais 233 | 2 | invocação | 0 | 100 | não | sim | sono 5 rod. | igual a spwi220 |  |
| Palavra de Poder, Matar | spwi912 | 60atala, 62mdarf e mais 99 | 9 | invocação | 1 | 80 | não | sim | efeito 326; efeito 209 | a própria magia |  |
| Palavra de Poder, Matar | uvd066 | 60atala, 62mdarf e mais 99 | 9 | invocação | 0 | 100 | não | sim | matar | igual a spwi912 |  |
| Palavra de Poder: Silenciar | spwi612 | 60inhatr, 61izbela e mais 269 | 6 | invocação | 1 | 80 | não | sim | silêncio 7 rod. | a própria magia |  |
| Palavra Profana | sppr715 | 60ojaiha, 61thoras e mais 58 | 7 | invocação | 1 | 1 | não | sim | efeito 326; matar; atordoar 10 rod.; lentidão 10 rod.; surdez 10 rod. | a própria magia |  |
| Palavra Profana | uvd048 | 60ojaiha, 61thoras e mais 58 | 7 | invocação | 0 | 100 | não | sim | matar; atordoar 10 rod.; lentidão 10 rod.; surdez 10 rod. | igual a sppr715 |  |
| Palavra Sagrada | sppr710 | 20emma, amelm01 e mais 28 | 7 | invocação | 1 | 1 | não | sim | efeito 326; matar; atordoar 10 rod.; lentidão 10 rod.; surdez 10 rod. | a própria magia |  |
| Palavra Sagrada | uvd047 | 20emma, amelm01 e mais 28 | 7 | invocação | 0 | 100 | não | sim | matar; atordoar 10 rod.; lentidão 10 rod.; surdez 10 rod. | igual a sppr710 |  |
| Palavra Secreta | spwi419 | amcarras, amelm01 e mais 234 | 4 | abjuração | 4 | 40 | não | não | efeito 230 | a própria magia |  |
| Palma Tremenda | spcl820 | ammgrd01, ammgrd02 e mais 114 | 1 | - | 0 | 1 | não | não | efeito 248 0.833333 rod.; efeito 282 0.833333 rod. | arquivo do jogo |  |
| Paralisar | spin990 | bazgau01, bdgauth e mais 32 | 1 | encantamento | 0 | 35 | Feitiço -1 | sim | efeito 172; efeito 171 1.33333 rod.; prender 20 rod. | arquivo do jogo |  |
| Paralisar | spin999 | abydem01, balor01 e mais 17 | 1 | - | 1 | 50 | Feitiço +1 | sim | prender 6 rod.; efeito 172; efeito 171 | arquivo do jogo |  |
| Paralisação de Dragoa Prateada | spin832 | dragsilv, udsilver | 6 | - | 3 | 30 | Sopro | não | atordoar 2 rod. | arquivo do jogo |  |
| Parar o Tempo | dw#rilts | gorgua01, gorgua03 | 9 | transmutação | 9 | 1 | não | sim | efeito 231 2 rod.; efeito 144 1 rod.; efeito 177 1 rod.; efeito 177 | igual a spwi909 | 4 |
| Parar o Tempo | dw#wish3 | dw#wish3 | 9 | transmutação | 5 | 1 | não | sim | efeito 231 12 rod.; efeito 144 6 rod.; efeito 188 4 rod.; efeito 282 4 rod.; efeito 177 6 rod.; efeito 177 | igual a spwi909 |  |
| Parar o Tempo | spwi909 | 25spell, 63orricf e mais 156 | 9 | transmutação | 9 | 1 | não | sim | efeito 231 6 rod.; efeito 144 3 rod.; efeito 177 3 rod.; efeito 177 | a própria magia |  |
| Parar o Tempo | spwish17 | ohnwish | 9 | transmutação | 0 | 1 | não | sim | efeito 231 12 rod.; efeito 144 6 rod.; efeito 188 4 rod.; efeito 282 4 rod.; efeito 177 6 rod.; efeito 177 | igual a spwi909 |  |
| Parede de Gelo | ohbicew | ohbdev03 | 1 | evocação | 1 | 40 | não | sim | dano 6d10; dano 3d10 | arquivo do jogo |  |
| Parede de Luz Lunar | iwpr423 | 20emma, 40odea | 1 | evocação | 7 | 100 | não | não | efeito 326 | igual a sppr427 |  |
| Parede de Luz Lunar | sppr427 | cernd10, cernd12 e mais 10 | 4 | evocação | 7 | 100 | não | sim | efeito 326 | a própria magia |  |
| Parede de Névoa | ohbwfog | ohbdrag1 | 1 | evocação | 1 | 30 | não | sim | cegueira 1.16667 rod. | arquivo do jogo |  |
| Passo da Sombra | spsd02 | bdccrec2, bdkorde4 e mais 14 | 1 | - | 1 | 1 | não | não | efeito 231 2.33333 rod.; efeito 144 1.16667 rod.; calar feitiços 1.16667 rod.; efeito 1 1.16667 rod. | arquivo do jogo |  |
| Pedra Incandescente | jwsiege | sarfakie | 1 | - | 1 | 100 | Feitiço | não | dano 5d10; sono 3 rod.; efeito 269 0.166667 rod. | arquivo do jogo |  |
| Pedra Mágica | sppr106 | 20emma, accalia e mais 135 | 1 | encantamento | 4 | 50 | não | sim | dano 1d4 | a própria magia |  |
| Pedra para Carne | spwi625 | bazpat01, bazpat02 e mais 12 | 6 | transmutação | 6 | 50 | não | não | efeito 43 | a própria magia |  |
| Pedra para Carne | uvmenc29 | chalpc01, chalpc02 e mais 14 | 6 | transmutação | 6 | 50 | não | não | efeito 43 | igual a spwi625 |  |
| Pele de Casca de Árvore | sppr202 | 11elytha, 12nolan e mais 369 | 2 | transmutação | 5 | 1 | não | sim | armadura 24 rod.; salvamento 24 rod.; efeito 34 24 rod.; efeito 35 24 rod.; efeito 36 24 rod.; efeito 282 24 rod. | a própria magia |  |
| Pele de Casca de Árvore (lançado anteriormente) | dwsp202 | amaran, archdr e mais 34 | 2 | transmutação | 5 | 1 | não | sim | armadura 24 rod.; salvamento 24 rod.; efeito 34 24 rod.; efeito 35 24 rod.; efeito 36 24 rod.; efeito 282 24 rod. | arquivo do jogo |  |
| Pele de Pedra | dw#ogrem | elemogre | 4 | transmutação | 1 | 1 | não | não | só desenho e som | igual a spwi408 |  |
| Pele de Pedra | melstone | demogor2, finmel01 e mais 1 | 8 | transmutação | 0 | 1 | não | não | só desenho e som | igual a spwi408 |  |
| Pele de Pedra | spin167 | dembal01, dembal02 e mais 18 | 1 | transmutação | 1 | 1 | não | não | efeito 172; efeito 171 3 rod. | igual a spwi408 |  |
| Pele de Pedra | spin694 | bazdra02, bazdra03 e mais 17 | 1 | transmutação | 0 | 1 | não | não | só desenho e som | igual a spwi408 |  |
| Pele de Pedra | spwi408 | 11elytha, 12nolan e mais 857 | 4 | transmutação | 1 | 1 | não | não | só desenho e som | a própria magia |  |
| Pele de Pedra (lançado anteriormente) | dwsw408 | alai, alhel e mais 472 | 4 | transmutação | 1 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| Peles de Ferro | sppr506 | 40ilium, 61yaprie e mais 78 | 5 | transmutação | 1 | 1 | não | não | só desenho e som | a própria magia |  |
| Peles de Ferro (lançado anteriormente) | dwsp506 | amaran, archdr e mais 29 | 5 | transmutação | 9 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| Pensamento Rígido | sppr311 | 20emma, 41bishop e mais 264 | 3 | encantamento | 5 | 35 | Feitiço | sim | confusão 10 rod. | a própria magia |  |
| Perdição | iwpr111 | 30gobsh1, 30orcsh1 e mais 53 | 1 | encantamento | 10 | 100 | Feitiço | sim | efeito 325 200 rod.; efeito 278 200 rod. | igual a sppr113 | 16 |
| Perdição | sppr113 | 30gobsh1, 31gobsh1 e mais 324 | 1 | transmutação | 9 | 25 | não | sim | acerto 10 rod.; salvamento 10 rod.; efeito 34 10 rod.; efeito 35 10 rod.; efeito 36 10 rod.; efeito 37 10 rod. | a própria magia |  |
| Perfurar Escudo | spwi805 | amelm01, baelot7 e mais 32 | 8 | abjuração | 8 | 40 | não | não | resistência à magia 20 rod.; efeito 230 | a própria magia |  |
| Perfurar Magia | dw#wndss | gormind, ohb3iren e mais 7 | 6 | abjuração | 6 | 40 | não | não | resistência à magia 12 rod.; efeito 230 | igual a spwi608 |  |
| Perfurar Magia | spwi608 | amelm01, ammag01 e mais 121 | 6 | abjuração | 6 | 40 | não | não | resistência à magia 20 rod.; efeito 230 | a própria magia |  |
| Perícia com Espada Longa | bdhaerpr | haer10, haer11 e mais 3 | 1 | - | 0 | 1 | não | não | efeito 233 | arquivo do jogo |  |
| Piada do Coringa: Confusão | ohbjoke1 | ohbjoker | 1 | - | 0 | 35 | não | não | confusão 10 rod. | arquivo do jogo |  |
| Piada do Coringa: Doença | ohbjoke3 | ohbjoker | 1 | - | 0 | 35 | não | não | doença 1200 rod. | arquivo do jogo |  |
| Piada do Coringa: Fraqueza | ohbjoke2 | ohbjoker | 1 | - | 0 | 35 | não | não | doença 1200 rod. | arquivo do jogo |  |
| Picada de Cobra | iwpr524 | 61yaprie, 61yasumm | 5 | transmutação | 5 | 1 | não | sim | efeito 111 20 rod. | igual a sppr333 |  |
| Pisão do Gigante | bpgiaqke | bpgiafir | 7 | transmutação | 0 | 60 | Morte -2 | não | efeito 269 0.333333 rod.; sono 1.33333 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: sono 8 s |
| Planta Cambaleante | iwpr723 | 63madan, 63madan2 e mais 1 | 7 | invocação | 10 | 100 | não | não | efeito 177 | arquivo do jogo |  |
| Poder Camaleônico | idin998 | albion, cdyucham e mais 15 | 1 | evocação | 0 | 1 | não | sim | armadura 280 rod. | arquivo do jogo |  |
| Poder Camaleônico | iwin998 | 60pbsorc, 60vifan1 | 1 | evocação | 0 | 1 | não | sim | armadura 280 rod. | arquivo do jogo |  |
| Poder Sagrado | ohtmps1 | kpchap01 | 1 | evocação | 1 | 1 | não | sim | acerto 20 rod.; efeito 18 20 rod.; Força 20 rod.; efeito 97 20 rod.; efeito 282 20 rod. | igual a sppr412 |  |
| Poder Sagrado | sppr412 | 41zack, 60hiephe e mais 85 | 4 | evocação | 6 | 1 | não | sim | acerto 20 rod.; efeito 18 20 rod.; Força 20 rod.; efeito 97 20 rod.; efeito 282 20 rod. | a própria magia |  |
| Porrete de Carvalho | sppr110 | aerbod01, aerie e mais 176 | 1 | transmutação | 2 | 1 | não | sim | efeito 326; efeito 111 24 rod. | a própria magia |  |
| Porrete de Metal Estelar | sppr424 | cernd10, cernd12 e mais 10 | 4 | invocação | 7 | 1 | não | sim | efeito 111 30 rod. | a própria magia |  |
| Porta das Sombras | spwi505 | 61izbel2, 61izbela e mais 505 | 5 | ilusão | 2 | 1 | não | sim | invisível 20 rod.; efeito 326 20 rod.; efeito 326 | a própria magia |  |
| Porta das Sombras (lançado anteriormente) | dwsw505 | alhel, amcarras e mais 223 | 5 | ilusão | 2 | 1 | não | sim | invisível 20 rod.; efeito 326 20 rod.; efeito 326 | arquivo do jogo |  |
| Porta Dimensional | bdddoorx | bdhamadc, bdhamadr e mais 2 | 1 | transmutação | 1 | 900 | não | não | invisível 0.166667 rod.; teleportar | igual a spwi402 |  |
| Porta Dimensional | dw#vmjum | bodvam01, bodvam02 e mais 58 | 4 | transmutação | 2 | 400 | não | sim | efeito 297; teleportar 0.166667 rod. | igual a spwi402 |  |
| Porta Dimensional | ohnddoor | ohnlanne | 1 | transmutação | 1 | 400 | não | sim | teleportar 0.166667 rod. | igual a spwi402 |  |
| Porta Dimensional | spin142 | cyspidph, dogblink e mais 18 | 1 | transmutação | 0 | 200 | não | não | efeito 172; efeito 171; teleportar | igual a spwi402 |  |
| Porta Dimensional | spin565 | garock, sendai3 | 4 | - | 0 | 200 | não | não | só desenho e som | igual a spwi402 | 7 |
| Porta Dimensional | spwi402 | 41nick, 60ccabal e mais 301 | 4 | transmutação | 1 | 400 | não | sim | teleportar 0.166667 rod. | a própria magia |  |
| Porta Dimensional | spwi994 | 40spiphs, dryadha e mais 2 | 4 | transmutação | 0 | 200 | não | não | teleportar | a própria magia |  |
| Porta Dimensional | spwi995 | baelot7, bdbanno e mais 36 | 4 | - | 0 | 200 | não | não | efeito 68 0.333333 rod. | a própria magia |  |
| Portal | bdbelhg1 | bdbelhif | 1 | invocação | 1 | 30 | não | não | efeito 331 400 rod. | arquivo do jogo |  |
| Portal | bdbelhg2 | bdbelhif | 1 | invocação | 1 | 30 | não | não | efeito 331 400 rod. | arquivo do jogo |  |
| Portal do Éter | sppr750 | bdbelhif | 7 | transmutação | 3 | 1 | não | sim | efeito 326; labirinto 5 rod. | a própria magia |  |
| Portão | spin548 | demogor2, ohb5bhal | 9 | - | 3 | 50 | não | não | curar+50; resistência à magia 3 rod.; efeito 177 400 rod. | igual a sppr703 | 23 |
| Portão | sppr703 | 62neoorc, 62neoorn e mais 30 | 7 | invocação | 5 | 30 | não | não | efeito 177 33.3333 rod. | a própria magia |  |
| Portão | spwi905 | 62mdarf, amelm01 e mais 19 | 9 | invocação | 9 | 30 | não | não | efeito 177 33 rod.; efeito 326; efeito 146 | a própria magia |  |
| Postura da Sombra! | balth10 | balth | 6 | ilusão | 4 | 1 | não | sim | invisível 5 rod.; invisível 10 rod.; armadura 2.5 rod. | arquivo do jogo |  |
| Postura Defensiva | spdwd02 | bdabibla, bdabigre e mais 149 | 1 | - | 0 | 1 | não | não | efeito 86 10 rod.; efeito 87 10 rod.; efeito 88 10 rod.; efeito 89 10 rod.; efeito 176 10 rod.; efeito 36 10 rod.; ... | arquivo do jogo |  |
| Postura Lunar! | balth02 | balth | 6 | - | 1 | 1 | não | não | salvamento 5 rod.; efeito 18 5 rod.; imunidade 5 rod.; efeito 282 5 rod.; efeito 310 5 rod. | arquivo do jogo |  |
| Postura Solar! | balth01 | balth | 6 | evocação | 3 | 40 | Feitiço | sim | efeito 146; dano 12d6; efeito 235 0.333333 rod.; dano 1d8 | arquivo do jogo |  |
| Praga de Insetos | sppr517 | 20dereth, 40odea e mais 71 | 5 | invocação | 5 | 40 | Sopro | sim | efeito 272 6 rod.; efeito 233 6 rod.; medo 1 rod. | a própria magia |  |
| Prender a Alma | bdgameov | bdangath, bdffwiz | 1 | - | 3 | 1 | não | não | efeito 165 20 rod. | arquivo do jogo |  |
| Prender a Alma | spin788 | demilich, hldemi | 9 | abjuração | 1 | 10 | Morte -5 | não | efeito 177; aprisionar | arquivo do jogo |  |
| Preço do Demônio: Constituição | spin861 | ppdemon | 1 | - | 1 | 50 | não | não | efeito 10 | arquivo do jogo |  |
| Preço do Demônio: Destreza | spin860 | ppdemon | 1 | - | 1 | 50 | não | não | efeito 15 | arquivo do jogo |  |
| Preço do Demônio: Inteligência | spin858 | ppdemon | 1 | - | 1 | 50 | não | não | efeito 19 | arquivo do jogo |  |
| Preço do Demônio: Sabedoria | spin859 | ppdemon | 1 | - | 1 | 50 | não | não | efeito 49 | arquivo do jogo |  |
| Produzir Chama | bdpflame | bdabibla, bdabigre e mais 10 | 1 | transmutação | 1 | 60 | Sopro | sim | dano 1d4+1; dano 1d2 1 rod.; dano 1d2 2 rod. | arquivo do jogo |  |
| Produzir Fogo | sppr418 | cernd10, cernd12 e mais 10 | 4 | transmutação | 7 | 40 | não | sim | dano 1d4+20 | a própria magia |  |
| Projetar Força | spin547 | gorgit, gorgith2 | 0 | abjuração | 0 | 30 | Feitiço -10; Sopro | não | efeito 177 0.333333 rod.; sono 0.5 rod.; dano 2d10+10 | arquivo do jogo |  |
| Projetar Imagem | spwi703 | amelm01, bpalueno e mais 23 | 7 | ilusão | 6 | 1 | não | sim | efeito 233 20 rod.; efeito 236 20 rod. | a própria magia |  |
| Projéteis Potentes de Mordenkainen | iwwi422 | 53dridwi, 53driwih e mais 33 | 4 | evocação | 4 | 100 | não | sim | dano 2d4; efeito 333 | igual a spwi429 |  |
| Projéteis Potentes de Mordenkainen | spwi429 | amfaheed, aran02 e mais 53 | 4 | evocação | 4 | 100 | não | sim | dano 2d4; efeito 333 | a própria magia |  |
| Projétil Mágico | balth06 | balth | 1 | evocação | 0 | 70 | não | sim | dano 2d2+1 | igual a spwi112 |  |
| Projétil Mágico | dw#brkin | bazdra02, bazdra03 e mais 76 | 1 | evocação | 1 | 60 | não | não | efeito 47 | igual a spwi112 | 3 |
| Projétil Mágico | spin962 | behdir01, firmon03 | 1 | evocação | 0 | 60 | não | sim | efeito 172; efeito 171 1.33333 rod.; dano 1d4+1 | igual a spwi112 |  |
| Projétil Mágico | spwi112 | 11elytha, 11phaen e mais 1132 | 1 | evocação | 1 | 60 | não | sim | dano 1d4+1 | a própria magia |  |
| Prole de Aranhas | spin172 | dw#senyl, gortan3 e mais 1 | 1 | invocação | 6 | 25 | não | não | efeito 177 24 rod.; efeito 172; efeito 171 3 rod. | igual a spwi423 |  |
| Prole de Aranhas | spwi423 | 41nick, 41zack e mais 215 | 4 | invocação | 6 | 25 | não | não | efeito 177 24 rod. | a própria magia |  |
| Proteção contra a Petrificação | spwi108 | 61izbel2, 61izbela e mais 28 | 1 | abjuração | 1 | 1 | não | sim | imunidade 50 rod. | a própria magia |  |
| Proteção contra Armas Mágicas | dw#misld | alhel, amfaheed e mais 18 | 6 | ilusão | 1 | 1 | não | sim | efeito 233 20 rod.; efeito 236 20 rod.; invisível 20 rod.; efeito 326 20 rod.; efeito 326 | igual a spwi611 | 4 |
| Proteção contra Armas Mágicas | spin168 | demosum1, gorwom03 e mais 1 | 1 | abjuração | 1 | 1 | não | sim | efeito 120 4 rod.; efeito 233 4 rod.; efeito 172; efeito 171 5 rod. | igual a spwi611 |  |
| Proteção contra Armas Mágicas | spin686 | bazdra02, dragblue e mais 5 | 1 | abjuração | 1 | 1 | não | sim | efeito 120 4 rod.; efeito 233 4 rod. | igual a spwi611 |  |
| Proteção contra Armas Mágicas | spwi611 | 25spell, 62saabl1 e mais 344 | 6 | abjuração | 1 | 1 | não | sim | efeito 120 4 rod.; efeito 233 4 rod. | a própria magia |  |
| Proteção contra Armas Normais | spwi511 | 11elytha, 12nolan e mais 207 | 5 | abjuração | 2 | 1 | não | sim | efeito 120 20 rod. | a própria magia |  |
| Proteção contra Eletricidade | spwi512 | 61izbel2, 61izbela e mais 42 | 5 | abjuração | 5 | 1 | não | sim | efeito 29 200 rod. | a própria magia |  |
| Proteção contra Eletricidade (lançado anteriormente) | dwsw512 | bazdra01, gromg08 e mais 4 | 5 | abjuração | 5 | 1 | não | sim | efeito 29 200 rod. | arquivo do jogo |  |
| Proteção contra Energia | spwi803 | amelm01, bdcoldh e mais 38 | 8 | abjuração | 8 | 1 | não | sim | efeito 28 20 rod.; efeito 29 20 rod.; efeito 30 20 rod.; efeito 84 20 rod.; efeito 85 20 rod.; efeito 31 20 rod.; ... | a própria magia |  |
| Proteção contra Energia Mágica | spwi606 | amelm01, amlich01 e mais 61 | 6 | abjuração | 6 | 1 | não | sim | efeito 31 200 rod.; efeito 233 200 rod. | a própria magia |  |
| Proteção contra Energia Mágica (lançado anteriormente) | dwsw606 | amlich01, bazdra01 e mais 41 | 6 | abjuração | 6 | 1 | não | sim | efeito 31 200 rod.; efeito 233 200 rod. | arquivo do jogo |  |
| Proteção contra Frio | spwi320 | amelm01, bazdra01 e mais 77 | 3 | abjuração | 3 | 1 | não | sim | efeito 146; efeito 28 200 rod. | a própria magia |  |
| Proteção contra Frio (lançado anteriormente) | dwsw320 | bazdra01, c6elven2 e mais 62 | 3 | abjuração | 3 | 1 | não | sim | efeito 146; efeito 28 200 rod. | arquivo do jogo |  |
| Proteção contra Morte | sppr409 | 61ryhpr1, 61ryhpr2 e mais 134 | 4 | necromancia | 1 | 25 | não | sim | imunidade 200 rod.; efeito 282 180 rod. | a própria magia |  |
| Proteção contra Morte (lançado anteriormente) | dwsp409 | sahamb03, sahamb06 | 4 | necromancia | 1 | 25 | não | sim | imunidade 200 rod.; efeito 282 180 rod. | arquivo do jogo |  |
| Proteção Contra Mortos | iwpr516 | 61yaprie, 61yasumm | 5 | necromancia | 7 | 1 | não | sim | efeito 334 10 rod. | igual a sppr521 |  |
| Proteção Contra Mortos | sppr521 | aerie, aerie10 e mais 12 | 5 | necromancia | 7 | 1 | não | sim | efeito 334 | a própria magia |  |
| Proteção contra o Bem | bdcaela1 | bdcaela2, bdcaela3 e mais 1 | 1 | abjuração | 1 | 1 | não | sim | efeito 233 10 rod.; efeito 219 10 rod. | arquivo do jogo |  |
| Proteção contra o Bem | ohbprog | ohbcel01, ohbcel02 e mais 5 | 1 | abjuração | 1 | 1 | não | sim | efeito 233 10 rod.; efeito 219 10 rod. | arquivo do jogo |  |
| Proteção contra o Bem, Raio de 3m | ohbprog1 | ohbcel01, ohbcel02 e mais 2 | 1 | abjuração | 1 | 1 | não | sim | efeito 233 200 rod.; efeito 219 200 rod. | arquivo do jogo |  |
| Proteção contra o Bem, Raio de 3m | ohprgd10 | ohhraffi | 4 | abjuração | 7 | 15 | não | sim | efeito 100 200 rod.; efeito 219 200 rod. | arquivo do jogo |  |
| Proteção contra o Fogo | sppr306 | 41barsha, 41clerif e mais 162 | 3 | abjuração | 6 | 1 | não | sim | efeito 84 23 rod.; efeito 30 23 rod. | a própria magia |  |
| Proteção contra o Fogo | spwi319 | alhel, amelm01 e mais 136 | 3 | abjuração | 3 | 1 | não | sim | efeito 146; efeito 30 200 rod. | a própria magia |  |
| Proteção contra o Fogo (lançado anteriormente) | dwsp306 | chgood09, daqilue e mais 22 | 3 | abjuração | 6 | 1 | não | sim | efeito 84 23 rod.; efeito 30 23 rod. | arquivo do jogo |  |
| Proteção contra o Fogo (lançado anteriormente) | dwsw319 | alhel, amlich01 e mais 97 | 3 | abjuração | 3 | 1 | não | sim | efeito 146; efeito 30 200 rod. | arquivo do jogo |  |
| Proteção contra o Mal | spcl213 | 20kntvir, 20kris e mais 132 | 1 | abjuração | 1 | 1 | não | sim | efeito 233 10 rod.; efeito 219 10 rod.; efeito 100 10 rod. | igual a sppr107 |  |
| Proteção contra o Mal | spin121 | ajanti, ajanti4 e mais 41 | 1 | abjuração | 4 | 1 | não | sim | efeito 233 10 rod.; armadura 10 rod.; imunidade 10 rod.; salvamento 10 rod.; efeito 34 10 rod.; efeito 35 10 rod.; ... | igual a sppr107 |  |
| Proteção contra o Mal | sppr107 | 12nolan, 20kris e mais 235 | 1 | abjuração | 4 | 1 | não | sim | efeito 233 60 rod.; efeito 219 60 rod.; efeito 100 60 rod. | a própria magia |  |
| Proteção contra o Mal | spwi113 | 11elytha, 50limha e mais 177 | 1 | abjuração | 1 | 1 | não | sim | efeito 233 40 rod.; efeito 219 40 rod.; efeito 100 40 rod. | a própria magia |  |
| Proteção contra o Mal, Raio de 3 m | sppr408 | 60ytprie, 61ryhpr1 e mais 157 | 4 | abjuração | 7 | 15 | não | sim | efeito 233 200 rod.; efeito 100 200 rod.; efeito 219 200 rod. | a própria magia |  |
| Proteção contra o Plano Negativo | spcl105 | ohb2dorn, ohgith03 | 0 | - | 0 | 1 | não | não | imunidade; efeito 282 | igual a sppr413 |  |
| Proteção contra o Plano Negativo | sppr413 | 61ryhpr1, 61ryhpr2 e mais 97 | 4 | abjuração | 3 | 30 | não | sim | imunidade 5 rod.; efeito 282 5 rod. | a própria magia |  |
| Proteção contra os Elementos | spwi702 | 40rangrc, 41bishop e mais 78 | 7 | abjuração | 7 | 1 | não | sim | efeito 28 20 rod.; efeito 29 20 rod.; efeito 30 20 rod.; efeito 84 20 rod.; efeito 85 20 rod.; efeito 233 20 rod. | a própria magia |  |
| Proteção contra Projéteis Normais | spra303 | bpbrng01, bpbwar01 e mais 38 | 3 | abjuração | 3 | 1 | não | sim | efeito 83 50 rod.; efeito 156 50 rod. | igual a spwi311 |  |
| Proteção contra Projéteis Normais | spwi311 | 11elytha, 12caball e mais 453 | 3 | abjuração | 3 | 1 | não | sim | efeito 83 50 rod.; efeito 156 50 rod. | a própria magia |  |
| Proteção contra Projéteis Normais (lançado anteriormente) | dwsw311 | alhel, amarch01 e mais 270 | 3 | abjuração | 3 | 1 | não | sim | efeito 83 50 rod.; efeito 156 50 rod. | arquivo do jogo |  |
| Proteção contra Raios | sppr407 | 41clerif, 41clerim e mais 112 | 4 | abjuração | 7 | 1 | não | sim | efeito 29 90 rod. | a própria magia |  |
| Proteção contra Ácido | spwi517 | 61izbel2, 61izbela e mais 44 | 5 | abjuração | 6 | 1 | não | sim | efeito 27 200 rod. | a própria magia |  |
| Proteção contra Ácido (lançado anteriormente) | dwsw517 | amlich01, chevil09 e mais 18 | 5 | abjuração | 6 | 1 | não | sim | efeito 27 200 rod. | arquivo do jogo |  |
| Punho Cerrado de Bigby | spwi818 | 60atala, 63buvai e mais 53 | 8 | evocação | 8 | 35 | Morte -2 | sim | efeito 176 0.333333 rod.; efeito 177 0.333333 rod.; efeito 146 0.166667 rod.; dano 3d6 0.166667 rod.; efeito 185 0.166667 rod. | a própria magia |  |
| Punho de Dragão | balth03 | balth | 6 | - | 0 | 1 | não | não | efeito 248 2 rod. | arquivo do jogo |  |
| Punhos de Fogo | spcl238 | bdcru108, bdcult01 e mais 35 | 1 | - | 1 | 1 | não | sim | efeito 248 5 rod. | arquivo do jogo |  |
| Pânico | bdfear | bdogre1d, bdogrem | 1 | - | 0 | 100 | não | não | medo 5 rod.; efeito 106 5 rod. | arquivo do jogo |  |
| Pânico | bdpanic | bdbart0_, bdgarric | 9 | - | 1 | 30 | não | não | medo 3.33333 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: medo 20 s |
| Pó Brilhante | spwi224 | alhel, amcarras e mais 284 | 2 | invocação | 2 | 20 | Feitiço | sim | cegueira 4 rod.; efeito 146 | a própria magia |  |
| Pó de Duende | sppr516 | bpapple, bpbpre01 e mais 12 | 5 | transmutação | 9 | 1 | não | sim | invisível 1200 rod. | a própria magia |  |
| Pó de Gelo | uvmenc44 | gpmage1, slmage2 | 4 | evocação | 0 | 40 | não | sim | efeito 30 1 rod. | arquivo do jogo |  |
| Pó de Vidro | spin935 | bdshkfam, bpmpdu01 e mais 31 | 1 | evocação | 1 | 15 | Sopro | sim | efeito 177 5 rod. | arquivo do jogo |  |
| Queda de Belhifet | idin973 | belhif | 1 | geral | 0 | 100 | não | não | matar | arquivo do jogo |  |
| Raio | cdstaf12 | chsam01, chsam02 e mais 4 | 3 | evocação | 3 | 100 | Feitiço | sim | dano 10d6; atordoar 5 rod. | igual a spwi308 |  |
| Raio | ohbwi308 | ohbdev02 | 1 | evocação | 1 | 100 | Feitiço | sim | dano 5d6 | igual a spwi308 |  |
| Raio | spcl722 | bparty5_, dorotea e mais 2 | 3 | evocação | 3 | 100 | Feitiço | sim | dano 10d6 | igual a spwi308 |  |
| Raio | spdr301 | bperwen | 3 | evocação | 3 | 100 | Feitiço | sim | dano 10d6 | igual a spwi308 |  |
| Raio | spin579 | kobamp01 | 5 | evocação | 3 | 50 | Feitiço | sim | dano 5d6 | igual a spwi308 |  |
| Raio | spin932 | meplig01 | 2 | evocação | 1 | 50 | não | sim | dano 1d4; dano+2 | igual a spwi308 | 15 |
| Raio | spin933 | bdmepl01, bdmepsul e mais 2 | 3 | evocação | 1 | 50 | não | sim | dano 1d4 | igual a spwi308 | 15 |
| Raio | spin989 | bazgau01, bdgauth e mais 3 | 1 | evocação | 0 | 100 | Feitiço | sim | efeito 172; efeito 171 1.33333 rod.; dano 10d6 | igual a spwi308 |  |
| Raio | spwi308 | 21elfmge, 21xuki e mais 444 | 3 | evocação | 3 | 100 | Feitiço | sim | dano 10d6 | a própria magia |  |
| Raio | uvmenc35 | talmiss | 3 | evocação | 3 | 100 | Feitiço | sim | dano 10d6 | igual a spwi308 |  |
| Raio | uvmenc42 | hlkoshi | 3 | evocação | 3 | 100 | Feitiço | sim | dano 10d6 | igual a spwi308 |  |
| Raio Abrasador | iwpr113 | 20malara, 20rndmal e mais 5 | 1 | evocação | 4 | 100 | Feitiço | sim | dano 1d6+15; cegueira 3 rod.; dano+15 | igual a sppr115 |  |
| Raio Abrasador | sppr115 | amaran, archdr e mais 61 | 1 | evocação | 4 | 100 | Feitiço | sim | cegueira 3 rod.; efeito 326 | a própria magia |  |
| Raio Antimagia | spin186 | golbur01 | 1 | abjuração | 5 | 140 | não | não | efeito 172; efeito 171 2 rod.; dissipar; efeito 221 | arquivo do jogo |  |
| Raio Antimagia | spin550 | behhiv01, gorwom05 e mais 1 | 1 | abjuração | 0 | 140 | não | não | resistência à magia 1 rod.; efeito 144 1 rod.; efeito 146; imunidade 1 rod.; dissipar 0.166667 rod.; dissipar 0.333333 rod.; ... | arquivo do jogo |  |
| Raio Antimagia | spin992 | beheld01, behobs01 e mais 21 | 1 | abjuração | 0 | 140 | não | não | resistência à magia 1 rod.; efeito 144 1 rod.; efeito 146; imunidade 1 rod.; dissipar 0.166667 rod.; dissipar 0.333333 rod.; ... | arquivo do jogo |  |
| Raio Brilhante | bdcaela4 | bdcaela2, bdcaela3 e mais 1 | 1 | evocação | 1 | 40 | não | não | dano 5d6; efeito 177 | arquivo do jogo |  |
| Raio de Enfraquecimento | spwi221 | 11phaen, 12caball e mais 243 | 2 | encantamento | 2 | 40 | Feitiço | sim | Força 20 rod. | a própria magia |  |
| Raio de Morte | dw#besud | beheld01, behhiv01 e mais 22 | 7 | necromancia | 0 | 40 | não | sim | matar | arquivo do jogo |  |
| Raio de Morte | spin180 | behhiv01, gorwom05 e mais 1 | 1 | transmutação | 0 | 40 | Morte -2 | sim | efeito 172; efeito 171 1.33333 rod.; dano 2d8; matar | arquivo do jogo |  |
| Raio de Morte | spin991 | beheld01, behobs01 e mais 21 | 1 | transmutação | 0 | 40 | Morte | sim | efeito 172; efeito 171 1.33333 rod.; matar | arquivo do jogo |  |
| Raio de Queimadura | spin987 | behdir01, firmon03 | 1 | evocação | 0 | 15 | não | sim | efeito 172; efeito 171 1.33333 rod.; dano 3d6 | arquivo do jogo |  |
| Raio de Sol | sppr707 | amelm01, bazliz01 e mais 29 | 7 | evocação | 4 | 8 | não | sim | efeito 146; efeito 326 | a própria magia |  |
| Raio Frio | bdunslgu | bdunslgu | 1 | necromancia | 1 | 30 | Morte | sim | dano 2d12; lentidão 3 rod.; armadura 3 rod.; acerto 3 rod. | arquivo do jogo |  |
| Raio Rubi de Reversão | spwi704 | alhel, amarch01 e mais 113 | 7 | transmutação | 7 | 40 | não | não | efeito 230 | a própria magia |  |
| Raio Rubi de Reversão | uvmenc30 | ohnvgb | 7 | transmutação | 5 | 40 | não | não | efeito 230 | igual a spwi704 |  |
| Raio Solar | spcl236 | bdcru108, bdcult01 e mais 35 | 1 | - | 0 | 50 | não | sim | efeito 177; dano 5d8; efeito 140 0.166667 rod. | arquivo do jogo |  |
| Raio Solar da Alma | spcl239 | ohb1rasd, ohbdmnk1 e mais 18 | 1 | - | 1 | 30 | não | sim | efeito 177 100 rod.; efeito 146 | arquivo do jogo |  |
| Rajada do Matador | ch3away | chaldt01, chalin01 e mais 1 | 2 | - | 1 | 10 | Varinha | não | dano 2d10; efeito 235 0.5 rod.; dano 1d8; sono 0.666667 rod. | arquivo do jogo |  |
| Rajada Mágica | bdithtyl | bdithtyl | 1 | - | 0 | 60 | não | não | efeito 235 0.166667 rod.; dano 5d6 | arquivo do jogo |  |
| Rebento de Nuvens | sppr325 | cernd10, cernd12 e mais 19 | 3 | evocação | 6 | 100 | Feitiço | sim | dano 2d6; dano 2d3 | a própria magia |  |
| Recitação | sppr420 | aerie, aerie10 e mais 95 | 4 | abjuração | 7 | 40 | não | não | efeito 146 | a própria magia |  |
| Recordação Extraordinária | sppr611 | anomen10, anomen12 e mais 29 | 6 | transmutação | 9 | 1 | não | não | efeito 261 | a própria magia |  |
| Redemoinho | dgwhirl | finmel01 | 7 | abjuração | 1 | 100 | não | não | efeito 235 0.333333 rod.; sono 0.5 rod.; dano 1d6+1 0.333333 rod. | igual a sppr616 | 12 |
| Redemoinho | iwpr613 | 41sdji, 60heart | 6 | evocação | 9 | 100 | Sopro | sim | efeito 326; matar; dano 2d8; atordoar 2 rod. | igual a sppr616 |  ABERTO: SEM RM: atordoar |
| Redemoinho | sppr616 | cernd12, cernd13 e mais 6 | 6 | evocação | 9 | 100 | Sopro | sim | efeito 326; matar; dano 2d8; atordoar 2 rod. | a própria magia |  |
| Redemoinho | uvd022 | 41sdji, 60heart | 6 | evocação | 0 | 100 | Sopro | sim | matar; dano 2d8; atordoar 2 rod. | igual a sppr616 |  ABERTO: SEM RM: atordoar |
| Redemoinho | uvd046 | cernd12, cernd13 e mais 6 | 6 | evocação | 0 | 100 | Sopro | sim | matar; dano 2d8; atordoar 2 rod. | igual a sppr616 |  |
| Redemoinho de elemental do ar | spin973 | elair01, elairg01 e mais 22 | 9 | - | 1 | 20 | Feitiço | não | efeito 326; dano 2d8; matar | arquivo do jogo |  |
| Redemoinho de elemental do ar | uvd043 | elair01, elairg01 e mais 22 | 9 | - | 0 | 100 | Feitiço | não | dano 2d8; matar | arquivo do jogo |  |
| Regeneração | sppr711 | 53ginafd, 62saralo e mais 83 | 7 | necromancia | 7 | 1 | não | sim | regenerar 10 rod.; efeito 233 10 rod. | a própria magia |  |
| Regeneração de Troll | bliztrl | trolic04 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | cdtroll1 | cdtroll2 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | eletro01 | eletro03 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | kptrol13 | kptrol23 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | obsice01 | obsice11 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | pptroll1 | pptroll2 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin537 | hgtrl02 | 7 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin670 | rogtro02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin739 | trolsp02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin740 | trolsn02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin741 | trolsi02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin742 | trolgi02 | 7 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin743 | trolfr02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin744 | trolde02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin791 | trolic02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin847 | firamb05 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin849 | troll03 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin850 | dgtrol02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | spin955 | troll02 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração de Troll | torgal3 | torgal2 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| Regeneração (lançado anteriormente) | dwsp711 | daqilue, democler e mais 19 | 7 | necromancia | 7 | 1 | não | sim | regenerar 10 rod.; efeito 233 10 rod. | arquivo do jogo |  |
| Relâmpago Globular | iwwi525 | 61izbel2, 61izbela e mais 8 | 5 | evocação | 5 | 1 | não | sim | efeito 111 20 rod. | arquivo do jogo |  |
| Remover Magia | ohbwi302 | ohbcel01, ohbcel02 e mais 4 | 1 | abjuração | 1 | 40 | não | não | efeito 326; efeito 146; dissipar; efeito 177 | igual a spwi302 |  |
| Remover Magia | spin147 | dembal01, dembal02 e mais 62 | 1 | abjuração | 3 | 40 | não | não | efeito 326; efeito 146; dissipar; efeito 177; efeito 123; efeito 172; ... | igual a spwi302 |  |
| Remover Magia | spwi302 | 31gobsor, 31orcwd e mais 777 | 3 | abjuração | 3 | 40 | não | não | efeito 326; efeito 146; dissipar; efeito 177; efeito 123 | a própria magia |  |
| Remover Magia | uvd026 | ohbcel01, ohbcel02 e mais 4 | 1 | abjuração | 0 | 100 | não | não | efeito 146; dissipar; efeito 177 | igual a spwi302 |  |
| Remover Magia | uvd034 | dembal01, dembal02 e mais 62 | 1 | abjuração | 0 | 100 | não | não | efeito 146; dissipar; efeito 177; efeito 123 | igual a spwi302 |  |
| Remover Magia | uvd055 | 31gobsor, 31orcwd e mais 777 | 3 | abjuração | 0 | 100 | não | não | efeito 146; dissipar; efeito 177; efeito 123 | igual a spwi302 |  |
| Remover Maldição | sppr307 | aerbod01, aerie e mais 98 | 3 | abjuração | 6 | 1 | não | sim | efeito 26 | a própria magia |  |
| Remover Maldição | spwi410 | 11elytha, 41mystic e mais 29 | 4 | abjuração | 4 | 1 | não | sim | efeito 26 | a própria magia |  |
| Remover o Medo | spcl222 | bdasha03, bdbfor13 e mais 14 | 1 | abjuração | 1 | 30 | não | sim | moral; efeito 146; imunidade 50 rod.; efeito 106 50 rod. | igual a sppr108 |  |
| Remover o Medo | sppr108 | 12nolan, 41barsha e mais 547 | 1 | abjuração | 1 | 30 | não | sim | moral; efeito 146; imunidade 50 rod.; efeito 106 50 rod. | a própria magia |  |
| Remover Paralisia | sppr308 | 41rshamf, 41rshamm e mais 376 | 3 | abjuração | 6 | 150 | não | sim | efeito 146; efeito 163 | a própria magia |  |
| Renovação Completa | ohsmode1 | barbari2, bard2 e mais 12 | 1 | - | 0 | 1 | não | não | efeito 32; efeito 146; efeito 26; moral; Força; acerto; ... | arquivo do jogo |  |
| Renovação Sombria | ohbbclt1 | ohbbclt3, ohbbclt4 e mais 2 | 1 | - | 0 | 1 | não | não | curar+100; efeito 146 | arquivo do jogo |  |
| Repelir Mortos-vivos | sppr515 | aerie, aerie10 e mais 63 | 5 | abjuração | 5 | 1 | não | sim | efeito 177 11 rod. | a própria magia |  |
| Repelir Mortos-vivos | sppr515d | aerie, aerie10 e mais 63 | 5 | abjuração | 5 | 10 | não | sim | efeito 177 0.5 rod.; efeito 177 | igual a sppr515 | 25 |
| Resistir ao Fogo/Frio | sppr210 | aerbod01, aerie e mais 212 | 2 | transmutação | 5 | 1 | não | sim | efeito 146 | a própria magia |  |
| Resistir ao Medo | spwi210 | amelm01, bdandrus e mais 104 | 2 | abjuração | 1 | 30 | não | sim | moral; efeito 146; imunidade 50 rod.; efeito 106 50 rod. | a própria magia |  |
| Resistir à Magia | spcl904 | hprelate, ohdcru03 e mais 11 | 1 | transmutação | 0 | 1 | não | não | resistência à magia 4 rod. | arquivo do jogo |  |
| Resistência ao Medo | spcl104 | ohb2dorn, ohgith03 | 2 | - | 1 | 1 | não | não | efeito 106; efeito 146; moral; imunidade | arquivo do jogo |  |
| Resistência à Magia | sppr509 | 61yaprie, 61yasumm e mais 133 | 5 | transmutação | 9 | 1 | não | sim | resistência à magia 23 rod. | a própria magia |  |
| Resistência à Magia (lançado anteriormente) | dwsp509 | ammajira, ar18prie e mais 24 | 5 | transmutação | 9 | 1 | não | sim | resistência à magia 23 rod. | arquivo do jogo |  |
| Ressurreição | sppr712 | 40bdawn, 61prisi2 e mais 23 | 7 | necromancia | 9 | 30 | não | não | efeito 326 | a própria magia |  |
| Restauração Completa | bdrejuve | baelot7, dorn7 e mais 10 | 1 | - | 0 | 300 | não | não | efeito 43; efeito 146; dissipar; curar+100; efeito 316 | arquivo do jogo |  |
| Restauração Maior | dw#wish5 | dw#wish5 | 7 | necromancia | 5 | 0 | não | não | efeito 146; moral; efeito 93; curar+100 | igual a sppr713 |  |
| Restauração Maior | ohbresto | ohbwing | 1 | necromancia | 1 | 0 | não | não | efeito 146; moral; efeito 93; curar+100 | igual a sppr713 |  |
| Restauração Maior | sppr713 | 62saralo, 67toral e mais 21 | 7 | necromancia | 3 | 0 | não | não | efeito 146; moral; efeito 93; curar+100; efeito 326 | a própria magia |  |
| Restauração Menor | spbd003a | bdbf1, bdbf2 e mais 31 | 0 | - | 0 | 1000 | não | não | efeito 316 | igual a sppr417 |  |
| Restauração Menor | sppr417 | 53ginafd, 60nate e mais 115 | 4 | necromancia | 2 | 0 | não | não | efeito 146; efeito 93 | a própria magia |  |
| Retomar a Forma de Vampiro | spin811 | sarbat | 0 | - | 0 | 1 | não | não | substituir 0.166667 rod. | arquivo do jogo |  |
| Retomar a Forma de Vampiro | spin812 | c6bat | 0 | - | 0 | 1 | não | não | substituir 0.166667 rod. | arquivo do jogo |  |
| Retomar a Forma Humana | spin868 | cebear01 | 1 | - | 0 | 1 | não | não | efeito 146 | arquivo do jogo |  |
| Retribuição | ohbglov1 | ohbwing, ohbwing2 | 1 | - | 0 | 6 | não | não | dano 2d4 | arquivo do jogo |  |
| Revelar a Verdadeira Forma | bdffdopp | bdffdopp | 1 | - | 1 | 1 | não | não | substituir | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#dop7 | noblpa | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#dop71 | noblpa1 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#dop72 | noblpa2 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#dop73 | noblpa3 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#dop74 | noblpa4 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#dop75 | noblpa5 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#dopss | dopmer | 1 | - | 1 | 1 | não | não | substituir | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#dopzo | dopald, irlent e mais 1 | 1 | - | 1 | 1 | não | não | substituir | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#hdp7 | noblpa | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#hdp71 | noblpa1 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#hdp72 | noblpa2 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#hdp73 | noblpa3 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#hdp74 | noblpa4 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | dw#hdp75 | noblpa5 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | igual a spwi961 |  |
| Revelar a Verdadeira Forma | spwi961 | noblpa1 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | a própria magia |  |
| Revelar a Verdadeira Forma | spwi962 | noblpa2 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | a própria magia |  |
| Revelar a Verdadeira Forma | spwi963 | noblpa3 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | a própria magia |  |
| Revelar a Verdadeira Forma | spwi964 | noblpa4 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | a própria magia |  |
| Revelar a Verdadeira Forma | spwi965 | noblpa5 | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | a própria magia |  |
| Revelar a Verdadeira Forma | spwi990 | noblpa | 1 | - | 1 | 1 | não | não | substituir 0.166667 rod. | a própria magia |  |
| Revelar a Verdadeira Forma | spwi992 | dryadha, hamasu e mais 2 | 1 | - | 1 | 1 | não | não | substituir | a própria magia |  |
| Revelar a Verdadeira Forma | spwi993 | dopmer | 1 | - | 1 | 1 | não | não | substituir | a própria magia |  |
| Revelar o Oculto | ohbddeti | ohbdem03 | 1 | - | 0 | 100 | não | não | efeito 146; efeito 220; efeito 177; efeito 221 | arquivo do jogo |  |
| Ritual Sombrio | ohrshad | ohralor2 | 1 | invocação | 2 | 15 | não | não | só desenho e som | arquivo do jogo |  |
| Rochas Pontiagudas | sppr519 | cernd10, cernd12 e mais 7 | 5 | transmutação | 6 | 30 | Feitiço | não | dano 2d4; efeito 126 1 rod. | a própria magia |  |
| Rogar Maldição | ohbdemi | ohbdli01, ohbdli02 | 1 | abjuração | 1 | 30 | Feitiço -4 | não | efeito 283 | arquivo do jogo |  |
| Ruína | spwish23 | magetest | 1 | evocação | 0 | 50 | não | não | efeito 105 | arquivo do jogo |  |
| Salto Dimensional | spin500 | bddarskh, bdneothe | 1 | - | 0 | 400 | não | sim | teleportar 0.166667 rod. | arquivo do jogo |  |
| Saltos Frequentes de Lutzaen | iwin195 | 63isarn, 63isarn2 | 1 | transmutação | 1 | 400 | não | sim | teleportar 0.166667 rod. | arquivo do jogo |  |
| Sangue Ardente de Beltyn | idwi417 | cdpresio, presio | 4 | necromancia | 4 | 200 | não | sim | efeito 333 | igual a spwi422 |  |
| Sangue Ardente de Beltyn | iwwi417 | 00jabir, 00nur e mais 16 | 4 | necromancia | 4 | 200 | não | sim | efeito 333 | igual a spwi422 |  |
| Sangue Ardente de Beltyn | spwi422 | bpwylli2, cult2 e mais 22 | 4 | necromancia | 4 | 200 | não | sim | efeito 333 | a própria magia |  |
| Santuário | iwpr109 | 41bishop, 61lizsha e mais 2 | 1 | abjuração | 4 | 1 | não | sim | efeito 153 10 rod. | igual a sppr109 |  |
| Santuário | sppr109 | 41cathin, 41lysara e mais 384 | 1 | abjuração | 4 | 1 | não | sim | efeito 153 10 rod. | a própria magia |  |
| Sementes de Fogo | sppr606 | amelm01, arundel e mais 19 | 6 | invocação | 9 | 1 | não | sim | efeito 122 30 rod. | a própria magia |  |
| Sentença de Morte | idin135 | wvirgin, wvirginn | 1 | geral | 0 | 1 | Feitiço | sim | matar | arquivo do jogo |  |
| Sequenciador de Feitiços | dw#dt0 | dragred, dw#ysdra e mais 1 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#dt10 | gorsal | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#dt2 | dragblue | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#dt2b | dragblue, dragpurp | 1 | geral | 0 | 11 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#dt5 | bazdra02, dragbrow | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#dt7 | bazdra03, fsdragon | 1 | geral | 0 | 9 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#dt7b | bazdra03, fsdragon | 1 | geral | 0 | 9 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#dt8 | dragsilv, udsilver | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq0 | cutammag, gaius e mais 6 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq1 | demmag, dw#lich2 e mais 5 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq10 | amcarras, ar18mage e mais 7 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq11 | dadrow2, drow06 e mais 10 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq12 | gorlic01, ohnrwt3 e mais 3 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq13 | cowenf1, susuneer | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq14 | pwarden, tanwiz03 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq15 | dcowl1, l-mage01 e mais 1 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq16 | beheld01, illasera e mais 2 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq17 | flyfgt04, hldemi e mais 3 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq18 | arnfgt06, melsum06 e mais 5 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq19 | c6bguard, cederil e mais 4 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq2 | arnwar05, celich e mais 11 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq20 | cult2, dagmag01 e mais 4 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq22 | amsaemon, bazdra01 e mais 3 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq22b | amsaemon, dw#eldo4 e mais 2 | 1 | geral | 0 | 3 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq23 | ppsha | 1 | geral | 0 | 7 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq23b | ppsha | 1 | geral | 0 | 7 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq24 | dw#rrak3, firban01 e mais 4 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq24b | dw#rrak3, firban01 e mais 4 | 1 | geral | 0 | 3 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq25 | firmag01, liia e mais 2 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq25b | firmag01, liia e mais 2 | 1 | geral | 0 | 3 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq26 | firlch01, mage18y e mais 2 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq26b | firlch01, mage18y e mais 2 | 1 | geral | 0 | 4 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq27 | demosum4, dw#eldo3 e mais 6 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq27b | demosum4, dw#eldo3 e mais 6 | 1 | geral | 0 | 4 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq28 | hllayen, ppireni2 e mais 2 | 1 | geral | 0 | 2 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq28b | hllayen, ppireni2 e mais 2 | 1 | geral | 0 | 2 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq29 | breg01, halbaz e mais 4 | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq29b | breg01, halbaz e mais 4 | 1 | geral | 0 | 11 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq30 | dw#eldo1, grvlch01 e mais 4 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq31 | chsam01, cowenf4 e mais 5 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq31b | chsam01, cowenf4 e mais 5 | 1 | geral | 0 | 10 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq32 | bodtan, dw#odam2 e mais 2 | 1 | geral | 0 | 5 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq32b | bodtan, dw#odam2 e mais 2 | 1 | geral | 0 | 5 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq33 | aran02, o#hajan e mais 1 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq33b | aran02, o#hajan e mais 1 | 1 | geral | 0 | 8 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq34 | sargrd06, uddrow17 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq34b | sargrd06, uddrow17 | 1 | geral | 0 | 3 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq35 | bazeye01, bdturm03 e mais 6 | 1 | geral | 0 | 8 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq35b | bazeye01, bdturm03 e mais 6 | 1 | geral | 0 | 8 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq36 | alhel, amfaheed e mais 26 | 1 | geral | 0 | 11 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq36b | alhel, amfaheed e mais 26 | 1 | geral | 0 | 11 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq37 | amlich01, c6harp e mais 11 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq4 | chsam02, gmage14 e mais 2 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq41 | hgmag02, hlsion e mais 2 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq41b | hgmag02, hlsion e mais 2 | 1 | geral | 0 | 4 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi710 | 1 |
| Sequenciador de Feitiços | dw#sq5 | suadsaan | 1 | geral | 0 | 12 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq7 | amarch01, bheye e mais 7 | 1 | geral | 0 | 12 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq8 | degard, drofod02 e mais 7 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | dw#sq9 | arnwar06, bazeye02 e mais 5 | 1 | geral | 0 | 12 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi710 |  |
| Sequenciador de Feitiços | spwi710 | 50limha, 62saabl1 e mais 53 | 7 | evocação | 9 | 1 | não | não | efeito 257 | a própria magia |  |
| Sequenciador Menor | dw#dt11 | bazdra02, bazdra03 e mais 8 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#dt3 | dragblac, gorsal e mais 2 | 1 | geral | 0 | 5 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms0 | alai, alhel e mais 73 | 1 | geral | 0 | 5 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms0b | alai, alhel e mais 73 | 1 | geral | 0 | 5 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms1 | amcarras, bdprin e mais 33 | 1 | geral | 0 | 5 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms10 | aran02, bently e mais 54 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms11 | cowled, cuchol e mais 36 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms12 | dw#rrak4, hlshang e mais 1 | 1 | geral | 0 | 5 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms13 | bheye, dw#eldo1 e mais 2 | 1 | geral | 0 | 7 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms13b | davaeo | 1 | geral | 0 | 7 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms1b | amcarras, bdprin e mais 32 | 1 | geral | 0 | 5 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms2 | amcst04, arnwar05 e mais 40 | 1 | geral | 0 | 4 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms3 | arnfgt06, bazdra01 e mais 24 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms3b | arnfgt06, beheld01 e mais 23 | 1 | geral | 0 | 3 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms4 | cowenf3, dw#remg2 e mais 20 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms4b | cowenf3, dw#remg2 e mais 20 | 1 | geral | 0 | 3 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms5 | c6elf5, cowenf2 e mais 19 | 1 | geral | 0 | 10 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms5b | c6elf5, cowenf2 e mais 19 | 1 | geral | 0 | 10 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms6 | amarch01, angelo e mais 24 | 1 | geral | 0 | 7 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms6b | amarch01, angelo e mais 24 | 1 | geral | 0 | 7 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms7 | amtmag01, c6extr04 e mais 22 | 1 | geral | 0 | 7 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms7b | amtmag01, c6extr04 e mais 22 | 1 | geral | 0 | 7 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms8 | amlich01, arlin e mais 67 | 1 | geral | 0 | 9 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | dw#ms8b | amlich01, arlin e mais 67 | 1 | geral | 0 | 9 | não | não | efeito 172; efeito 171 240 rod.; imunidade 0.166667 rod.; efeito 189 0.166667 rod. | igual a spwi420 | 1 |
| Sequenciador Menor | dw#ms9 | arkion, arntra02 e mais 51 | 1 | geral | 0 | 3 | não | não | efeito 146; efeito 172; efeito 171 240 rod. | igual a spwi420 |  |
| Sequenciador Menor | spwi420 | aerie12, alai e mais 56 | 4 | evocação | 9 | 1 | não | não | efeito 257 | a própria magia |  |
| Serviçal Aéreo | dwap601 | ammajira, berkref e mais 48 | 6 | invocação | 9 | 20 | não | não | efeito 177 200 rod. | igual a sppr601 |  |
| Serviçal Aéreo | sppr601 | amelm01, ammajira e mais 134 | 6 | invocação | 9 | 20 | não | não | efeito 177 200 rod. | a própria magia |  |
| Seta da Glória | sppr612 | 50barsh, 50barshh e mais 30 | 6 | evocação | 9 | 40 | não | sim | efeito 177 | a própria magia |  |
| Silêncio, Raio 5 m | spin692 | dragred, dragsilv e mais 5 | 1 | transmutação | 5 | 80 | Feitiço -5 | sim | silêncio 40 rod. | igual a sppr211 |  |
| Silêncio, Raio 5 m | spin998 | abydem01, demnab01 e mais 13 | 8 | transmutação | 1 | 80 | Feitiço -5 | sim | silêncio 10 rod. | igual a sppr211 |  |
| Silêncio, Raio 5 m | sppr211 | 20emma, 30gobsh1 e mais 437 | 2 | transmutação | 5 | 80 | Feitiço -5 | sim | silêncio 40 rod. | a própria magia |  |
| Simulacro | dw#clone | ppireni1, ppireni2 | 8 | ilusão | 9 | 25 | não | não | efeito 236 | igual a spwi804 |  |
| Simulacro | spwi804 | 50limha, 62saabl1 e mais 21 | 8 | ilusão | 9 | 1 | não | sim | efeito 233 20 rod.; efeito 236 20 rod. | a própria magia |  |
| Soco Congelado | spdm105 | ohbdmnk1, ohbdmnk2 e mais 43 | 1 | necromancia | 1 | 1 | não | sim | efeito 248 10 rod. | arquivo do jogo |  |
| Sol Maior | spcl237 | bdcru108, bdcult01 e mais 35 | 4 | - | 1 | 40 | não | sim | efeito 30 23 rod.; efeito 84 23 rod.; efeito 233 23 rod.; efeito 177 23 rod. | arquivo do jogo |  |
| Sombras | spwi632 | arnwar09, ppcowled | 6 | ilusão | 6 | 50 | não | sim | efeito 331 20 rod. | a própria magia |  |
| Sono Profundo | bdgassa1 | bddausto | 1 | - | 0 | 30 | não | não | sono | arquivo do jogo |  |
| Sono Sepulcral | ibodhi6 | bodhi2, c6bodhi e mais 2 | 5 | encantamento | 0 | 35 | Feitiço | sim | sono 9 rod. | arquivo do jogo |  |
| Sopra Areia | spin942 | bpmpar01, mepair01 | 1 | - | 1 | 4 | não | não | dano 1d6; efeito 165 0.5 rod. | arquivo do jogo |  |
| Sopro de Dragão das Sombras | spin893 | dragshad, ohryxtra e mais 1 | 6 | - | 4 | 320 | Sopro | não | cegueira 1 rod.; drenar nível | arquivo do jogo |  |
| Sopro de Dragão de Topázio | ohbdrag1 | ohbdrag1, ohbdrag2 e mais 1 | 1 | - | 1 | 30 | Sopro | não | dano 12d6+12; Força 30 rod. | arquivo do jogo |  |
| Sopro de Dragão Fantasma | bddraggh | bdhalat, bdhalat2 e mais 1 | 1 | - | 3 | 15 | Sopro | não | efeito 93 | arquivo do jogo |  |
| Sopro de Dragão Negro | spin691 | dragblac, hdragred e mais 1 | 1 | - | 4 | 320 | Sopro | não | dano 24d4+12 | arquivo do jogo |  |
| Sopro de Dragão Verde | drgrbrht | bazdra03, fsdragon | 6 | - | 0 | 320 | Sopro | não | dano 24d6+12 | arquivo do jogo |  |
| Sopro de Dragão Verde | spin535 | bazdra03, bddrggry e mais 4 | 1 | - | 4 | 320 | não | não | só desenho e som | arquivo do jogo |  |
| Sopro de Dragão Verde Jovem | bgdgbrht | bddrggry, bdmorent e mais 2 | 0 | - | 0 | 320 | Sopro | não | dano 10d6; veneno 1.66667 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: veneno 10 s |
| Sopro de Dragão Vermelho | spin693 | dragred, dw#ysdra e mais 3 | 6 | - | 0 | 320 | Sopro | não | dano 24d10+12 | arquivo do jogo |  |
| Sopro de Dragão Vermelho | spin894 | dragred, dw#ysdra e mais 2 | 1 | - | 3 | 30 | não | não | só desenho e som | arquivo do jogo |  |
| Sopro de Fogo | iwhlhnd | 61xhelh1, 61xhelh2 e mais 3 | 1 | - | 1 | 7 | Sopro | não | efeito 165 0.166667 rod.; dano 2d6+6; efeito 326 | arquivo do jogo |  |
| Sopro de Fogo do Cão do Inferno | spin956 | hellho01, obsfir05 | 1 | - | 1 | 10 | Sopro | sim | dano+8 | arquivo do jogo |  |
| Sopro de Névoa Mental | iwin221 | 53mgolem | 1 | encantamento | 0 | 5 | Sopro +6 | sim | efeito 49 5 rod. | arquivo do jogo |  |
| Sopro de Ácido | ohrgrog | ohrtallu | 1 | - | 0 | 320 | Morte -4; Sopro | não | dano 11d6+12; sono 2 rod. | arquivo do jogo |  |
| Sopro do Dragão | spwi922 | amlich01, bazdra01 e mais 75 | 9 | - | 3 | 320 | Sopro | não | dano 20d10; efeito 177 0.333333 rod.; sono 0.5 rod. | a própria magia |  |
| Sopro Elétrico de Dragão Azul | spin597 | dragblue, dragpurp | 1 | - | 5 | 320 | Sopro | não | dano 24d10+6 | arquivo do jogo |  |
| Sopro Venenoso de Golem | idin991 | cyirong, golemiro | 1 | geral | 0 | 5 | Morte -4 | não | efeito 326; matar; dano 1d8 | arquivo do jogo |  |
| Sopro Ácido | bdmepwat | bdmephiw | 1 | - | 1 | 30 | Sopro | não | dano 2d4; dano 2d4 1 rod. | arquivo do jogo |  |
| Sopro Ácido | iwin225 | 60guardi | 1 | encantamento | 0 | 100 | Morte | não | dano 14d4 | arquivo do jogo |  |
| Sopro Ácido de Dragão Marrom | spin596 | bazdra02, dragbrow | 1 | - | 3 | 320 | Sopro | não | dano 24d6+18 | arquivo do jogo |  |
| Sorte | spwi209 | 61izbel2, 61izbela e mais 52 | 2 | encantamento | 2 | 15 | não | sim | efeito 277 3 rod.; efeito 276 3 rod.; efeito 275 3 rod.; efeito 92 3 rod.; efeito 91 3 rod.; efeito 90 3 rod.; ... | a própria magia |  |
| Sudário da Morte | ibodhi7 | c6bodhi, chevil08 | 4 | evocação | 4 | 1 | não | não | efeito 1 10000 rod.; efeito 102; efeito 28 10000 rod.; efeito 85 10000 rod.; efeito 233 10000 rod.; efeito 232 10000 rod. | arquivo do jogo |  |
| Sudário da Morte | ibodhi7d | c6bodhi, chevil08 | 4 | evocação | 3 | 1000 | não | sim | salvamento 6 rod.; efeito 34 6 rod.; efeito 35 6 rod.; efeito 36 6 rod.; efeito 37 6 rod.; dano 1d8+2 | arquivo do jogo |  |
| Sufocar | iwwi711 | 51harsho, 61izbela e mais 1 | 7 | transmutação | 7 | 100 | Sopro | sim | dano 4d8; efeito 1 4 rod.; armadura 4 rod.; acerto 4 rod.; efeito 15 4 rod.; efeito 126 4 rod. | igual a spwi709 | 20 |
| Sufocar | spwi709 | amlich01, bazeye02 e mais 24 | 7 | transmutação | 7 | 30 | Feitiço | sim | dano 4d8; efeito 1 1 rod.; armadura 1 rod.; acerto 1 rod.; efeito 15 1 rod.; efeito 176 1 rod.; ... | a própria magia |  |
| Sumir de Vista | spin672 | behgas01 | 4 | - | 0 | 1 | não | não | invisível | arquivo do jogo |  |
| Surdez | spwi223 | 50limha2, 53dross e mais 114 | 2 | ilusão | 2 | 40 | Feitiço | sim | surdez | a própria magia |  |
| Símbolo, Atordoar | sppr718 | 63madan, 63madan2 e mais 31 | 7 | invocação | 3 | 70 | Feitiço -4 | sim | atordoar 9 rod. | a própria magia |  |
| Símbolo, Atordoar | spwi816 | amelm01, bdangath e mais 38 | 8 | invocação | 9 | 70 | Feitiço -4 | sim | atordoar 9 rod. | a própria magia |  |
| Símbolo, Atordoar | spwi898 | 25spell, amelm01 e mais 84 | 8 | invocação | 9 | 30 | Feitiço -4 | sim | atordoar 20 rod. | a própria magia |  |
| Símbolo, Desesperança | sppr733 | dw#drcta, gorpri1 e mais 8 | 7 | invocação | 3 | 30 | Feitiço -2 | sim | atordoar 20 rod. | a própria magia |  |
| Símbolo, Dor | bdsympai | bdbelhif | 1 | invocação | 1 | 30 | Feitiço | sim | armadura 110 rod.; acerto 110 rod.; efeito 15 110 rod. | igual a sppr716 |  |
| Símbolo, Dor | idpr714 | lordm | 7 | invocação | 3 | 35 | Feitiço | sim | armadura 110 rod.; acerto 110 rod.; efeito 15 110 rod. | igual a sppr716 |  |
| Símbolo, Dor | iwpr714 | 60ojaiha, 61ypblar e mais 1 | 7 | invocação | 3 | 35 | Feitiço | sim | armadura 110 rod.; acerto 110 rod.; efeito 15 110 rod. | igual a sppr716 |  |
| Símbolo, Dor | sppr716 | daghaun1, dempit e mais 9 | 7 | invocação | 3 | 30 | Feitiço | sim | armadura 110 rod.; acerto 110 rod.; efeito 15 110 rod. | a própria magia |  |
| Símbolo, Medo | sppr706 | amelm01, fciwdelm e mais 23 | 7 | invocação | 3 | 30 | Feitiço -4 | sim | medo 9 rod. | a própria magia |  |
| Símbolo, Medo | spwi811 | 00sglb, 30yquogg e mais 67 | 8 | invocação | 9 | 70 | Feitiço -4 | sim | medo 9 rod. | a própria magia |  |
| Símbolo, Medo | spwi899 | 25spell, alhel e mais 71 | 8 | invocação | 9 | 30 | Feitiço -4 | sim | medo 20 rod. | a própria magia |  |
| Símbolo, Morte | sppr719 | 41sgmum, hgskl01 e mais 25 | 7 | invocação | 3 | 70 | Morte | sim | efeito 326; efeito 209 | a própria magia |  |
| Símbolo, Morte | spwi817 | aerie12, amelm01 e mais 37 | 8 | invocação | 9 | 70 | Morte | sim | efeito 326; efeito 209 | a própria magia |  |
| Símbolo, Morte | spwi897 | alhel, amlich01 e mais 69 | 8 | invocação | 9 | 30 | Morte | sim | efeito 326; efeito 209 | a própria magia |  |
| Símbolo, Morte | uvd049 | 41sgmum, hgskl01 e mais 25 | 7 | invocação | 0 | 100 | Morte | sim | matar | igual a sppr719 |  |
| Símbolo, Morte | uvd064 | aerie12, amelm01 e mais 37 | 8 | invocação | 0 | 100 | Morte | sim | matar | igual a sppr719 |  |
| Símbolo, Morte | uvd065 | alhel, amlich01 e mais 69 | 8 | invocação | 0 | 100 | Morte | sim | matar | igual a sppr719 |  |
| Teia | iwin281 | 53vidrw2 | 1 | geral | 2 | 40 | Feitiço +8 | não | teia 1.16667 rod. | igual a spwi215 | 13 |
| Teia | spdr201 | bperwen | 2 | evocação | 2 | 40 | Feitiço -2 | sim | teia 1.16667 rod. | igual a spwi215 |  |
| Teia | spin144 | ohbmena7, senspi01 e mais 2 | 1 | evocação | 0 | 40 | Sopro -4 | não | efeito 172; efeito 171 3 rod.; teia 1.16667 rod.; efeito 177 10 rod. | igual a spwi215 | 13 |
| Teia | spwi215 | 21elfmge, 21xuki e mais 109 | 2 | evocação | 2 | 40 | Feitiço -2 | sim | teia 1.16667 rod.; efeito 177 10 rod. | a própria magia |  |
| Teia de Mímico | spin566 | gormim04 | 3 | - | 1 | 40 | Feitiço -2 | sim | teia 3.5 rod. | arquivo do jogo |  |
| Teia de Vórtice | spin575 | ohbmena7, senspi01 e mais 2 | 3 | - | 1 | 40 | Feitiço -4 | sim | lentidão 7.5 rod.; armadura 7.5 rod.; acerto 7.5 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: lentidão 45 s |
| Teia Emaranhada | bdspidga | bdspidga | 1 | - | 1 | 40 | Sopro -2 | não | teia 2 rod.; paralisar 2 rod. | arquivo do jogo |  |
| Telecinesia | dw#bate2 | dembal01, dembal02 e mais 14 | 6 | - | 0 | 25 | Feitiço -10 | sim | efeito 235 0.666667 rod.; dano 1d8 0.166667 rod.; dano 1d8 0.333333 rod.; paralisar 0.666667 rod.; dano 1d8 0.5 rod. | arquivo do jogo |  |
| Telecinesia | dw#batel | dembal01, dembal02 e mais 18 | 6 | - | 0 | 25 | Feitiço -10 | sim | efeito 235 0.666667 rod.; dano 1d8 0.166667 rod.; dano 1d8 0.333333 rod.; paralisar 0.666667 rod.; dano 1d8 0.5 rod. | arquivo do jogo |  |
| Telecinesia | dw#bestl | beheld01, behhiv01 e mais 22 | 3 | encantamento | 0 | 40 | não | não | só desenho e som | arquivo do jogo |  |
| Telecinesia | spin177 | beheld01, behhiv01 e mais 22 | 1 | - | 0 | 25 | Feitiço | sim | efeito 172; efeito 171 1.33333 rod.; efeito 235 0.666667 rod.; dano 1d8 0.166667 rod.; dano 1d8 0.333333 rod.; paralisar 0.666667 rod.; ... | arquivo do jogo |  |
| Telecinesia | spin501 | bdneothe | 1 | - | 0 | 35 | não | não | efeito 177 600 rod. | arquivo do jogo |  |
| Teleportar | idin167a | rndcryp, uvx439 | 1 | - | 0 | 400 | não | não | só desenho e som | arquivo do jogo |  |
| Teleportar | spin660 | c#stlmst, dw#wish1 e mais 27 | 4 | - | 0 | 200 | não | não | efeito 68 0.166667 rod. | arquivo do jogo |  |
| Teleporte Infernal | bdbeltel | bdbelhif | 1 | - | 0 | 900 | não | não | invisível 0.166667 rod.; teleportar | arquivo do jogo |  |
| Teleporte Sem Erro | bdtelaw | bdabibla, bdabigre e mais 15 | 1 | - | 1 | 900 | não | não | efeito 68 | arquivo do jogo |  |
| Teleporte Sem Erro | bdtelwe | bdabibla, bdabigre e mais 15 | 1 | transmutação | 1 | 900 | não | não | invisível 0.166667 rod.; teleportar | arquivo do jogo |  |
| Teletransporte Sem Erro | dw#fitel | abydem01, dbonef01 e mais 93 | 4 | - | 1 | 200 | não | não | teleportar | igual a spwi931 |  |
| Teletransporte Sem Erro | ohbtelwe | ohbcel01, ohbcel02 e mais 11 | 1 | transmutação | 0 | 900 | não | não | teleportar | igual a spwi931 |  |
| Teletransporte Sem Erro | spin146 | abydem01, dbonef01 e mais 94 | 1 | transmutação | 1 | 200 | não | não | teleportar; efeito 172; efeito 171 | igual a spwi931 |  |
| Teletransporte Sem Erro | spwi931 | kirinh, nymphsu e mais 4 | 4 | transmutação | 1 | 200 | não | não | teleportar 0.166667 rod. | a própria magia |  |
| Tempestade da Sombra | bdshadt | bddridr1, bddridrf e mais 1 | 1 | invocação | 1 | 30 | não | não | efeito 138 0.333333 rod. | arquivo do jogo |  |
| Tempestade da Vingança | sppr722 | chgood09, demogor2 e mais 21 | 7 | - | 8 | 50 | Feitiço; Morte | sim | efeito 326; dano 1d6; dano 1d6 1 rod.; dano 1d6 2 rod.; matar; veneno 3 rod.; ... | a própria magia |  |
| Tempestade da Vingança | uvd050 | chgood09, demogor2 e mais 21 | 7 | - | 0 | 100 | Feitiço; Morte | sim | dano 1d6; dano 1d6 1 rod.; dano 1d6 2 rod.; matar; veneno 3 rod. | igual a sppr722 |  |
| Tempestade de Fogo | sppr705 | 61yaprie, 61yasumm e mais 65 | 7 | evocação | 9 | 80 | não | não | dano 2d8+20; efeito 177 10 rod. | a própria magia |  |
| Tempestade de Gelo | idwi404 | dlfznbne, dlsgem e mais 8 | 4 | evocação | 4 | 40 | não | sim | dano 1d6+1 | igual a spwi404 |  |
| Tempestade de Gelo | spwi404 | 20dereth, 20malarh e mais 132 | 4 | evocação | 4 | 40 | não | sim | dano 2d8; efeito 177 10 rod. | a própria magia |  |
| Tempestade de Vento | dw#airbu | gorchr, udelda | 0 | - | 1 | 30 | Feitiço -10 | não | efeito 177 0.333333 rod.; dano 1d8+12; sono 0.5 rod. | arquivo do jogo |  |
| Tempestade Fervente | spin927 | elemep02, mepste01 e mais 1 | 2 | - | 1 | 20 | Sopro | sim | atordoar 1 rod.; dano 2d6 | arquivo do jogo |  |
| Tempestade Ácida | spwi706 | bazdra01, c6elven2 e mais 24 | 7 | evocação | 7 | 40 | Feitiço | sim | dano 1d4; dano 1d4 1 rod.; dano 1d4 2 rod.; dano 1d6 3 rod.; dano 1d6 4 rod.; dano 1d6 5 rod.; ... | a própria magia |  |
| Terminar Feitiço | spin871 | wizeye | 1 | - | 0 | 1 | não | não | efeito 123; matar | arquivo do jogo |  |
| Terremoto | ohbquake | ohbwing | 1 | transmutação | 1 | 40 | Feitiço; Feitiço -2; Feitiço -6 | sim | efeito 269 0.333333 rod.; sono 4 rod.; dano 6d6; invocar 3 rod.; dano 3d6 2 rod.; efeito 272 4.66667 rod.; ... | igual a sppr720 |  |
| Terremoto | spogre01 | elemogre, elemsunn | 1 | transmutação | 1 | 40 | Feitiço; Feitiço -2; Feitiço -6 | sim | efeito 269 0.333333 rod.; sono 2 rod.; dano 6d6; invocar 3 rod.; dano 3d6 2 rod.; efeito 272 4.66667 rod.; ... | igual a sppr720 |  |
| Terremoto | sppr720 | bdearthe, bpapple e mais 38 | 7 | transmutação | 9 | 40 | Feitiço; Feitiço -2; Feitiço -6 | sim | efeito 269 0.333333 rod.; sono 4 rod.; dano 6d6; invocar 3 rod.; dano 3d6 2 rod.; efeito 272 4.66667 rod.; ... | a própria magia |  |
| Toque da Morte | ibodhi5 | bodhi2, c6bodhi e mais 2 | 6 | necromancia | 0 | 50 | não | sim | efeito 326; efeito 18 50 rod.; dano+36; matar; efeito 177 | arquivo do jogo |  |
| Toque da Morte | uvd014 | bodhi2, c6bodhi e mais 2 | 6 | necromancia | 0 | 100 | não | sim | dano+36; matar; efeito 177 | arquivo do jogo |  |
| Toque Debilitante | bdisease | bdbress, bdtart | 1 | - | 0 | 1 | não | não | doença | arquivo do jogo |  |
| Toque do Carniçal | spwi218 | 62saabl1, 62saabl2 e mais 101 | 2 | necromancia | 2 | 1 | não | sim | efeito 326; efeito 111 5 rod. | a própria magia |  |
| Toque do Lich | iwwi610 | 61izbela | 6 | necromancia | 6 | 1 | não | sim | efeito 111 20 rod.; imunidade 20 rod. | igual a spwi631 |  |
| Toque do Vampiro | spdm108 | ohbdmnk1, ohbdmnk2 e mais 40 | 1 | necromancia | 3 | 1 | não | sim | efeito 146 | igual a spwi314 |  |
| Toque do Vampiro | spin106 | amelm01, bdcccle1 e mais 22 | 1 | necromancia | 3 | 1 | não | sim | efeito 146 | igual a spwi314 |  |
| Toque do Vampiro | spin997 | abydem01, demnab01 e mais 12 | 1 | necromancia | 1 | 1 | não | sim | efeito 146; efeito 172; efeito 171 | igual a spwi314 |  |
| Toque do Vampiro | spwi314 | 41necrom, 41rnecro e mais 123 | 3 | necromancia | 3 | 1 | não | sim | efeito 146 | a própria magia |  |
| Toque dos Quatro Elementos | spin787 | dagenie | 1 | invocação | 1 | 100 | não | não | dano 1d6+1 | arquivo do jogo |  |
| Toque Macabro | spwi117 | 21elfmge, 21xuki e mais 23 | 1 | necromancia | 1 | 1 | não | sim | efeito 326; efeito 111 10 rod. | a própria magia |  |
| Toque Mofado | sppr326 | cernd10, cernd12 e mais 19 | 3 | transmutação | 6 | 1 | Feitiço | sim | doença; efeito 146 1.16667 rod. | a própria magia |  |
| Transferência Infernal | idin978 | belhif | 1 | geral | 0 | 300 | não | não | efeito 146; efeito 148 | arquivo do jogo |  |
| Transformação de Tenser | spwi603 | amelm01, beheld01 e mais 18 | 6 | transmutação | 6 | 1 | não | sim | armadura 20 rod.; acerto 20 rod.; dano a mais 20 rod.; calar feitiços 20 rod.; efeito 18 20 rod.; efeito 282 20 rod. | a própria magia |  |
| Transformação na Saqueadora | ohbbclt3 | ohbbclt3 | 1 | - | 1 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| Transmutar Lançador | spwi416 | amelm01, bdangath e mais 50 | 4 | transmutação | 4 | 1 | não | não | efeito 146 800 rod.; efeito 171; efeito 172 800 rod. | a própria magia |  |
| Transmutar Outro | spin538 | ysgp04 | 4 | transmutação | 4 | 10 | Petrificação -4 | sim | efeito 177 600000 rod.; efeito 177 0.5 rod. | igual a spwi415 |  |
| Transmutar Outro | spwi415 | aerie10, aerie11 e mais 74 | 4 | transmutação | 4 | 40 | Petrificação | sim | efeito 146; efeito 111 | a própria magia |  |
| Transporte Infernal | bdbelinf | bdbelhif | 1 | evocação | 1 | 40 | Sopro | sim | efeito 140 0.333333 rod.; dano 6d8 | arquivo do jogo |  |
| Tremor | iwpr719 | 60heart, 60inhein | 7 | transmutação | 9 | 40 | Feitiço; Feitiço -2; Feitiço -6 | sim | efeito 269 0.333333 rod.; sono 4 rod.; dano 6d6; invocar 3 rod.; dano 3d6 2 rod.; efeito 272 4.66667 rod.; ... | igual a sppr748 |  ABERTO: SEM RM: dano |
| Uivo de Demi-lich | ohbdemi2 | ohbdli01, ohbdli02 | 1 | necromancia | 1 | 1 | Morte | sim | matar | arquivo do jogo |  |
| Uivo de Demi-lich | spin789 | demilich, hldemi | 9 | necromancia | 9 | 1 | Morte | sim | matar | arquivo do jogo |  |
| Uivo do Cão da Lua | ohdcdaw2 | ohdcdawg | 6 | - | 2 | 40 | não | sim | moral; efeito 161; imunidade 15 rod.; efeito 106 15 rod.; efeito 219 15 rod.; efeito 100 15 rod. | arquivo do jogo |  |
| Uivo do Cão da Lua | ohdcdawg | ohdcdawg | 6 | - | 2 | 40 | Feitiço -2 | sim | efeito 326 | arquivo do jogo |  |
| Uivo do Cão da Lua | spin891 | moondog, ohdcdawg | 6 | - | 2 | 40 | Feitiço -2 | sim | efeito 326; moral; efeito 146; imunidade 15 rod.; efeito 106 15 rod.; efeito 219 15 rod.; ... | arquivo do jogo |  |
| Ultraexplosão | iwin219 | 53elderb | 1 | encantamento | 0 | 22 | Morte +4 | sim | efeito 165 0.166667 rod.; atordoar 6 rod.; atordoar 7 rod.; atordoar 8 rod.; atordoar 9 rod.; atordoar 10 rod. | arquivo do jogo |  |
| Utilizar Poder Sagrado | bdcaela2 | bdcaela2, bdcaela3 e mais 1 | 1 | evocação | 2 | 1 | não | sim | efeito 132 10 rod.; efeito 282 10 rod. | igual a sppr214 |  |
| Utilizar Poder Sagrado | bhaal2a | chalpc09, chalpc10 e mais 6 | 2 | evocação | 1 | 1 | não | sim | efeito 132 10 rod.; efeito 282 10 rod. | igual a sppr214 |  |
| Utilizar Poder Sagrado | spin103 | amelm01, bdadoy e mais 28 | 1 | evocação | 2 | 1 | não | sim | efeito 132 10 rod.; efeito 282 10 rod. | igual a sppr214 |  |
| Utilizar Poder Sagrado | sppr214 | 11ragnib, 41bishop e mais 427 | 2 | evocação | 2 | 1 | não | sim | efeito 132 10 rod.; efeito 282 10 rod. | a própria magia |  |
| Utilizar Poder Sagrado (lançado anteriormente) | dwsp214 | aasim, amtcle01 e mais 106 | 2 | evocação | 2 | 1 | não | sim | efeito 132 10 rod.; efeito 282 10 rod. | arquivo do jogo |  |
| Vapor Escaldante | spin562 | golice01 | 3 | necromancia | 0 | 15 | Sopro | sim | dano 10d3 | arquivo do jogo |  |
| Veneno | sppr411 | 53dropr, 53kadres e mais 241 | 4 | necromancia | 4 | 10 | Morte | sim | dano 8d8; veneno 10 rod. | a própria magia |  |
| Veneno de Mímico | spin568 | gormim02 | 1 | - | 9 | 5 | não | não | dano 3d12 | arquivo do jogo |  |
| Ventilador de Chamas | spin938 | bdmepf01, bdmephit e mais 7 | 2 | - | 1 | 4 | não | sim | dano+4 | arquivo do jogo |  |
| Viagem Planar | dw#mfesc | damind1, damind2 e mais 13 | 4 | - | 0 | 200 | não | não | efeito 68 0.333333 rod. | arquivo do jogo |  |
| Viagem Planar | spin181 | damind1, damind2 e mais 30 | 1 | transmutação | 0 | 400 | não | não | efeito 172; efeito 171 3 rod.; teleportar | arquivo do jogo |  |
| Vigor | dw#wish4 | dw#wish4 | 1 | transmutação | 5 | 1 | não | não | efeito 86 15 rod.; efeito 87 15 rod.; efeito 88 15 rod.; efeito 89 15 rod. | arquivo do jogo |  |
| Vigor | spcl907 | abazigal, alufie01 e mais 160 | 1 | transmutação | 0 | 1 | não | não | efeito 86 15 rod.; efeito 87 15 rod.; efeito 88 15 rod.; efeito 89 15 rod. | arquivo do jogo |  |
| Vigor Inesgotável | sppr423 | aerie, aerie10 e mais 19 | 4 | necromancia | 9 | 1 | não | não | efeito 93 | a própria magia |  |
| Vigor Troll | iwwi620 | 53malavo, 61izbela e mais 1 | 6 | necromancia | 6 | 1 | não | sim | efeito 177 | igual a spwi629 |  |
| Visão de Longa Distância | sppr415 | aerie, aerie10 e mais 80 | 4 | adivinhação | 4 | 6 | não | sim | efeito 239 23 rod. | a própria magia |  |
| Visão do Cão da Lua | spin696 | moondog, ohdcdawg e mais 1 | 3 | - | 3 | 40 | não | sim | efeito 220; efeito 233; efeito 115 10 rod.; efeito 146 | arquivo do jogo |  |
| Visão Verdadeira | spcl232 | bdasha03, bdbfor13 e mais 18 | 5 | adivinhação | 1 | 40 | não | sim | efeito 220; efeito 177; efeito 146 1 rod.; efeito 146 2 rod.; efeito 146 3 rod.; efeito 146 4 rod.; ... | igual a sppr505 |  |
| Visão Verdadeira | spcl232d | bdasha03, bdbfor13 e mais 18 | 5 | adivinhação | 0 | 40 | não | não | efeito 220; efeito 177; efeito 221; efeito 146 | igual a sppr505 |  |
| Visão Verdadeira | spcl732 | bdcrucm7 | 5 | adivinhação | 3 | 40 | não | sim | efeito 220; efeito 177; efeito 146 1 rod.; efeito 146 2 rod.; efeito 146 3 rod.; efeito 146 4 rod.; ... | igual a sppr505 |  |
| Visão Verdadeira | spin139 | demgla01, demglab e mais 30 | 1 | adivinhação | 8 | 40 | não | sim | efeito 220; efeito 177; efeito 146 1 rod.; efeito 146 2 rod.; efeito 146 3 rod.; efeito 146 4 rod.; ... | igual a sppr505 |  |
| Visão Verdadeira | spin684 | elekuo01, elekuo02 e mais 13 | 6 | adivinhação | 6 | 40 | não | sim | efeito 220; efeito 177; efeito 233 10 rod. | igual a sppr505 |  |
| Visão Verdadeira | sppr505 | 53ginafd, 61alchem e mais 197 | 5 | adivinhação | 8 | 40 | não | sim | efeito 220; efeito 177; efeito 146 1 rod.; efeito 146 2 rod.; efeito 146 3 rod.; efeito 146 4 rod.; ... | a própria magia |  |
| Visão Verdadeira | sppr505d | 53ginafd, 61alchem e mais 197 | 5 | adivinhação | 0 | 40 | não | não | efeito 220; efeito 177; efeito 221; efeito 146 | igual a sppr505 |  |
| Visão Verdadeira | sppr950 | 11elytha, 25spell e mais 352 | 6 | adivinhação | 8 | 40 | não | não | efeito 220; efeito 177; efeito 221; efeito 146 | a própria magia |  |
| Visão Verdadeira | spwi609 | 11elytha, 25spell e mais 320 | 6 | adivinhação | 8 | 40 | não | sim | efeito 220; efeito 177; efeito 146 1 rod.; efeito 146 2 rod.; efeito 146 3 rod.; efeito 146 4 rod.; ... | a própria magia |  |
| Vocalizar | spin175 | finsol04 | 1 | transmutação | 2 | 1 | não | sim | efeito 146; imunidade 10 rod.; efeito 172; efeito 171 | igual a spwi219 |  |
| Vocalizar | spwi219 | 25spell, 53dross e mais 667 | 2 | transmutação | 2 | 1 | não | sim | efeito 146; imunidade 10 rod. | a própria magia |  |
| Vômito de Víboras | effv1 | 60ytsorc, 61izbela | 7 | invocação | 7 | 1 | não | sim | efeito 177 | igual a spwi730 |  |
| Vômito de Víboras | iwwi719 | 60ytsorc, 61izbela | 7 | invocação | 7 | 1 | não | sim | efeito 333 20 rod.; calar feitiços 20 rod. | igual a spwi730 |  |
| Zona de Ar Puro | sppr318 | aerbod01, aerie e mais 195 | 3 | abjuração | 3 | 1 | não | não | efeito 177 10 rod. | a própria magia |  |
| sem nome (engrenagem) | #beltyn | bpwylli2, cult2 e mais 22 | 1 | geral | 0 | 0 | Feitiço | sim | dano; dano 3d4; fúria 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | #cdhgtrl | 30firtlg, 30firtrl e mais 1 | 1 | - | 8 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | #cdtorga | torgal, torgal3 | 1 | - | 8 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | #cdtrlbl | trolic03 | 1 | - | 8 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | #cureber | 20vrek, 30firtlg e mais 99 | 1 | - | 0 | 1000 | não | não | efeito 4 | arquivo do jogo |  |
| sem nome (engrenagem) | #curebld | 11elytha, 12nolan e mais 813 | 1 | - | 0 | 1000 | não | não | efeito 75 | arquivo do jogo |  |
| sem nome (engrenagem) | #curecon | 20vrek, 30firtlg e mais 128 | 1 | - | 0 | 1000 | não | não | efeito 242 | arquivo do jogo |  |
| sem nome (engrenagem) | #curedef | 11elytha, 12nolan e mais 1741 | 1 | - | 0 | 1000 | não | não | efeito 81 | arquivo do jogo |  |
| sem nome (engrenagem) | #curedis | 00bashsh, 00jabir e mais 6004 | 1 | - | 0 | 1000 | não | não | efeito 79 | arquivo do jogo |  |
| sem nome (engrenagem) | #curedrk | 11denham, 11elytha e mais 844 | 1 | - | 0 | 1000 | não | não | efeito 164 | arquivo do jogo |  |
| sem nome (engrenagem) | #curefbm | 11elytha, 12nolan e mais 1653 | 1 | - | 0 | 1000 | não | não | efeito 77 | arquivo do jogo |  |
| sem nome (engrenagem) | #curefer | 00sgfyr, 00sglb e mais 3112 | 1 | - | 0 | 1000 | não | não | efeito 161 | arquivo do jogo |  |
| sem nome (engrenagem) | #curehol | 20sabrin, 20vrek e mais 602 | 1 | - | 0 | 1000 | não | não | efeito 162 | arquivo do jogo |  |
| sem nome (engrenagem) | #cureinv | 11elytha, 25spell e mais 1422 | 1 | - | 0 | 1000 | não | não | efeito 116 | arquivo do jogo |  |
| sem nome (engrenagem) | #cureldr | 53ginafd, 60nate e mais 174 | 1 | - | 0 | 1000 | não | não | efeito 224 | arquivo do jogo |  |
| sem nome (engrenagem) | #curendt | ohbdem03 | 1 | - | 0 | 1000 | não | não | efeito 70 | arquivo do jogo |  |
| sem nome (engrenagem) | #curepse | wizeye | 1 | - | 0 | 1000 | não | não | efeito 270 | arquivo do jogo |  |
| sem nome (engrenagem) | #curepsn | 00bashsh, 00jabir e mais 6097 | 1 | - | 0 | 1000 | não | não | efeito 11 | arquivo do jogo |  |
| sem nome (engrenagem) | #curesil | 25spell, 53dross e mais 682 | 1 | - | 0 | 1000 | não | não | efeito 48 | arquivo do jogo |  |
| sem nome (engrenagem) | #cureslp | 20vrek, 30firtlg e mais 103 | 1 | - | 0 | 1000 | não | não | efeito 2 | arquivo do jogo |  |
| sem nome (engrenagem) | #curestn | 20sabrin, 20vrek e mais 1397 | 1 | - | 0 | 1000 | não | não | efeito 46 | arquivo do jogo |  |
| sem nome (engrenagem) | #prayerb | 53ginafd, 61alchem e mais 102 | 3 | invocação | 0 | 40 | não | sim | acerto 20 rod.; dano a mais 20 rod.; efeito 325 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | #prayerg | 53ginafd, 61alchem e mais 102 | 3 | invocação | 0 | 40 | não | sim | acerto 20 rod.; dano a mais 20 rod.; efeito 325 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | #rdremov | 40bdawn, 61prisi2 e mais 76 | 1 | - | 0 | 1000 | não | não | efeito 172 | arquivo do jogo |  |
| sem nome (engrenagem) | #reciteb | aerie, aerie10 e mais 95 | 4 | invocação | 0 | 40 | não | sim | acerto 20 rod.; efeito 325 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | #reciteg | aerie, aerie10 e mais 95 | 4 | invocação | 0 | 40 | não | sim | acerto 20 rod.; efeito 325 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | #soflamc | 51harsho, amcst04 e mais 61 | 1 | - | 0 | 1000 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | #trollre | 20vrek, 30troll e mais 68 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | ag#ai | hgnya01, ppireni1 e mais 1 | 1 | geral | 0 | 0 | não | não | efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | ag#immun | hgnya01, ppireni1 e mais 1 | 1 | geral | 0 | 0 | não | não | efeito 177 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | balshld2 | balor01, telbal2 | 4 | evocação | 3 | 1000 | não | não | dano 4d6 | arquivo do jogo |  |
| sem nome (engrenagem) | balth01a | balth | 6 | - | 0 | 1 | não | sim | efeito 248 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | balth01b | balth | 6 | - | 0 | 2 | não | não | dano 1d10 | arquivo do jogo |  |
| sem nome (engrenagem) | bdamul26 | bdsha01a, bdsha01b e mais 10 | 1 | - | 0 | 1 | não | não | efeito 18 | arquivo do jogo |  |
| sem nome (engrenagem) | bdarrow1 | bdtarget | 1 | - | 0 | 2000 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | bdarrow2 | bdtarget | 1 | - | 0 | 2000 | não | não | efeito 170 | arquivo do jogo |  |
| sem nome (engrenagem) | bdarrow3 | bdtarget | 0 | - | 0 | 2000 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | bdawake | bdberta, bdmorent | 1 | - | 0 | 30 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | bdax1h05 | bdmkhi7 | 1 | - | 0 | 30 | não | não | confusão 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdbeldis | bdbelhif | 1 | - | 0 | 60 | não | não | doença 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdbonefi | bdbonefi | 1 | - | 0 | 60 | não | não | doença 200 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdbow06 | bdschae2, bdschael e mais 2 | 1 | - | 0 | 100 | não | não | efeito 126 3 rod.; armadura 3 rod.; efeito 154 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdbump1 | bddssen, bddssen1 e mais 15 | 1 | - | 0 | 30 | não | não | efeito 300 | arquivo do jogo |  |
| sem nome (engrenagem) | bdbump2 | bddssen, bddssen1 e mais 12 | 1 | - | 0 | 30 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | bdcrimsn | bdcult43 | 1 | - | 0 | 1 | não | sim | velocidade 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdcutspy | 00bashsh, 41ingrat e mais 55 | 1 | - | 0 | 300 | não | não | efeito 268 0.166667 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bddagg05 | bdwyrmli | 1 | - | 0 | 30 | não | não | dano+1 1 rod.; dano+1 2 rod.; dano+1 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bddcor01 | bddcor01, bdthrix | 1 | - | 0 | 60 | não | não | atordoar 2 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bddcor1a | bddcor01, bdthrix | 1 | - | 0 | 60 | não | não | dano+1; dano+1 1 rod.; dano+1 2 rod.; dano+1 3 rod.; dano+1 4 rod.; dano+1 5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bddispb2 | bddispbe, bddispbp | 1 | ilusão | 0 | 1 | não | não | efeito 232 60000 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bddragb2 | 41rbasha, 41rbawar e mais 858 | 1 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | bddragbl | bdrigah, bdrigah2 | 1 | - | 0 | 1 | não | não | efeito 301 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bddraggf | bdhalat, bdhalat2 e mais 1 | 0 | - | 1 | 320 | não | não | acerto 10 rod.; medo 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdhafear | bdhamatu | 1 | - | 0 | 30 | Varinha | não | medo 3 rod.; efeito 106 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdhalb02 | bdcrus12 | 1 | - | 0 | 60 | não | não | dano+1; dano+1 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdhalb03 | bdure4d | 1 | - | 0 | 30 | Feitiço | não | lentidão 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdhelm16 | bdsha01a, bdsha01b e mais 10 | 1 | - | 0 | 1 | não | não | efeito 130 | arquivo do jogo |  |
| sem nome (engrenagem) | bdhelm17 | voghil7 | 1 | - | 0 | 30 | Varinha | não | atordoar 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdhishdw | bdure2a | 1 | - | 0 | 1 | não | não | invisível 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdinvis | bdakanna, bdasha04 e mais 50 | 1 | - | 0 | 1 | não | não | invisível | arquivo do jogo |  |
| sem nome (engrenagem) | bdlemure | bdcut57b, bdlemurd e mais 1 | 1 | - | 0 | 30 | não | não | efeito 220; efeito 221; efeito 146; efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | bdmucou2 | bdneothe | 1 | - | 0 | 999 | Morte -2 | não | dano 2d8+5 | arquivo do jogo |  |
| sem nome (engrenagem) | bdmucous | bdneothe | 1 | - | 0 | 30 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | bdneoawe | bdneothe | 1 | necromancia | 2 | 40 | Feitiço +2 | sim | medo 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdneobre | bdneothe | 1 | - | 0 | 60 | não | sim | efeito 143 | arquivo do jogo |  |
| sem nome (engrenagem) | bdnerau2 | bdnereid, bdpwater | 1 | encantamento | 0 | 100 | Feitiço | sim | encantar 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdnighte | glint7 | 1 | ilusão | 0 | 1 | não | sim | invisível 10 rod.; efeito 326 9.5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdoffscr | aerbod01, aerie10 e mais 41 | 1 | - | 0 | 1 | não | não | efeito 222; efeito 177 0.166667 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdpweapn | bdabibla, bdabigre e mais 250 | 0 | - | 0 | 100 | Morte -2 | não | dano+6; veneno 4 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdsalf01 | bdsalf01 | 1 | - | 0 | 0 | não | não | dano 1d6 | arquivo do jogo |  |
| sem nome (engrenagem) | bdsha12a | bdsha12a, bdsha18a | 1 | - | 0 | 32767 | não | não | dano 1d3 | arquivo do jogo |  |
| sem nome (engrenagem) | bdshamb | bdshamb | 1 | - | 0 | 100 | não | não | efeito 126 3 rod.; armadura 3 rod.; efeito 154 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdshblod | bdsentry | 1 | - | 0 | 1 | não | não | Força 5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdshld02 | bdisabel | 1 | - | 0 | 32767 | Feitiço | não | dano 1d4; cegueira 2 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdshriec | bdshriek | 1 | - | 1 | 20 | não | não | confusão 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdshried | bdshriek | 1 | - | 1 | 20 | não | não | surdez 4 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdshries | bdshriek | 1 | - | 1 | 20 | não | não | atordoar 2 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdshsdl2 | bdshsoul | 1 | - | 0 | 1 | não | sim | dano 8d3 | arquivo do jogo |  |
| sem nome (engrenagem) | bdshunsu | bdearthe, bdsha01a e mais 11 | 1 | - | 0 | 30 | não | não | efeito 68 | arquivo do jogo |  |
| sem nome (engrenagem) | bdsmhit | barbari2, bard2 e mais 12 | 1 | - | 0 | 100 | não | não | dano+5 | arquivo do jogo |  |
| sem nome (engrenagem) | bdspace | bddssen, bddssen1 e mais 5 | 1 | - | 0 | 30 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | bdspace0 | bddssen, bddssen1 e mais 5 | 1 | - | 0 | 30 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | bdspy | bdkorlas, bdshkorl | 1 | - | 0 | 600 | não | não | efeito 268 | arquivo do jogo |  |
| sem nome (engrenagem) | bdstaf02 | bdsha01a, bdsha01b e mais 10 | 1 | - | 0 | 1 | não | não | Força | arquivo do jogo |  |
| sem nome (engrenagem) | bdstonef | bdtherl2, bdtherli | 1 | - | 0 | 30 | não | sim | armadura 50 rod.; efeito 325 50 rod.; efeito 15 50 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdsumfir | bdcrubb1, bdcrubb2 e mais 1 | 6 | invocação | 12 | 45 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | bdsw1h21 | bdure2a | 1 | - | 0 | 60 | não | não | dano+1; dano+1 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | bdunspy | bdkorlas, bdshkorl | 1 | - | 0 | 600 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | bdunsumm | bdteleki | 1 | - | 0 | 40 | não | não | efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | bdvicpor | viconi7 | 1 | - | 0 | 90 | não | não | efeito 107 | arquivo do jogo |  |
| sem nome (engrenagem) | bdvisibl | bdammon, bdcaela2 e mais 4 | 1 | - | 0 | 100 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | bdweakds | bdasha01, bdasha02 e mais 93 | 1 | - | 1 | 40 | não | não | acerto | arquivo do jogo |  |
| sem nome (engrenagem) | bdwynan | bdahdrek, bdandrus e mais 1 | 1 | abjuração | 5 | 80 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | cdax2h5b | gromg04 | 2 | - | 0 | 1 | Feitiço | não | efeito 235 0.166667 rod.; sono 0.333333 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | cdhgtrl | 30firtlg, 30firtrl e mais 1 | 1 | - | 8 | 1 | não | não | dissipar; efeito 146; efeito 2; imunidade 0.166667 rod.; efeito 173 3.33333 rod.; imunidade 3.33333 rod.; ... | arquivo do jogo | 26 |
| sem nome (engrenagem) | cdinvexp | 11elytha, 41nick e mais 720 | 1 | - | 9 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | cdmiscbc | chalpc01, chalpc02 e mais 7 | 1 | - | 0 | 1 | não | não | drenar nível; velocidade 3.33333 rod.; curar+20; Força 3.33333 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | cdtorgal | torgal, torgal3 | 1 | - | 8 | 1 | não | não | dissipar; efeito 146; efeito 2; imunidade 0.166667 rod.; efeito 173 3.33333 rod.; imunidade 3.33333 rod.; ... | arquivo do jogo | 26 |
| sem nome (engrenagem) | cdtrlblz | trolic03 | 1 | - | 8 | 1 | não | não | dissipar; efeito 146; efeito 2; imunidade 0.166667 rod.; efeito 173 3.33333 rod.; imunidade 3.33333 rod.; ... | arquivo do jogo | 26 |
| sem nome (engrenagem) | cdwi325 | ohrsahan, rasaad12 | 3 | - | 0 | 1 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | cdwi917a | amelm01, fciwdelm e mais 1 | 2 | - | 2 | 1 | não | não | efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | cdwstyl1 | druear01, drufir01 e mais 5 | 1 | - | 0 | 32767 | não | não | efeito 233 0.333333 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | clck04 | khalid7, shabod01 | 1 | - | 0 | 32767 | não | não | efeito 111 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | clck27a | ohbliz01, sewrak01 | 1 | - | 0 | 32767 | não | não | efeito 111 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | clck27b | ohbliz01, sewrak01 | 1 | - | 0 | 32767 | não | não | efeito 111 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | clck27c | ohbliz01, sewrak01 | 1 | - | 0 | 32767 | não | não | efeito 111 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | destself | amelm01, amlich01 e mais 55 | 1 | - | 0 | 300 | não | não | efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#amkce | 51harsho, 61izbela e mais 43 | 1 | geral | 0 | 0 | não | não | efeito 57 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#amkcn | 51harsho, 61izbela e mais 43 | 1 | geral | 0 | 0 | não | não | efeito 57 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#amkle | 51harsho, 61izbela e mais 43 | 1 | geral | 0 | 0 | não | não | efeito 57 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#amkln | 51harsho, 61izbela e mais 43 | 1 | geral | 0 | 0 | não | não | efeito 57 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#amkne | 51harsho, 61izbela e mais 43 | 1 | geral | 0 | 0 | não | não | efeito 57 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#amknn | 51harsho, 61izbela e mais 43 | 1 | geral | 0 | 0 | não | não | efeito 57 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#barwf | baresh2 | 1 | - | 0 | 1 | não | não | substituir | arquivo do jogo |  |
| sem nome (engrenagem) | dw#bhpan | beheld01, behhiv01 e mais 24 | 1 | geral | 0 | 0 | não | não | dissipar; efeito 102 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#blhda | 00jabir, 00nur e mais 3348 | 1 | geral | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#bslr | bd328oso, bdbearbl e mais 83 | 1 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#bslw | bd328oso, bdbearbl e mais 83 | 1 | - | 0 | 1 | não | não | efeito 126 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#calab | aasim, acolyte1 e mais 916 | 1 | geral | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#ckcnf | carsa | 1 | geral | 0 | 0 | não | sim | confusão 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#ckhld | carsa | 1 | geral | 0 | 0 | não | sim | prender 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#ckslp | carsa | 1 | geral | 0 | 0 | não | sim | sono 50 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#dampl | 51harsho, 61izbela e mais 43 | 7 | necromancia | 0 | 40 | não | sim | efeito 168 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de1 | bazgau01, bdgauth e mais 3 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de10 | behdir01, firmon03 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de11 | behdir01, firmon03 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de14 | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de15 | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de16 | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de17 | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de18 | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de19 | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de20 | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de21 | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de22 | behdir01, firmon03 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de23 | behdir01, firmon03 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de24 | bazgau01, bdgauth e mais 3 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de3 | bazgau01, bdgauth e mais 5 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de6 | bazgau01, bdgauth e mais 3 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#de7 | bazgau01, bdgauth e mais 5 | 1 | geral | 0 | 0 | não | não | efeito 172; efeito 171 240 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#dedir | behdir01, firmon03 | 1 | geral | 0 | 0 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#degau | bazgau01, bdgauth e mais 3 | 1 | geral | 0 | 0 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#drahp | bazdra02, bazdra03 e mais 15 | 1 | geral | 0 | 0 | não | não | efeito 221; efeito 18 50000 rod.; efeito 146 48333.3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#elemp | elemchan, elemsunn e mais 1 | 7 | invocação | 9 | 35 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#evil | 51harsho, 61izbela e mais 43 | 1 | geral | 0 | 0 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#fiehp | abydem01, dbonef01 e mais 101 | 1 | geral | 0 | 0 | não | não | efeito 221; efeito 18 50000 rod.; efeito 146 48333.3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#gargo | amcarras | 0 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#gnihp | bdefreet, bpal_ata e mais 16 | 1 | geral | 0 | 0 | não | não | efeito 221; efeito 18 50000 rod.; efeito 146 48333.3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#hdani | 11elytha, 25spell e mais 1594 | 1 | ilusão | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#hprem | abydem01, bazdra02 e mais 138 | 1 | geral | 0 | 0 | não | não | efeito 221 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#illre | damind1, damind2 e mais 17 | 1 | geral | 0 | 0 | não | não | efeito 221; efeito 86 166666 rod.; efeito 87 166666 rod.; efeito 88 166666 rod.; efeito 89 166666 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#innat | abydem01, bazdra02 e mais 162 | 1 | geral | 0 | 0 | não | não | efeito 221; imunidade; efeito 189 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#inrem | abydem01, bazdra02 e mais 136 | 1 | geral | 0 | 0 | não | não | efeito 221 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#licim | amlich01, cedelich e mais 26 | 1 | geral | 0 | 1 | não | não | imunidade; efeito 29; efeito 28; efeito 120; efeito 102; efeito 100; ... | arquivo do jogo |  |
| sem nome (engrenagem) | dw#mmsee | alhel, amcst04 e mais 446 | 1 | geral | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#ohbef | ohbdorma | 1 | evocação | 0 | 40 | Feitiço | sim | dano 16d8 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#p730a | chgood09, dembal01 e mais 30 | 1 | geral | 0 | 0 | não | não | efeito 272 250 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#p730b | chgood09, dembal01 e mais 30 | 1 | geral | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#pmscr | bdvidyad, bentan e mais 4 | 0 | - | 0 | 30 | não | não | efeito 221; efeito 220; efeito 146; efeito 177; dissipar; efeito 155 100 rod.; ... | arquivo do jogo |  |
| sem nome (engrenagem) | dw#pssee | damind1, damind2 e mais 19 | 1 | geral | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#rerem | damind1, damind2 e mais 17 | 1 | geral | 0 | 0 | não | não | efeito 221 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#sinat | damind1, damind2 e mais 17 | 1 | geral | 0 | 0 | não | não | efeito 221; efeito 193 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#sirem | damind1, damind2 e mais 17 | 1 | geral | 0 | 0 | não | não | efeito 221 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#spimi | elemimix, elemzaam | 1 | evocação | 0 | 40 | Feitiço | sim | dano 20d8 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#tyset | beheld01, behund01 e mais 9 | 1 | geral | 0 | 0 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#vmbat | bodvam01, bodvam02 e mais 58 | 1 | geral | 0 | 0 | não | não | efeito 171 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#vmfea | bodvam01, bodvam02 e mais 58 | 1 | geral | 0 | 0 | não | não | efeito 171 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#vmmes | bodvam01, bodvam02 e mais 58 | 1 | geral | 0 | 0 | não | não | efeito 171 | arquivo do jogo |  |
| sem nome (engrenagem) | dw#w403a | 41ondabo, 41sdji e mais 225 | 1 | geral | 0 | 0 | não | não | efeito 272 250 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#w403b | 41ondabo, 41sdji e mais 225 | 1 | geral | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#w418a | 00jabir, 00nur e mais 270 | 1 | geral | 0 | 0 | não | não | efeito 272 250 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dw#w418b | 00jabir, 00nur e mais 270 | 1 | geral | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dw#wbsee | dw#eldo1, dw#rrak4 e mais 14 | 1 | geral | 0 | 0 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | dwfpdeva | bdidylet, devaevil e mais 9 | 0 | - | 0 | 0 | não | não | efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | dwfpdgcn | demogor2, ohb5bhal | 0 | - | 0 | 0 | não | sim | confusão 8 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dwfpdgfb | demogor2, ohb5bhal | 0 | - | 0 | 0 | não | sim | enfraquecer a mente 8 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dwfpohdv | ohbcel01, ohbcel02 | 0 | - | 0 | 0 | não | não | efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | dwfpsmsl | finmel01, ohb4mlsn | 0 | - | 0 | 0 | não | sim | lentidão 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | dwfpsmst | finmel01, ohb4mlsn | 0 | - | 0 | 0 | não | sim | atordoar 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | effblud1 | 50barld | 0 | - | 0 | 1 | não | sim | fúria 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | effdd1 | 60heart, 60madae e mais 19 | 0 | - | 0 | 1 | Sopro | não | cegueira 30 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | effdrag1 | 60guardi | 0 | - | 0 | 1 | não | não | matar | arquivo do jogo |  |
| sem nome (engrenagem) | efffear | 41cornug, 41pfiend e mais 10 | 0 | - | 0 | 1 | Sopro -3 | não | medo 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | effik | 41nick, 41ondabo e mais 16 | 0 | - | 0 | 1 | não | não | dano+1 | arquivo do jogo |  |
| sem nome (engrenagem) | effmnk1 | 52mnkbr, 52mnkbr1 e mais 4 | 0 | evocação | 0 | 1 | não | não | dano 1d3+2 | arquivo do jogo |  |
| sem nome (engrenagem) | effmnk2 | 52mnkcl, 52mnkcl1 e mais 1 | 0 | evocação | 0 | 1 | não | não | dano 1d4 | arquivo do jogo |  |
| sem nome (engrenagem) | effnv1 | 40odea | 0 | transmutação | 0 | 1 | Feitiço | sim | efeito 325 6 rod.; efeito 278 6 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | effpfe | 63madan, 63madan2 e mais 1 | 0 | - | 0 | 1 | Feitiço | sim | cegueira 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | effpsn1 | 51harhor, 52harhor | 0 | transmutação | 0 | 1 | Morte -1 | sim | veneno 3.33333 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: veneno 20 s |
| sem nome (engrenagem) | effrod1 | 50hadbru | 0 | - | 0 | 1 | não | não | dano 1d6 | arquivo do jogo |  |
| sem nome (engrenagem) | effsoul1 | 62puuk | 0 | necromancia | 0 | 1 | Petrificação -2; Petrificação -3 | sim | dano 1d4; Força 60 rod.; fúria 60 rod.; efeito 18 60 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | efftrea1 | 50trede | 0 | - | 0 | 1 | não | não | efeito 154 1 rod.; efeito 126 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | effuhc1 | 60dray, 60iselor | 0 | evocação | 0 | 1 | não | não | dano 2d6 | arquivo do jogo |  |
| sem nome (engrenagem) | effuhc3 | 41sheri | 0 | evocação | 0 | 1 | não | não | dano 2d6+3; acerto 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | effwom1 | 20emma, 40odea | 0 | evocação | 0 | 1 | não | não | dano 5d10 | arquivo do jogo |  |
| sem nome (engrenagem) | effwom2 | 20emma, 40odea | 0 | evocação | 0 | 1 | não | não | dano 2d10 | arquivo do jogo |  |
| sem nome (engrenagem) | finbalor | dembal01, dembal02 e mais 15 | 7 | evocação | 4 | 40 | não | não | efeito 272; efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | flpr717a | 20dereth, 40ilium e mais 53 | 0 | evocação | 2 | 40 | Feitiço -2 | sim | medo 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | ghast1p | bdghast, bhghoul2 e mais 42 | 1 | - | 0 | 1000 | não | não | paralisar 7 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | ghoullop | gholor01 | 1 | - | 0 | 1000 | não | não | paralisar 5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | haerprof | haer19 | 0 | - | 0 | 1 | não | não | efeito 233 | arquivo do jogo |  |
| sem nome (engrenagem) | icetrlst | trolic03, trolic04 | 1 | - | 0 | 1000 | não | não | atordoar 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | idin976 | belhif | 1 | transmutação | 0 | 300 | não | não | teleportar 0.166667 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | idin977 | belhif | 1 | evocação | 0 | 40 | Feitiço | não | dano 2d8; dano 1d8 | arquivo do jogo |  |
| sem nome (engrenagem) | idin986 | arundel, hermit | 1 | geral | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | idin989x | shikata | 1 | geral | 0 | 0 | não | não | dano 2d4+1 | arquivo do jogo |  |
| sem nome (engrenagem) | idin994x | cduh8004, rldumbh e mais 5 | 1 | geral | 0 | 0 | Feitiço | não | confusão 2.5 rod. | arquivo do jogo |  ABERTO: DURACAO QUEBRADA: confusão 15 s |
| sem nome (engrenagem) | idin995x | frostsal, invissal e mais 5 | 1 | geral | 0 | 0 | não | não | dano 1d6 | arquivo do jogo |  |
| sem nome (engrenagem) | idin996x | msmsalf, rldsalfi e mais 6 | 1 | geral | 0 | 0 | não | não | dano 1d6 | arquivo do jogo |  |
| sem nome (engrenagem) | idinvis | 00hadya, 00rogba1 e mais 2 | 1 | - | 9 | 1 | não | sim | invisível 1000 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | idinvis4 | 40bdcult, 40cultww | 1 | - | 9 | 1 | não | sim | invisível | arquivo do jogo |  |
| sem nome (engrenagem) | idinvis5 | 00ochx, 00sglb e mais 37 | 1 | - | 9 | 1 | não | não | efeito 47 | arquivo do jogo |  |
| sem nome (engrenagem) | idinvis6 | 00sglb, 41cornug e mais 17 | 1 | - | 1 | 50 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | idinvis7 | 00sglb, 41cornug e mais 13 | 1 | - | 1 | 50 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | idinvis8 | 00bashsh | 1 | - | 1 | 50 | não | não | invisível; efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | idinvis9 | 00arif, 00bashsh e mais 10 | 1 | - | 1 | 50 | não | não | efeito 47; efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | idinvs13 | 61mandal | 1 | - | 9 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | idinvs14 | 61mandal | 1 | - | 1 | 50 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | idinvul | 00bashsh, 41oriaes e mais 5 | 1 | - | 0 | 1 | não | não | efeito 32; efeito 146; efeito 77; efeito 224; efeito 26; efeito 46; ... | arquivo do jogo |  |
| sem nome (engrenagem) | idmxhps | eepomab, pomimg | 6 | - | 9 | 1 | não | sim | curar+100 | arquivo do jogo |  |
| sem nome (engrenagem) | idrinvs | es8watr, esmerth e mais 26 | 6 | - | 9 | 1 | não | não | efeito 47 | arquivo do jogo |  |
| sem nome (engrenagem) | idshp20m | 52mnkcr2, 52mnkcrb | 1 | - | 1 | 50 | não | não | curar+100; curar+20 | arquivo do jogo |  |
| sem nome (engrenagem) | idshp25m | 52mnkcr2, 52mnkcrb | 1 | - | 1 | 50 | não | não | curar+100; curar+25 | arquivo do jogo |  |
| sem nome (engrenagem) | idshp30m | 52mnkcr2, 52mnkcrb | 1 | - | 1 | 50 | não | não | curar+100; curar+30 | arquivo do jogo |  |
| sem nome (engrenagem) | idshp40m | 52mnkcr2, 52mnkcrb | 1 | - | 1 | 50 | não | não | curar+100; curar+40 | arquivo do jogo |  |
| sem nome (engrenagem) | idshp50m | 52mnkcr2, 52mnkcrb | 1 | - | 1 | 50 | não | não | curar+100; curar+50 | arquivo do jogo |  |
| sem nome (engrenagem) | idtrlre | dlsnotr, invistrl e mais 10 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | idtrlreg | dlsnotr, invistrl e mais 10 | 1 | - | 8 | 1 | não | não | dissipar; efeito 11; efeito 2; efeito 4; efeito 46; efeito 75; ... | arquivo do jogo | 26 |
| sem nome (engrenagem) | idwi417x | cdpresio, presio | 1 | geral | 0 | 0 | Feitiço | sim | dano 2d4; fúria 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | idwi619b | 61izbela, 61prisi1 e mais 3 | 6 | - | 0 | 1 | não | sim | Força 10 rod.; efeito 15 10 rod.; efeito 10 10 rod.; invocar 166.667 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | iwchunk | 52mnkcl, 52mnkcl1 e mais 1 | 1 | - | 1 | 50 | não | não | matar | arquivo do jogo |  |
| sem nome (engrenagem) | iwcprem | 61mandal | 1 | - | 1 | 50 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | iwdbump | 00sglb | 1 | - | 0 | 30 | não | não | efeito 300 | arquivo do jogo |  |
| sem nome (engrenagem) | iwin994x | 41sbwht, 41sduhk e mais 6 | 1 | geral | 0 | 0 | Feitiço | não | confusão 4 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | iwin996x | 41sdsal, 41sssal e mais 1 | 1 | geral | 0 | 0 | não | não | dano 2d6 | arquivo do jogo |  |
| sem nome (engrenagem) | iwjumpof | 00bashsh, 00sglb e mais 14 | 1 | - | 0 | 1 | não | não | efeito 222 | arquivo do jogo |  |
| sem nome (engrenagem) | iwperai | 52mnkbr, 52mnkbr1 e mais 37 | 1 | - | 1 | 50 | não | não | efeito 293 | arquivo do jogo |  |
| sem nome (engrenagem) | iwshp0 | 40bdcult, 40cultww | 1 | - | 1 | 50 | não | não | curar | arquivo do jogo |  |
| sem nome (engrenagem) | iwwi084 | 41oriaes | 10 | - | 0 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | iwwi417x | 00jabir, 00nur e mais 16 | 1 | geral | 0 | 0 | Feitiço | sim | dano 3d4; fúria 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | iwwi422b | 53dridwi, 53driwih e mais 33 | 4 | evocação | 4 | 100 | Feitiço | sim | dano+30 | arquivo do jogo |  |
| sem nome (engrenagem) | iwwi424y | 50limha2, 53imphra e mais 15 | 1 | evocação | 1 | 50 | Petrificação | sim | dano 6d4 | arquivo do jogo |  |
| sem nome (engrenagem) | iwwi424z | 50limha2, 53imphra e mais 15 | 0 | - | 1 | 40 | Feitiço | sim | dano 10d4; efeito 146 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | jwcomet | orphan2 | 1 | - | 1 | 100 | não | não | efeito 269 0.166667 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | k#cure12 | k#famrem, k#famsum | 1 | - | 0 | 50 | não | não | curar+12 | arquivo do jogo |  |
| sem nome (engrenagem) | k#cure24 | k#famrem, k#famsum | 1 | - | 0 | 50 | não | não | curar+24 | arquivo do jogo |  |
| sem nome (engrenagem) | k#cure4 | k#famsum | 1 | - | 0 | 50 | não | não | curar+4 | arquivo do jogo |  |
| sem nome (engrenagem) | k#cure6 | k#famsum | 1 | - | 0 | 50 | não | não | curar+6 | arquivo do jogo |  |
| sem nome (engrenagem) | k#cure9 | k#famrem, k#famsum | 1 | - | 0 | 50 | não | não | curar+9 | arquivo do jogo |  |
| sem nome (engrenagem) | k#unrest | k#telbgt | 1 | - | 0 | 1 | não | não | curar+100; efeito 93 | arquivo do jogo |  |
| sem nome (engrenagem) | k#unsele | alora, alora6 e mais 85 | 1 | - | 0 | 1 | não | não | efeito 365 | arquivo do jogo |  |
| sem nome (engrenagem) | k#unselr | alora, alora6 e mais 85 | 1 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | keldorn | keldor10, keldor12 e mais 4 | 4 | evocação | 4 | 1000 | não | não | dano+5 | arquivo do jogo |  |
| sem nome (engrenagem) | leat23a | ohb2phar, sendai | 4 | evocação | 3 | 1000 | não | não | dano 1d4 | arquivo do jogo |  |
| sem nome (engrenagem) | nabpara | abydem01, demnab01 e mais 10 | 1 | geral | 0 | 0 | não | não | efeito 272 | arquivo do jogo |  |
| sem nome (engrenagem) | nabparab | abydem01, demnab01 e mais 10 | 3 | encantamento | 3 | 35 | Feitiço -1 | sim | prender 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | oh_vsbl | ohbvmp01, ohnlanne e mais 1 | 1 | - | 0 | 40 | não | não | efeito 136 | arquivo do jogo |  |
| sem nome (engrenagem) | ohbbleed | ohbdev02 | 1 | - | 0 | 60 | não | não | efeito 177 0.166667 rod.; dano+1; dano+1 1 rod.; dano+1 2 rod.; dano+1 3 rod.; dano+1 4 rod.; ... | arquivo do jogo |  |
| sem nome (engrenagem) | ohbdcorn | ohbdev02 | 1 | - | 0 | 60 | não | não | efeito 177 0.166667 rod.; atordoar 2 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | ohbewwsl | ohbewwei, ohbgol01 e mais 2 | 1 | - | 0 | 1 | não | não | lentidão 2 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | ohbimpri | ohbdem01, ohbdem02 e mais 52 | 1 | - | 0 | 300 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | ohbinvul | ohbbclt1, ohbbclt2 e mais 61 | 1 | - | 0 | 100 | não | não | efeito 208; efeito 120; efeito 102; efeito 100 | arquivo do jogo |  |
| sem nome (engrenagem) | ohdsw0 | dorn, dorn10 e mais 7 | 0 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | ohdsw1 | dorn, dorn10 e mais 7 | 0 | - | 0 | 1 | não | não | efeito 278 1200 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | ohdsw2 | dorn, dorn10 e mais 7 | 0 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | ohdsw3 | dorn, dorn2 e mais 2 | 0 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | ohdsw4 | dorn, dorn10 e mais 7 | 1 | - | 0 | 32767 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | ohdtitle | dorn10, dorn12 e mais 2 | 0 | - | 1 | 40 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | ohhdrai2 | ohhex10, ohhex11 e mais 5 | 1 | - | 0 | 2 | não | não | efeito 10 5 rod.; efeito 138 1 rod.; efeito 165 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | ohhfrost | ohhdecoy | 3 | - | 0 | 100 | não | não | matar; efeito 208 | arquivo do jogo |  |
| sem nome (engrenagem) | ohnkill | ohnamani, ohndaxus e mais 1 | 1 | - | 0 | 40 | não | não | matar | arquivo do jogo |  |
| sem nome (engrenagem) | ohrhug | wilson13, wilson9 | 0 | - | 0 | 30 | não | não | efeito 177; dano 2d6 | arquivo do jogo |  |
| sem nome (engrenagem) | ohsmode2 | barbari2, bard2 e mais 12 | 1 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | ohsmode3 | a, aerbod01 e mais 229 | 1 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | ohtmps2d | kpchap01 | 2 | invocação | 1 | 40 | não | sim | armadura 10 rod.; acerto 10 rod.; efeito 18 10 rod.; efeito 22 10 rod.; salvamento 10 rod.; efeito 34 10 rod.; ... | arquivo do jogo |  |
| sem nome (engrenagem) | ohtmps2e | kpchap01 | 2 | invocação | 1 | 40 | não | sim | armadura 10 rod.; acerto 10 rod.; efeito 18 10 rod.; efeito 22 10 rod.; salvamento 10 rod.; efeito 34 10 rod.; ... | arquivo do jogo |  |
| sem nome (engrenagem) | ohwakeup | ohdvern | 0 | abjuração | 0 | 20 | Feitiço -10 | não | efeito 146 0.333333 rod.; efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | ojdiv01 | 00ochx | 1 | - | 1 | 50 | não | não | curar-3; curar-6; curar-9; curar-12; curar-15; curar-18; ... | arquivo do jogo |  |
| sem nome (engrenagem) | spauru | gorgua01 | 7 | evocação | 2 | 6 | não | não | dano 2d12 | arquivo do jogo |  |
| sem nome (engrenagem) | spbd002 | bdbf1, bdbf2 e mais 31 | 1 | necromancia | 0 | 1000 | não | não | drenar nível | arquivo do jogo |  |
| sem nome (engrenagem) | spbd002a | bdbf1, bdbf2 e mais 31 | 1 | necromancia | 0 | 1000 | não | não | efeito 146; curar+10; drenar nível | arquivo do jogo |  |
| sem nome (engrenagem) | spbgbfs2 | 60atala, 63buvai e mais 56 | 1 | - | 0 | 1000 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spbp001 | barbari2, bard2 e mais 12 | 0 | - | 0 | 1 | não | não | efeito 295; imunidade | arquivo do jogo |  |
| sem nome (engrenagem) | spcl237d | bdcru108, bdcult01 e mais 35 | 4 | evocação | 3 | 1000 | não | não | dano 1d8+2 | arquivo do jogo |  |
| sem nome (engrenagem) | spcl239a | ohb1rasd, ohbdmnk1 e mais 18 | 4 | - | 1 | 0 | Feitiço | sim | dano 9d6; efeito 177; cegueira 100 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spcl321d | alufie01, amcapt01 e mais 716 | 1 | - | 0 | 1 | não | não | armadura 5 rod.; acerto 5 rod.; dano a mais 5 rod.; efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | spdn01a | bdabibla, bdabigre e mais 124 | 1 | necromancia | 1 | 1 | não | não | dano+100 | arquivo do jogo |  |
| sem nome (engrenagem) | spimixd | elemimix, elemzaam | 4 | evocação | 3 | 1000 | não | não | dano 1d12+8 | arquivo do jogo |  |
| sem nome (engrenagem) | spin104a | amelm01, bdccarc1 e mais 21 | 1 | necromancia | 0 | 30 | não | sim | dano+4 | arquivo do jogo |  |
| sem nome (engrenagem) | spin106a | amelm01, bdcccle1 e mais 64 | 1 | necromancia | 3 | 1 | não | sim | dano 6d6; efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | spin545a | gorgit, gorgith2 | 1 | necromancia | 1 | 10 | não | sim | dano 1d6+4 | arquivo do jogo |  |
| sem nome (engrenagem) | spin593 | shupol01 | 5 | invocação | 1 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin595v | dragyell | 1 | - | 3 | 30 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin665 | bazeye03 | 1 | adivinhação | 0 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin725 | trskin03 | 1 | - | 1 | 100 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | spin728 | trskin01 | 1 | - | 1 | 100 | não | não | substituir | arquivo do jogo |  |
| sem nome (engrenagem) | spin729 | trskin01, trskin03 | 1 | - | 1 | 100 | não | não | efeito 53 16666.7 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spin745 | aerbod01, aerie10 e mais 4 | 0 | abjuração | 1 | 1 | não | não | efeito 107 | arquivo do jogo |  |
| sem nome (engrenagem) | spin794 | dadrow20, dagenie e mais 6 | 1 | adivinhação | 1 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin795 | suelfw9, udgith02 e mais 1 | 1 | adivinhação | 1 | 100 | não | não | efeito 269 0.5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spin796 | dadrow20, dagenie e mais 6 | 1 | adivinhação | 1 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin797 | dadrow20, dagenie e mais 6 | 1 | invocação | 1 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin800 | udpent | 1 | adivinhação | 1 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin817 | c6bodhi | 3 | - | 0 | 1 | não | não | lentidão 1.66667e+06 rod.; Força; efeito 15; dano+20 | arquivo do jogo | 28 |
| sem nome (engrenagem) | spin818 | c6del, c6harei e mais 5 | 3 | - | 0 | 1 | não | não | lentidão 1.66667e+06 rod.; Força | arquivo do jogo | 28 |
| sem nome (engrenagem) | spin830 | dragsilv, udsilver | 4 | transmutação | 4 | 40 | não | sim | mudar de forma 611000 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spin833v | ohdddolr, ohddixth | 1 | - | 3 | 30 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin835 | bdettin, bdghostf e mais 37 | 1 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin867 | dadrow10, dadrow11 e mais 77 | 1 | - | 0 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin891a | moondog, ohdcdawg | 1 | - | 0 | 1000 | não | não | dano+5 1 rod.; dano+5 2 rod.; dano+5; efeito 106 0.166667 rod.; medo 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spin893v | ohryxtra | 6 | - | 4 | 15 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin899 | hlkang, lassal02 | 1 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin905 | amarch01, botsmith e mais 17 | 1 | - | 3 | 5 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spin906 | bdelefir, elairsu1 e mais 3 | 0 | - | 0 | 1 | não | não | efeito 365; efeito 106 2.83333 rod.; efeito 146; moral 2.83333 rod.; imunidade 2.83333 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spin997a | abydem01, demnab01 e mais 12 | 1 | - | 0 | 1000 | não | sim | dano 6d6 | arquivo do jogo |  |
| sem nome (engrenagem) | spinhumr | 00jabir, 00nur e mais 929 | 1 | - | 0 | 32767 | não | não | efeito 172; efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | spinhumw | 00jabir, 00nur e mais 786 | 1 | - | 0 | 32767 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | spja01a | jahei12b, jahei14 e mais 9 | 5 | necromancia | 0 | 1000 | não | não | efeito 32; efeito 146; efeito 31; dano+10; efeito 367 10.1667 rod.; efeito 177 10 rod.; ... | arquivo do jogo |  |
| sem nome (engrenagem) | sppr115c | amaran, archdr e mais 61 | 1 | evocação | 0 | 1000 | Feitiço | sim | dano 1d6+20 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr115d | amaran, archdr e mais 61 | 1 | evocação | 0 | 1000 | Feitiço | sim | dano 1d6+40 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr203d | 12nolan, 20orcshm e mais 332 | 2 | invocação | 0 | 40 | não | sim | efeito 131 10 rod.; efeito 325 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | sppr203e | 12nolan, 20orcshm e mais 332 | 2 | invocação | 0 | 40 | não | sim | efeito 137 10 rod.; efeito 325 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | sppr323d | anomen10, anomen12 e mais 46 | 3 | necromancia | 0 | 1 | não | não | dano 1d6 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr326a | cernd10, cernd12 e mais 19 | 3 | transmutação | 6 | 1 | não | não | doença | arquivo do jogo |  |
| sem nome (engrenagem) | sppr329a | aerbod01, aerie e mais 18 | 3 | necromancia | 0 | 1000 | não | sim | efeito 343 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr427a | cernd10, cernd12 e mais 10 | 1 | evocação | 0 | 100 | não | não | dano 2d10 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr427b | cernd10, cernd12 e mais 10 | 1 | evocação | 0 | 100 | não | não | dano 3d10 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr450a | bdmkhi7 | 1 | invocação | 0 | 100 | não | sim | acerto 10 rod.; salvamento 10 rod.; efeito 34 10 rod.; efeito 35 10 rod.; efeito 36 10 rod.; efeito 37 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | sppr450b | bdmkhi7 | 1 | invocação | 0 | 40 | Feitiço | sim | dano 10d4 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr503d | 11elytha, 12nolan e mais 405 | 5 | evocação | 0 | 40 | Feitiço | sim | dano 20d8 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr504a | 61prisi2, aerie e mais 61 | 5 | necromancia | 0 | 1000 | não | não | efeito 32; efeito 146; efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr518a | aerie, aerie10 e mais 51 | 5 | encantamento | 0 | 40 | não | sim | acerto 20 rod.; efeito 1 20 rod.; efeito 325 20 rod.; imunidade 20 rod.; efeito 18 20 rod.; efeito 93 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | sppr518b | aerie, aerie10 e mais 51 | 5 | encantamento | 0 | 40 | não | sim | acerto 20 rod.; efeito 325 20 rod.; efeito 18 20 rod.; efeito 93 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | sppr550a | bdmkhi7 | 5 | necromancia | 0 | 1000 | não | não | efeito 32; efeito 146; efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr609d | amelm01, bazliz01 e mais 29 | 4 | - | 0 | 1 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | sppr707a | amelm01, bazliz01 e mais 29 | 7 | evocação | 0 | 8 | Feitiço | não | dano 20d6; matar | arquivo do jogo |  |
| sem nome (engrenagem) | sppr707b | amelm01, bazliz01 e mais 29 | 7 | evocação | 0 | 8 | Feitiço | sim | efeito 146; cegueira 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | sppr707c | amelm01, bazliz01 e mais 29 | 7 | evocação | 0 | 8 | não | não | dano 3d6 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr712a | 40bdawn, 61prisi2 e mais 23 | 7 | necromancia | 0 | 1000 | não | não | efeito 32; efeito 146; curar+100; efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr729a | ohbtim03, ohbtim04 e mais 5 | 7 | necromancia | 0 | 1000 | não | não | efeito 32; efeito 146; curar 3d10+19; efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr730d | chgood09, demogor2 e mais 13 | 7 | evocação | 3 | 1000 | não | não | dano 2d10+2 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr750b | bdbelhif | 1 | - | 0 | 1 | não | sim | labirinto 5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | sppr951d | baelot7, baeloth | 4 | evocação | 3 | 1000 | não | não | dano 1d8+2 | arquivo do jogo |  |
| sem nome (engrenagem) | sppr952d | gdruid | 4 | evocação | 3 | 1000 | não | não | dano 1d8+2 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi118a | 11oswald, 12caball e mais 875 | 1 | - | 0 | 1000 | não | não | cegueira 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spwi118d | 11oswald, 12caball e mais 875 | 1 | - | 0 | 1000 | não | não | cegueira 10 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spwi118e | 11oswald, 12caball e mais 875 | 1 | - | 0 | 1000 | não | não | atordoar 3 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spwi118g | 11oswald, 12caball e mais 875 | 1 | - | 0 | 1000 | não | não | atordoar 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spwi119a | 12caball, 41necrom e mais 282 | 1 | necromancia | 0 | 1000 | não | sim | dano+4 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi204b | aerie10, aerie11 e mais 109 | 2 | evocação | 0 | 1000 | Feitiço | sim | dano 8d3 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi204c | aerie10, aerie11 e mais 109 | 2 | evocação | 0 | 1000 | Feitiço | sim | dano 8d6 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi314a | 41necrom, 41rnecro e mais 123 | 1 | necromancia | 3 | 1 | não | sim | dano 6d6; efeito 177 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi403d | 41ondabo, 41sdji e mais 227 | 4 | evocação | 3 | 1000 | não | não | dano 1d8+2 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi411b | 00sgfyr, 00sglb e mais 321 | 4 | - | 4 | 50 | não | não | sono 22 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spwi413a | 61izbel2, 61izbela e mais 22 | 0 | transmutação | 0 | 40 | não | sim | efeito 185 10 rod.; invisível 10 rod.; efeito 1 10 rod.; efeito 176 10 rod.; imunidade 10 rod.; efeito 120 10 rod.; ... | arquivo do jogo |  |
| sem nome (engrenagem) | spwi414a | 41necrom, 41nick e mais 177 | 1 | - | 0 | 1000 | Feitiço | não | efeito 31; dano 2d4 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi418d | 00jabir, 00nur e mais 273 | 4 | evocação | 3 | 1000 | não | não | dano 1d8+2 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi429b | amfaheed, aran02 e mais 53 | 4 | evocação | 4 | 100 | Feitiço | sim | dano+20 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi431y | arnwar06, bdzaviak e mais 75 | 1 | invocação | 0 | 1000 | Petrificação | sim | dano 4d4 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi431z | arnwar06, bdzaviak e mais 75 | 1 | - | 0 | 1000 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spwi523d | 25spell, 53imphra e mais 199 | 5 | evocação | 3 | 0 | Feitiço | sim | dano 15d6 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi524b | 51harsho, amcst04 e mais 61 | 1 | evocação | 0 | 1000 | Feitiço | sim | dano 1d4; imunidade; efeito 333; efeito 333 0.5 rod.; efeito 333 0.166667 rod.; efeito 333 1.5 rod.; ... | arquivo do jogo |  |
| sem nome (engrenagem) | spwi524c | 51harsho, amcst04 e mais 61 | 1 | - | 0 | 1000 | não | não | dano 2d6 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi711a | 61izbel2, aerie12 e mais 55 | 1 | - | 0 | 32767 | não | não | efeito 111 1.5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spwi818a | 60atala, 63buvai e mais 53 | 1 | evocação | 0 | 1000 | não | sim | efeito 146 1.16667 rod.; efeito 177; sono 4 rod.; dano 6d6 2 rod.; dano 4d6 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spwi818b | 60atala, 63buvai e mais 53 | 1 | - | 0 | 1000 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spwi918a | bazdra01, gorapr e mais 15 | 1 | evocação | 0 | 1000 | não | sim | efeito 146 1.16667 rod.; efeito 177; sono 2 rod.; dano 4d10 2 rod.; dano 3d10 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | spwi918b | bazdra01, gorapr e mais 15 | 1 | - | 0 | 1000 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | spwi933 | dursword | 0 | - | 0 | 1 | não | não | efeito 153 | arquivo do jogo |  |
| sem nome (engrenagem) | spwi987 | dreppi3, erik3 e mais 9 | 1 | - | 1 | 1 | não | não | substituir | arquivo do jogo |  |
| sem nome (engrenagem) | spwi988 | elmins4, gorion3 e mais 1 | 1 | - | 1 | 1 | não | não | substituir | arquivo do jogo |  |
| sem nome (engrenagem) | sr_cael | bdcaela2, bdcaela3 e mais 1 | 1 | - | 1 | 50 | não | não | efeito 27; efeito 29; efeito 63; efeito 171; efeito 104 | arquivo do jogo |  |
| sem nome (engrenagem) | sr_haer | haer10, haer11 e mais 3 | 1 | - | 1 | 50 | não | não | efeito 171; efeito 104 | arquivo do jogo |  |
| sem nome (engrenagem) | sr_vcba | a, baelot7 e mais 11 | 1 | - | 1 | 50 | não | não | efeito 91; efeito 37; efeito 171; efeito 272; efeito 104 | arquivo do jogo |  |
| sem nome (engrenagem) | srdblind | a, baelot7 e mais 11 | 1 | - | 1 | 50 | não | não | efeito 278 10 rod.; efeito 325 10 rod.; efeito 275 10 rod.; efeito 90 10 rod.; efeito 91 10 rod.; efeito 92 10 rod.; ... | arquivo do jogo |  |
| sem nome (engrenagem) | trollreg | 20vrek, 30troll e mais 68 | 1 | - | 8 | 1 | não | não | dissipar; efeito 146; efeito 2; imunidade 0.166667 rod.; efeito 173 3.33333 rod.; imunidade 3.33333 rod.; ... | arquivo do jogo | 26 |
| sem nome (engrenagem) | ubmkliv | ubmalkal | 1 | - | 0 | 1 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc001 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc002 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc003 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc004 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc005 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc006 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc007 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc008 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc009 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc010 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc011 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc012 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc013 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc014 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc015 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc016 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc017 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc018 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc019 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc020 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc021 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc022 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc023 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc024 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc025 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc026 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc027 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc028 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc029 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc030 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc031 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc032 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc033 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc034 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc035 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc036 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc037 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc038 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc039 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc040 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc041 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc042 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc043 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc044 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc045 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc046 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc047 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc048 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc049 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc050 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc051 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc052 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc053 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc054 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc055 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc056 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc057 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc058 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc059 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc060 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc061 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc062 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc063 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc064 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc065 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc066 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc067 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc068 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc069 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc070 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc071 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc072 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc073 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc074 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc075 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc076 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc077 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc078 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc079 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc080 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc081 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc082 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc083 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc084 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc085 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc086 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc087 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc088 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc089 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc090 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc091 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc092 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc093 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc094 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc095 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc096 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc097 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc098 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc099 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc100 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc101 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc102 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc103 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc104 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc105 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc106 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc107 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc108 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc109 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc110 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc111 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc112 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc113 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc114 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc115 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc116 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc117 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc118 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc119 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc120 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc121 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc122 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc123 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc124 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc125 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc126 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc127 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc128 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc129 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc130 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc131 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc132 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc133 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc134 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc135 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc136 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc137 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc138 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc139 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc140 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc141 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc142 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc143 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc144 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc145 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc146 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc147 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc148 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc149 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc150 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc151 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc152 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc153 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc154 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc155 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc156 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc157 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc158 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc159 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc160 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc161 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc162 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc163 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc164 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc165 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc166 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc167 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc168 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc169 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc170 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc171 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc172 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc173 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc174 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc175 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc176 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc177 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc178 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc179 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc180 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc181 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc182 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc183 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc184 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc185 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc186 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc187 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc188 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc189 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc190 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc191 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc192 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc193 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc194 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc195 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc196 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc197 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc198 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc199 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc200 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc201 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc202 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc203 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc204 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc205 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc206 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc207 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc208 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc209 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc210 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc211 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc212 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc213 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc214 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc215 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc216 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc217 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc218 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc219 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc220 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc221 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc222 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc223 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc224 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc225 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc226 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc227 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc228 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc229 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc230 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc231 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc232 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc233 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc234 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc235 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc236 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc237 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc238 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc239 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc240 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc241 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc242 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc243 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc244 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc245 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc246 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc247 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc248 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc249 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvc250 | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 53 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11a | 11denham, 11elytha e mais 488 | 1 | - | 0 | 1 | não | não | curar+3 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11b | 11denham, 11elytha e mais 488 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11c | 11denham, 11elytha e mais 488 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11d | 11elytha, 12nolan e mais 159 | 1 | - | 0 | 1 | não | não | curar+4 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11e | 11elytha, 12nolan e mais 159 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11f | 11elytha, 12nolan e mais 159 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11g | 11denham, 11elytha e mais 414 | 1 | - | 0 | 1 | não | não | curar+5 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11h | 11denham, 11elytha e mais 414 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11i | 11denham, 11elytha e mais 414 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11j | 11denham, 11elytha e mais 509 | 1 | - | 0 | 1 | não | não | curar+6 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11k | 11denham, 11elytha e mais 509 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11l | 11denham, 11elytha e mais 509 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11m | 11elytha, 12nolan e mais 430 | 1 | - | 0 | 1 | não | não | curar+7 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11n | 11elytha, 12nolan e mais 430 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11o | 11elytha, 12nolan e mais 430 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11p | 11elytha, 12nolan e mais 300 | 1 | - | 0 | 1 | não | não | curar+8 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11q | 11elytha, 12nolan e mais 300 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11r | 11elytha, 12nolan e mais 300 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11s | 62saralo, 67toral e mais 21 | 1 | - | 0 | 1 | não | não | curar+9 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11t | 62saralo, 67toral e mais 21 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcl11u | 62saralo, 67toral e mais 21 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvcorpo | 00bashsh, 40bdawn e mais 97 | 1 | - | 1 | 0 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | uvd000 | fenten | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd002 | bdidylet, devaevil e mais 9 | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd005 | elemchan | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd006 | elemcryo, finsol03 | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd007 | elemhydr | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd008 | elemimix | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd009 | elemogre | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd010 | elemsunn | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd011 | elemyanc, finsol02 | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd012 | elemzaam | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd013 | finsol04 | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd016 | cyirong, golemiro | 1 | geral | 0 | 100 | Morte -4 | não | matar; dano 1d8 | arquivo do jogo |  |
| sem nome (engrenagem) | uvd023 | elemep03, mepsal01 e mais 1 | 1 | - | 0 | 100 | Petrificação | não | atordoar 2 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvd024 | ohbbrvgr | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd028 | ohdplanb, ohdplanj e mais 7 | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd030 | chalrv01 | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd070 | chevil09, hllayen | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd072 | chalpc09, chalpc10 e mais 7 | 1 | - | 0 | 100 | não | não | dissipar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd081 | bdpatres, ulraun | 1 | - | 0 | 100 | Varinha | sim | sono 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvd082 | cedelich, grvlch01 | 1 | - | 0 | 100 | Morte -4 | sim | dano 1d10; matar | arquivo do jogo |  |
| sem nome (engrenagem) | uvd083 | 50drawy, 51drawy | 1 | - | 0 | 100 | Sopro -10 | não | lentidão 2 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvdesdar | aerbod01, aerie e mais 142 | 1 | - | 0 | 0 | não | não | efeito 172; efeito 171; efeito 172 35 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvdinvp | 30orcwd, 41mystic e mais 356 | 2 | adivinhação | 2 | 1 | não | não | efeito 146 | arquivo do jogo |  |
| sem nome (engrenagem) | uvdinvs | 30orcwd, 41mystic e mais 356 | 2 | - | 0 | 1 | não | sim | efeito 272 200 rod.; efeito 193 200 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvdmal1 | aerbod01, aerie e mais 175 | 1 | - | 0 | 40 | não | não | efeito 115 | arquivo do jogo |  |
| sem nome (engrenagem) | uvdmal2 | aerbod01, aerie e mais 175 | 1 | - | 0 | 40 | não | não | efeito 115 | arquivo do jogo |  |
| sem nome (engrenagem) | uvdmal3 | aerbod01, aerie e mais 175 | 1 | - | 0 | 40 | não | não | efeito 115 | arquivo do jogo |  |
| sem nome (engrenagem) | uvdmal4 | aerbod01, aerie e mais 175 | 1 | - | 0 | 40 | não | não | efeito 115 | arquivo do jogo |  |
| sem nome (engrenagem) | uvdmalp | aerbod01, aerie e mais 171 | 2 | - | 0 | 1 | não | sim | efeito 146; efeito 272 210 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvdmalu | aerbod01, aerie e mais 175 | 2 | adivinhação | 2 | 5 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvdmalw | amelm01, bdikros e mais 6 | 2 | - | 0 | 1 | não | sim | efeito 146; efeito 272 200 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvdr07a | 20dereth, 20malara e mais 86 | 1 | - | 0 | 1 | não | não | curar | arquivo do jogo |  |
| sem nome (engrenagem) | uvdr07b | 20dereth, 20malara e mais 86 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvdr07c | 20dereth, 20malara e mais 86 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvengol | uvagu2, uvagu3 e mais 1 | 1 | - | 0 | 40 | não | não | dano 1d8+4; efeito 126 1 rod.; efeito 278 1 rod.; armadura 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvflg1 | 00jabir, 00nur e mais 1335 | 1 | - | 0 | 1 | não | não | efeito 286 0.5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvflg2 | 00jabir, 00nur e mais 1335 | 1 | - | 0 | 1 | não | não | efeito 286 0.5 rod.; efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvflg3 | 00jabir, 00nur e mais 1335 | 1 | - | 0 | 1 | não | não | efeito 286 0.5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvflg4 | 10kicksh, 11denham e mais 1108 | 1 | - | 0 | 1 | não | não | efeito 286 0.5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvflga | 11denham, 40odea e mais 238 | 1 | - | 0 | 1 | não | não | efeito 1 0.5 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvflvd | 00jabir, 00nur e mais 239 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvflvf | 11denham, 40odea e mais 238 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvflvq | 10kicksh, 11denham e mais 1108 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvflvx | 10kicksh, 11denham e mais 1108 | 1 | - | 0 | 1 | não | não | efeito 326 | arquivo do jogo |  |
| sem nome (engrenagem) | uvma05a | uvma05d | 1 | - | 0 | 1 | não | não | efeito 278 1.16667 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc01 | angaar, ar18dwaf e mais 169 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc06 | accalia, barl e mais 56 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc07 | 20sabrin, alvanh e mais 123 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc08 | baresh, baresh2 e mais 90 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc09 | bodfgt01, braiwa5 e mais 2 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc11 | giantfg, giantfn e mais 4 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc14 | 10brogan, 10gohar e mais 357 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc15 | ankhegq | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc16 | dink | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc18 | aegnoll, appar e mais 180 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc19 | 10jorun, 11koluhm e mais 82 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc23 | ohbszass, ohnszass | 1 | - | 0 | 100 | Feitiço -4 | sim | efeito 146 3.83333 rod.; prender 4 rod.; dano 1d6+1; efeito 146 1 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc34 | 10blanc, 10cranda e mais 212 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc36 | 10black, 12black e mais 327 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc37 | 10reig, 11deagle e mais 630 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc38 | 10kicksh, 10magdr e mais 518 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc40 | gnollper | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc41 | 20sabrin, 60heart e mais 51 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvmenc43 | 12illigm, baronp e mais 137 | 1 | - | 0 | 0 | não | não | efeito 122 | arquivo do jogo |  |
| sem nome (engrenagem) | uvoqueda | c#stlmst, elmin1 e mais 3 | 1 | invocação | 0 | 100 | não | não | só desenho e som | arquivo do jogo |  |
| sem nome (engrenagem) | uvredma | uvair2, uvair3 e mais 1 | 1 | - | 0 | 40 | não | não | efeito 326; dano 2d8 | arquivo do jogo |  |
| sem nome (engrenagem) | uvredmm | uvair2, uvair3 e mais 1 | 1 | - | 0 | 40 | não | não | matar | arquivo do jogo |  |
| sem nome (engrenagem) | uvrpfo | alhel, amelm01 e mais 136 | 3 | abjuração | 3 | 1 | não | sim | efeito 84 200 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvrpfr | amelm01, bazdra01 e mais 77 | 3 | abjuração | 3 | 1 | não | sim | efeito 85 200 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvrrfo | aerbod01, aerie e mais 212 | 2 | transmutação | 5 | 1 | não | sim | efeito 30 20 rod.; efeito 84 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvrrfr | aerbod01, aerie e mais 212 | 2 | transmutação | 5 | 1 | não | sim | efeito 28 20 rod.; efeito 85 20 rod. | arquivo do jogo |  |
| sem nome (engrenagem) | uvs_ncae | bdcaela2, bdcaela3 e mais 1 | 1 | - | 1 | 50 | não | não | efeito 172 | arquivo do jogo |  |
| sem nome (engrenagem) | uvs_nhae | haer10, haer11 e mais 3 | 1 | - | 1 | 50 | não | não | efeito 172 | arquivo do jogo |  |
| sem nome (engrenagem) | uvs_nvic | a, baelot7 e mais 11 | 1 | - | 1 | 50 | não | não | efeito 172; efeito 171 | arquivo do jogo |  |
| Ácido de Mímico | spin913 | bdmimic, c#ebg1bd e mais 8 | 1 | - | 9 | 5 | não | não | dano 3d12 | arquivo do jogo |  |
| Égide | iwwi909 | 41nick, 53malavo e mais 5 | 9 | abjuração | 1 | 1 | não | sim | efeito 27 10 rod.; efeito 28 10 rod.; efeito 29 10 rod.; efeito 30 10 rod.; armadura 10 rod.; resistência à magia 10 rod.; ... | igual a spwi906 |  |
| Êxtase do Pai | spin864 | ppshad01 | 7 | necromancia | 0 | 40 | não | sim | matar; dano 2d8+1 | arquivo do jogo |  |
| Óculos de Vistas | spbd000 | bdzaviak | 1 | - | 1 | 20 | não | não | só desenho e som | arquivo do jogo |  |

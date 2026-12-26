# Feitiços iguais e feitiços escondidos (P153 e P155)

Gerado por `feiticos_iguais.py`; não editar à mão. Base lida: `_prova-iwd2ui`. Tudo saiu dos arquivos; nada foi lançado em jogo para estas listas.

## Resumo

- **Iguais com outro nome:** na mesma lista (só mago ou só sacerdote) há 2 pares iguais em tudo: Lâmina de Gelo e Lâmina de Gelo; Levantar os Mortos e Chamar Espírito.
- Entre mago e sacerdote há 4 pares iguais com nome diferente. Tirar um deles tira o feitiço daquela classe inteira.
- 25 pares da mesma lista têm o mesmo efeito, mas mudam tempo, alcance, área ou teste. Não são iguais; estão na tabela para decidir.
- **Escondidos ou sem acesso:** 7 feitiços de verdade podem virar opção. 6 são do IWD2 e já estão na conta do P93.
- Só com uma criatura, sem loja: nenhum. O mago comum não tem onde comprar o pergaminho.

## Iguais em tudo, na mesma lista (P153)

Ficam os dois de cada par, cada um com o motivo. Par novo sem motivo faz o programa sair 1.

| Um | Outro | Por que ficam os dois |
|---|---|---|
| Lâmina de Gelo (`sppr221`) | Lâmina de Gelo (`sppr332`) | É a mesma magia em duas listas: a do druida no 2º nível e a do clérigo no 3º, como no IWD2. O arquivo de uma exclui o clérigo e o da outra, o druida. Tirar uma tira a magia daquela classe. |
| Levantar os Mortos (`sppr504`) | Chamar Espírito (`sppr550`) | O Chamar Espírito é a versão do xamã e fica escondido do clérigo e do druida. Tirar um tira a magia do xamã ou do clérigo. |

O patrulheiro/clérigo usa as duas listas e pode ver a Lâmina de Gelo nos dois níveis [Provável, pela regra das classes; não visto em jogo]. É a mesma magia, sem prejuízo.

## Iguais em tudo, um do mago e outro do sacerdote

Recomendo manter os dois; no máximo, dar o mesmo nome.

| Um | Outro |
|---|---|
| Remover o Medo (`sppr108`) | Resistir ao Medo (`spwi210`) |
| Dissipar Invisibilidade (`sppr309`) | Detectar Invisibilidade (`spwi203`) |
| Dominação Mental (`sppr405`) | Dominação (`spwi506`) |
| Peles de Ferro (`sppr506`) | Pele de Pedra (`spwi408`) |

Com o mesmo nome nas duas listas, o que é normal: Detectar o Mal; Invocar Monstro I; Invocar Monstro II; Força do Touro; Barreira Elemental Menor; Animar os Mortos; Remover Maldição; Invocar Monstro III; Visão de Longa Distância; Invocar Monstro IV; Dispensar; Visão Verdadeira; Invocar Monstro V; Muralha de Fogo; Invocar Monstro VI; Banimento; Dreno de Energia; Símbolo, Atordoar; Símbolo, Morte; Barreira Elemental.

## Mesmo efeito, com outra medida, na mesma lista

Tempo, alcance e teste medidos no nível 20. "Pega todos" inclui o seu grupo. Na Escuridão, os 6 s são de cada toque: a área continua no chão.

| Um | Outro |
|---|---|
| Proteção contra o Mal (`sppr107`, 1º): toque; um alvo; 6 min; sem teste | Proteção contra o Mal, Raio de 3 m (`sppr408`, 4º): no próprio; em área, só aliados; 20 min; sem teste |
| Pensamento Rígido (`sppr311`, 3º): 10 m; um alvo; 1 min; contra magia; tem outros imunes | Confusão (`sppr709`, 7º): 14 m; em área, só inimigos; 1 min; contra magia com -2; tem outros imunes |
| Capa de Medo (`sppr416`, 4º): no próprio; em área, só inimigos; 24 s; contra magia; tem outros imunes | Símbolo, Medo (`sppr706`, 7º): 9 m; em área, pega todos; 48 s; contra magia com -4; tem outros imunes |
| Dispensar (`sppr432`, 4º): 30 m; um alvo; instantânea; contra magia; tem outros imunes | Banimento (`sppr620`, 6º): 30 m; em área, pega todos; instantânea; contra magia; tem outros imunes |
| Curar (`sppr607`, 6º): no próprio; um alvo; instantânea; sem teste | Cura Completa em Massa (`sppr746`, 7º): no próprio; em área, só aliados; instantânea; sem teste |
| Palavra Sagrada (`sppr710`, 7º): no próprio; em área, só inimigos; 1 min; sem teste; só maus | Palavra Profana (`sppr715`, 7º): no próprio; em área, pega todos; 1 min; sem teste; só bons |
| Símbolo, Atordoar (`sppr718`, 7º): 21 m; em área, pega todos; 48 s; contra magia com -4; tem outros imunes | Símbolo, Desesperança (`sppr733`, 7º): 9 m; em área, só inimigos; 2 min; contra magia com -2; tem outros imunes |
| Cegueira (`spwi106`, 1º): 9 m; um alvo; 10 min; contra magia | Escuridão, Raio de 4,5 metros (`spwi228`, 2º): 9 m; em área, só inimigos; 6 s; sem teste; morto-vivo é imune; tem outros imunes |
| Cegueira (`spwi106`, 1º): 9 m; um alvo; 10 min; contra magia | Palavra de Poder: Cegar (`spwi815`, 8º): 24 m; em área, só inimigos; 36 s; sem teste |
| Assustar (`spwi125`, 1º): 9 m; um alvo; 18 s; contra magia com -6; tem outros imunes | Horror (`spwi205`, 2º): 12 m; em área, só inimigos; 1 min; contra magia; tem outros imunes |
| Assustar (`spwi125`, 1º): 9 m; um alvo; 18 s; contra magia com -6; tem outros imunes | Emoção: Medo (`spwi428`, 4º): 15 m; em área, só inimigos; 30 s; contra magia |
| Assustar (`spwi125`, 1º): 9 m; um alvo; 18 s; contra magia com -6; tem outros imunes | Símbolo, Medo (`spwi811`, 8º): 21 m; em área, pega todos; 48 s; contra magia com -4; tem outros imunes |
| Horror (`spwi205`, 2º): 12 m; em área, só inimigos; 1 min; contra magia; tem outros imunes | Emoção: Medo (`spwi428`, 4º): 15 m; em área, só inimigos; 30 s; contra magia |
| Horror (`spwi205`, 2º): 12 m; em área, só inimigos; 1 min; contra magia; tem outros imunes | Símbolo, Medo (`spwi811`, 8º): 21 m; em área, pega todos; 48 s; contra magia com -4; tem outros imunes |
| Invisibilidade (`spwi206`, 2º): toque; um alvo; 2 h; sem teste | Invisibilidade, Raio de 3 m (`spwi307`, 3º): no próprio; em área, só aliados; 2 h; sem teste |
| Escuridão, Raio de 4,5 metros (`spwi228`, 2º): 9 m; em área, só inimigos; 6 s; sem teste; morto-vivo é imune; tem outros imunes | Palavra de Poder: Cegar (`spwi815`, 8º): 24 m; em área, só inimigos; 36 s; sem teste |
| Remover Magia (`spwi302`, 3º): 12 m; em área, só inimigos; instantânea; sem teste | Dissipar Magia (`spwi326`, 3º): 12 m; em área, pega todos; instantânea; sem teste |
| Invisibilidade Melhorada (`spwi405`, 4º): toque; um alvo; 2 min 18 s; sem teste | Porta das Sombras (`spwi505`, 5º): no próprio; um alvo; 2 min; sem teste |
| Invisibilidade Melhorada (`spwi405`, 4º): toque; um alvo; 2 min 18 s; sem teste | Invisibilidade em Massa (`spwi721`, 7º): 10 m; em área, só aliados; 2 min; sem teste |
| Palavra Secreta (`spwi419`, 4º): 12 m; um alvo; instantânea; sem teste | Chicote de Proteções de Khelben (`spwi705`, 7º): 6 m; um alvo; instantânea; sem teste |
| Emoção: Medo (`spwi428`, 4º): 15 m; em área, só inimigos; 30 s; contra magia | Símbolo, Medo (`spwi811`, 8º): 21 m; em área, pega todos; 48 s; contra magia com -4; tem outros imunes |
| Porta das Sombras (`spwi505`, 5º): no próprio; um alvo; 2 min; sem teste | Invisibilidade em Massa (`spwi721`, 7º): 10 m; em área, só aliados; 2 min; sem teste |
| Dominação (`spwi506`, 5º): 12 m; um alvo; 48 s; contra magia com -2; elfo é imune; meio-elfo é imune; tem outros imunes | Dominação em Massa (`spwi936`, 9º): 30 m; em área, só inimigos; 2 min; contra magia; elfo é imune; meio-elfo é imune; morto-vivo é imune; tem outros imunes |
| Dispensar (`spwi530`, 5º): 30 m; um alvo; instantânea; contra magia; tem outros imunes | Banimento (`spwi729`, 7º): 30 m; em área, pega todos; instantânea; contra magia; tem outros imunes |
| Símbolo, Morte (`spwi817`, 8º): 21 m; em área, pega todos; instantânea; contra morte; tem outros imunes | Palavra de Poder, Matar (`spwi912`, 9º): 24 m; um alvo; instantânea; sem teste; tem outros imunes |

## Escondidos que podem virar opção (P155 e P156)

| Feitiço | De quem | Nível no arquivo | O que falta e o cuidado |
|---|---|---|---|
| Névoa Corrosiva de Malavon (`idwi904`) | mago | 9º | A névoa de 9º nível do Malavon, do IWD1. Uma forma só: faltam as por nível, se for para crescer. |
| Agilidade Mental de Daer'Ragh (`marw201`) | mago | 2º | Pronto, com texto próprio e quatro formas por nível: lança feitiços mais rápido. |
| Agilidade Física de Daer'Ragh (`marw301`) | mago | 3º | Pronto, com texto próprio e quatro formas por nível: Destreza e ataque mais rápido. |
| Purificação da Alma de Daer'Ragh (`marw401`) | mago | 4º | Pronto, com texto próprio e cinco formas por nível: tira a espera entre um feitiço e outro. É forte. |
| Proteção contra o Bem, Raio de 3m (`ohprgd10`) | sacerdote | 4º | Pronto, de sacerdote, 14 formas por nível. Útil para grupo mau. |
| Transformação Drow (`spin825`) | mago | 1º | Vira drow de verdade. Falta texto próprio: usa o de Transmutar Outro. É de 1º nível no arquivo: escolher um nível. |
| Invocar Vaca (`spwi299`) | mago | 2º | Brincadeira do BG2, com pergaminho e sem loja. Funciona. |

Todos os de mago precisam de pergaminho à venda, e de sair da `HIDESPL.2DA` os que estão nela.

## Do IWD2, já trazidos só para as criaturas (P93)

Têm uma forma só, com a força de nível alto. Servem de base, não prontos. A `iwwi214` também existe, mas é a Força do BG2, não a do IWD2.

Dedos Congelantes (`iwpr117`); Centelhas Lunares (`iwpr226`); Planta Cambaleante (`iwpr723`); Banimento Menor (`iwwi524`); Relâmpago Globular (`iwwi525`); Esfolamento (`iwwi810`).

## Peças internas: deixar escondidas

| Feitiço | Por quê |
|---|---|
| Luzes Brilhantes (`bddelend`) | Luz de cena do SoD. |
| Golpe de Fogo Abissal (`dw#abyfs`) | Golpe de Fogo de demônio, com o texto do comum. |
| Expulsão (`dw#adban`) | Aprisionamento com outro nome, para inimigo. |
| Aura Sombria (`dw#darkl`) | Poder de inimigo do SCS. |
| Viagem Planar (`dw#mfesc`) | Fuga das criaturas do SCS: faz sumir quem lança. |
| Espelho de Oposição (`dw#nyopp`) | Versão do SCS para inimigo, feita com a Projetar Imagem. |
| Atividade Melhorada (`dw#qalac`) | Atividade Melhorada, que já é poder de alto nível. |
| Porta Dimensional (`dw#vmjum`) | Outra versão da Porta Dimensional (`spwi402`), de cena ou de criatura. |
| Escudo do Caos Melhorado (lançado anteriormente) (`dwsw723`) | Marca do SCS para inimigo que já começa protegido. |
| Vômito de Víboras (`effv1`) | Parte do Vômito de Víboras do IWD2 (P93). |
| Sudário da Morte (`ibodhi7`) | Escudo da Bodhi (Ascension), com o texto do Escudo de Fogo. |
| Convocar Homens-lagarto (`idpr398`) | Invocação de um xamã do IWD1; cabe na conta das invocações do P93. |
| Convocar Trolls (`idpr399`) | Invocação de um xamã do IWD1; cabe na conta das invocações do P93. |
| Atentado de Bolas de Neve de Snilloc (`idwi220`) | Versão de criatura ou item das Bolas de Neve de Snilloc, que já se aprende (`spwi204`). |
| Mortalha de Fogo (`idwi511x`) | Resposta da Mortalha de Fogo ao pular de um alvo para outro. |
| Mortalha de Fogo (`idwi511y`) | Resposta da Mortalha de Fogo ao pular de um alvo para outro. |
| Contatar Outros Planos (`idwi517`) | Contatar Outros Planos, do IWD1: só abre a conversa com o espírito numa cena. |
| Tremor (`iwpr720`) | Parte do Tremor do IWD2 (P93). |
| Atentado de Bolas de Neve de Snilloc (`iwwi220`) | Versão de criatura ou item das Bolas de Neve de Snilloc, que já se aprende (`spwi204`). |
| Mortalha de Fogo (`iwwi511x`) | Resposta da Mortalha de Fogo ao pular de um alvo para outro. |
| Mortalha de Fogo (`iwwi511y`) | Resposta da Mortalha de Fogo ao pular de um alvo para outro. |
| Névoa Ácida (`iwwi605`) | A Névoa Ácida do IWD2 para criatura; o par dela já se aprende (`spwi614`). |
| O Feitiço MDK2 (`mdk2summ`) | Brincadeira ligada a um item. |
| Diminuir Resistência ao Veneno (`spin530`) | Efeito de criatura: só baixa a resistência a veneno. |
| Drenagem de Vida (`spin545`) | Poder dos githyanki. |
| Imperador (`spin632`) | Carta de um baralho mágico, com o texto de outro feitiço. |
| Sumo Sacerdotisa (`spin634`) | Carta de um baralho mágico, com o texto de outro feitiço. |
| Contenda (`spin635`) | Carta de um baralho mágico, com o texto de outro feitiço. |
| Desafio (`spin636`) | Carta de um baralho mágico, com o texto de outro feitiço. |
| Chuva de Dragão (`spin723`) | Efeito de anel do SoD. |
| Maldição de Morte (`spin813`) | Maldição de cena, com o texto do Dedo da Morte. |
| Maldição de Morte (`spin824`) | Maldição de cena, com o texto do Dedo da Morte. |
| Sopro de Fogo do Cão do Inferno (`spin956`) | Sopro de criatura. |
| Chamado Harpista (`spja01`) | O Chamado Harpista da Jaheira. |
| Contingência - Imagem de Espelho (`spwi298`) | Sub-escolha de contingência. |
| Porta Dimensional (`spwi926`) | Outra versão da Porta Dimensional (`spwi402`), de cena ou de criatura. |
| Porta Dimensional (`spwi982`) | Outra versão da Porta Dimensional (`spwi402`), de cena ou de criatura. |
| Porta Dimensional (`spwi994`) | Outra versão da Porta Dimensional (`spwi402`), de cena ou de criatura. |
| Porta Dimensional (`spwi995`) | Outra versão da Porta Dimensional (`spwi402`), de cena ou de criatura. |
| Invocar Vaca (`spwm188`) | Surto de magia selvagem. |
| Furacão (`spyanc01`) | Poder de elemental, sem ícone. |
| Esfrega a Lâmpada (`u!kgen`) | Uso da lâmpada do gênio. |

## O resto, só a conta

- São 1144 arquivos com nome e descrição fora das listas de aprender. 399 o jogador alcança por classe, kit, alto nível, domínio ou outro feitiço.
- 574 repetem o nome de um que já se alcança: versões para criatura, item ou cena.
- 116 são poderes de criatura, de item ou de cena, e não feitiços de livro.
- Escuridão e Luzes Dançantes já saíram da `HIDESPL.2DA`. O feiticeiro já as escolhe; falta o pergaminho à venda para o mago.
- Defeito de nome: `idwi511x`, `idwi511y`, `iwwi511x` e `iwwi511y` mostram uma fala de personagem no lugar do nome (texto 272795). São peças da Mortalha de Fogo.
- `sppr414`, `sppr510` e `sppr699` são as versões do BG2 de Causar Ferimentos e Ferir. Estão escondidas com razão.

# Fichas das classes e kits (P319, P322 a P325)

Gerado por `python3 ferramentas/fichas_classes.py --md`; não editar à mão. Dados: `docs/fichas-classes.json`.
**Proposta não é jogo:** só está no jogo o que diz *sim* na última coluna. Os livros foram lidos em cópia digital, que dá a seção e não a página impressa.

Com ficha: 60. Sem ficha: 0.

## Como se converte de uma edição para a outra

- **C1.** Nível. Baldur's Gate 3, 3.5 e Pathfinder: o nível da classe vale igual. Classe de prestígio da 3.5: nível de prestígio + 5, porque o Discípulo de Dragão pede 8 graduações numa perícia e o máximo é nível + 3.
- **C2.** Salvaguarda. Reflexos vira sopro; Fortitude vira morte ou paralisia; Vontade vira feitiço. A dificuldade numérica não passa; no lugar vale a tabela 38 do High-Level Campaigns: -1 do 13 ao 15 e mais -1 a cada 3 níveis, até -6 no 28.
- **C3.** Resistência a elemento. 5 pontos viram 25%, 10 pontos ou 'metade do dano' viram 50%, imunidade vira 100%.
- **C4.** Iniciativa. A 3.5 rola d20 e a 2ª edição rola d10: o bônus cai à metade.
- **C5.** Atributo. +2 na 3.5 vira +1 na 2ª edição: é a conta que o jogo original já fez na Constituição do discípulo.
- **C6.** '3 + modificador por dia' vale 6: modificador +3 de quem tem 16, o mínimo que o especialista precisa.
- **C7.** 'Soma o modificador de Carisma ao dano da magia' vira +15% no dano daquele elemento: +4 (Carisma 18) sobre os 28 pontos médios de 8d6.
- **C8.** Classe de armadura. A 3.5 e o BG3 sobem do 10; a 2ª desce do 10: 13 vira 7 e cada +1 natural vira -1.
- **C9.** Vida vinda do Baldur's Gate 3 vale dois terços: um druida de nível 12 com Constituição 16 tem 99 pontos lá (8 no 1, 5 por nível, +3 em todos) e 64 de média aqui (9d8, +2 até o 9, 2 por nível depois).
- **C10.** Animal da 3.5: cada dado de vida a mais dá os pontos que a ficha do animal já usa por dado e -1 no TAC0; armadura natural segue a C8; Força e Destreza seguem a C5, arredondadas para cima.
- **C11.** Ponto de ki vira uso por dia, na escada do Golpe Atordoante do jogo original (SPCL811: 1, 5, 9, 13 e mais 1 a cada 4 níveis). No Baldur's Gate 3 o golpe atordoante e a postura paciente custam 1 ponto de ki cada: um uso paga o outro.
- **C13.** Vantagem e desvantagem da 5ª edição valem 5 pontos em 20: o próprio livro usa +5 e -5 nos testes passivos. https://www.dndbeyond.com/sources/dnd/basic-rules-2014/using-ability-scores
- **C14.** Metade do nível somada ao dano de magia de 1 dado de 6 por nível vira +15%: 0,5 sobre a média de 3,5 por dado é 14% em qualquer nível. É o mesmo número da C7.
- **C15.** Toque à distância. Neste motor o feitiço não rola ataque: o poder acerta sempre e uma salvaguarda contra feitiço corta o dano à metade, ou anula o que não é dano.
- **C16.** Recarga em descanso curto (Baldur's Gate 3) vale 3 usos por dia: lá são dois descansos curtos por dia, mais o uso com que se acorda.
- **C17.** Classe de prestígio que pede ataque-base: o nível de prestígio soma o ataque-base pedido, que no guerreiro é o nível (Defensor +7: o 1º de prestígio é o 8º nível; Duelista +6: o 7º). A C1 fica para a que pede perícia.
- **C18.** Redução de dano. 5 pontos a menos por golpe viram 15% de resistência a dano físico: 5 sobre os 30 de um golpe forte em nível alto, a régua que o jogo original usou no Bárbaro (20% no 19) e que a ficha do Guerreiro já segue.
- **C19.** Uma vez por encontro vale 3 vezes por dia, a mesma conta do descanso curto (C16).
- **C20.** Ataque Extra do Baldur's Gate 3: lá todo combatente ganha um golpe a mais por volta do 5. Aqui o guerreiro ganha o mesmo golpe em duas metades, no 7 e no 13; quem o recebe por outra classe segue essas metades.
- **C21.** Reação do Baldur's Gate 3 sem limite de uso acontece sozinha, uma vez por rodada: é o ritmo dela lá.
- **C22.** Pontos de feitiçaria. Lá são tantos por dia quanto o nível, até 12. Usos por dia = pontos divididos pelo custo e pelo número de poderes que os gastam, sem crescer depois do 12.

## Abjurador (`ABJURER`, mago): proposta

Mago que protege a si e aos seus. Nenhum outro mago faz a equipe inteira apanhar menos; em troca fica sem Alteração e sem Ilusão.

Paga com: Não aprende nem lança Alteração nem Ilusão (jogo original). -15% para aprender de outras escolas (jogo original).

**BG3 / 5ª edição.** Par de lá: [Abjuration School](https://bg3.wiki/wiki/Arcane_Ward). O que dá: 2: cada abjuração lançada soma o círculo dela a uma barreira, até 2 por nível, que desconta esse tanto de cada dano e perde 1; 6: a barreira serve a um aliado; 10: o descanso curto soma o nível. Não entra: o motor não soma pontos por escola nem desconta um por golpe. O papel fica com o Campo de proteção, do Pathfinder, que também cobre os aliados.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Abjuração | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03391.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Resistência | Escolhe um elemento a cada descanso (fogo, frio, ácido ou eletricidade): 25% de resistência; 50% no 11; imune no 20. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/abjuration/) | resistência 5 a um elemento, trocável a cada dia; 10 no 11; imunidade no 20 | C1 e C3 | 214 (menu) que aplica 27, 28, 29 ou 30 até o descanso | não |
| 1 | Campo de proteção | Por 3 rodadas, ele e os aliados a até 3 metros têm a classe de armadura 1 ponto melhor, e mais 1 a cada 5 níveis. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/abjuration/) | raio de 10 pés por rodadas iguais ao modificador de Inteligência; +1 na classe de armadura e mais 1 a cada 5 níveis; 3 + Inteligência por dia | C6 (modificador +3) e C8 | 0 em área só de aliados | não |
| 8 | Vontade de ferro | +1 na salvaguarda contra paralisia, veneno e morte. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03391.htm) | no 8, +1 contra paralisia, veneno e morte | nenhuma | 33 | não |
| 11 | Pele protegida | A classe de armadura base melhora 1 ponto. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03391.htm) | no 11, a classe de armadura base melhora 1 ponto | nenhuma | 0, permanente | não |
| 14 | Livre de amarras | Imune a toda magia de imobilizar. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03391.htm) | no 14, imune a todas as formas de hold | nenhuma | 101 contra 175 e 185, como na Ação Livre (SPPR403) | não |

**Em aberto:**
- Campo de proteção: no 30 são 7 pontos para a equipe: medir junto das proteções que não somam no jogo.

**Ficou de fora:**
- Absorver 3 pontos por nível de dano de elemento por dia (Pathfinder, 6): o motor não guarda um total que se gasta.
- Barreira arcana, que cresce a cada abjuração lançada (BG3, 2, 6 e 10): o motor não soma pontos por escola nem desconta um por golpe.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Adivinho (`DIVINER`, mago): proposta

Mago que sabe antes. Não ganha dano: age primeiro, não é surpreendido e decide a rolagem que importa. Tem de empatar com o mago sem escola em luta e vencê-lo em iniciativa e segurança.

Paga com: Não aprende nem lança Conjuração (Player's Handbook; jogo original). -15% para aprender de outras escolas (jogo original).

**BG3 / 5ª edição.** Entrou: Presságio (nível 2; lá, dois dados sorteados no descanso, um terceiro no 6; trocam a rolagem de ataque ou de salvaguarda de alguém por perto); Terceiro olho (nível 10; lá, no 10, visão no escuro e ver o invisível, uma vez por descanso cada). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Adivinhação | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03393.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Pressentimento | Nunca é pego de surpresa: não sofre golpe pelas costas. Lança mais rápido: 1 no 1 e 2 no 8. O limite de tudo somado é 1 nas magias de tempo 2 a 5 e 2 nas de 6 ou mais. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/) | sempre age na rodada de surpresa; iniciativa + metade do nível, mínimo 1 | C4: metade da metade, nível / 4, até 2: é o limite da 2ª edição para tudo somado (Alacrity, Tome of Magic, p. 24, https://regalgoblins.com/2erules/TM/DD04180.htm; P340, 30/12/2026) | 292 e 189. O limite é do 2400 e da biblioteca das perícias | não |
| 1 | Sorte do adivinho | Toca um aliado, ou a si: + metade do nível (mínimo 1) no ataque e nas salvaguardas por 1 rodada. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/) | toque; bônus de insight igual a metade do nível em ataque, perícia, atributo e salvaguarda, por 1 rodada; 3 + Inteligência por dia | C6. O +10 do nível 20 é grande, mas dura 1 rodada e gasta a ação do mago | 54 e 325 por 6 segundos | não |
| 2 | Presságio | 2 vezes por dia, 3 do nível 6 em diante: um inimigo à vista falha, ou um aliado passa, na próxima salvaguarda da rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divination_School) | dois dados sorteados no descanso, um terceiro no 6; trocam a rolagem de ataque ou de salvaguarda de alguém por perto | o motor não guarda dado sorteado: vira escolha entre os dois usos, com -10 ou +10 na salvaguarda, metade do d20, porque o dado sorteado nem sempre serve | 214 (escolha) e 325 com +10 ou -10 por 1 rodada | não |
| 10 | Terceiro olho | Enxerga no escuro e enxerga o invisível. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divination_School) | no 10, visão no escuro e ver o invisível, uma vez por descanso cada | C1; permanente no lugar de uma vez por descanso, que na prática dura o dia inteiro | 63 e 193 | não |
| 11 | Achar armadilhas | 3 vezes por dia, como o feitiço de sacerdote. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03393.htm) | no 11, find traps até 3 vezes por dia | nenhuma | feitiço Achar Armadilhas como poder nato (só acha, não desarma) | não |
| 12 | Foco mental | Por 1 rodada por nível, Inteligência, Sabedoria ou Destreza vai a 18 (12 a 16), 19 (17 a 20), 20 (21 a 25), 21 (26 a 29) ou 22 (30); as outras duas caem 2. Vale para todo mago. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01372.htm) | Mental Focus, com teste que piora 2 a cada uso no dia | o teste (sucesso com 4 ou menos, mais o ajuste) vira 1 uso por dia que não falha | 19, 49 e 15 com valor fixo, escolhidos por 214 | não |
| 12 | Escultura de feitiço | Uma magia escolhida causa 2 dados de dano a mais ou dura o dobro. A escolha é para sempre. Círculo máximo: 1º no 12, 2º no 15, 3º no 18, 4º no 21, 5º no 24, 6º no 27, 7º no 30. Vale para todo mago. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01372.htm) | Spell Sculpting, com teste e objeto de 500 po por círculo | por decidir: o motor não multiplica alcance de magia pronta; o dobro do alcance e metade do tempo de conjuração ficam de fora: no motor os dois são da magia, e não de quem a lança | 214 (magia do círculo) e 328 com o nome dela na ficha; a biblioteca aumenta os efeitos quando ele a lança | não |
| 14 | Mente fechada | Imune a sondagem: Conhecer Tendência e detecção não funcionam nele. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03393.htm) | no 14, imune a ESP, know alignment e clairaudience | nenhuma | 206 contra Conhecer Tendência e 69. Quase não aparece no jogo: vale pela regra, não pela força | não |

## Anão defensor (`DWARVEN_DEFENDER`, guerreiro): proposta

A porta fechada: ninguém passa e ninguém o derruba. A 2ª edição não tem esse kit (o mais perto é a Guardiã do Lar, do Complete Book of Dwarves); a escada é a da 3.5 e a do Pathfinder.

Paga com: Só anão (jogo original e 3.5). Mestre, quatro pontos, só em machado e martelo de guerra; nas outras, dois (jogo original). Na postura anda pela metade; no livro não sai do lugar.

**BG3 / 5ª edição.** Par de lá: [nenhuma: o guerreiro de lá tem Arcane Archer, Battle Master, Champion e Eldritch Knight](https://bg3.wiki/wiki/Fighter). O que dá: nenhuma das quatro é de postura ou de defesa parada. Não entra: não há o que converter. A escada é a da 3.5, com o Pathfinder.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Postura defensiva | Por 1 turno, classe de armadura 2 pontos melhor, +1 de Força, +2 de Constituição e +2 nas salvaguardas, e anda pela metade. 1 vez por dia e mais 1 a cada 4 níveis. | [Pathfinder](https://www.d20pfsrd.com/classes/prestige-classes/apg/stalwart-defender/) | +4 de Força, +4 de Constituição, +2 em Vontade e +2 de esquiva na classe de armadura (a da 3.5 dá +2 de Força e +4 na armadura) | C5 na Constituição e na Força (a Força parte dos +2 da 3.5); a armadura é a do Pathfinder, sem conta. Com os +4 da 3.5, e antes com os 50% de resistência do jogo original, nenhuma equipe forte dispensava o Defensor (P341). A duração e os usos são os do jogo original | a magia do jogo sem 86 a 89, com 0, 44 e 10 | parcial |
| 1 | Vida de defensor | d12 de vida. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/dwarvenDefender.html) | d12 | nenhuma | já existe | sim |
| 1 | Escudo do ofício | A armadura melhor vale só dentro da postura: 2 pontos. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/dwarvenDefender.html) | +1, +2, +3 e +4 de esquiva no 1, 4, 7 e 10 de prestígio | C8; a esquiva sempre ligada do livro (+1 a +4) não se soma à da postura: com as duas o Defensor voltava a ser obrigatório (P341) | 0, dentro da postura | não |
| 11 | Defesa sem medo | Na postura, imune a medo. | [Pathfinder](https://www.d20pfsrd.com/classes/prestige-classes/apg/stalwart-defender/) | poder defensivo, do 4 de prestígio: imune a abalado e amedrontado na postura | C17 | 101 para 24, dentro da postura | não |
| 12 | Couro de pedra | 3% de resistência a dano físico; 9% no 14 e 15% no 17. | [Pathfinder](https://www.d20pfsrd.com/classes/prestige-classes/apg/stalwart-defender/) | redução de dano 1 no 5 de prestígio, 3 no 7 e 5 no 10 | C17 e C18, no lugar dos 5% a cada 5 níveis do jogo original (P341) | 86 a 89, cada degrau no lugar do anterior | parcial |
| 13 | Costas guardadas | Ninguém lhe dá golpe pelas costas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/dwarvenDefender.html) | no 6 de prestígio não pode ser flanqueado | C17 | 292 | não |
| 15 | Defesa que anda | Na postura, a perda de movimento cai de metade para um quarto. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/dwarvenDefender.html) | no 8 de prestígio anda um passo de 5 pés por rodada sem perder a postura | C17; a postura do jogo já deixa andar, então o ganho vira menos perda | magia de postura própria, do 15 em diante, com 176 | não |
| 17 | Defesa renovada | Na postura, cura 5d8 em si. 1 vez por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/prestige-classes/apg/stalwart-defender/) | poder defensivo: cura 1d8 + Constituição a cada 2 níveis de prestígio, até 5d8, uma vez por dia | C17; 5d8 no 10 de prestígio, que é o 17 | 17 em si | não |

**Ficou de fora:**
- Interceptar o golpe dado no vizinho (Pathfinder): o motor não troca o alvo de um golpe.
- Última palavra: um ataque ao cair (Pathfinder, 10): quem cai no motor já não age.
- Guardiã do Lar (Complete Book of Dwarves): +1 defendendo a fortaleza, que não existe na saga.
- Esquiva sempre ligada (3.5, +1 a +4): já está na postura, e as duas somadas faziam dele o tanque obrigatório (P341).

## Arqueiro (`FERALAN`, patrulheiro): proposta

O dano à distância do grupo. Já é forte no começo, então o que ganha vem tarde: um golpe de área, flechas que ferem quem exige arma mágica e defesa contra outros atiradores.

Paga com: No máximo um ponto em arma corpo a corpo (jogo original). Não usa armadura de metal (jogo original). Não encanta animais (jogo original).

**BG3 / 5ª edição.** Entrou: Marca do Caçador (nível 1; lá, 1d6 a mais em cada golpe de arma na criatura marcada, passando a marca à próxima quando ela cai. No SRD 5.2 (https://www.dndbeyond.com/sources/dnd/free-rules/character-classes) o patrulheiro a lança desde o nível 1, sem gastar espaço, 2, 3, 4, 5 e 6 vezes por dia nos níveis 1, 5, 9, 13 e 17). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Longe da mata | Em cidade, dentro de casa e em masmorra, a chance de Esconder-se nas Sombras e de Mover-se em Silêncio cai à metade. O bônus de item não cai. | [AD&D 2ª edição](https://regalgoblins.com/2erules/PHB/DD01466.htm) | a chance de se esconder e de andar em silêncio vale inteira na natureza e metade fora dela | natureza é a área que o jogo marca como ar livre sem ser cidade; interior sem marca conta como cidade | 272 com a marca da área (atributo 262); 275 e 59 em 50% | não |
| 1 | Terreno predileto | Escolhe um terreno: cidade, subterrâneo ou mata e campo. Nele a chance vale inteira e mais 10 pontos, e ele age 1 ponto mais rápido com a arma. Escolhe outro no 8 e fica com os três no 13; no 18, 20 pontos e 2 de rapidez. Conversão nossa: no livro o primeiro vem no 3 e não apaga a metade. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/ranger/) | 1º terreno no 3, outro no 8 e a cada 5 níveis; +2 em Furtividade e iniciativa no terreno, e mais +2 num deles a cada passo | +2 em d20 na Furtividade = 10 pontos em 100; +2 de iniciativa em d20 = 1 no d10 (C4); o primeiro vem no 1 porque a penalidade também vem; os aumentos do livro (7 passos no 18) viram 6, dois em cada um dos três terrenos | menu que põe um estado; a aura de Longe da mata o lê; 275, 59 e 190 | não |
| 1 | Marca do Caçador | Todo golpe e todo tiro dele causam 1d6 a mais por 1 hora (1 turno no nível 1). 2 vezes por dia; 3 no 5, 4 no 9, 5 no 13 e 6 no 17. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Hunter%27s_Mark) | 1d6 a mais em cada golpe de arma na criatura marcada, passando a marca à próxima quando ela cai. No SRD 5.2 (https://www.dndbeyond.com/sources/dnd/free-rules/character-classes) o patrulheiro a lança desde o nível 1, sem gastar espaço, 2, 3, 4, 5 e 6 vezes por dia nos níveis 1, 5, 9, 13 e 17 | C1. A marca que passa de alvo em alvo vira dano em todo alvo; sem a concentração, que o motor não tem, dura 1 hora do jogo. No nível 1 dura 1 turno: conversão nossa, para a equipe do começo não depender do patrulheiro (P341) | 248 e 249 com 12 | não |
| 3 | Mira de arqueiro | +1 para acertar e no dano à distância a cada 3 níveis. | [jogo original](https://www.d20pfsrd.com/classes/core-classes/fighter/archetypes/paizo-fighter-archetypes/archer/) | +1 no ataque e no dano com arcos no 5, e mais 1 a cada 4 níveis | números do jogo original, que são maiores | já existe | sim |
| 4 | Disparo Anunciado | Por 10 segundos, cada flecha que acerta também tira armadura, salvaguarda e Força, conforme o nível. 1 vez por dia a cada 4 níveis. | [jogo original](https://www.d20pfsrd.com/classes/core-classes/fighter/archetypes/paizo-fighter-archetypes/archer/) | tiros de truque: desarmar, derrubar, agarrar | números do jogo original | já existe | sim |
| 6 | Flechas encantadas | As flechas dele ferem quem só arma mágica fere: contam como +1 no 6, +2 no 8, +3 no 10, +4 no 12 e +5 no 14. Acerto e dano não mudam. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/arcaneArcher.html) | no 1, 3, 5, 7 e 9 da classe de prestígio, as flechas viram mágicas de +1 a +5 | C1; o acerto e o dano ficam de fora porque a Mira de arqueiro já os dá | 345, só enquanto usa arma de projétil | não |
| 9 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/ranger.html) | evasão no 9, só com armadura leve ou nenhuma | C1 e C2; o kit já não usa metal, então a condição do livro está cumprida | 328, estado EVASION (252) | não |
| 13 | Arqueiro esquivo | Classe de armadura 2 pontos melhor contra projéteis; 4 pontos no 17. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/fighter/archetypes/paizo-fighter-archetypes/archer/) | +2 de esquiva contra ataques à distância no 13 e +4 no 17 | C1 e C8 | 0 só contra projéteis | não |
| 13 | Chuva de flechas | 1 vez por dia, uma flecha em cada inimigo à vista, até 1 por nível. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/arcaneArcher.html) | no 8 de prestígio, 1 vez por dia, um ataque contra até um alvo por nível | C1; o feitiço não rola ataque, então vale a C15: a salvaguarda corta à metade | 326 em área, com 12 perfurante | não |
| 15 | Flecha da morte | 1 vez por dia, a próxima flecha que ferir mata, salvo com salvaguarda contra morte com -1; -2 no 16 e segue a tabela. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/arcaneArcher.html) | no 10 de prestígio, o alvo ferido passa numa salvaguarda de Fortitude ou morre | C1 e C2 | 249 com 55 | não |
| 19 | Defesa à distância | 15% de resistência a dano de projétil. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/fighter/archetypes/paizo-fighter-archetypes/archer/) | no 19, redução de dano 5 contra ataques à distância | C18 | 89, com +15 | não |

**Em aberto:**
- Flechas encantadas: medir se o 345 vale para a munição ou só para o arco.
- Chuva de flechas: o dano é o de uma flecha comum mais o bônus da Mira no nível: a conta sai da tabela do kit.

**Ficou de fora:**
- O kit chamado Feralan no livro da 2ª edição é outra coisa (criado por animais, sem armadura e sem arco longo): FERALAN aqui é só o nome interno.
- Tiro rápido (3.5, no 2; 2ª edição, elfo arqueiro): um ataque a mais no kit que já mais atira deixaria os outros para trás.
- Baldur's Gate 3, Caçador: a Saraivada (11) é a mesma Chuva de flechas; o Matador de Colossos soma dano a quem já tem o maior à distância.
- Interceptar flecha (Pathfinder, Toxófilo): o motor não desvia um projétil já lançado.

## Assassino (`ASSASIN`, ladrão): proposta

Um golpe, um morto. O resto do tempo ele some e envenena.

Paga com: Só 15 pontos de perícia por nível (jogo original).

**BG3 / 5ª edição.** Entrou: Ataque furtivo (nível 1; lá, uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto); Esquiva instintiva (nível 5; lá, no 5, uma vez por rodada, o ataque que o acerta causa metade do dano). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Golpe pelas costas | Dano x2 a x5 como todo ladrão, x6 no 17 e x7 no 21. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01506.htm) | x5 do 13 em diante | números do jogo original | já existe | sim |
| 1 | Mão treinada | +1 para acertar e no dano. | [jogo original](https://regalgoblins.com/2erules/) | Complete Thief's Handbook, Assassin: usa qualquer arma | números do jogo original | já existe | sim |
| 1 | Envenenar Arma | 1 vez por dia, mais 1 a cada 4 níveis. | [jogo original](https://regalgoblins.com/2erules/) | Complete Thief's Handbook, Assassin: identifica venenos, 5% por nível, e sabe o antídoto | números do jogo original | já existe | sim |
| 1 | Ataque furtivo | Uma vez por rodada, o golpe corpo a corpo que acerta causa 1d6 de dano a mais; mais 1d6 a cada 2 níveis, até 10d6 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Sneak_Attack_(Melee)) | uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto | dados iguais aos do livro, até o 20º nível dele (10d6); o motor não reconhece flanco nem aliado perto: vale sempre, só corpo a corpo, uma vez por rodada em cada alvo. Medido na equipe de seis (equipe_de_seis.py) | 248 com 12, travado por estado de 1 rodada no alvo | não |
| 4 | Mão de ladrão | +1 para acertar no 4, 8, 12, 16 e 20, e meio ataque a mais no 8 e no 15. Só na classe única. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Rogue) | ataque-base que chega a 15 no 20, com o segundo golpe no 8 e o terceiro no 15 | reforço da saga já instalado | já existe | sim |
| 5 | Esquiva instintiva | 15% de resistência a dano físico. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Uncanny_Dodge) | no 5, uma vez por rodada, o ataque que o acerta causa metade do dano | C1 e C21: meio golpe por rodada, contra os três golpes que um inimigo forte dá, é um sexto do dano: 15% de resistência | 86 a 89 | não |
| 7 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [jogo original](https://regalgoblins.com/2erules/HLC/DD01387.htm) | evasão no 16 na 2ª edição; no 2 na 3.5 e no 7 no Baldur's Gate 3 | o nível é o do Icewind Dale 1 | já existe: estado EVASION, consultado por 151 feitiços | sim |
| 7 | Sangue frio | +1 nas salvaguardas contra morte e veneno; mais 1 a cada 2 níveis, até +5 no 15. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Assassin) | +1 contra veneno no 2 de prestígio e mais 1 a cada 2, até +5 no 10 | C1 (nível de prestígio + 5); aqui veneno e morte são a mesma salvaguarda | 33 | não |
| 9 | Invisível | Invisibilidade 1 vez por dia; Invisibilidade Melhorada no 15. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Assassin) | magias próprias: invisibilidade no 2º círculo e invisibilidade maior no 4º | C1; o 2º círculo chega no 4 de prestígio e o 4º no 10 | 171 com as magias que já existem | não |
| 13 | Esconder-se à vista | Esconde-se mesmo com inimigo olhando. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Assassin) | no 8 de prestígio | C1 | o que o motor já faz pelo Dançarino das Sombras | não |
| 16 | Ataque mortal | 1 vez por dia, o próximo golpe pelas costas que ferir mata ou paralisa 1d6 rodadas, à escolha, salvo com salvaguarda contra morte com -2. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Assassin) | depois de 3 rodadas estudando, o golpe furtivo mata ou paralisa (Fortitude) | C2; no livro vem no 1 de prestígio, aqui no 16, o nível em que o High-Level Campaigns põe o golpe improvisado que mata | 248 com 55 ou 109, só no golpe pelas costas | não |

**Em aberto:**
- Esconder-se à vista: não é efeito de magia: ler no executável como o motor reconhece o kit.
- Ataque mortal: morto de história não pode sumir antes da conversa: usar a lista de quem já é imune à morte súbita.

**Ficou de fora:**
- Baldur's Gate 3, Assassinar: crítico certo em quem está surpreso é a mesma ideia do Ataque mortal; um só basta.
- Baldur's Gate 3, Infiltrar (9): disfarce não muda nada neste jogo.

## Bardo puro (`BARD`, bardo): proposta

O que sabe de tudo um pouco: canta, identifica, rouba, conjura até o 6º círculo e empresta magia de outras classes.

Paga com: Só um ponto por arma e por estilo (jogo original). Não conjura de armadura e não usa escudo maior que broquel (jogo original). Tem de ser neutro em algum eixo (jogo original e 2ª edição).

**BG3 / 5ª edição.** Entrou: Inspiração (nível 3; lá, soma um dado a uma jogada de um aliado: d6 no 1, d8 no 5 e d10 no 10; 3 usos, 4 no 5 e 5 no 8); Segredos mágicos (nível 10; lá, no 10 aprende duas magias de qualquer classe). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Canções | As seis canções dos bardos, no 1, 3, 5, 7, 9 e 11. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01508.htm) | canta por 3 rodadas antes da luta: +1 para acertar, nas salvaguardas ou +2 de moral | números do Icewind Dale 1, que são maiores | já existe | sim |
| 1 | Saber de bardo | 10 pontos de Conhecimento por nível. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01508.htm) | 5% por nível de saber a história de um item mágico | números do jogo original | já existe | sim |
| 2 | Magia de mago | Conjura até o 6º círculo. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01509.htm) | tabela 32 | números do jogo original | já existe | sim |
| 3 | Inspiração | Um aliado tem +3 para acertar e nas salvaguardas por 1 rodada; +4 no 5 e +5 no 10. 3 vezes por dia; 4 no 5 e 5 no 8. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Bard) | soma um dado a uma jogada de um aliado: d6 no 1, d8 no 5 e d10 no 10; 3 usos, 4 no 5 e 5 no 8 | o dado vira a média dele (3, 4 e 5) e vale 1 rodada, porque o motor não deixa escolher a jogada; chega no 3 para não competir com a primeira canção | 278 e 33 a 37 num aliado | não |
| 10 | Segredos mágicos | Escolhe dois feitiços de sacerdote ou de druida, até o 4º círculo. Lança cada um 1 vez por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Bard) | no 10 aprende duas magias de qualquer classe | C1; o limite é o círculo que o bardo de 10 já alcança aqui | 214 (menu) que aplica 171 | não |
| 12 | Canção da liberdade | 1 vez por dia, tira de todos os aliados à vista encanto, confusão, medo, sono e maldição. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/bard.html) | no 12, a canção quebra encantamentos | C1 | cura de cada estado, em área | não |
| 15 | Heroísmo | 1 vez por dia, um aliado tem armadura 4 pontos melhor e +4 nas salvaguardas por 1 turno; dois aliados no 18. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/bard.html) | no 15, +4 nas salvaguardas e +4 de esquiva para um aliado, dois no 18 | C1 e C8 | 0 e 33 a 37 | não |
| 20 | Canção fatal | 1 vez por dia, um inimigo que a ouve morre, salvo com salvaguarda contra feitiço com -3; quem se salva fica atordoado 1 rodada. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/bard/) | no 20, a apresentação mata um alvo que falhe na Vontade; quem passa fica atordoado por 1d4 rodadas | C1 e C2; o atordoamento fica no mínimo do dado | 13 e 45 | não |

**Ficou de fora:**
- Usar varinhas como mago (High-Level Campaigns, 24): o bardo do jogo já usa.
- Criar pergaminhos e poções (High-Level Campaigns, 27): já estão entre os talentos de alto nível do jogo.
- Fascinar (3.5): parar o inimigo que não está lutando não tem uso no jogo.

## Bufão (`JESTER`, bardo): proposta

O bobo que ninguém consegue levar a sério nem enganar: confunde o inimigo e tem sorte de sobra.

Paga com: A canção dele não ajuda os aliados (jogo original).

**BG3 / 5ª edição.** Entrou: Palavras cortantes (nível 3; lá, no 3, tira 1d6 do ataque ou do dano de um inimigo, gastando uma inspiração). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Canções | As seis canções dos bardos, no 1, 3, 5, 7, 9 e 11, e a do bufão, que confunde, deixa lento e derruba. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01508.htm) | canta por 3 rodadas antes da luta: +1 para acertar, nas salvaguardas ou +2 de moral | números do Icewind Dale 1, que são maiores | já existe | sim |
| 1 | Sorte do bobo | +1 em todas as salvaguardas e armadura 1 ponto melhor. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Bard's Handbook, Jester: +1 nas salvaguardas, na iniciativa, na surpresa, nas perícias e na armadura; não vale para acertar nem para o dano | igual ao livro no que o motor tem | 0 e 33 a 37 | não |
| 1 | Mente de bufão | Imune a confusão; no 10, imune a encanto. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Bard's Handbook, Jester: imune a loucura; bônus igual ao nível contra encantamento | loucura vira confusão; +10 numa salvaguarda é quase nunca falhar, e aí vira imunidade | 101 do 128 e do 5 | não |
| 3 | Palavras cortantes | Um inimigo tem -3 para acertar e no dano por 1 turno, sem salvaguarda. 3 vezes por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/College_of_Lore) | no 3, tira 1d6 do ataque ou do dano de um inimigo, gastando uma inspiração | o dado vira a média, 3; vale 1 turno porque o motor não deixa escolher a jogada | 278 e 73 no alvo | não |
| 6 | Sugestão | 1 vez por dia, um inimigo luta por ele por 5 rodadas, salvo com salvaguarda contra feitiço. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/bard.html) | no 6, sugestão em quem ele fascinou | C1 e C2 | 5, ou o domínio com prazo | não |
| 14 | Melodia assustadora | 1 vez por dia, inimigos a até 9 metros fogem de medo por 1 rodada a cada 2 níveis, salvo com salvaguarda contra feitiço com -1. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/bard/) | no 14, uma canção que apavora quem falha na Vontade | C1 e C2 | 24 em área | não |

**Em aberto:**
- Sugestão: sugestão não obriga a lutar contra os amigos: decidir entre encanto e parar de lutar.

**Ficou de fora:**
- Provocação (2ª edição): obrigar o inimigo a atacar só o bufão não existe no motor.
- Piadas que mudam a reação (2ª edição): as conversas do jogo são escritas, não sorteadas.

## Bárbaro (`BARBARIAN`, guerreiro): proposta

Aguenta mais que qualquer guerreiro e, na fúria, bate como gigante. O kit da 2ª edição não tem poder nenhum depois do nível 1: a escada dele é a da 3.5.

Paga com: Sem armadura de placas (jogo original). No máximo especialização, dois pontos, em arma (jogo original). Na fúria, a classe de armadura fica 2 pontos pior.

**BG3 / 5ª edição.** Entrou: Fúria que não cai (nível 11; lá, uma vez por descanso curto, ao cair a 0 em fúria fica com 1). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Fúria | Por 5 rodadas, +2 de Força e Constituição, e imune a encantamento, confusão, imobilizar, imbecilidade, medo, labirinto, aprisionamento, atordoar, dreno de nível e sono. 1 vez por dia e mais 1 a cada 4 níveis. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/barbarian.html) | +4 de Força e Constituição, +2 em Vontade, -2 na classe de armadura, por 3 + Constituição rodadas; 1 por dia, e mais 1 no 4, 8, 12, 16 e 20 | C5: o +4 do livro vira +2. O jogo original não tinha feito a conta, e o bárbaro ficava acima de todo guerreiro (P341) | já existe | parcial |
| 1 | Vida de bárbaro, passo largo e costas guardadas | d12 de vida, anda 2 pontos mais rápido e ninguém lhe dá golpe pelas costas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/barbarian.html) | d12; +10 pés de movimento; esquiva sobrenatural no 2 e no 5 | o jogo original junta tudo no nível 1 | já existe | sim |
| 11 | Pele dura | 10% de resistência a dano físico; 15% no 15 e 20% no 19. | [jogo original](https://cayzle.com/3Esrd/barbarian.html) | redução de dano 1 no 7, até 5 no 19 | porcentagens do jogo original | já existe | sim |
| 11 | Fúria maior | A fúria passa a dar +3 de Força e Constituição; +4 no 20. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/barbarian.html) | +6 no 11 e +8 no 20, com +3 e +4 em Vontade | C1 no nível e C5 no atributo: +6 e +8 viram +3 e +4 | magia de fúria própria por faixa de nível | não |
| 11 | Fúria que não cai | Uma vez por dia, o golpe que o mataria em fúria o deixa com 1 ponto de vida. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Barbarian) | uma vez por descanso curto, ao cair a 0 em fúria fica com 1 | C1; 1 por dia no lugar dos 3 da C16, porque o motor só segura a morte ligada antes, durante toda a fúria | 208 (vida mínima 1) por 1 rodada, posto por 232 quando a vida cai abaixo de 10% | não |
| 14 | Vontade de ferro | Em fúria, +2 na salvaguarda contra feitiço. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/barbarian.html) | +4 em Vontade contra encantamento, em fúria | as imunidades da fúria do jogo já cobrem encantamento; sobra o resto dos feitiços, à metade | 37 dentro da fúria | não |
| 24 | Fúria apavorante | Ao entrar em fúria, inimigos a até 9 metros fogem por 1d4 rodadas; salvaguarda contra feitiço com -5. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/epicClasses.html) | talento épico: quem ameaça ou ataca o bárbaro em fúria entra em pânico se tem menos dados de vida, ou fica abalado | C2 (24: -5); a comparação de níveis vira salvaguarda | 24 em área, junto da fúria | não |

**Em aberto:**
- Fúria maior: Força acima de 25 não existe: quem chega a 25 com item não ganha nada.
- Fúria apavorante: ler a página própria do talento: a lista épica só dá o nome.

**Ficou de fora:**
- Bônus contra armadilha (3.5, 3 em diante): o motor não separa a salvaguarda contra armadilha.
- Fúria sem cansaço (3.5, 17): a fúria do bárbaro no jogo já não cansa.
- Ataque imprudente (BG3, 2): vantagem nos dois sentidos; a fúria já é essa troca.
- Resistência depois do 19 (3.5 épico, +1 a cada 3): com 20% e os itens da saga, chega à imunidade; fica no teto do jogo.

## Cavaleiro (`CAVALIER`, paladino): proposta

O paladino contra dragões e demônios: não treme, não queima e segura o moral dos outros.

Paga com: Não usa arma de projétil (jogo original).

**BG3 / 5ª edição.** Entrou: Destruição Divina (nível 2; lá, gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Caçador de monstros | +3 para acertar e no dano contra demônios e dragões. | [jogo original](https://adnd2e.fandom.com/wiki/Wyrmslayer_(Character_Kit)) | o Matador de Dragões soma o nível ao dano contra a espécie jurada e +1 contra os outros dragões maus | números do jogo original | já existe | sim |
| 1 | Coração firme | Imune a encanto, medo e veneno. | [jogo original](https://regalgoblins.com/2erules/) | Complete Fighter's Handbook, Cavalier: imune a medo e +4 contra encanto, sono e ordem | números do jogo original, que são maiores | já existe | sim |
| 1 | Couraça do juramento | 20% de resistência a fogo e a ácido. | [jogo original](https://adnd2e.fandom.com/wiki/Wyrmslayer_(Character_Kit)) | escudo do deus contra o sopro | números do jogo original | já existe | sim |
| 1 | Remover o Medo | 1 vez por dia por nível. | [jogo original](https://regalgoblins.com/2erules/) | Complete Fighter's Handbook, Cavalier: irradia coragem a 10 pés enquanto luta | números do jogo original | já existe | sim |
| 2 | Destruição Divina | O próximo golpe corpo a corpo que acertar em 1 turno causa 2d8 a mais de dano mágico; 3d8 no 9 e 4d8 no 17. 2 vezes por dia; 3 no 3, 6 no 5, 7 no 7, 9 no 9, 10 no 11, 11 no 13, 12 no 15, 14 no 17 e 15 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divine_Smite) | gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2 | C1. Os espaços de magia do paladino da 5ª edição (2 no nível 2 até 15 no 19) viram usos por dia, e o dado é a média dos círculos que ele tem em cada nível. Entra para a equipe forte não depender da classe guerreiro (P341) | 248 com 12, até acertar | não |
| 3 | Mão de cavaleiro | +1 para acertar corpo a corpo; +2 no 9 e +3 no 15. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Fighter's Handbook, Cavalier: +1 com a espada no 3, +2 no 9, +3 no 15, e o mesmo com maça e mangual no 5, 11 e 17 | a escada da espada vale para toda arma de mão, porque o motor não separa por arma num bônus de classe | 284 | não |
| 9 | Escudo contra o sopro | Passou na salvaguarda contra sopro, nenhum dano, em vez de metade. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Wyrmslayer_(Character_Kit)) | com o escudo do deus, salvaguarda contra sopro bem-sucedida tira todo o dano | o livro dá o escudo depois de uma missão de 1 a 2 anos; aqui chega no 9, quando o paladino do livro começa a lançar magia | 328, estado EVASION (252) | não |
| 14 | Estandarte maior | Aliados a até 9 metros têm +2 nas salvaguardas contra feitiço. | [Pathfinder](https://www.d20pfsrd.com/classes/base-classes/cavalier/) | no 14, o estandarte dá +2 contra encanto e compulsão a quem o vê | C1 e C2; o motor não separa encanto das outras magias numa salvaguarda | 272 com 37 em área, como a aura de proteção que já existe | não |

**Em aberto:**
- Escudo contra o sopro: vale para tudo que consulta a evasão, não só o sopro: o texto tem de dizer.

**Ficou de fora:**
- Desafio (Pathfinder): soma o nível ao dano. Com 4 golpes por rodada seriam 80 pontos a mais no 20.
- Lança montada, Investida poderosa e Investida suprema: pedem montaria.
- Baldur's Gate 3, Juramento da Coroa: receber o dano de um aliado e obrigar o inimigo a atacá-lo não existem no motor.

## Caçador de Recompensas (`BOUNTY_HUNTER`, ladrão): proposta

O dono do campo: arma o terreno antes, segura a presa e não a deixa fugir.

Paga com: Só 20 pontos de perícia por nível (jogo original).

**BG3 / 5ª edição.** Entrou: Ataque furtivo (nível 1; lá, uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto); Esquiva instintiva (nível 5; lá, no 5, uma vez por rodada, o ataque que o acerta causa metade do dano). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Armadilhas especiais | Além das comuns, armadilhas que ferem e deixam lento; imobilizam no 11, prendem numa esfera no 16 e mandam ao Labirinto no 21. 1 vez por dia, mais 1 a cada 5 níveis. | [jogo original](https://regalgoblins.com/2erules/) | Complete Thief's Handbook, Bounty Hunter: o livro não dá poder nenhum | números do jogo original | já existe | sim |
| 1 | Mão de armadilheiro | +15 em Armar Armadilhas. | [jogo original](https://regalgoblins.com/2erules/) | Complete Thief's Handbook, Bounty Hunter: o livro não dá poder nenhum | números do jogo original | já existe | sim |
| 1 | Ataque furtivo | Uma vez por rodada, o golpe corpo a corpo que acerta causa 1d6 de dano a mais; mais 1d6 a cada 2 níveis, até 10d6 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Sneak_Attack_(Melee)) | uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto | dados iguais aos do livro, até o 20º nível dele (10d6); o motor não reconhece flanco nem aliado perto: vale sempre, só corpo a corpo, uma vez por rodada em cada alvo. Medido na equipe de seis (equipe_de_seis.py) | 248 com 12, travado por estado de 1 rodada no alvo | não |
| 4 | Mão de ladrão | +1 para acertar no 4, 8, 12, 16 e 20, e meio ataque a mais no 8 e no 15. Só na classe única. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Rogue) | ataque-base que chega a 15 no 20, com o segundo golpe no 8 e o terceiro no 15 | reforço da saga já instalado | já existe | sim |
| 5 | Esquiva instintiva | 15% de resistência a dano físico. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Uncanny_Dodge) | no 5, uma vez por rodada, o ataque que o acerta causa metade do dano | C1 e C21: meio golpe por rodada, contra os três golpes que um inimigo forte dá, é um sexto do dano: 15% de resistência | 86 a 89 | não |
| 7 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [jogo original](https://regalgoblins.com/2erules/HLC/DD01387.htm) | evasão no 16 na 2ª edição; no 2 na 3.5 e no 7 no Baldur's Gate 3 | o nível é o do Icewind Dale 1 | já existe: estado EVASION, consultado por 151 feitiços | sim |
| 8 | Passo de caçador | Anda 2 pontos mais rápido; 4 no 11 e 6 no 14. | [D&D 3.5 (SRD)](https://www.dndtools.org/classes/bloodhound/) | no 3 de prestígio, +3 metros atrás do alvo; +6 no 6 e +9 no 9 | C1; 3 metros sobre os 9 de uma pessoa viram 2 pontos sobre 9; vale sempre, porque o motor não sabe quem é o alvo | 126 | não |
| 10 | Golpe que enfraquece | Todo golpe corpo a corpo que fere tira 1 de Força por 5 rodadas, até 4 no total. | [D&D 3.5 (SRD)](https://www.dndtools.org/classes/bloodhound/) | no 5 de prestígio, cada acerto no alvo tira 2 de Força | C1 e C5; no livro só no alvo marcado e sem limite: aqui em qualquer um, com teto e prazo | 248 com 44 | não |
| 11 | Olho que não perde | Vê o invisível. | [D&D 3.5 (SRD)](https://www.dndtools.org/classes/bloodhound/) | no 6 de prestígio vê invisível | C1 | 193 | não |
| 13 | Movimento livre | Nada o prende nem o deixa lento. | [D&D 3.5 (SRD)](https://www.dndtools.org/classes/bloodhound/) | no 8 de prestígio, movimento livre | C1 | 163, 101 do 40, do 154 e do 157 | não |

**Em aberto:**
- Golpe que enfraquece: quatro golpes iguais podem não somar no motor: medir.

**Ficou de fora:**
- Marcar um alvo (3.5, 1): pede 10 minutos de estudo, uma vez por semana; na saga o alvo muda a cada sala.
- Localizar criatura, faro e achar o caminho (3.5, 7, 9 e 10): o mapa do jogo já mostra.
- Baldur's Gate 3 não tem caçador de recompensas nem subclasse parecida.

## Caçador de mortos-vivos (`UNDEAD_HUNTER`, paladino): proposta

Expulsa como clérigo, não paralisa, não perde nível, e termina o lich que os outros só arranham.

Paga com: Não cura pelas mãos (jogo original e 2ª edição).

**BG3 / 5ª edição.** Entrou: Destruição Divina (nível 2; lá, gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Inimigo dos mortos | +3 para acertar e no dano contra mortos-vivos. | [jogo original](https://www.d20pfsrd.com/classes/core-classes/paladin/archetypes/paizo-paladin-archetypes/undead-scourge/) | o golpe sagrado vale em dobro contra mortos-vivos | números do jogo original | já existe | sim |
| 1 | Corpo consagrado | Imune a imobilização, paralisia e dreno de nível. | [jogo original](https://regalgoblins.com/2erules/) | Complete Paladin's Handbook, Ghosthunter: 95% contra a paralisia dos mortos-vivos | números do jogo original | já existe | sim |
| 1 | Tirar a paralisia | Remover Paralisia 3 vezes por dia; 4 no 5, 5 no 10, 6 no 15 e 7 no 20. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Paladin's Handbook, Ghosthunter: 3 vezes por dia até o 4, e mais 1 a cada 5 níveis | igual ao livro | 171 com a magia de sacerdote que já existe | não |
| 1 | Expulsar como clérigo | Expulsa mortos-vivos com o nível inteiro, sem perder 2, e desde o 1. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Paladin's Handbook, Ghosthunter: expulsa como clérigo do mesmo nível | igual ao livro | 323, com +2 | não |
| 2 | Destruição Divina | O próximo golpe corpo a corpo que acertar em 1 turno causa 2d8 a mais de dano mágico; 3d8 no 9 e 4d8 no 17. 2 vezes por dia; 3 no 3, 6 no 5, 7 no 7, 9 no 9, 10 no 11, 11 no 13, 12 no 15, 14 no 17 e 15 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divine_Smite) | gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2 | C1. Os espaços de magia do paladino da 5ª edição (2 no nível 2 até 15 no 19) viram usos por dia, e o dado é a média dos círculos que ele tem em cada nível. Entra para a equipe forte não depender da classe guerreiro (P341) | 248 com 12, até acertar | não |
| 5 | Dissipar o Mal | A criatura má e invocada que ele tocar volta para de onde veio, salvo com salvaguarda contra feitiço. 1 vez por dia; 2 no 10, 3 no 15 e 4 no 20. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Paladin's Handbook, Ghosthunter: Dissipar o Mal 1 vez por dia no 5, 2 no 10, 3 no 15 e 4 no 20 | igual ao livro | 171 com magia de sacerdote de 5º círculo | não |
| 8 | Aura da vida | Mortos-vivos a até 3 metros têm -4 nas salvaguardas contra feitiço. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/paladin/archetypes/paizo-paladin-archetypes/undead-scourge/) | no 8, mortos-vivos a 10 pés têm -4 na Vontade contra energia positiva e não se curam com a negativa | C1 e C2; o motor não separa energia positiva das outras magias | 272 com 37 em área, só em morto-vivo | não |
| 11 | Aniquilar | 1 vez por dia, o próximo golpe que ferir um morto-vivo o destrói, salvo com salvaguarda contra feitiço. Quem tem mais que o dobro do nível dele é imune. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/paladin/archetypes/paizo-paladin-archetypes/undead-scourge/) | no 11, gasta um golpe sagrado: Vontade ou o morto-vivo é destruído; quem tem o dobro dos dados de vida é imune | C1 e C2 | 248 com 13 só em morto-vivo e limite de nível | não |

**Em aberto:**
- Expulsar como clérigo: o botão só aparece no 3: conferir se dá para adiantar.
- Dissipar o Mal: achar qual dos feitiços do jogo é o Dispel Evil do livro.
- Aniquilar: morto-vivo de história não pode sumir antes da conversa: usar a lista de quem já é imune à morte súbita.

**Ficou de fora:**
- Baldur's Gate 3, Expulsar o Profano: é a expulsão que ele já faz.
- Olhos de caçador (Pathfinder, detectar mortos-vivos): o jogo já marca inimigo na tela.
- No livro não tem magia de sacerdote; no jogo original tem, e nada original se tira.

## Clérigo puro (`CLERIC`, clérigo): proposta

O sacerdote que ninguém cura melhor e que segura a linha contra mortos-vivos e medo. Os sacerdotes de um deus têm as magias de domínio; ele tem o Domínio da Vida e as perícias da Eminência. Hoje perde para oito kits, que têm tudo o que ele tem e mais.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Sem magia de domínio e sem o poder próprio de um deus: é o preço de não ter kit.

**BG3 / 5ª edição.** Entrou: Discípulo da Vida (nível 1; lá, o alvo recupera 2 + o círculo da magia a mais); Preservar a Vida (nível 2; lá, gasta uma carga de Canalizar Divindade e devolve 3 pontos por nível aos aliados); Curandeiro abençoado (nível 6; lá, você recupera 2 + o círculo da magia ao curar outro). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Curandeiro perito | Uma Curar Ferimentos Leves por dia, além das memorizadas. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SP/DD02953.htm) | lança uma cura de ferimentos leves por dia além das magias normais | nenhuma: já é 2ª edição | 171 (inata, SPPR103) | não |
| 1 | Discípulo da Vida | Toda magia de cura lançada por ele devolve 2 pontos a mais, mais 1 por círculo da magia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Life_Domain) | o alvo recupera 2 + o círculo da magia a mais | C1; o bônus é por magia e não por dado, por isso não encolhe com a C9 | sem caminho provado: a magia de cura não pergunta quem a lançou | não |
| 1 | Mão pronta | As magias saem 1 ponto mais rápidas; o mínimo é 1. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SP/DD02953.htm) | o tempo de lançar cai 1, nunca abaixo de 1 | nenhuma: já é 2ª edição | 189, com +1 (o Amuleto de Poder do jogo usa +1) | não |
| 1 | Vigor do ofício | +1 ponto de vida por nível, até o 9. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SP/DD02953.htm) | rola 1d10 de vida no lugar de 1d8 | a média sobe de 4,5 para 5,5; do 10 em diante a vida é fixa | 18, um por nível na tabela dele, porque a tabela de vida é uma só para a classe e os kits | não |
| 2 | Preservar a Vida | Cura todos os aliados a até 9 metros em 2 pontos por nível. 3 vezes por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Life_Domain) | gasta uma carga de Canalizar Divindade e devolve 3 pontos por nível aos aliados | C1, C9 (3 viram 2) e C16; não cresce no 6, porque lá a carga também paga a expulsão, que aqui é livre | 17 em área só de aliados, uma forma por nível | não |
| 6 | Curandeiro abençoado | Ao curar outra pessoa com uma magia, recupera 2 pontos mais 1 por círculo. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Life_Domain) | você recupera 2 + o círculo da magia ao curar outro | C1 | 17 em quem lança, com 326 que só vale para o clérigo sem kit, em cada magia de cura | não |
| 10 | Eminência | Por 1 rodada por nível, inimigos a até 9 metros com menos de 4 dados de vida fogem; os outros resistem com uma salvaguarda contra feitiço. Vale até para mortos-vivos. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01377.htm) | aura de 1 rodada por nível; quem é hostil e está a 30 pés foge se tem menos de 4 dados, e os outros têm salvaguarda contra feitiço; atinge até quem é imune ao medo | o teste vira 1 uso por dia que não falha | 24 em área que se repete, uma vez por criatura; o morto-vivo imune a 24 precisa de outro efeito | não |
| 10 | Vontade divina | Por 1 rodada por nível, imune a encanto, domínio, comando, missão forçada e medo. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01377.htm) | o teste anula qualquer compulsão: encanto, geas, quest, medo, recipiente mágico, comando | o teste vira 1 uso por dia que não falha, e a reação vira proteção ligada antes, porque o motor não pergunta na hora do golpe | 101 para 5, 24 e 241 | não |
| 10 | Força divina | Por 1 rodada por nível, Força, Sabedoria ou Carisma vai a 18 (10 a 14), 19 (15 a 19), 20 (20 a 24), 21 (25 a 29) ou 22 (30); as outras duas caem 2. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01377.htm) | uma das três sobe ao valor da tabela por 1 rodada por nível e as outras duas caem 2; não dá magias a mais | o teste vira 1 uso por dia que não falha | 44, 49 e 6 com valor fixo, escolhidos por 214 | não |
| 15 | Detectar o engano | Por 10 rodadas (20 no 18, 30 no 21), desfaz as imagens falsas dos inimigos a até 9 metros: Imagem de Espelho, Embaçar, Porta Sombria. Não revela invisível. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01377.htm) | por 1 turno do 15 ao 17, 2 do 18 ao 20 e 3 do 21 ao 23, vê através de imagem falsa com uma salvaguarda; não vale para invisibilidade nem metamorfose | o teste vira 1 uso por dia que não falha; o turno vale 10 rodadas; ver através da imagem vira desfazê-la | 221 pelo tipo de proteção ilusória, em área que se repete | não |
| 18 | Golpe divino | Cone de fogo sem calor: 6d8 de dano só nos inimigos, metade com salvaguarda contra sopro. 9 metros no 18, 15 no 21, 21 no 24, 27 no 27 e 33 no 30. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01377.htm) | cone de 30 pés no 18 até 110 no 30, só fere inimigos; o mestre escolhe entre assombro, cegueira, queimadura de 6d8 e outros | o efeito que o mestre escolheria fica sempre na queimadura; o teste vira 1 uso por dia que não falha | 12 (dano mágico) em cone que poupa aliados | não |
| 21 | Invencibilidade | Por 5 rodadas (10 no 24, 15 no 27), imune a morte instantânea, petrificação, atordoamento, paralisia, cegueira, surdez e dreno de nível. Dano comum entra. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01377.htm) | adia o efeito nocivo especial por 5 rodadas do 21 ao 23, 10 do 24 ao 26 e 15 do 27 ao 30; não segura dano, encanto, enredar nem aprisionar | o teste vira 1 uso por dia que não falha; adiar vira não sofrer, porque o motor não guarda o efeito para depois | 101 para 13, 55, 134, 45, 175, 74, 80 e 216 | não |

**Em aberto:**
- Discípulo da Vida: o motor não tem efeito que aumente a cura dada; medir se uma versão própria das magias de cura, trocada só para ele, funciona.
- Preservar a Vida: no 20 são 40 pontos para cada um, três vezes: medir contra a Cura Completa em Grupo.
- Eminência: achar o efeito que faz fugir quem é imune ao medo comum, sem fazer fugir chefe de história.
- Força divina: a Sabedoria de 19 em diante dá imunidade a certos feitiços no livro; o motor não dá, e o texto tem de dizer.
- Detectar o engano: o livro continua a tabela depois do 23 e a parte de conversa (saber quando alguém mente) não tem uso no motor.
- Invencibilidade: um pouco mais forte que o livro, que cobra o efeito no fim; se o juiz reprovar, cair para a metade das rodadas.

**Ficou de fora:**
- Magias duram 1 rodada a mais a cada 2 níveis (Skills & Powers): o motor só estica a duração por cópia de cada magia.
- +1 na salvaguarda contra dreno de energia (Skills & Powers): quase todo dreno do jogo vem sem salvaguarda, e o próprio livro diz que aí não vale.
- Voz divina (High-Level Campaigns, 15): prende a atenção de quem ouve até alguém ser ferido, e depois sugere em massa; o motor não tem atenção que se quebra com barulho.
- Intervenção Divina (BG3, 10): uma vez na vida; os números só foram lidos em resumo.
- Detectar mortos-vivos e ver a tendência (Skills & Powers): Conhecer Tendência já é magia do jogo, e a detecção não muda luta nenhuma.
- As perícias da Eminência são, no livro, de qualquer sacerdote: ficarem só no clérigo puro é escolha nossa, porque os de um deus já têm domínio e poder próprio.

## Conjurador (`CONJURER`, mago): proposta

Mago dos aliados chamados: os dele ficam mais tempo em campo e os do inimigo somem.

Paga com: Não aprende nem lança Invocação, nem Adivinhação do 5º círculo em diante (jogo original). -15% para aprender de outras escolas (jogo original).

**BG3 / 5ª edição.** Entrou: Transposição (nível 6; lá, no 6, teleporta ou troca de lugar com um aliado, 1 vez por descanso longo; volta ao lançar conjuração). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Conjuração | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03392.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Encanto do invocador | Criatura que ele chama fica mais rodadas: metade do nível, no mínimo 1. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/conjuration/) | magia de invocar dura mais metade do nível em rodadas | C1; o invocado permanente do 20 não entra: o jogo limita invocados a cinco e a luta inteira passaria a ser deles | cada magia de invocar ganha, para quem tem o kit, a duração maior (177 e 67) | não |
| 1 | Dardo de ácido | 1d6 de ácido mais metade do nível num inimigo a até 9 metros; metade se passar na salvaguarda contra feitiço. A resistência a magia não o para. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/conjuration/) | 1d6 + 1 a cada 2 níveis, toque à distância a 30 pés, ignora resistência a magia; 3 + Inteligência por dia | C6 e C15 | 12 (ácido), sem dissipar nem resistir | não |
| 6 | Transposição | Teleporta-se a um ponto à vista, 1 vez por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Conjuration_School) | no 6, teleporta ou troca de lugar com um aliado, 1 vez por descanso longo; volta ao lançar conjuração | C1; a troca de lugar e a recarga caem: o motor não faz nenhuma das duas | 124 (é o da Porta Dimensional, SPWI402) | não |
| 14 | Mandar embora | Dispensa toda criatura invocada pelo inimigo a até 9 metros, com 5 dados de vida ou menos. 3 vezes por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03392.htm) | no 14, dispensa até 10 dados de vida de invocados, cada um até 5, 3 vezes por dia, à vista, com 1 rodada de concentração | C6 e C16; o motor não soma dados de vida: sai o teto de 10 dados ao todo, fica o de 5 por criatura, e vale para todas a até 9 metros | 68, com condição de invocado e de nível | não |

**Em aberto:**
- Encanto do invocador: quantas magias são; medir antes de prometer.
- Transposição: o jogo tirou a Porta Dimensional do jogador porque ela pula portas e gatilhos da história: só entra se o mapa provar que não se pula nada.

**Ficou de fora:**
- Lançar sem componente material (Spells & Magic, 11): o jogo não cobra componente; não mudaria nada.
- Criar água (BG3, 2): sem uso no jogo.
- Concentração que o dano não quebra (BG3, 10): nesta regra a magia já lançada não depende de concentração.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Dançarino das Sombras (`SHADOWDANCER`, ladrão): proposta

Some na frente do inimigo, para o tempo e aparece do outro lado.

Paga com: Não pode ser ordeiro (jogo original e 3.5). Golpe pelas costas menor: x2, e x3 do 9 em diante (jogo original). Só 20 pontos de perícia por nível, e não arma armadilhas (jogo original).

**BG3 / 5ª edição.** Entrou: Ataque furtivo (nível 1; lá, uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto); Esquiva instintiva (nível 5; lá, no 5, uma vez por rodada, o ataque que o acerta causa metade do dano). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Esconder-se à vista | Esconde-se mesmo com inimigo olhando. | [jogo original](https://www.dandwiki.com/wiki/SRD:Shadowdancer) | no 1 de prestígio | número do jogo original | já existe | sim |
| 1 | Filho da sombra | +10 em Esconder-se e em Silêncio, e +1 em todas as salvaguardas. | [jogo original](https://www.dandwiki.com/wiki/SRD:Shadowdancer) | mente escorregadia: uma segunda salvaguarda contra encanto | números do jogo original | já existe | sim |
| 1 | Ataque furtivo | Uma vez por rodada, o golpe corpo a corpo que acerta causa 1d6 de dano a mais; mais 1d6 a cada 2 níveis, até 10d6 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Sneak_Attack_(Melee)) | uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto | dados iguais aos do livro, até o 20º nível dele (10d6); o motor não reconhece flanco nem aliado perto: vale sempre, só corpo a corpo, uma vez por rodada em cada alvo. Medido na equipe de seis (equipe_de_seis.py) | 248 com 12, travado por estado de 1 rodada no alvo | não |
| 4 | Mão de ladrão | +1 para acertar no 4, 8, 12, 16 e 20, e meio ataque a mais no 8 e no 15. Só na classe única. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Rogue) | ataque-base que chega a 15 no 20, com o segundo golpe no 8 e o terceiro no 15 | reforço da saga já instalado | já existe | sim |
| 5 | Passo da Sombra | Por 7 segundos só ele se move; não ataca nem conjura. 1 vez por dia a cada 5 níveis. | [jogo original](https://regalgoblins.com/2erules/HLC/DD01387.htm) | voo nas sombras: de sombra em sombra | números do jogo original | já existe | sim |
| 5 | Esquiva instintiva | 15% de resistência a dano físico. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Uncanny_Dodge) | no 5, uma vez por rodada, o ataque que o acerta causa metade do dano | C1 e C21: meio golpe por rodada, contra os três golpes que um inimigo forte dá, é um sexto do dano: 15% de resistência | 86 a 89 | não |
| 7 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [jogo original](https://regalgoblins.com/2erules/HLC/DD01387.htm) | evasão no 16 na 2ª edição; no 2 na 3.5 e no 7 no Baldur's Gate 3 | o nível é o do Icewind Dale 1 | já existe: estado EVASION, consultado por 151 feitiços | sim |
| 7 | Esquiva sobrenatural | Ninguém lhe dá golpe pelas costas. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Shadowdancer) | no 2 de prestígio | C1 | 292 | não |
| 8 | Sombra companheira | 1 vez por dia, chama uma sombra que luta por ele 1 turno por nível; cresce a cada 3 níveis. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Shadowdancer) | no 3 de prestígio, uma sombra que ganha 2 dados de vida a cada 3 níveis e não expulsa nem é expulsa | C1; é uma invocação, não um companheiro fixo | 67 com uma sombra por degrau | não |
| 9 | Salto nas sombras | Salta para um ponto à vista, como a Porta Dimensional. 1 vez por dia; 2 no 11, 3 no 13 e 4 no 15. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Shadowdancer) | no 4 de prestígio, salta de sombra em sombra; mais longe no 6, 8 e 10 | C1; a distância que cresce vira usos, porque o motor não mede metros por dia | 171 com a Porta Dimensional | não |
| 10 | Rolamento defensivo | 1 vez por dia, o golpe que o deixaria caído tira só metade. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Shadowdancer) | no 5 de prestígio, 1 vez por dia, metade do golpe que o mataria | C1 | 232 com vida baixa, que liga 50% de resistência física por 1 rodada | não |

**Em aberto:**
- Sombra companheira: a sombra do jogo tira Força: conferir se a nossa pode fazer isso ao inimigo sem travar.
- Rolamento defensivo: o motor reage depois do golpe, não antes: medir se salva de verdade.

**Ficou de fora:**
- Ilusão silenciosa (3.5, 3 de prestígio): imagem parada não engana ninguém neste jogo.
- Baldur's Gate 3 não tem o kit; o Passo das Sombras do monge da Sombra é o mesmo salto.

## Discípulo de dragão (`DRAGON_DISCIPLE`, feiticeiro): proposta

Feiticeiro que luta de perto: troca uma magia por círculo por corpo de dragão. Tem de ficar atrás do feiticeiro em magia e à frente dele em vida, armadura, dano corpo a corpo e resistência.

Paga com: Uma magia a menos por círculo por dia (jogo original).

**BG3 / 5ª edição.** Entrou: Escamas (nível 1; lá, CA base 13 sem armadura; não acumula com Mage Armour); Vigor dracônico (nível 1; lá, +1 de vida por nível de feiticeiro); Afinidade elemental (nível 6; lá, soma o Carisma ao dano do elemento). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Cor do dragão | Escolhe uma das dez cores. Ela decide o elemento e a forma do sopro: negro ácido em linha, azul e bronze eletricidade em linha, verde ácido em cone, vermelho e dourado fogo em cone, branco e prateado frio em cone, latão fogo em linha, cobre ácido em linha. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | escolhe a variedade no 1º nível da classe de prestígio | C1 não se aplica: a escolha é da linhagem, que o feiticeiro tem desde o início (Pathfinder e BG3 também no 1) | 214 (menu de escolha) que aplica um feitiço por cor; os poderes seguintes leem a cor | não |
| 1 | Escamas | Sem armadura, a classe de armadura base é 7. Não soma com Armadura Arcana. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Draconic_Bloodline) | CA base 13 sem armadura; não acumula com Mage Armour | C8 | 0, tipo 16 (valor base): o próprio motor fica com a melhor base, sem somar | não |
| 1 | Vigor dracônico | +1 ponto de vida por nível. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Draconic_Bloodline) | +1 de vida por nível de feiticeiro | C1 | 18, um ponto a cada nível da tabela da classe | não |
| 1 | Armadura natural | -1 na CA nos níveis 1, 5, 10, 15 e 20. | [jogo original](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | +1 no 1, +2 no 4, +3 no 7, +4 na apoteose; épico, mais 1 a cada 3 níveis | fica o do jogo original, que chega a 5 no nível 20 | 0 (SPDD01) | sim |
| 3 | Sopro | 3d8 do elemento da cor, metade se passar na salvaguarda contra sopro. Sobe 1d8 no 6, 9, 12, 15 e 18 (8d8) e 2d8 no 22, 26 e 30 (14d8). | [jogo original](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | 2d8, 4d8 e 6d8; épico: +2d8 no 13 da classe e a cada 4 | até o 18 fica o do jogo; depois, C1 no épico: 13 + 5 = 18 já pago, seguem 22, 26 e 30; C2 | 12 com o tipo de dano da cor, projétil de cone ou de linha | parcial |
| 4 | Resistência da cor | 25% no 4, 50% no 8, 75% no 12 e 100% na apoteose, no elemento da cor. | [jogo original](https://www.d20pfsrd.com/classes/core-classes/sorcerer/bloodlines/bloodlines-from-paizo/draconic-bloodline/) | 5 no 3 e 10 no 9 | fica o do jogo original (25% a cada 4 níveis), só que do elemento escolhido; C3 dá quase o mesmo | 27, 28, 29 ou 30 no lugar do fogo fixo (SPDD02) | parcial |
| 5 | Constituição | +1 no 5 e +1 no 15. | [jogo original](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | +2 no 6 da classe de prestígio | C5; já pago pelo jogo original | 10 (SPDD04) | sim |
| 6 | Afinidade elemental | +15% de dano nas magias do elemento da cor. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Draconic_Bloodline) | soma o Carisma ao dano do elemento | C7 | 332, com o tipo do elemento | não |
| 7 | Garras e mordida | Pode lutar com garras (1d4 cada) e mordida (1d6), sem gastar perícia de arma. Podem ser recolhidas. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | no 2 da classe de prestígio, Médio: garra 1d4, mordida 1d6, ataque total com penalidade nas garras | C1: 2 + 5 = 7 | 111 (arma criada) ligada e desligada por poder nato; 3 ataques é número a medir | não |
| 7 | Força de dragão | +1 de Força no 7 e no 9. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | +2 no 2 e no 4 da classe de prestígio | C1 e C5 | 44 | não |
| 10 | Sentido às cegas | Enxerga quem está invisível. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | no 5, 30 pés; no 10, 60 pés | C1: 5 + 5 = 10; o livro limita a 9 metros; o motor não limita por distância | 193 deixa mirar no invisível; o motor não limita por distância: conferir se não passa do livro | não |
| 11 | Garras do elemento | As garras contam como mágicas e somam 1d6 do elemento da cor. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/sorcerer/bloodlines/bloodlines-from-paizo/draconic-bloodline/) | mágicas no 5; 1d6 no 7; +1d6 do elemento no 11 | C1; o 1d6 do 7 fica de fora para não somar duas edições no mesmo dado | efeito na arma criada | não |
| 14 | Asas | Voa até um ponto à vista e ignora efeito de chão: enredar, gordura, terremoto. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | no 9 da classe de prestígio, voo na velocidade de andar | C1: 9 + 5 = 14. No BG3 o voo do feiticeiro é ir até um ponto, que é o que o motor sabe fazer | 124 (salto até o ponto) com o desenho das asas; 206 contra cada magia de chão. O motor não tem altura: voo contínuo não existe | não |
| 15 | Apoteose | Imune a sono, a paralisia e ao elemento da cor; +2 de Força, +1 de Carisma; enxerga no escuro. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | no 10: modelo do meio-dragão, +4 Força, +2 Carisma, armadura natural +4, visão no escuro, imune a sono, paralisia e ao elemento | C1: 10 + 5 = 15; C5; C3. O componente de hoje dá no 16 | 101 (39, 109, 175, 185), 44, 6, 63 e a resistência a 100% | parcial |
| 17 | Sopro duas e três vezes | 2 vezes por dia no 17 e 3 no 20. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/sorcerer/bloodlines/bloodlines-from-paizo/draconic-bloodline/) | 1 vez no 9, 2 no 17, 3 no 20 | C1 | tabela da classe: ganha o feitiço de novo | não |

## Druida (`DRUID`, druida): proposta

O druida inteiro: muda de forma, tem as magias da terra e recupera o que gastou. Os três kits trocam parte disto por uma coisa só.

Paga com: Só armadura e escudo sem metal, e as armas da lista do jogo. Só neutro (jogo original). Não expulsa mortos-vivos (Player's Handbook).

**BG3 / 5ª edição.** Entrou: Recuperação natural (nível 2; lá, repõe magia fora de combate; o maior círculo é 1 no 2, 2 no 3, 3 no 5, 4 no 7 e 5 no 9); Magias da terra (nível 3; lá, no 3, 5, 7 e 9 escolhe um terreno e ganha as duas magias dele, sempre prontas); Passo da terra (nível 6; lá, terreno difícil não o atrasa e tem vantagem contra planta mágica que prende); Guarda da natureza (nível 10; lá, imune a doença e veneno, e ao encanto e ao medo de fada e elemental). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Filho do tempo | 10% de resistência a fogo e a eletricidade. | [AD&D 2ª edição](https://regalgoblins.com/2erules/PHB/DD01493.htm) | +2 nas salvaguardas contra fogo e eletricidade | o motor não separa salvaguarda por elemento: +2 em 20 são 10% | 29, 30 e 84 | não |
| 2 | Recuperação natural | 1 vez por dia, devolve uma magia já lançada do 1º círculo; do 2º no 3, do 3º no 5, do 4º no 7 e do 5º no 9. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Natural_Recovery) | repõe magia fora de combate; o maior círculo é 1 no 2, 2 no 3, 3 no 5, 4 no 7 e 5 no 9 | C1; as cargas do dia vão todas numa magia só | 261, círculo de sacerdote | não |
| 3 | Magias da terra | 1 vez por dia, Pele de Árvore ou Imobilizar Pessoa; no 5, Chamar Relâmpago ou Velocidade. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | no 3, 5, 7 e 9 escolhe um terreno e ganha as duas magias dele, sempre prontas | C1; entram as do bosque e do campo, que o jogo já tem; ganhar as duas vira escolher uma por dia, como no domínio dos sacerdotes | 214 (escolha) sobre 171 | não |
| 5 | Formas da natureza | Lobo da neve no 5, besouro, urso, lobo e urso negro no 7, urso polar no 9, elementais de fogo no 11, terra no 13 e água no 15. 1 vez por dia cada. | [jogo original](https://regalgoblins.com/2erules/) | no 7, réptil, ave ou mamífero, cada um 1 vez por dia | números do jogo original | já existe | sim |
| 6 | Passo da terra | Teia, Emaranhar e outras magias de prender com planta não o seguram. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | terreno difícil não o atrasa e tem vantagem contra planta mágica que prende | C1; vantagem contra um efeito que só prende vira não ser preso, como o Passo na Floresta da 3.5 | 206 para cada uma dessas magias | não |
| 7 | Vida nova na forma | Ao mudar de forma, recupera de 10% a 60% da vida que perdeu. | [AD&D 2ª edição](https://regalgoblins.com/2erules/PHB/DD01493.htm) | ao assumir uma forma nova cura 1d6 x 10% do dano sofrido | igual ao livro | 17 em porcentagem, em cada magia de forma | não |
| 9 | Sangue limpo | Imune a veneno. | [jogo original](https://regalgoblins.com/2erules/) | imune a veneno no 9 (3.5) | números do jogo original | já existe | sim |
| 10 | Guarda da natureza | Imune a doença. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | imune a doença e veneno, e ao encanto e ao medo de fada e elemental | C1; veneno ele já tem; o motor não pergunta se quem encanta é fada | 101 do 78 | não |
| 10 | Força divina | Por 1 rodada por nível, Força, Sabedoria ou Carisma vai a 18 (10 a 14), 19 (15 a 19), 20 (20 a 24), 21 (25 a 29) ou 22 (30); as outras duas caem 2. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01377.htm) | perícia de sacerdote de nível alto, com teste | igual à ficha do Clérigo puro | 44, 49 e 6 com valor fixo, escolhidos por 214 | não |
| 15 | Corpo atemporal | Não se cansa. | [jogo original](https://regalgoblins.com/2erules/) | no 15 não sofre pela idade (3.5) | números do jogo original | já existe | sim |
| 18 | Pele dos elementos | +10% de resistência a fogo, frio, eletricidade e ácido no 18, no 21 e no 24. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |

**Em aberto:**
- Recuperação natural: conferir se o 261 devolve a de maior círculo ou uma qualquer.
- Magias da terra: os terrenos do 7 e do 9 ainda não foram casados com magia do jogo.
- Vida nova na forma: a cura em porcentagem do motor conta da vida cheia, não da perdida: conferir.

**Ficou de fora:**
- Não deixar rastro, falar com bichos e mil faces (Player's Handbook e 3.5): não mudam nada no jogo.
- Resistir ao encanto de fada (Player's Handbook, 7): o motor não sabe quem é fada.
- Um truque a mais (Baldur's Gate 3, 2): a 2ª edição não tem truque.

## Druida totêmico (`TOTEMIC_DRUID`, druida): proposta

Druida que chama e comanda animais. O espírito tem de segurar a linha de frente do começo ao fim da saga; quem o protege é a magia do druida.

Paga com: Não tem as formas do druida comum, só a do próprio totem (jogo original, afrouxado pelo livro, que dá as duas). A forma do totem não cura, e a ferida dela continua no corpo humano (Complete Druid's Handbook). O totem é escolhido uma vez e não muda.

**BG3 / 5ª edição.** Par de lá: [nenhum círculo dos quatro (Land, Moon, Spores, Stars) chama animal de totem; o parente mais perto é o bárbaro Wildheart](https://bg3.wiki/wiki/Wildheart). O que dá: 3: escolhe um coração de bicho (urso, águia, alce, tigre ou lobo), que muda a fúria dele. Não entra: lá o totem é a fúria do bárbaro, e este druida não tem fúria. Os poderes da 5ª edição dele vêm do Círculo do Pastor, que o Baldur's Gate 3 não traz.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Animal espiritual | Chama por 6 turnos um urso, lobo, leão ou cobra espiritual, 1 vez por dia e mais 1 a cada 5 níveis. Cresce no 3, 5, 7 e 10. | [jogo original](https://regalgoblins.com/2erules/CDH/DD05057.htm) | não existe no livro: é do Baldur's Gate 2 | fica o do jogo original | 67 (SPCL621) | sim |
| 1 | Forma do totem | Vira o animal do totem nível/3 + 1 vezes por dia: urso (CA 7, 3 ataques, 1d3/1d3/1d6), lobo (CA 7, 1 ataque, 1d4+1), leão (CA 5, 3 ataques, 1d4/1d4/1d10) ou cobra (CA 6, 1 ataque de 1 e veneno: 1 por rodada por 5 rodadas, salvo com salvaguarda). | [AD&D 2ª edição](https://regalgoblins.com/2erules/CDH/DD05057.htm) | vira o totem, do tamanho de um rato ao de um urso, nível/3 (para baixo) + 1 vezes por dia, sem cura | nenhuma; os números são os do urso negro, lobo, leão e cobra venenosa do Monstrous Manual | 214 (escolha do totem, uma vez), depois 111 e 146 como nas outras formas | não |
| 1 | Fala dos bichos | Animais comuns e gigantes da espécie do totem não o atacam; se ele atacar um, o bicho revida. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CDH/DD05057.htm) | conversa livremente com a espécie do totem, como na magia falar com animais | conversa não existe no motor: vira paz com a espécie | 177 por raça, em volta do druida; a provar | não |
| 2 | Aura do espírito | 1 vez por descanso, por 1 turno: cada aliado a até 9 metros ganha 5 pontos de vida temporários, mais 1 por nível do druida. | [D&D 5ª edição](https://dnd5e.wikidot.com/druid:shepherd) | no 2, espírito do urso: 5 + nível em vida temporária a cada criatura escolhida na aura, por 1 minuto | C1; o número fica igual: é menor que o de uma magia de cura do mesmo nível | 18 em área, com duração | não |
| 6 | Invocador poderoso | Todo animal que ele chama tem 2 pontos de vida a mais por dado de vida. | [D&D 5ª edição](https://dnd5e.wikidot.com/druid:shepherd) | no 6, feras e fadas chamadas por magia ganham 2 pontos por dado e golpes mágicos | C1; o golpe mágico já existe: os espíritos ferem como arma +4 ou +6 | 18 na ficha dos animais chamados por ele | não |
| 10 | Espírito guardião | Durante a aura, o animal chamado recupera metade do nível do druida por rodada. | [D&D 5ª edição](https://dnd5e.wikidot.com/druid:shepherd) | no 10, a fera chamada que termina o turno na aura recupera metade do nível do druida | C1; turno da 5ª edição é a rodada daqui | 98 no animal, com a duração da aura | não |
| 12 | Espírito que não para de crescer | O animal espiritual ganha 2 dados de vida, -2 na CA, +1 de Força e +1 de Destreza no 12, outra vez no 15 e outra no 18. | [D&D 3.5 (SRD)](https://srd.dndtools.org/srd/classes/baseCore/druid.html) | companheiro animal: +2 dados, +2 de armadura natural e +1 em Força e Destreza a cada 3 níveis, até +12, +12 e +6 no 18 | C1, C8 e C10 (8 pontos por dado); só os três degraus depois do 9 a 11, porque até o 10 o jogo já o faz crescer | três fichas a mais por animal em SPCL621 | não |
| 14 | Chamado fiel | 1 vez por descanso, quando a vida dele fica por um fio, quatro animais surgem e o defendem. | [D&D 5ª edição](https://dnd5e.wikidot.com/druid:shepherd) | no 14, ao cair a 0 ou ficar incapaz, chama quatro feras | C1; no jogo 0 é morte, então o gatilho é vida baixa | 232 (magia por condição) e 67 | não |

## Encantador (`ENCHANTER`, mago): proposta

Mago que tira o inimigo da luta sem matá-lo. O bônus da escola some contra quem é imune à mente; por isso os poderes extras enfraquecem em vez de dominar.

Paga com: Não aprende nem lança Invocação nem Necromancia (jogo original). -15% para aprender de outras escolas (jogo original).

**BG3 / 5ª edição.** Par de lá: [Enchantment School](https://bg3.wiki/wiki/Split_Enchantment). O que dá: 2: olhar que encanta e incapacita uma criatura, 1 vez por descanso longo; 6: quem o ataca é encantado e procura outro alvo; 10: o encanto de um alvo pega dois. Não entra: o olhar faz o mesmo que o Toque que atordoa; o motor não desvia um golpe; e o encanto em dois alvos pede uma cópia de cada magia da escola.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Encantamento | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03394.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Toque que atordoa | Um inimigo tocado perde a rodada. Não pega quem tem mais dados de vida que o nível dele. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/enchantment/) | toque; pasmo por 1 rodada; sem efeito em quem tem mais dados de vida que o nível; 3 + Inteligência por dia | C6; o toque rola ataque, como nas magias de toque do jogo | 45 por 6 segundos, com 324 para os de nível maior | não |
| 8 | Aura de desespero | Inimigos a até 9 metros sofrem -2 no ataque, no dano e nas salvaguardas, por 1 rodada por nível, 1 vez por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/enchantment/) | aura de 30 pés, -2 em ataque, dano, salvaguarda e testes; rodadas por dia iguais ao nível | C1; as rodadas soltas viram um uso só, porque o motor não liga e desliga | 54, 73 e 325, repetidos a cada rodada só em inimigos | não |
| 11 | Ação livre | 1 vez por dia, por 1 hora, em si ou em quem tocar: nada prende nem deixa lento. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03394.htm) | no 11, free action igual à magia de sacerdote do 4º círculo, por 1 hora | nenhuma | os efeitos da Ação Livre (SPPR403) | não |
| 14 | Mente própria | Imune a encantos. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03394.htm) | no 14, imune a todas as formas de charm | nenhuma | 101 contra 5 e 241 | não |

**Em aberto:**
- Toque que atordoa: 6 rodadas seguidas prendem um inimigo sozinho: o livro permite; medir no solo.

**Ficou de fora:**
- Olhar hipnótico (BG3, 2): faz o mesmo que o Toque que atordoa, só que mais.
- Encanto que vira o golpe do inimigo para outro (BG3, 6): o motor não desvia um golpe.
- Encanto dividido em dois alvos (BG3, 10): pediria uma cópia de cada magia da escola. É o poder que mais falta a este kit: voltar aqui se o juiz o achar fraco.
- Devolver encantamento ao resistir (Pathfinder, 20): o motor devolve sempre ou nunca.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Escaldo (`SKALD`, bardo): proposta

O bardo de guerra: canta e o grupo inteiro bate mais forte, aguenta mais e, no fim, levanta quem caiu.

Paga com: Bater Carteiras é um quarto do normal (jogo original).

**BG3 / 5ª edição.** Par de lá: [College of Valour](https://bg3.wiki/wiki/College_of_Valour). O que dá: 3: um aliado soma 1d6 ao próximo ataque, dano, salvaguarda ou armadura (1d8 no 5, 1d10 no 10), com armadura média, escudo e armas marciais; 6: um ataque a mais. Não entra: o Canto de guerra já dá acerto e dano ao grupo inteiro o tempo todo, e o ataque a mais, medido na equipe de seis, tornava o escaldo obrigatório (P341).

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Canções | As seis canções dos bardos, no 1, 3, 5, 7, 9 e 11, e a do escaldo. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01508.htm) | canta por 3 rodadas antes da luta: +1 para acertar, nas salvaguardas ou +2 de moral | as do Icewind Dale 1, com os números delas | já existe | sim |
| 1 | Canto de guerra | A canção do escaldo dá aos aliados +1 para acertar e no dano, +2 no 8 e +3 no 14, e +1 na armadura do 3 em diante. A imunidade ao medo vem no 15; a atordoar e confusão, no 20. | [D&D 3.5 (SRD)](https://www.cayzle.com/3Esrd/bard.html) | Inspirar Coragem: +1 no ataque e no dano, +2 no 8, +3 no 14 e +4 no 20; o canto de guerra do escaldo (2ª edição, Complete Bard's Handbook) dá +1 na armadura | igual ao livro até o 14; o +4 do 20 fica fora porque, medido na equipe de seis, tornava o escaldo obrigatório. O jogo original dava +2 e +4 em tudo: sem o escaldo a melhor equipe caía a 78%. A armadura começa no 3, e não no 1: no nível 1 ela punha o escaldo em toda equipe do topo (P341) | 278, 73 e 0 dentro da canção | não |
| 1 | Mão de guerreiro | +1 para acertar e no dano com qualquer arma. | [jogo original](https://regalgoblins.com/2erules/) | Complete Bard's Handbook, Skald: +1 no ataque enquanto canta e +1 no dano com espada larga, machado ou lança | números do jogo original | já existe | sim |
| 3 | Canto antes da batalha | Cada aliado à vista ganha pontos de vida a mais, iguais ao nível dele, por 1 turno. 1 vez por dia; 2 no 9 e 3 no 15. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Bard's Handbook, Skald: pontos de vida extras iguais aos dados de vida dele, entre os efeitos do canto | igual ao livro no número; os usos crescem com os degraus do canto (3, 9 e 15) | 18 em área, com prazo | não |
| 9 | Pele de canção | Ele e os aliados que ouvem a canção têm 3% de resistência a dano físico; 6% no 14 e 9% no 19. | [Pathfinder](https://www.d20pfsrd.com/classes/hybrid-classes/skald/) | redução de dano 1 no 9, 2 no 14 e 3 no 19, também para os aliados em fúria | C1 e C18 | 86 a 89 dentro da canção do escaldo | não |
| 10 | Canto fúnebre | 1 vez por dia, inimigos a até 9 metros têm -2 para acertar e nas salvaguardas por 1 turno. | [Pathfinder](https://www.d20pfsrd.com/classes/hybrid-classes/skald/) | no 10, inimigos a 30 pés ficam abalados enquanto ele canta | C1; abalado é -2 nas jogadas | 278 e 33 a 37 em área | não |
| 14 | Canção dos caídos | 1 vez por dia, levanta um aliado morto com 1 ponto de vida. | [Pathfinder](https://www.d20pfsrd.com/classes/hybrid-classes/skald/) | no 14, aliados mortos a 60 pés voltam a lutar, atordoados, enquanto ele canta | C1; o motor não devolve à morte quem levantou, então é um só e com 1 ponto | 32 | não |

**Em aberto:**
- Canto antes da batalha: ver o que o motor faz quando o prazo acaba com a pessoa abaixo da vida emprestada: não pode matar.

**Ficou de fora:**
- Baldur's Gate 3, Colégio da Bravura, ataque extra: a canção dele já é a melhor para acertar e ferir.
- Poderes de fúria (Pathfinder): são do Bárbaro.
- Canção da Marcha (Pathfinder): o cansaço do jogo se resolve dormindo.
- Mestre escaldo (Pathfinder, 20), o ataque a mais dos aliados: medido na equipe de seis, tornava o escaldo obrigatório.

## Espadachim (`BLADE`, bardo): proposta

O bardo que briga na frente: gira, desvia e aprende a bater duas vezes.

Paga com: Metade do Conhecimento e metade de Bater Carteiras (jogo original).

**BG3 / 5ª edição.** Entrou: Ataque extra (nível 7; lá, ataque extra no 6). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Canções | As seis canções dos bardos, no 1, 3, 5, 7, 9 e 11, e a própria do espadachim. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01508.htm) | canta por 3 rodadas antes da luta: +1 para acertar, nas salvaguardas ou +2 de moral | números do Icewind Dale 1, que são maiores | já existe | sim |
| 1 | Giro ofensivo | Por 4 rodadas, +2 para acertar e no dano, 1 ataque a mais e dano máximo. 1 vez por dia a cada 4 níveis. | [jogo original](https://regalgoblins.com/2erules/) | Complete Bard's Handbook, Blade: 1 rodada girando e um golpe que abala o inimigo | números do jogo original, que são maiores | já existe | sim |
| 1 | Giro defensivo | Por 4 rodadas, parado, armadura 1 ponto melhor por nível, até 10. 1 vez por dia a cada 4 níveis. | [jogo original](https://regalgoblins.com/2erules/) | Complete Bard's Handbook, Blade: armadura melhora metade do nível e quem o ataca pode se ferir | números do jogo original, que são maiores | já existe | sim |
| 1 | Duas armas | Pode pôr três pontos em Lutar com Duas Armas. | [jogo original](https://regalgoblins.com/2erules/) | Complete Bard's Handbook, Blade: duas armas sem penalidade na principal e -2 na outra | números do jogo original | já existe | sim |
| 3 | Exibição de armas | Por 1 rodada por nível, aliados à vista têm +1 para acertar. 3 vezes por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Bard's Handbook, Blade: gira a arma por 1 rodada; moral inimigo -2 e aliados +1 no ataque, por 1 rodada por nível, 1 vez por encontro | C19; o moral do inimigo quase não conta no motor e fica de fora; no 1 ele já tem os dois giros, então chega no 3 | 278 em área | não |
| 6 | Sede de lâmina | A arma de um aliado, ou a dele, ganha +1 para acertar e no dano por 1 turno; +2 no 9, +3 no 12, +4 no 15 e +5 no 18. 1 vez por dia. | [Pathfinder](https://legacy.aonprd.com/advancedPlayersGuide/coreClasses/bard.html) | Duelista Arcano: +1 numa arma no 6, e mais 1 a cada 3 níveis até +5 no 18 | C1 | 278 e 73, e 345 com o mesmo número | não |
| 7 | Ataque extra | Meio ataque a mais por rodada; mais meio no 13. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/College_of_Swords) | ataque extra no 6 | C20 | 1, com +1/2 | não |
| 10 | Graça | +2 nas salvaguardas contra sopro. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/duelist.html) | no 4 de prestígio, +2 em Reflexos | C17 (ataque-base 6) e C2 | 36, com +2 | não |

**Ficou de fora:**
- Golpe preciso do Duelista (3.5): os giros já dão o dano dele.
- Floreio de Lâmina (Baldur's Gate 3): empurrar e teleportar até o alvo no meio do golpe não existe no motor.
- Arremesso de truque (2ª edição): o jogo não tem mira em parte do corpo.

## Espadachim ladrão (`SWASHBUCKLER`, ladrão): proposta

O ladrão que luta de frente, com graça e areia nos olhos.

Paga com: O golpe pelas costas dele não multiplica o dano (jogo original).

**BG3 / 5ª edição.** Entrou: Ataque furtivo (nível 1; lá, uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto); Audácia (nível 3; lá, +2 de iniciativa no 3, +3 no 5 e +4 no 10); Golpe sujo (nível 4; lá, no 4: areia nos olhos, desarmar e zombaria); Esquiva instintiva (nível 5; lá, no 5, uma vez por rodada, o ataque que o acerta causa metade do dano). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Duelo | Armadura 1 ponto melhor no 1 e a cada 5 níveis; +1 para acertar e no dano a cada 5 níveis. | [jogo original](https://regalgoblins.com/2erules/) | Complete Thief's Handbook, Swashbuckler: acerta como guerreiro na arma de escolha | números do jogo original | já existe | sim |
| 1 | Escola de lâmina | Dois pontos em qualquer arma de mão de ladrão e três em Lutar com Duas Armas. | [jogo original](https://regalgoblins.com/2erules/) | Complete Thief's Handbook, Swashbuckler: metade das perícias de arma nas armas da escola | números do jogo original | já existe | sim |
| 1 | Ataque furtivo | Uma vez por rodada, o golpe corpo a corpo que acerta causa 1d6 de dano a mais; mais 1d6 a cada 2 níveis, até 10d6 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Sneak_Attack_(Melee)) | uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto | dados iguais aos do livro, até o 20º nível dele (10d6); o motor não reconhece flanco nem aliado perto: vale sempre, só corpo a corpo, uma vez por rodada em cada alvo. Medido na equipe de seis (equipe_de_seis.py) | 248 com 12, travado por estado de 1 rodada no alvo | não |
| 3 | Audácia | A arma dele é 1 ponto mais rápida; 2 no 10. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Rakish_Audacity) | +2 de iniciativa no 3, +3 no 5 e +4 no 10 | C4 | 190 | não |
| 4 | Mão de ladrão | +1 para acertar no 4, 8, 12, 16 e 20, e meio ataque a mais no 8 e no 15. Só na classe única. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Rogue) | ataque-base que chega a 15 no 20, com o segundo golpe no 8 e o terceiro no 15 | reforço da saga já instalado | já existe | sim |
| 4 | Golpe sujo | 3 vezes por dia, o próximo acerto, à escolha: cega 1 rodada, desarma 1 rodada ou deixa -2 para acertar por 5 rodadas; salvaguarda contra sopro evita. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Swashbuckler) | no 4: areia nos olhos, desarmar e zombaria | C1, C2 e C16 | 214 (menu) com 74, 144 e 278 por 248 | não |
| 5 | Esquiva instintiva | 15% de resistência a dano físico. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Uncanny_Dodge) | no 5, uma vez por rodada, o ataque que o acerta causa metade do dano | C1 e C21: meio golpe por rodada, contra os três golpes que um inimigo forte dá, é um sexto do dano: 15% de resistência | 86 a 89 | não |
| 7 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [jogo original](https://regalgoblins.com/2erules/HLC/DD01387.htm) | evasão no 16 na 2ª edição; no 2 na 3.5 e no 7 no Baldur's Gate 3 | o nível é o do Icewind Dale 1 | já existe: estado EVASION, consultado por 151 feitiços | sim |
| 12 | Golpe preciso | +1d6 de dano corpo a corpo, sem escudo e sem arma na outra mão; +2d6 no 17. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Duelist) | +1d6 com arma leve no 5 de prestígio e +2d6 no 10, com a outra mão vazia | C17 (ataque-base 6 no ladrão só no 8: o 5º de prestígio é o 12º); nenhuma no dado | 248 com 12 | não |
| 16 | Aparar flechas | Armadura 4 pontos melhor contra projéteis. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Duelist) | desvia uma flecha por rodada no 9 de prestígio | C17; a mesma conta da ficha do Kensai | 0 só contra projéteis | não |

**Em aberto:**
- Golpe preciso: o motor não testa a mão vazia numa passiva: ou vira inata ligada e desligada, ou vale sempre com número menor.

**Ficou de fora:**
- Acerto de guerreiro na arma de escolha (2ª edição): o +1 a cada 5 níveis e o reforço da saga já pagam isso.
- Panache (Baldur's Gate 3, 9): encantar com um floreio é do bardo.
- Guarda elaborada (3.5): é do Kensai, que não tem outra defesa.

## Feiticeiro (`SORCERER`, feiticeiro): proposta

Poucas magias, dobradas à vontade dele: acelera, reforça e lança calado. Hoje não ganha nada depois do 1.

Paga com: Aprende poucas magias e não copia de pergaminho (jogo original). Nenhuma armadura (jogo original).

**BG3 / 5ª edição.** Entrou: Magia acelerada (nível 3; lá, por 3 pontos, a magia sai como ação bônus, e sobra a ação para outra); Magia reforçada (nível 3; lá, por 3 pontos, o alvo tem desvantagem na primeira salvaguarda); Magia sutil (nível 10; lá, por 1 ponto, lança mesmo calado; terceira escolha no 10). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Magia no sangue | Lança sem decorar, qualquer magia que saiba, e mais vezes por dia que o mago. | [jogo original](https://regalgoblins.com/2erules/) | lança sem preparar (3.5) | números do jogo original | já existe | sim |
| 3 | Magia acelerada | 1 vez por dia, por 1 rodada, lança uma segunda magia sem esperar; 2 no 12. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Metamagic) | por 3 pontos, a magia sai como ação bônus, e sobra a ação para outra | C1 e C22: 3 pontos, dois poderes | 188, por 1 rodada | não |
| 3 | Magia reforçada | 1 vez por dia, um inimigo tem -5 na salvaguarda contra feitiço por 1 rodada; 2 no 12. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Metamagic) | por 3 pontos, o alvo tem desvantagem na primeira salvaguarda | C1, C13 e C22: 3 pontos, dois poderes | 37, com -5 | não |
| 10 | Magia sutil | Imune a Silêncio. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Metamagic) | por 1 ponto, lança mesmo calado; terceira escolha no 10 | C1; a 1 ponto, nesse nível, dá para toda magia do dia | 101 do 38 | não |

**Em aberto:**
- Magia acelerada: o 188 deixa lançar enquanto couber na rodada, não só mais uma: medir quantas saem.
- Magia reforçada: marcar o inimigo gasta a rodada, a não ser que saia na hora: tempo de lançamento 0.

**Ficou de fora:**
- Magia estendida, distante e gêmea (Baldur's Gate 3, 2): o motor só muda duração, alcance e número de alvos por cópia de cada magia.
- Magia cuidadosa (Baldur's Gate 3, 2): poupar aliado pede uma cópia de cada magia de área.
- Trocar pontos por magia (Baldur's Gate 3, 2): é o poder do mago, a Recuperação arcana.
- Trocar magia aprendida (3.5, 4 e cada nível par): o motor não tira magia escolhida na tela de nível.
- Linhagem (Pathfinder): é o que o Discípulo de Dragão já faz.
- Sábio no 21 (High-Level Campaigns): responde pergunta, não muda luta.

## Guarda Negro (`BLACKGUARD`, paladino): proposta

O paladino do outro lado: veneno, desespero e um servo do abismo.

Paga com: Tem de ser mau (jogo original e 3.5). Não cura pelas mãos nem lança magia de paladino (jogo original).

**BG3 / 5ª edição.** Entrou: Destruição Divina (nível 2; lá, gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2); Aura do ódio (nível 7; lá, no 7, soma o Carisma ao dano corpo a corpo dele e dos mortos-vivos e demônios por perto). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Absorver Vida | Tira 2 pontos por nível de um inimigo e cura o mesmo tanto. 1 vez por dia. | [jogo original](https://www.d20pfsrd.com/classes/alternate-classes/antipaladin/) | toque da corrupção: 1d6 a cada 2 níveis | números do jogo original | já existe | sim |
| 1 | Envenenar Arma | 1 vez por dia, mais 1 a cada 5 níveis. | [jogo original](https://cayzle.com/3Esrd/blackguard.html) | usa veneno sem risco de se envenenar | números do jogo original | já existe | sim |
| 1 | Sem medo nem dreno | Imune a medo e a dreno de nível. | [jogo original](https://cayzle.com/3Esrd/blackguard.html) | fala com o plano negativo e comanda mortos-vivos | números do jogo original | já existe | sim |
| 2 | Destruição Divina | O próximo golpe corpo a corpo que acertar em 1 turno causa 2d8 a mais de dano mágico; 3d8 no 9 e 4d8 no 17. 2 vezes por dia; 3 no 3, 6 no 5, 7 no 7, 9 no 9, 10 no 11, 11 no 13, 12 no 15, 14 no 17 e 15 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divine_Smite) | gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2 | C1. Os espaços de magia do paladino da 5ª edição (2 no nível 2 até 15 no 19) viram usos por dia, e o dado é a média dos círculos que ele tem em cada nível. Entra para a equipe forte não depender da classe guerreiro (P341) | 248 com 12, até acertar | não |
| 3 | Aura de Desespero | Inimigos a até 9 metros perdem acerto, dano e armadura, mais a cada degrau. 1 vez por dia. | [jogo original](https://cayzle.com/3Esrd/blackguard.html) | no 3 de prestígio, inimigos a 10 pés têm -2 nas salvaguardas | números do jogo original | já existe | sim |
| 7 | Aura do ódio | +3 no dano corpo a corpo dele e dos mortos-vivos e demônios aliados a até 3 metros. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Oathbreaker) | no 7, soma o Carisma ao dano corpo a corpo dele e dos mortos-vivos e demônios por perto | C1; o modificador vale 3, como na C6 | 272 com 73 em área, só em aliado morto-vivo ou demônio | não |
| 8 | Bênção sombria | +2 em todas as salvaguardas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/blackguard.html) | no 2 de prestígio soma o Carisma às salvaguardas | C17 (ataque-base 6: o 1º de prestígio é o 7º); o número é o +2 que a 2ª edição dá ao paladino pelo mesmo motivo | 33 a 37 | não |
| 8 | Destruir o Bem | O Destruir o Mal do paladino, virado contra os bons. 1 vez por dia; 2 no 11 e 3 no 16. No 20 vale contra qualquer um. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/blackguard.html) | 1 vez por dia no 2 de prestígio, 2 no 5 e 3 no 10 | C17; o dano é o do Destruir o Mal do jogo; valer contra todos no 20 é a Ponta de Lança do antipaladino (Pathfinder) | cópia de cdiplse com o alinhamento trocado | não |
| 11 | Servo do abismo | 1 vez por dia, chama um demônio menor por 1 turno por nível; ele cresce no 13, no 16 e no 19. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/blackguard.html) | no 5 de prestígio ganha um servo demoníaco, mais forte no 13, 16 e 19 | C17; o servo é uma invocação, não um companheiro fixo | 67 com uma criatura por degrau | não |
| 17 | Aura da depravação | 15% de resistência a dano físico. | [Pathfinder](https://www.d20pfsrd.com/classes/alternate-classes/antipaladin/) | no 17, redução de dano 5, vencida por arma do bem | C1 e C18; o motor não sabe se a arma é do bem | 86 a 89, com +15 | não |

**Em aberto:**
- Servo do abismo: a criatura sai do que o jogo já tem: escolher pela força, com a C10.

**Ficou de fora:**
- Ataque furtivo (3.5, 4, 7 e 10 de prestígio): ele não se esconde e o motor não reconhece flanco.
- Crueldades (Pathfinder): seis efeitos no toque; Envenenar Arma e Absorver Vida já ocupam o papel.

## Guerreiro puro (`FIGHTER`, guerreiro): proposta

O melhor com qualquer arma e o único que serve de tanque, arqueiro ou duelista sem trocar de ficha. Os kits trocam essa liberdade por um poder só.

Paga com: Nenhum poder de fúria, kai ou resistência: o que tem vem de treino, sempre ligado ou uma vez por descanso. Sem magia e sem perícias de ladrão (Player's Handbook).

**BG3 / 5ª edição.** Entrou: Retomar o fôlego (nível 1; lá, recupera 1d10 + o nível; volta em descanso curto). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Grande maestria | Até cinco pontos em qualquer arma, e três em Duas Armas. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01530.htm) | só o guerreiro se especializa em arma | os cinco pontos são do jogo original | tabelas do jogo | sim |
| 1 | Retomar o fôlego | Recupera 1d10 mais 1 por nível de vida, dois terços do total. 3 vezes por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Fighter) | recupera 1d10 + o nível; volta em descanso curto | C1, C9 e C16 | 17 em si, uma forma por nível | não |
| 2 | Coragem | +1 na salvaguarda contra medo; +2 no 6, +3 no 10, +4 no 14 e +5 no 18. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/fighter/) | +1 em Vontade contra medo no 2, e mais 1 a cada 4 níveis | C1 e C2; o motor não separa a salvaguarda por tipo de efeito: imunidade a medo no 18 no lugar da escada | 101 para 24, no 18 | não |
| 5 | Treino com arma | +1 para acertar e no dano; +2 no 9, +3 no 13 e +4 no 17. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/fighter/) | +1 com um grupo de armas no 5; a cada 4 níveis, um grupo novo e +1 nos anteriores | C1; vale para toda arma corpo a corpo e à distância, porque escolher grupo não muda nada para quem usa uma só | 278 e 73 | não |
| 10 | Foco interior | Por 1 rodada por nível, Força, Destreza ou Constituição vai a 18/00 (10 a 14), 19 (15 a 19), 20 (20 a 24), 21 (25 a 29) ou 22 (30); as outras duas caem 2. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01368.htm) | uma das três sobe ao valor da tabela por 1 rodada por nível; as outras duas caem 2 | o teste vira 1 uso por dia que não falha | 44, 15 e 10 com valor fixo, escolhidos por 214 | não |
| 15 | Golpe de morte | O próximo acerto corpo a corpo mata quem falhar na salvaguarda contra morte. Imune quem tem mais nível que ele. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01368.htm) | um ataque na rodada; se acerta, salvaguarda contra morte ou morre; mais dados de vida que o guerreiro, imune | o livro não limita os usos, só cobra a rodada inteira: 1 por dia é escolha nossa, porque aqui os outros ataques da rodada continuam | 248 com 13, até acertar | não |
| 15 | Resistência do veterano | Por 5 rodadas (10 no 20, 15 no 25, 20 no 30), imune a morte instantânea, petrificação, atordoamento, paralisia, cegueira e dreno de nível. Dano comum entra. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01368.htm) | adia o efeito nocivo especial por 5, 10, 15 ou 20 rodadas; não segura dano, encanto nem aprisionar | o teste vira 1 uso por dia que não falha; adiar vira não sofrer, como na Invencibilidade do clérigo | 101 para 13, 55, 134, 45, 175, 74 e 216 | não |
| 19 | Mestre da armadura | 5 pontos a menos de cada golpe viram 15% de resistência a dano físico. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/fighter/) | redução de dano 5 com armadura ou escudo | 5 pontos sobre os 30 de um golpe forte neste nível dão 15%, a mesma régua que o jogo original usou no bárbaro (20% no 19); o livro pede armadura ou escudo; o motor não pergunta o que ele veste, e guerreiro de nível 19 sem nenhum dos dois é raro | 86 a 89 | não |
| 21 | Fura-proteção | Qualquer arma na mão dele fere quem só se fere com +1; +2 no 24, +3 no 27 e +4 no 30. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01365.htm) | fere criaturas que pedem arma +1 no 21, +2 no 24, +3 no 27 e +4 no 30, até de mãos vazias; sem bônus de acerto ou dano | nenhuma: já é 2ª edição | 344 (encanto que a arma conta) | não |
| 21 | Olhar que intimida | Inimigos a até 9 metros com 4 dados de vida ou menos fogem; os outros, salvaguarda contra morte ou -2 para acertar e nas salvaguardas por 10 rodadas. A salvaguarda piora 2 no 24, 4 no 27 e 6 no 30. 3 vezes por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01365.htm) | a 10 jardas; 4+1 dados ou menos recuam pelo resto do dia; os outros salvam contra morte ou levam -2 enquanto estiverem a 60 pés | 'enquanto a 60 pés' vira 10 rodadas, e o livro não limita usos: 3 por dia é escolha nossa | 24, 278 e 325 em área só de inimigos | não |

**Em aberto:**
- Retomar o fôlego: no 20 são 17 pontos por uso: confirmar que não toma o lugar das poções.
- Coragem: a regra escrita na tela tem de ser a que vale: decidir entre a escada (que o motor não faz) e a imunidade no 18.
- Treino com arma: soma com a grande maestria: medir contra o kensai, que ganha +1 a cada 3 níveis e paga com a armadura.
- Golpe de morte: chefes de história imunes, por lista de programa.

**Ficou de fora:**
- Golpe em roda (High-Level Campaigns, 10): o Ataque Rodopiante dos talentos de alto nível do jogo já faz mais.
- Surto de ação e ataque extra (BG3, 2, 5 e 11): o jogo já dá 2 e 2,5 ataques por nível, e o Ataque Furioso entre os talentos de alto nível.
- Perícias que falam com gente: Cativar e desafiar (High-Level Campaigns): sem uso no motor.
- Item e montaria de estimação (High-Level Campaigns, 10): não há montaria nem item que quebre fora do BG1.
- Mestria no crítico (Pathfinder, 20): +1 no multiplicador de crítico não existe no motor.

## Ilusionista (`ILLUSIONIST`, mago): proposta

Mago que não é achado. Perde as magias de matar e ganha sumir, cegar e desfazer a mentira dos outros.

Paga com: Não aprende nem lança Necromancia, Invocação nem Abjuração (jogo original). -15% para aprender de outras escolas (jogo original).

**BG3 / 5ª edição.** Entrou: Ver o invisível (nível 6; lá, no 6, See Invisibility, volta no descanso curto); Eu ilusório (nível 10; lá, no 10, uma cópia ilusória se põe diante do golpe e o faz errar; volta no descanso curto). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Ilusão | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03395.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Raio que cega | Cega um inimigo a até 9 metros por 1 rodada; quem tem mais dados de vida que o nível dele sofre só -1 no ataque. Salvaguarda contra feitiço anula. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/illusion/) | toque à distância a 30 pés; cego por 1 rodada, ou ofuscado se tiver mais dados de vida; 3 + Inteligência por dia | C6 e C15 | 74 por 6 segundos, ou 54 com -1 | não |
| 6 | Ver o invisível | Lança Detectar Invisibilidade como poder nato, 3 vezes por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Illusion_School) | no 6, See Invisibility, volta no descanso curto | C1 e C16 | a magia SPWI203 como poder nato | não |
| 8 | Campo de invisibilidade | Invisibilidade Melhorada em si, por 1 rodada por nível, 1 vez por dia, sem gastar tempo. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/illusion/) | no 8, invisível como na invisibilidade maior, em ação rápida, por rodadas por dia iguais ao nível | C1; as rodadas soltas viram um uso só | os efeitos da SPWI405, com tempo de lançar 0 | não |
| 10 | Eu ilusório | Uma imagem falsa recebe um golpe por ele, 3 vezes por dia, sem gastar tempo. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Illusion_School) | no 10, uma cópia ilusória se põe diante do golpe e o faz errar; volta no descanso curto | C1 e C16; o motor não reage ao golpe: a imagem fica pronta antes | 159, com 1 imagem | não |
| 11 | Dissipar ilusão | Desfaz as ilusões de um alvo a até 27 metros: 50% de chance, 5% a mais ou a menos por nível de diferença. 3 vezes por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03395.htm) | no 11, dispel phantasmal force 3 vezes por dia, 50% e 5% por nível de diferença, 30 jardas | nenhuma | 220 na escola de Ilusão; a conta por nível é a do 58 | não |

**Em aberto:**
- Dissipar ilusão: o 220 não faz a conta por nível: medir com 324 por faixa de nível.

**Ficou de fora:**
- O +2 na salvaguarda contra a escola no nível 8 (Spells & Magic): o jogo já dá +2 desde o 1.
- Ilusões que duram mais (Pathfinder, 1): só as de concentração, que este jogo não tem.
- Ilusão menor como ação bônus (BG3, 2): o jogo não tem a magia.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Inquisidor (`INQUISITOR`, paladino): proposta

O fim da magia dos outros: dissipa, enxerga o que é falso e julga.

Paga com: Não cura pelas mãos (jogo original e 2ª edição). Não lança magia de sacerdote (jogo original e 2ª edição). Não expulsa mortos-vivos (jogo original e 2ª edição).

**BG3 / 5ª edição.** Entrou: Destruição Divina (nível 2; lá, gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Dissipar Magia | Com o dobro do nível dele, velocidade 1. 1 vez por dia, mais 1 a cada 4 níveis. | [jogo original](https://regalgoblins.com/2erules/) | Complete Paladin's Handbook, Inquisitor: dissipa magia má sem componentes, de 1 a 6 vezes por dia, do 3 ao 18 | números do jogo original | já existe | sim |
| 1 | Visão Verdadeira | 1 vez por dia, mais 1 a cada 4 níveis. | [jogo original](https://regalgoblins.com/2erules/) | Complete Paladin's Handbook, Inquisitor: 80% de imunidade a ilusões e mais 1% por nível | números do jogo original | já existe | sim |
| 1 | Vontade de ferro | Imune a encanto e a imobilização. | [jogo original](https://regalgoblins.com/2erules/) | Complete Paladin's Handbook, Inquisitor: 90% de imunidade a controle da mente e a possessão | números do jogo original | já existe | sim |
| 1 | Julgamento | Por 1 turno, à escolha: +1 no dano (mais 1 a cada 3 níveis), +1 para acertar, na armadura ou nas salvaguardas (mais 1 a cada 5). 1 vez por dia, mais 1 a cada 3 níveis, até 7 no 19. | [Pathfinder](https://www.d20pfsrd.com/classes/base-classes/inquisitor/) | 1 a 7 por dia; Destruição +1 e mais 1 a cada 3 níveis; Justiça, Proteção e Pureza +1 e mais 1 a cada 5 | C1 e C8; vale 1 turno, a duração de uma luta | 214 (menu) com 73, 278, 0 e 33 a 37 | não |
| 2 | Destruição Divina | O próximo golpe corpo a corpo que acertar em 1 turno causa 2d8 a mais de dano mágico; 3d8 no 9 e 4d8 no 17. 2 vezes por dia; 3 no 3, 6 no 5, 7 no 7, 9 no 9, 10 no 11, 11 no 13, 12 no 15, 14 no 17 e 15 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divine_Smite) | gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2 | C1. Os espaços de magia do paladino da 5ª edição (2 no nível 2 até 15 no 19) viram usos por dia, e o dado é a média dos círculos que ele tem em cada nível. Entra para a equipe forte não depender da classe guerreiro (P341) | 248 com 12, até acertar | não |
| 8 | Segundo julgamento | Dois julgamentos valem ao mesmo tempo; três no 16. | [Pathfinder](https://www.d20pfsrd.com/classes/base-classes/inquisitor/) | dois de uma vez no 8 e três no 16 | C1 | um 328 por julgamento conta quantos estão ligados | não |
| 15 | Nada o engana | Imune a feitiços de ilusão. | [AD&D 2ª edição](https://regalgoblins.com/2erules/) | Complete Paladin's Handbook, Inquisitor: 80% mais 1% por nível, no máximo 95% | 95% no 15 vira imunidade: o motor não sorteia imunidade a cada feitiço | 204, escola de ilusão | não |
| 20 | Julgamento final | 1 vez por dia, o próximo golpe que ferir mata, salvo com salvaguarda contra morte com -3. | [Pathfinder](https://www.d20pfsrd.com/classes/base-classes/inquisitor/) | no 20, um ataque; se acerta, salvaguarda de Fortitude ou morre | C1 e C2 | 248 com 55 | não |

**Em aberto:**
- Nada o engana: conferir se não barra a Imagem de Espelho que um aliado põe nele.

**Ficou de fora:**
- Maldição da arma (Pathfinder, 5 e 12, 4d6 contra um tipo): com o julgamento no dano, dois bônus no mesmo golpe.
- Firmeza (Pathfinder, 11): o motor não anula efeito parcial de Fortitude.
- Baldur's Gate 3, Juramento de Vingança: o Voto de Inimizade é vantagem contra um inimigo, o mesmo papel do julgamento Justiça.

## Invocador (`INVOKER`, mago): proposta

Mago de dano. É o único que bate mais forte com o elemento, e paga sem Encantamento e sem Conjuração.

Paga com: Não aprende nem lança Encantamento nem Conjuração (jogo original). -15% para aprender de outras escolas (jogo original).

**BG3 / 5ª edição.** Par de lá: [Evocation School](https://bg3.wiki/wiki/Empowered_Evocation). O que dá: 2: os aliados não sofrem dano das invocações dele; 6: truque que fere mesmo quem resiste; 10: soma o modificador de Inteligência ao dano da invocação. A do 10 já está na ficha pela versão do Pathfinder (Magia intensa, desde o 1), e as duas não se somam. A do 2 pede uma cópia de cada magia de área; truque não existe na 2ª edição.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Invocação | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03396.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Magia intensa | +15% no dano de fogo, frio, eletricidade e magia pura que ele causa. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/evocation/) | magia de invocação que tira vida soma metade do nível, uma vez por magia; no BG3 (10) soma o modificador de Inteligência | C14; o motor mede tipo de dano, não escola: pega também a magia de outra escola com o mesmo elemento | 332 por tipo de dano | não |
| 1 | Míssil de força | 1d4 mais metade do nível num inimigo, sem errar. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/evocation/) | 1d4 + metade do nível, acerta sempre, como o míssil mágico; 3 + Inteligência por dia | C6 | 12 (magia) | não |
| 11 | Casca grossa | A salvaguarda contra Invocação sobe de +2 para +3. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03396.htm) | +2 no 8 e +3 no 11, também contra varinhas | o +2 o jogo já dá; entra só o que falta | 346 na escola de Invocação | não |
| 14 | Imune à própria arte | Escolhe uma magia de invocação até o 3º círculo: ela não o afeta mais. Item e sopro que a imitem, sim. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03396.htm) | no 14, imune a uma magia de invocação até o 3º círculo, à escolha | nenhuma | 214 (menu, uma vez só) que aplica 206 | não |

**Ficou de fora:**
- Esculpir magia, que poupa os aliados (BG3, 2): o motor pediria uma cópia de cada magia de área com projétil que só fere inimigo. É o poder que mais muda o jogo deste kit: medir o trabalho antes de prometer.
- Muro de elemento (Pathfinder, 8): o jogo não tem muro que se desenhe.
- Truque que fere mesmo quem resiste (BG3, 6): a 2ª edição não tem truque.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Kensai (`KENSAI`, guerreiro): proposta

O golpe mais certo e mais forte do grupo, sem armadura para errar. Nem a 2ª edição nem o Baldur's Gate 3 têm esse kit nas páginas lidas: as fontes são o Duelista da 3.5 e o Kensai do Pathfinder.

Paga com: Sem armadura, escudo, elmo de guerra, manoplas nem braçais (jogo original e Pathfinder). Sem arma de projétil (jogo original). Não pode ser caótico (jogo original).

**BG3 / 5ª edição.** Par de lá: [nenhuma: nem no guerreiro (Arcane Archer, Battle Master, Champion, Eldritch Knight) nem no monge (Drunken Master, Four Elements, Open Hand, Shadow)](https://bg3.wiki/wiki/Monk). O que dá: nenhuma das oito luta com a espada e sem armadura como ele. Não entra: não há o que converter. As fontes são o Duelista da 3.5 e o Pathfinder.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Um com a lâmina | +1 para acertar e no dano a cada 3 níveis; arma 1 ponto mais rápida a cada 4. | [jogo original](https://www.d20pfsrd.com/classes/base-classes/magus/archetypes/paizo-magus-archetypes/kensai/) | foco na arma escolhida, de graça; conta como guerreiro para talentos | números do jogo original | já existe | sim |
| 1 | Defesa sagaz | Classe de armadura 2 pontos melhor, sem armadura. | [jogo original](https://www.d20pfsrd.com/classes/base-classes/magus/archetypes/paizo-magus-archetypes/kensai/) | sem armadura, soma a Inteligência à classe de armadura, até o nível | o jogo original fixou em 2, porque o motor não soma Inteligência | já existe | sim |
| 1 | Kai | Por 10 segundos, todo acerto causa o dano máximo. 1 vez por dia e mais 1 a cada 4 níveis. | [jogo original](https://www.d20pfsrd.com/classes/base-classes/magus/archetypes/paizo-magus-archetypes/kensai/) | golpe perfeito no 4: gasta 1 ponto da reserva e os dados da arma dão o máximo | números do jogo original | já existe | sim |
| 13 | Guarda elaborada | Enquanto ligada, -4 para acertar e classe de armadura 7 pontos melhor; 8 no 14, 9 no 15 e 10 no 16. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/duelist.html) | no 7 de prestígio, lutando na defensiva, +1 na classe de armadura por nível de duelista | C17 e C8; o -4 é a penalidade de lutar na defensiva da mesma regra | 0 e 278, ligada e desligada por uma inata | não |
| 15 | Desviar flechas | Classe de armadura 4 pontos melhor contra projéteis. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/duelist.html) | no 9 de prestígio ganha Desviar Flechas: apara 1 por rodada | C17; aparar 1 por rodada vira ser 20% mais difícil de acertar, que tira 1 flecha em 5 | 0 só contra projéteis | não |
| 19 | Mestre do iaijutsu | A arma ataca sempre primeiro: velocidade 0. | [Pathfinder](https://www.d20pfsrd.com/classes/base-classes/magus/archetypes/paizo-magus-archetypes/kensai/) | no 19 a iniciativa conta como 20 natural | C1 | 190, com -10 | não |
| 20 | Mestria da arma | Acerto crítico com 19 ou 20 no dado. | [Pathfinder](https://www.d20pfsrd.com/classes/base-classes/magus/archetypes/paizo-magus-archetypes/kensai/) | no 20 todo crítico confirma e multiplica 1 a mais | sem confirmação nem multiplicador no motor, o ganho vira 1 ponto a mais na faixa do crítico | 301, com +1 | não |

**Em aberto:**
- Guarda elaborada: 10 pontos podem deixá-lo intocável no 16: o juiz compara com o guerreiro de placas do mesmo momento.

**Ficou de fora:**
- Golpe preciso, +1d6 a +4d6 (3.5, 5 em diante): ele já soma +1 a cada 3 níveis; com os dois ninguém mais bateria perto.
- Ataque de oportunidade a mais (Pathfinder, 7 e 11): não existe no motor.
- Inteligência no dano contra desprevenido (Pathfinder, 13): o motor não soma Inteligência nem sabe quem está desprevenido.

## Ladrão puro (`THIEF`, ladrão): proposta

O que faz de tudo: mais pontos de perícia que qualquer kit de ladrão, golpe pelas costas inteiro e, no fim da saga, os truques do High-Level Campaigns, que é onde a 2ª edição resolve o ladrão de nível alto.

Paga com: Armadura de couro ou mais leve para usar as perícias; armas da lista do ladrão (Player's Handbook e jogo original). O golpe pelas costas pede estar escondido ou atrás do alvo, e não vale contra quem é imune. Bate como ladrão: THAC0 sobe 1 a cada 2 níveis.

**BG3 / 5ª edição.** Entrou: Ataque furtivo (nível 1; lá, uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto); Esquiva instintiva (nível 5; lá, no 5, uma vez por rodada, o ataque que o acerta causa metade do dano). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Perícias de ladrão | 40 pontos no nível 1 e 25 por nível, livres entre as sete perícias. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01500.htm) | 60 pontos no nível 1 e 30 por nível | os números menores são os do jogo original, que dá os pontos fixos de raça e Destreza por fora | tabela THIEFSKL do jogo | sim |
| 1 | Golpe pelas costas | Dano da arma x2 (1 a 4), x3 (5 a 8), x4 (9 a 12) e x5 (13 em diante). | [AD&D 2ª edição](https://regalgoblins.com/2erules/PHB/DD01506.htm) | x2, x3, x4 e x5 nos mesmos níveis | nenhuma: já é a regra da 2ª edição | tabela BACKSTAB do jogo | sim |
| 1 | Ataque furtivo | Uma vez por rodada, o golpe corpo a corpo que acerta causa 1d6 de dano a mais; mais 1d6 a cada 2 níveis, até 10d6 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Sneak_Attack_(Melee)) | uma vez por rodada, 1d6 a mais, e mais 1d6 a cada 2 níveis, em alvo com desvantagem de posição ou com aliado perto | dados iguais aos do livro, até o 20º nível dele (10d6); o motor não reconhece flanco nem aliado perto: vale sempre, só corpo a corpo, uma vez por rodada em cada alvo. Medido na equipe de seis (equipe_de_seis.py) | 248 com 12, travado por estado de 1 rodada no alvo | não |
| 4 | Golpe que debilita | O golpe pelas costas que fere também atrapalha por 1 rodada, à escolha: classe de armadura 2 pontos pior, -2 para acertar ou metade do movimento. 3 pontos no 10 e 4 no 16. Um efeito por vez. | [Pathfinder](https://www.d20pfsrd.com/classes/unchained-classes/rogue-unchained/) | ataque furtivo debilita por 1 rodada; -2, e mais 2 contra o ladrão, que sobe no 10 e no 16 | C1; a parte que só vale contra o próprio ladrão vale para a equipe, com 1 ponto a mais no 10 e no 16 em vez de 2 | 340 (efeito do golpe pelas costas), com a escolha por 214 | não |
| 5 | Esquiva instintiva | 15% de resistência a dano físico. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Uncanny_Dodge) | no 5, uma vez por rodada, o ataque que o acerta causa metade do dano | C1 e C21: meio golpe por rodada, contra os três golpes que um inimigo forte dá, é um sexto do dano: 15% de resistência | 86 a 89 | não |
| 7 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. Vale sozinha. | [jogo original](https://regalgoblins.com/2erules/HLC/DD01387.htm) | evasão no 16 na 2ª edição; no 2 na 3.5 e no 7 no Baldur's Gate 3 | o nível é o do Icewind Dale 1 | já existe: estado EVASION, consultado por 151 feitiços | sim |
| 8 | Esquiva sobrenatural | Ninguém lhe dá golpe pelas costas. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Rogue) | no 4 não perde a Destreza quando surpreso; no 8 não pode mais ser flanqueado por ladrão menos de 4 níveis acima | C1; neste motor só existe a parte do 8, e sem comparar níveis | 292 | não |
| 11 | Foco interior | Por 1 rodada por nível, Destreza, Inteligência ou Constituição vai a 18 (11 a 15), 19 (16 a 20), 20 (21 a 25) ou 21 (26 a 30); as outras duas caem 2. 1 vez por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01387.htm) | uma das três sobe ao valor da tabela por 1 rodada por nível e as outras duas caem 2 | o teste vira 1 uso por dia que não falha | 15, 19 e 10 com valor fixo, escolhidos por 214 | não |
| 16 | Indetectável | Magia de detectar invisível, de adivinhação e o Detectar o Engano não o revelam. Visão Verdadeira sim. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01387.htm) | protege de adivinhação como o feitiço de 3º círculo, com um teste; vale contra detectar invisibilidade | o teste some, porque o feitiço de mesmo nome no jogo não falha | 69, sempre ligado | não |
| 16 | Golpe improvisado | O próximo acerto corpo a corpo, à escolha: cegar 2 rodadas (salvaguarda contra sopro), desarmar (petrificação), segurar 1 rodada (paralisia), atordoar 2d4 rodadas (sopro) ou matar (morte; imune quem tem mais nível que ele). 1 vez por dia no 16, 2 no 21 e 3 no 26. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01387.htm) | 1 por dia, e pode ser aprendido várias vezes, uma por uso; cinco efeitos com essas salvaguardas | o livro cobra pontos por uso extra e não fixa quantos: a escada de 5 em 5 níveis é escolha nossa, a mesma do Sentir Perigo do livro; cegar dura 2 rodadas, a média de quem precisa tirar 9 ou menos num dado de 20 a cada rodada | 248 (efeito no golpe) até acertar, escolhido por 214 | não |
| 20 | Golpe de mestre | O golpe pelas costas que fere pode, à escolha, adormecer 1 minuto, paralisar 2d6 rodadas ou matar; salvaguarda contra morte com -3. Uma vez por alvo a cada dia. | [Pathfinder](https://www.d20pfsrd.com/classes/unchained-classes/rogue-unchained/) | todo furtivo pode adormecer, paralisar 2d6 rodadas ou matar; salvaguarda; depois o alvo fica imune por 24 horas | C1 e C2 (nível 20: -3) | 340 com 206 no alvo por 24 horas | não |
| 21 | Voo nas sombras | Escondido, salta para outro ponto à vista. 1 vez por hora de jogo. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01387.htm) | uma vez por hora move-se até 360 jardas, como Porta Dimensional, se o destino for tão escuro quanto a partida | a sombra do destino vira estar escondido, porque o motor não mede luz por ponto; 1 hora do jogo são 300 segundos | 124, com 318 que exige estar escondido | não |

**Em aberto:**
- Golpe que debilita: ver se a 340 vale também para o golpe à distância dos kits.
- Evasão: achar no motor quem anula o dano da metade; se não houver, vira bônus na salvaguarda, e o texto diz.
- Golpe improvisado: o golpe que mata não pode valer contra chefe de história: a lista de imunes tem de sair de programa.
- Golpe de mestre: mesmos imunes do Golpe improvisado.
- Voo nas sombras: a Porta Dimensional pula portas da história: vale a mesma trava decidida para a Transposição do conjurador.

**Ficou de fora:**
- Classificar armadilhas, Queda, Pé de pluma e Adaptação (High-Level Campaigns, 11): dois testes para desarmar, cair de muro, andar sobre neve e lutar em chão ruim não existem no motor.
- Sentir perigo (High-Level Campaigns, 16): o jogo mostra emboscada quando ela aparece; não há intenção hostil para ler.
- Viagem nas sombras (High-Level Campaigns, 16): velocidade que muda com a luz de cada ponto; o motor não sabe a luz do ponto. O Voo nas sombras cobre a ideia.
- Acuidade: Destreza no lugar da Força para acertar (Pathfinder, 1 e 3): o motor não troca o atributo; seria um bônus fixo, igual ao que a perícia de arma já dá.
- Correr, sair da luta e esconder-se como ação bônus (BG3, 2) e metade do dano de um golpe por rodada (BG3, 5): sem ação bônus nem reação no motor.
- Perícia acima de 95% (High-Level Campaigns, 11): o jogo original já deixa passar de 100.

## Louco Furioso (`BERSERKER`, guerreiro): proposta

A fúria que protege a mente: entra na luta contra magos quando os outros são dominados, e paga ao sair. É guerreiro inteiro, com grande maestria, menos à distância.

Paga com: Ao sair da fúria, -2 para acertar, no dano e na classe de armadura, e perde os 5 pontos de vida (jogo original; o livro também cansa). Não se especializa em arma à distância (o livro nem deixa usá-la em fúria). Não pode ser ordeiro (jogo original).

**BG3 / 5ª edição.** Entrou: Frenesi (nível 6; lá, gasta uma fúria: +2 no dano (+3 no 9) e um ataque como ação bônus, por 10 turnos); Presença que intimida (nível 10; lá, ação: amedronta um inimigo, e pode manter o medo). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Enfurecer | Por 1 turno, +1 para acertar, +3 no dano, 5 pontos de vida até o fim da fúria, e imune a encantamento, confusão, imobilizar, imbecilidade, medo, labirinto, aprisionamento, atordoar, dreno de nível e sono. 1 vez por dia e mais 1 a cada 4 níveis. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CFH/DD05140.htm) | +1 para acertar, +3 no dano, 5 pontos de vida; imune a encanto, sono, medo, comando e mais uma dúzia de feitiços | nenhuma nos números: são os do livro. O jogo original dava +2, +2, armadura e 15 pontos de vida, que no nível 1 dobravam a vida dele (P341). As imunidades ficam as do jogo | já existe | parcial |
| 6 | Frenesi | Em fúria, 1 meio ataque a mais por rodada; +1 no dano no 9. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Frenzy) | gasta uma fúria: +2 no dano (+3 no 9) e um ataque como ação bônus, por 10 turnos | C1, do 3 para o 6; um ataque inteiro a mais dobraria o dano do nível, por isso meio | 1 (ataques por rodada) e 73 dentro da fúria | não |
| 10 | Presença que intimida | Na fúria, o inimigo mais próximo foge por 2 rodadas; salvaguarda contra feitiço. 1 vez por fúria. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Berserker) | ação: amedronta um inimigo, e pode manter o medo | C1 e C2 | 24 num alvo, dado ao entrar na fúria | não |
| 12 | Frenesi sem morte | Em fúria, a primeira pancada que o mataria não o derruba por 1 rodada: fica com 1 ponto de vida. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/barbarian/rage-powers) | em fúria, ignora por 1 rodada as consequências de ter 0 de vida ou menos | C1 | 208 por 1 rodada, posto por 232, uma vez por fúria | não |
| 17 | Fôlego de ferro | Ao sair da fúria, não cansa mais. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/barbarian.html) | no 17 o bárbaro não fica fatigado depois da fúria | C1 | magia de fúria própria, do 17 em diante, sem a parte do cansaço | não |
| 20 | Fúria poderosa | A fúria passa a dar +3 para acertar e +6 no dano, já com o Frenesi. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/barbarian.html) | +8 de Força no 20, o dobro do nível 1 | C1; o livro dobra a Força: aqui soma 2 para acertar e 2 no dano | magia de fúria própria | não |

**Em aberto:**
- Frenesi: o motor limita a 5 ataques: medir com duas armas e Velocidade.
- Fúria poderosa: medir contra o kensai no 20 e no 30.

**Ficou de fora:**
- Luta até todos caírem e teste para não ferir aliado (Complete Fighter's Handbook): tira o personagem da mão de quem joga; o jogo original já deixou de fora.
- Virar o animal (Pathfinder, Beastkin): é outro kit, e a metamorfose fica com o druida.
- Fúria do bárbaro com +6 de Força: aí os dois kits virariam um.

## Mago (`MAGE`, mago): proposta

O único que não abre mão de escola nenhuma. Tem uma magia a menos por círculo que o especialista, e recupera parte dela.

Paga com: Nenhuma armadura (jogo original). Uma magia a menos por círculo que os especialistas.

**BG3 / 5ª edição.** Entrou: Recuperação arcana (nível 1; lá, repõe magia fora de combate; o maior círculo é 1 no 1, 2 no 3, 3 no 5, 4 no 7 e 5 no 9). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Todas as escolas | Aprende e lança magia das oito escolas. | [jogo original](https://regalgoblins.com/2erules/) | o mago escolhe de qualquer escola | números do jogo original | já existe | sim |
| 1 | Recuperação arcana | 1 vez por dia, devolve uma magia já lançada do 1º círculo; do 2º no 3, do 3º no 5, do 4º no 7 e do 5º no 9. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Arcane_Recovery) | repõe magia fora de combate; o maior círculo é 1 no 1, 2 no 3, 3 no 5, 4 no 7 e 5 no 9 | C1; as cargas do dia vão todas numa magia só | 261, círculo de mago | não |
| 12 | Foco mental | 1 vez por dia, Inteligência, Sabedoria ou Destreza vai a 18 (12 a 16), 19 (17 a 20), 20 (21 a 25), 21 (26 a 29) ou 22 (30), por 1 rodada por nível; as outras duas caem 2. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Skills_For_High-Level_Wizards_(HLC)) | no 12, com teste, sobe um dos três a esses valores e baixa os outros 2 | o teste vira 1 uso por dia que não falha, como na ficha do Clérigo puro | 19, 49 e 15 com valor fixo, escolhidos por 214 | não |
| 12 | Escultor de magia | Escolhe uma magia do 1º círculo: ela causa 2 dados a mais, ou dura o dobro. Outra do 2º no 15, do 3º no 18, do 4º no 21, do 5º no 24, do 6º no 27 e do 7º no 30. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Skills_For_High-Level_Wizards_(HLC)) | no 12, por magia: 2 dados a mais, duração dobrada, alcance dobrado ou metade do tempo; um círculo a mais a cada 3 níveis | o foco de 500 peças por círculo e o teste saem: a escolha é uma só por degrau | 214 (magia do círculo) e 328 com o nome dela na ficha; a biblioteca aumenta os efeitos quando ele a lança | não |

**Em aberto:**
- Recuperação arcana: conferir se o 261 devolve a de maior círculo ou uma qualquer.
- Escultor de magia: a lista de cada degrau tem de ser curta e fechada: cada opção é uma cópia de magia.

**Ficou de fora:**
- Poderes avulsos do Skills & Powers (magia mais rápida, d6 de vida, perceber magia): custam pontos, e quem abre as oito escolas já gastou os 40 que tem.
- Talento a mais no 5, 10, 15 e 20 (3.5): é metamagia, que lá custa um círculo maior; o Escultor já dá o mesmo sem essa conta.
- Objeto de estimação (High-Level Campaigns, 12): protege varinha e anel de quebrar, e no jogo eles não quebram.
- Familiar (3.5, 1): Achar Familiar já é magia do jogo.

## Mago selvagem (`WILDMAGE`, mago): proposta

A sorte é a escola dele: aposta, puxa a sorte do outro, e às vezes explode.

Paga com: 5% das magias saem com surto (jogo original). O nível de cada magia varia até 5 para cima ou para baixo (Tome of Magic).

**BG3 / 5ª edição.** Entrou: Marés do caos (nível 1; lá, vantagem na próxima jogada; a magia seguinte tem 50% de surto em vez de 5%, e volta no descanso curto); Dobrar a sorte (nível 6; lá, por 2 pontos, 1d4 a favor ou contra a jogada de alguém); Caos controlado (nível 11; lá, quando um inimigo lança magia, provoca nele um surto). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Magia a mais | Uma magia a mais em cada círculo. | [jogo original](https://regalgoblins.com/2erules/) | uma magia a mais por círculo, que tem de ser selvagem | números do jogo original | já existe | sim |
| 1 | Dweomer Descuidado de Nahal | Lança uma magia que sabe e não decorou, com surto. | [jogo original](https://regalgoblins.com/2erules/) | magia selvagem do 1º círculo | números do jogo original | já existe | sim |
| 1 | Marés do caos | 3 vezes por dia, por 1 rodada, +5 para acertar e nas salvaguardas; a magia lançada nessa rodada tem 50% de surto. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Tides_of_Chaos) | vantagem na próxima jogada; a magia seguinte tem 50% de surto em vez de 5%, e volta no descanso curto | C1, C13 e C16; os 5% de base são os mesmos do jogo | 278, 33 a 37 e 281 com +45, por 1 rodada | não |
| 3 | Escudo do Caos | De graça no livro; o Melhorado no 14. Empurra o surto para o lado bom. | [jogo original](https://regalgoblins.com/2erules/) | o jogo o criou para este kit | números do jogo original | já existe | sim |
| 6 | Dobrar a sorte | 3 vezes por dia, um inimigo tem -2 para acertar e nas salvaguardas por 1 rodada, ou um aliado tem +2; 6 vezes no 12. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Bend_Luck) | por 2 pontos, 1d4 a favor ou contra a jogada de alguém | C1 e C22: 2 pontos, um poder; 1d4 é 2,5 e fica em 2 | 278 e 33 a 37, com -2 ou +2 conforme o lado do alvo | não |
| 11 | Caos controlado | 3 vezes por dia, a próxima magia de um inimigo sai com surto. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Controlled_Chaos) | quando um inimigo lança magia, provoca nele um surto | C1; uma por rodada, sem limite, viraria todo mago inimigo inútil: ficam 3 por dia, como as Marés | 281 no inimigo | não |

**Em aberto:**
- Marés do caos: conferir a unidade do 281.
- Caos controlado: o motor pode só rolar surto para mago selvagem: ler no executável antes de prometer.

**Ficou de fora:**
- Mandar na varinha das maravilhas (Tome of Magic, 1): metade das vezes escolhe o efeito; é um objeto só, e o motor não pergunta a classe.
- Aprender magia selvagem mais fácil e as outras com -5% (o mesmo livro): o jogo tem três magias selvagens, e ganha duas de graça.
- Pathfinder: não achado o texto de um mago selvagem oficial.

## Matador de magos (`WIZARD_SLAYER`, guerreiro): proposta

Contra quem lança feitiço, ninguém é pior de enfrentar; contra o resto, é um guerreiro sem anéis nem mantos. Nenhuma edição lida tem a classe pronta: as peças são poderes de fúria do Pathfinder e o talento Mage Slayer do Baldur's Gate 3.

Paga com: Nenhum objeto mágico além de arma e armadura (jogo original). Fora da luta contra conjuradores não tem poder nenhum a mais.

**BG3 / 5ª edição.** Par de lá: [o talento Mage Slayer, de qualquer classe](https://bg3.wiki/wiki/Mage_Slayer). O que dá: vantagem na salvaguarda contra magia lançada ao lado dele; um ataque de reação em quem lança ao lado; quem ele fere tem desvantagem para manter a concentração. A terceira parte já é o Golpe que cala do jogo original, mais forte (25% de falha por acerto), e a primeira é a Superstição do Pathfinder, que vale a qualquer distância. Reação não existe no motor.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Golpe que cala | Cada acerto num conjurador soma 25% de falha nos feitiços dele. | [jogo original](https://bg3.wiki/wiki/Mage_Slayer) | quem ele acerta tem desvantagem para manter a concentração | números do jogo original | já existe | sim |
| 1 | Couro contra magia | 1% de resistência à magia por nível até o 19; depois, +5% e +1% alternados. | [jogo original](https://www.d20pfsrd.com/classes/core-classes/barbarian/rage-powers/paizo-rage-powers/superstition-ex) | bônus nas salvaguardas contra magia, que cresce a cada 4 níveis | números do jogo original | já existe | sim |
| 2 | Superstição | +1 na salvaguarda contra feitiço; +2 no 10, +3 no 18 e +4 no 26. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/barbarian/rage-powers/paizo-rage-powers/superstition-ex) | +2 contra magia no 2 e mais 1 a cada 4 níveis; recusa magia de aliado | C1; metade, porque no Pathfinder a dificuldade também sobe com o nível de quem lança | 37 | não |
| 2 | Caçador de bruxos | +1 no dano contra quem lança feitiço; +1 a cada 4 níveis, até +5 no 18. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/barbarian/rage-powers/paizo-rage-powers/witch-hunter-ex/) | em fúria, +1 no dano contra quem tem magia, e mais 1 a cada 4 níveis | C1; fora da fúria, que ele não tem | 179 para mago, feiticeiro, clérigo, druida, bardo e xamã | não |
| 6 | Quebra-feitiço | O próximo acerto dissipa a magia do alvo, com a força do nível dele. 1 vez por dia; 2 no 12 e 3 no 18. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/barbarian/rage-powers/paizo-rage-powers/spell-sunder-su/) | 1 vez por fúria, um golpe contra a magia: por pouco suprime 1 ou 2 rodadas, por 10 ou mais dissipa | C1; a disputa vira a do Dissipar Magia (nível contra nível); 1, 2 e 3 por dia é escolha nossa, a escada das fúrias que cabem num dia | 248 com 58 até acertar | não |

**Em aberto:**
- Superstição: o livro cobra recusar magia de aliado; aqui o preço já é não usar anel, manto nem amuleto.
- Caçador de bruxos: criatura com magia inata e classe de monstro fica de fora: medir quantas são.

**Ficou de fora:**
- Atacar de reação quem lança feitiço ao lado (BG3, Mage Slayer): sem reação no motor.
- Golpe de morte (High-Level Campaigns, 15): é de qualquer guerreiro no livro; fica com o guerreiro puro.
- Do 19 em diante ele só tem a resistência, que segue subindo: nenhuma fonte lida dá poder de matador de magos nesses níveis, e não se inventa.

## Mestre das feras (`BEASTMASTER`, patrulheiro): proposta

Patrulheiro que luta em dupla com um animal que cresce com ele. Sozinho tem de ficar atrás do patrulheiro comum em dano; com o animal ao lado, tem de empatar com ele nos níveis 10, 20 e 30.

Paga com: Nenhuma armadura acima de couro batido (jogo original; o livro diz que ele começa só com couro). Armas: as que ele mesmo faz, machado, clava, adaga, dardo, azagaia, bordão, funda e lança (Complete Ranger's Handbook), mais os arcos que o jogo já libera. Espada, alabarda, martelo e maça-estrela seguem proibidas. A proibição de todo metal, que o jogo tem, não é do livro e sai.

**BG3 / 5ª edição.** Entrou: Marca do Caçador (nível 1; lá, 1d6 a mais em cada golpe de arma na criatura marcada, passando a marca à próxima quando ela cai. No SRD 5.2 (https://www.dndbeyond.com/sources/dnd/free-rules/character-classes) o patrulheiro a lança desde o nível 1, sem gastar espaço, 2, 3, 4, 5 e 6 vezes por dia nos níveis 1, 5, 9, 13 e 17); Laço de combate (nível 5; lá, no 5, o companheiro soma o bônus de proficiência à CA e ao dano); Fúria bestial (nível 11; lá, no 11, um ataque a mais para os companheiros). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Companheiro animal | Escolhe um animal que o acompanha: urso, javali, corvo atroz, lobo ou aranha-lobo. Se cair, volta depois do descanso. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CRH/DD05709.htm) | animais comuns ou gigantes como companheiros em qualquer nível, em número pelo Carisma; o que morre se repõe | um só, para não encher a tela; a lista dos cinco é a do Baldur's Gate 3, que o dá no 3 | 214 (menu de escolha) e 67 (criatura chamada), uma ficha por animal e faixa de nível | não |
| 1 | Laço que fortalece | O animal ganha +1 ponto de vida a cada nível do mestre. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CRH/DD05709.htm) | a cada nível do mestre, todos os companheiros ganham 1 ponto de vida | nenhuma | 18 no animal, pelo nível de quem chama | não |
| 1 | Passo de bicho | +15% para se esconder e para andar em silêncio. | [jogo original](https://regalgoblins.com/2erules/CRH/DD05709.htm) | +5% para se esconder na natureza | fica o do jogo original, maior que o do livro | 59 e 275 | sim |
| 1 | Amizade com animais | Acalma e atrai animais comuns ou gigantes. | [jogo original](https://regalgoblins.com/2erules/CRH/DD05709.htm) | telepatia a 30 pés: o animal se acalma e não ataca; pode virar companheiro | fica o Enfeitiçar Animal que o jogo dá a cada 2 níveis | 5 (SPCL311) | sim |
| 1 | Longe da mata | Em cidade, dentro de casa e em masmorra, a chance de Esconder-se nas Sombras e de Mover-se em Silêncio cai à metade, contando o bônus do kit. O bônus de item não cai. | [AD&D 2ª edição](https://regalgoblins.com/2erules/PHB/DD01466.htm) | a chance de se esconder e de andar em silêncio vale inteira na natureza e metade fora dela | natureza é a área que o jogo marca como ar livre sem ser cidade; interior sem marca conta como cidade | 272 com a marca da área (atributo 262); 275 e 59 em 50% | não |
| 1 | Terreno predileto | Escolhe um terreno: cidade, subterrâneo ou mata e campo. Nele a chance vale inteira e mais 10 pontos, e ele age 1 ponto mais rápido com a arma. Escolhe outro no 8 e fica com os três no 13; no 18, 20 pontos e 2 de rapidez. Conversão nossa: no livro o primeiro vem no 3 e não apaga a metade. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/ranger/) | 1º terreno no 3, outro no 8 e a cada 5 níveis; +2 em Furtividade e iniciativa no terreno, e mais +2 num deles a cada passo | +2 em d20 na Furtividade = 10 pontos em 100; +2 de iniciativa em d20 = 1 no d10 (C4); o primeiro vem no 1 porque a penalidade também vem; os aumentos do livro (7 passos no 18) viram 6, dois em cada um dos três terrenos | menu que põe um estado; a aura de Longe da mata o lê; 275, 59 e 190 | não |
| 1 | Marca do Caçador | Todo golpe e todo tiro dele causam 1d6 a mais por 1 hora (1 turno no nível 1). 2 vezes por dia; 3 no 5, 4 no 9, 5 no 13 e 6 no 17. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Hunter%27s_Mark) | 1d6 a mais em cada golpe de arma na criatura marcada, passando a marca à próxima quando ela cai. No SRD 5.2 (https://www.dndbeyond.com/sources/dnd/free-rules/character-classes) o patrulheiro a lança desde o nível 1, sem gastar espaço, 2, 3, 4, 5 e 6 vezes por dia nos níveis 1, 5, 9, 13 e 17 | C1. A marca que passa de alvo em alvo vira dano em todo alvo; sem a concentração, que o motor não tem, dura 1 hora do jogo. No nível 1 dura 1 turno: conversão nossa, para a equipe do começo não depender do patrulheiro (P341) | 248 e 249 com 12 | não |
| 5 | Laço de combate | O animal ganha -3 na CA e +3 de dano; do 9 em diante, -4 e +4. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Beast_Master) | no 5, o companheiro soma o bônus de proficiência à CA e ao dano | C1 e C8; o bônus é 3 do 5 ao 8 e 4 do 9 ao 12, e para aí porque o jogo de origem acaba no 12 | 0 e 73 no animal | não |
| 6 | Animal que cresce | O animal ganha 2 dados de vida, -2 na CA, +1 de Força e +1 de Destreza no 6 e outra vez a cada 6 níveis, até o 36. | [D&D 3.5 (SRD)](https://srd.dndtools.org/srd/classes/baseCore/druid.html) | companheiro animal: +2 dados, +2 de armadura natural e +1 em Força e Destreza a cada 3 níveis de druida, a partir do 3; o patrulheiro conta metade do nível dele | C1, C8 e C10; metade do nível faz o degrau cair a cada 6 | uma ficha por animal e faixa de nível | não |
| 8 | Invocação de animais | Lança Invocação de Animal 1 no 8, 2 no 10 e 3 no 12. | [jogo original](https://regalgoblins.com/2erules/CRH/DD05709.htm) | no 9, horda de até 100 dados de vida por nível, reunida em uma semana | fica o do jogo original: a horda é exército de campanha e não cabe numa luta de seis | 67 (SPRA304 a SPRA306) | sim |
| 11 | Fúria bestial | O animal ganha 1 ataque a mais por rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Beast_Master) | no 11, um ataque a mais para os companheiros | C1 | 1 no animal | não |

## Metamorfo (`SHAPESHIFTER`, druida): proposta

Druida que luta transformado. Na forma tem de chegar perto do guerreiro em dano e aguentar a linha de frente nos níveis 1, 10, 20 e 30; fora dela é um druida completo, sem armadura.

Paga com: Nenhuma armadura (jogo original). Só o lobisomem e o lobisomem maior: nenhuma outra forma (jogo original). Por isso as formas elementais do Baldur's Gate 3 ficam de fora. Transformado, não lança magia nem usa item. Mudar de forma não cura: só ao voltar ao corpo humano recupera 1d4 (Complete Druid's Handbook).

**BG3 / 5ª edição.** Entrou: Transformação de combate (nível 2; lá, no 2, assume a forma com a ação bônus); Vida da fera (nível 2; lá, a forma tem vida própria, que sobe a cada 2 níveis: o lobo vai de 18 no 2 a 97 no 12); Cura lunar (nível 2; lá, no 2, gasta espaços de magia para recuperar 1d8 por círculo, na forma); Garras que crescem (nível 4; lá, no 4, o lobo dá 1d6 a mais; o dado sobe um tamanho no 8 e outro no 12); Golpe primitivo (nível 6; lá, no 6, os ataques na forma vencem resistência e imunidade a dano não mágico). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Lobisomem | Vira lobisomem 1 vez por dia, mais 1 a cada 2 níveis, até 6 no 11: CA 1, Força 19, 2 ataques de 1d6, 20% de resistência à magia. | [jogo original](https://regalgoblins.com/2erules/CDH/DD05056.htm) | formas desde o 1 em vez do 7, e o dobro de vezes por dia; até o 7, só criatura com metade dos dados de vida do druida | fica o do jogo original: uma forma só, mais forte que as do livro no começo | 111 e 146 (SPCL643) | sim |
| 2 | Transformação de combate | Transformar-se não gasta a rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Moon) | no 2, assume a forma com a ação bônus | C1; ação bônus vira tempo de lançamento 0 | tempo de lançamento 0 em SPCL643 e SPCL644 | sim |
| 2 | Vida da fera | Transformado, ganha 5 pontos de vida por nível, de 10 no 2 até 60 no 12. Somem ao voltar. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Wild_Shape) | a forma tem vida própria, que sobe a cada 2 níveis: o lobo vai de 18 no 2 a 97 no 12 | C1 e C9: 18 vira 12 e 97 vira 65; arredondado para 5 por nível e parado no 12, onde o jogo de origem acaba | 18 com a duração da forma, um degrau por nível | não |
| 2 | Cura lunar | Transformado, gasta uma magia decorada do círculo que escolher e recupera 1d8 por círculo dela. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Moon) | no 2, gasta espaços de magia para recuperar 1d8 por círculo, na forma | C1; nenhuma no dado | 214 (escolha do círculo) e 17; tirar a magia decorada ainda está a provar no motor | não |
| 4 | Garras que crescem | Os golpes da forma dão 1d6 a mais; 1d8 no 8 e 1d10 no 12. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Wild_Shape) | no 4, o lobo dá 1d6 a mais; o dado sobe um tamanho no 8 e outro no 12 | C1; nenhuma no dado | uma arma de forma por degrau (hoje CDBRBRP e CDBRBRP2) | não |
| 6 | Golpe primitivo | Os golpes da forma ferem como arma +2; +3 no 9 e +4 no 11. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Moon) | no 6, os ataques na forma vencem resistência e imunidade a dano não mágico | na 2ª edição a imunidade é por encanto: o +2 já vem do jogo desde o 1; +3 e +4 nos níveis em que o druida sem kit os recebe pelo Urso Polar (9) e pelo Elemental do Fogo (11) | encanto da arma da forma | parcial |
| 7 | Garras sem mudar o corpo | Em corpo humano, 2 ataques de 1d3 mais a Força. 1 vez por dia, até recolher as garras. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CDH/DD05056.htm) | no 7, transforma só parte do corpo: garras de urso, 2 ataques de 1d3 mais a Força; presas com veneno; asas | só as garras; voo e veneno ficam de fora, um por não existir no motor e o outro por não ser de lobo; no livro cada uso gasta uma transformação, e o motor não desconta de outro poder: fica 1 vez por dia | 111 (arma nas mãos) | não |
| 13 | Lobisomem maior | Vira lobisomem maior 1 vez por dia, mais 1 a cada 2 níveis, até 7 no 25: CA -6, Força 21, 3 ataques de 1d8, 50% contra os elementos, 40% de resistência à magia, regenera. | [jogo original](https://regalgoblins.com/2erules/CDH/DD05056.htm) | não existe no livro: é do Baldur's Gate 2 | fica o do jogo original | 111 e 146 (SPCL644) | sim |

## Monge da Alma do Sol (`SUN_SOUL`, monge): proposta

O monge que queima: raio, punho e corpo de luz, e o terror dos mortos-vivos.

Paga com: Não tem a Palma Vibrante nem o Golpe Atordoante (jogo original). Só leal e bom (jogo original).

**BG3 / 5ª edição.** Entrou: Evasão (nível 7; lá, evasão no 7; no 2 na 3.5); Punhos mais vezes (nível 9; lá, paga 1 ponto de ki, e ele tem 1 por nível); Sol Maior mais vezes (nível 18; lá, magias mais fortes custam 3 e 4 pontos de ki). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Punhos de monge | Bate com as mãos: de 1d6 no 1 a 1d20 no 15, meio ataque a mais a cada 3 níveis, e o punho vira mágico do 9 em diante. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | punho de 1d6 a 2d10; rajada de golpes desde o 1 | números do jogo original | já existe | sim |
| 1 | Corpo treinado | Armadura 9 no 1 e 1 ponto melhor a cada 2 níveis; desvia projéteis; anda mais rápido; +2 contra feitiço. | [jogo original](https://regalgoblins.com/2erules/) | Spells & Magic, Monk: armadura melhora 1 a cada nível par, até 2 no 16 | números do jogo original | já existe | sim |
| 2 | Raio Solar | 1d8 a cada 2 níveis, até 5d8, e mais 6 em morto-vivo. 1 vez por dia; mais 1 no 6, 10 e 15. | [jogo original](https://bg3.wiki/wiki/Way_of_the_Four_Elements) | magias dos elementos pagas com ki | números do jogo original | já existe | sim |
| 5 | Pureza | Imune a doença e a lentidão no 5, a encanto no 9, a veneno no 11 e a arma não mágica no 20. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | imune a doença no 5 e a veneno no 11 | números do jogo original | já existe | sim |
| 5 | Punhos de Fogo | +2d6 de fogo por golpe, de 1 a 5 rodadas conforme o nível. 1 vez por dia. | [jogo original](https://bg3.wiki/wiki/Fangs_of_the_Fire_Snake) | soco com +1d10 de fogo e +1d4 nos seguintes | números do jogo original | já existe | sim |
| 7 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Monk) | evasão no 7; no 2 na 3.5 | C1; entre os dois níveis, o do Baldur's Gate 3, que é o mesmo que o ladrão já tem no jogo | 328, estado EVASION (252) | não |
| 8 | Sol Maior | 50% de resistência a fogo, e quem o toca se queima: 1d8+2. 1 vez por dia. | [jogo original](https://bg3.wiki/wiki/Way_of_the_Four_Elements) | sem par no livro | números do jogo original | já existe | sim |
| 9 | Punhos mais vezes | Punhos de Fogo 2 vezes por dia; 3 no 15 e 4 no 21. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Fangs_of_the_Fire_Snake) | paga 1 ponto de ki, e ele tem 1 por nível | C11, com metade da escada: 2d6 em cada golpe vale mais que os 1d4 do livro | 171, mais um uso por degrau | não |
| 13 | Raio Solar da Alma | Todos em volta, até 9 metros, levam 9d6; mais 3 por dado em morto-vivo. 1 vez por dia. | [jogo original](https://bg3.wiki/wiki/Flames_of_the_Phoenix) | bola de fogo de 8d6 no 11 | números do jogo original | já existe | sim |
| 14 | Alma de diamante | 3% de resistência à magia por nível: 42% no 14, até 78% no 26. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | resistência a magia de nível + 10 no 13 | números do jogo original | já existe | sim |
| 18 | Sol Maior mais vezes | Sol Maior 2 vezes por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Way_of_the_Four_Elements) | magias mais fortes custam 3 e 4 pontos de ki | C11 | 171 | não |

**Ficou de fora:**
- Era o kit mais completo dos quatro: aqui só ganha usos no fim, onde a tabela dele parava.
- Bola de fogo da Fênix (Baldur's Gate 3, 11): o Raio Solar da Alma é a mesma ideia e mais forte.

## Monge da Lua Negra (`DARK_MOON`, monge): proposta

O monge de Shar: enxerga o falso, congela, cega e bate de dentro do escuro.

Paga com: Só leal e mau (jogo original). Não cura pelas mãos (jogo original). Não tem o Golpe Atordoante (jogo original).

**BG3 / 5ª edição.** Entrou: Manto de sombra (nível 5; lá, no 5, fica invisível na penumbra); Passo da sombra (nível 6; lá, no 6, salta 18 metros entre sombras e tem vantagem no golpe seguinte); Evasão (nível 7; lá, evasão no 7; no 2 na 3.5); Golpe da sombra (nível 11; lá, no 11, golpe com salto e +3d8 psíquico, por 3 pontos de ki). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Punhos de monge | Bate com as mãos: de 1d6 no 1 a 1d20 no 15, meio ataque a mais a cada 3 níveis, e o punho vira mágico do 9 em diante. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | punho de 1d6 a 2d10; rajada de golpes desde o 1 | números do jogo original | já existe | sim |
| 1 | Corpo treinado | Armadura 9 no 1 e 1 ponto melhor a cada 2 níveis; desvia projéteis; anda mais rápido; +2 contra feitiço. | [jogo original](https://regalgoblins.com/2erules/) | Spells & Magic, Monk: armadura melhora 1 a cada nível par, até 2 no 16 | números do jogo original | já existe | sim |
| 1 | Punho Congelante | Por 1 turno, +2 de dano de frio por golpe. 1 vez por dia, mais 1 a cada 4 níveis. | [jogo original](https://bg3.wiki/wiki/Way_of_Shadow) | golpe sombrio, com dano a mais | números do jogo original | já existe | sim |
| 1 | Artes de Shar | 1 vez por dia cada: Cegueira no 1, Embaçar no 3, Toque do Vampiro no 7 e Imagem de Espelho no 11. | [jogo original](https://bg3.wiki/wiki/Way_of_Shadow) | escuridão, silêncio e passos sem rastro no 3 | números do jogo original | já existe | sim |
| 1 | Olho da noite | +10 em Detectar Ilusões, e pode pôr pontos nela. | [jogo original](https://bg3.wiki/wiki/Way_of_Shadow) | visão no escuro no 3 | números do jogo original | já existe | sim |
| 5 | Pureza | Imune a doença e a lentidão no 5, a encanto no 9, a veneno no 11 e a arma não mágica no 20. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | imune a doença no 5 e a veneno no 11 | números do jogo original | já existe | sim |
| 5 | Manto de sombra | Invisível até atacar. 1 vez por dia, mais 1 a cada 4 níveis. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Way_of_Shadow) | no 5, fica invisível na penumbra | C1 e C11 | 20 numa inata | não |
| 6 | Passo da sombra | Salta para um ponto à vista; o golpe seguinte tem +5 para acertar. 1 vez por dia, mais 1 a cada 4 níveis. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Shadow_Step) | no 6, salta 18 metros entre sombras e tem vantagem no golpe seguinte | C1, C11 e C13 | 124 e 278 por 1 rodada | não |
| 7 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Monk) | evasão no 7; no 2 na 3.5 | C1; entre os dois níveis, o do Baldur's Gate 3, que é o mesmo que o ladrão já tem no jogo | 328, estado EVASION (252) | não |
| 11 | Golpe da sombra | 1 vez por dia, o próximo golpe tira 3d8 a mais. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Shadow_Strike) | no 11, golpe com salto e +3d8 psíquico, por 3 pontos de ki | C1; nenhuma no dado; dano psíquico não existe aqui, vira mágico; por 3 pontos fica em 1 uso | 248 com 12 | não |
| 13 | Palma Vibrante | Um golpe que mata, salvo com salvaguarda. 1 vez por dia. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | no 15, 1 vez por semana; no Pathfinder, 1 por dia | números do jogo original | já existe | sim |
| 14 | Alma de diamante | 3% de resistência à magia por nível: 42% no 14, até 78% no 26. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | resistência a magia de nível + 10 no 13 | números do jogo original | já existe | sim |

**Em aberto:**
- Manto de sombra: no livro só na penumbra: o motor não testa a claridade numa magia.

**Ficou de fora:**
- Silêncio (Baldur's Gate 3, 3): calar os magos inimigos com um monge de nível 3 decidiria luta demais.
- Postura paciente: ele não tem o Golpe Atordoante para pagar por ela.

## Monge da Velha Ordem (`OLD_ORDER`, monge): proposta

Monge que não se deixa atingir. A Velha Ordem é 'voltada à defesa', e diz-se que os mestres dela sobem de posto aguentando a surra de um ogro sem levantar a mão (descrição dos Mantos da Velha Ordem, Neverwinter Nights, 2002). A regra de mesa da ordem é só a licença de multiclasse; por isso os poderes vêm do monge da 2ª edição e da Mão Aberta, e juntá-los nesta ordem é escolha nossa.

Paga com: Só tendência leal (Icewind Dale 2). Não tem o Golpe Atordoante: os usos dele viram Postura paciente (C11).

**BG3 / 5ª edição.** Entrou: Postura paciente (nível 2; lá, no 2, 1 ponto de ki e a ação bônus: por 1 turno, quem ataca tem desvantagem, e o monge tem vantagem em Destreza); Curar a si mesmo (nível 7; lá, no 6, cura 3 por nível, só em si, e devolve metade do ki); Tranquilidade (nível 11; lá, no 11, depois do descanso longo, santuário permanente até atacar). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 2 | Postura paciente | Por 1 rodada, +5 na classe de armadura e na salvaguarda contra sopro. 1 vez por dia no 2 e mais 1 no 5, no 9 e a cada 4 níveis. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Patient_Defence) | no 2, 1 ponto de ki e a ação bônus: por 1 turno, quem ataca tem desvantagem, e o monge tem vantagem em Destreza | C1, C2, C11 e C13 | 0 (classe de armadura) e 36 (sopro), por 6 s | não |
| 7 | Ação livre | Nada o prende nem o deixa lento. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03426.htm) | no 7, o monge ganha o poder de ação livre, igual à magia de sacerdote do 4º círculo | nenhuma: o livro é da mesma edição; sempre ligada, porque o livro o dá como poder e não como magia por dia | os efeitos da magia Ação Livre (SPPR403), permanentes | não |
| 7 | Curar a si mesmo | Cura 3 pontos por nível, 1 vez por dia, só em si. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Wholeness_of_Body) | no 6, cura 3 por nível, só em si, e devolve metade do ki | C1; fica no 7, onde o jogo e a 3.5 o põem; o ki devolvido cai | 17 (SPCL815, que hoje cura 2 por nível) | parcial |
| 11 | Tranquilidade | Depois de cada descanso, santuário até o primeiro ataque. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Tranquillity) | no 11, depois do descanso longo, santuário permanente até atacar | C1; vira habilidade de 1 vez por dia, porque o motor não dispara nada ao descansar | 153, como a magia Santuário | não |

**Em aberto:**
- Postura paciente: 1 rodada é o que o livro dá; se em partida for pouco para pagar o Golpe Atordoante, a duração é a primeira coisa a mexer.
- Ação livre: SPCL814 (nível 5) já o livra de lentidão; a SPPR403 também barra aceleração: copiar sem essa parte.
- Tranquilidade: quanto dura sem atacar: o livro não põe limite; proposta, 8 horas.

**Ficou de fora:**
- Rajada que derruba, +1d4 por soco e explosão de ki (Mão Aberta, BG3): são de ataque, e a ordem é da defesa. Estavam na 1ª versão.
- Redução de dano: os mantos da ordem no Neverwinter Nights tiram 5 pontos de quem ataca sem arma +1. É poder do manto, não do monge, e 5 pontos passam do que o jogo já mediu no bárbaro (1 ponto da 3ª edição = 10%, 3 pontos = 20%). Serve de ideia para um item.
- Salvaguarda contra leitura da mente (Spells & Magic, 5): não há esse teste no jogo.

## Monge dos Alquebrados (`BROKEN_ONES`, monge): proposta

Monge de Ilmater que toma para si a dor dos outros: cura cedo, não cai e fica mais perigoso ferido. Três fontes: os níveis próprios da ordem (Champions of Valor, 3.5, p. 36), o sacerdote de Ilmater da 2ª edição (Faiths & Avatars) e o Campeão Martirizado (Player's Guide to Faerûn, 3.5). As três foram lidas em transcrição de fã, não no livro: números prováveis. O Baldur's Gate 3 não tem monge do sofrimento.

Paga com: Só Leal e Bom, Neutro e Bom ou Leal e Neutro (Icewind Dale 2). Não tem a Mente Serena, a proteção contra encantos do nível 9 (SPCL817): o livro da ordem a troca pela cura do 3. Não tem a cura própria do nível 7 (SPCL815): o livro da ordem também a troca. A do 3 fica no lugar, não se somam. Não tem a Palma Vibrante do 13 (SPCL820): os níveis do Campeão Martirizado não contam como de monge, e quem os toma no 6 não chega a ela até o 20.

**BG3 / 5ª edição.** Par de lá: [Way of the Open Hand](https://bg3.wiki/wiki/Wholeness_of_Body). O que dá: 6: cura 3 pontos por nível de monge e devolve metade do ki, 1 vez por descanso longo; 11: até o primeiro ataque do dia ninguém o fere. Não entra: a cura dele já vem da ordem (Curar pelas mãos, 2 por nível no 3, três níveis antes), e as duas juntas dariam 5 por nível. Ki não existe no motor.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 3 | Curar pelas mãos | Cura 2 pontos por nível, 1 vez por dia, em si ou em outro. | [D&D 3.5 (SRD)](https://dndtools.org/classes/broken-one-monk/) | no 3, cura pelo toque como o paladino; com Carisma 11 ou menos, 1 ponto por nível; entra no lugar da mente serena | C1; 2 por nível é o que o jogo já dá ao monge no 7 | 17 (o SPCL815, dado no 3) | parcial |
| 5 | Favor de Ilmater | 1 vez por dia, em si ou num aliado: tira atordoamento, confusão, debilidade mental, encanto e labirinto, e não deixa atordoar por 1 turno por nível. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Favor_of_Ilmater) | magia de sacerdote do 3º círculo; o sacerdote de Ilmater a lança no 5, 1 vez por dia; alcance de 10 jardas por nível | nenhuma: mesma edição. É também o alcance do monge da 2ª edição, que tem acesso menor à esfera necromântica | 46, 242, 77 e 212, com 101 contra 45 | não |
| 7 | Sem medo | Imune a medo. | [D&D 3.5 (SRD)](https://realmshelps.net/charbuild/classes/prestige/realms/martyrilmater.shtml) | nível 2 da classe de prestígio: imune a medo | C1: 2 + 5 | 101 contra 24 | não |
| 7 | Resistência de Ilmater | 1 vez por dia, por 1 rodada e mais 1 por nível: dobra os pontos de vida, +2 em todas as salvaguardas e não pode ser derrubado. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Endurance_of_Ilmater) | magia de sacerdote do 4º círculo; o sacerdote de Ilmater a lança no 7, 1 vez por dia; os pontos a mais somem primeiro; +2 nas outras salvaguardas | nenhuma: mesma edição. O poder é do sacerdote de Ilmater, não do monge: o livro só dá ao monge esferas até o 3º círculo | 18 (vida em porcentagem) e 33 a 37, com 101 contra 39 e 235 | não |
| 10 | Sofrimento Sagrado | Com menos da metade da vida, +5 para acertar e em todas as salvaguardas por 5 rodadas. | [D&D 3.5 (SRD)](https://realmshelps.net/charbuild/classes/prestige/realms/martyrilmater.shtml) | nível 5: se leva 50 ou mais de dano numa rodada e sobrevive, +1 em ataque e salvaguardas por 10 de dano, por rodadas iguais ao nível da classe | C1: 5 + 5; o gatilho vira metade da vida, porque o motor não soma o dano da rodada; 50 de dano = +5; 5 níveis = 5 rodadas | 232 (condição de vida) chamando 54 e 33 a 37 | não |

**Em aberto:**
- Favor de Ilmater: como tirar o encanto sem dissipar o resto; a segunda forma da magia (trocar de vida com o ferido) ficou de fora.
- Resistência de Ilmater: ao acabar, a vida que sobrou não pode matar nem ficar acima do máximo; testar o 18 no motor.
- Sofrimento Sagrado: de quanto em quanto tempo dispara de novo; com a Resistência de Ilmater ligada, a metade é da vida dobrada? testar o 232.

**Ficou de fora:**
- Carne sofrida, redução de dano 10 e 15 (Campeão Martirizado): pela conta que o jogo fez no bárbaro (10% no primeiro ponto, 5% por ponto a mais) daria 55% e 80%. Quebra o jogo.
- Graça do mártir, +2 fixo em salvaguardas: não tinha conta de livro; o +2 da Resistência de Ilmater tem, por tempo.
- Sacrifício dos Alquebrados (Champions of Valor, p. 28: trocar de lugar com o aliado e levar o golpe por ele) e a segunda forma do Favor de Ilmater: o motor não desvia um golpe já dado nem troca a vida de dois personagens.
- Rastreador tenaz (6) e Localizar criatura (7), do livro da ordem: só servem contra fiéis de Loviatar e não há rastro no jogo.
- Diehard (Campeão Martirizado, 1): o texto do talento não foi lido.
- Punho de 1d6 a 1d10: menor ou igual ao do monge.

## Monge puro (`MONK`, monge): proposta

O corpo como arma. Fraco até o 11 e forte depois: o que ganha aqui vem cedo.

Paga com: Não usa armadura nem escudo (jogo original e livros). Um ponto por arma, e só as de ladrão de uma mão (jogo original). Tem de ser leal (jogo original e livros).

**BG3 / 5ª edição.** Entrou: Postura paciente (nível 2; lá, por 1 turno, os ataques contra ele têm desvantagem); Evasão (nível 7; lá, evasão no 7; no 2 na 3.5); Curar a si mesmo (nível 7; lá, cura 3 vezes o nível no 6). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Punhos de monge | Bate com as mãos: de 1d6 no 1 a 1d20 no 15, meio ataque a mais a cada 3 níveis, e o punho vira mágico do 9 em diante. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | punho de 1d6 a 2d10; rajada de golpes desde o 1 | números do jogo original | já existe | sim |
| 1 | Corpo treinado | Armadura 9 no 1 e 1 ponto melhor a cada 2 níveis; desvia projéteis; anda mais rápido; +2 contra feitiço. | [jogo original](https://regalgoblins.com/2erules/) | Spells & Magic, Monk: armadura melhora 1 a cada nível par, até 2 no 16 | números do jogo original | já existe | sim |
| 1 | Golpe Atordoante | Por 1 rodada, todo golpe atordoa, salvo com salvaguarda. 1 vez por dia, mais 1 a cada 4 níveis. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | golpe atordoante | números do jogo original | já existe | sim |
| 2 | Postura paciente | Por 1 rodada, +5 na armadura e na salvaguarda contra sopro. Gasta um uso do Golpe Atordoante. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Patient_Defence) | por 1 turno, os ataques contra ele têm desvantagem | C11 e C13; a Velha Ordem tem usos próprios e não paga | 0 e 36, tirando um uso de spcl811 | não |
| 3 | Rajada de golpes | Um soco a mais por rodada, com -2 para acertar; -1 no 5 e sem penalidade no 9. Liga e desliga. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Monk) | um ataque a mais com -2; -1 no 5 e 0 no 9 | C1; os kits já têm a rajada do 1 ao 5 como reforço da saga: aqui é a mesma, com o preço do livro | 1 e 278, ligada e desligada por uma inata | parcial |
| 5 | Pureza | Imune a doença e a lentidão no 5, a encanto no 9, a veneno no 11 e a arma não mágica no 20. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | imune a doença no 5 e a veneno no 11 | números do jogo original | já existe | sim |
| 7 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Monk) | evasão no 7; no 2 na 3.5 | C1; entre os dois níveis, o do Baldur's Gate 3, que é o mesmo que o ladrão já tem no jogo | 328, estado EVASION (252) | não |
| 7 | Curar a si mesmo | Cura 3 pontos por nível, 1 vez por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Wholeness_of_Body) | cura 3 vezes o nível no 6 | C1; hoje cura 2 por nível, no 7 | 17, troca de spcl815 | parcial |
| 12 | Passo abundante | Porta Dimensional 1 vez por dia. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Monk) | porta dimensional 1 vez por dia no 12 | C1 | 171 com a Porta Dimensional | não |
| 13 | Palma Vibrante | Um golpe que mata, salvo com salvaguarda. 1 vez por dia. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | no 15, 1 vez por semana; no Pathfinder, 1 por dia | números do jogo original | já existe | sim |
| 14 | Alma de diamante | 3% de resistência à magia por nível: 42% no 14, até 78% no 26. | [jogo original](https://www.dandwiki.com/wiki/SRD:Monk) | resistência a magia de nível + 10 no 13 | números do jogo original | já existe | sim |
| 19 | Corpo vazio | 1 vez por dia, por 5 rodadas nada físico o fere, e ele também não ataca. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Monk) | etéreo por 1 rodada por nível ao dia no 19 | C1; 5 rodadas em vez de 19: etéreo, neste motor, vira esperar a luta passar | 120 de todo encanto e 145 | não |

**Em aberto:**
- Postura paciente: o motor gasta um uso de outro poder? Se não, dar 1 uso próprio no 2 e nenhum a mais.

**Ficou de fora:**
- Redução de dano 10 (3.5, 20): no 20 o jogo já dá imunidade a arma não mágica.
- Defletir flecha e devolver (Baldur's Gate 3, 3): a armadura contra projéteis dele já cresce até o 50.
- Ação livre no 7 (2ª edição): fica com a Velha Ordem, que não tem o Golpe Atordoante.

## Necromante (`NECROMANCER`, mago): proposta

Mago da vida e da morte: manda em mortos-vivos, levanta os seus e não perde nível para os dos outros.

Paga com: Não aprende nem lança Ilusão nem Encantamento (jogo original). -15% para aprender de outras escolas (jogo original).

**BG3 / 5ª edição.** Entrou: Servos mortos (nível 6; lá, no 6, ganha Animate Dead, levanta um corpo a mais, e cada servo tem vida a mais igual ao nível); Acostumado à morte (nível 10; lá, no 10, a vida máxima não pode ser reduzida). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Necromancia | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03397.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Comandar morto-vivo | Um morto-vivo a até 9 metros, com dados de vida até o nível dele, salva-se contra feitiço ou obedece por 1 rodada por nível. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/necromancy/) | Command Undead a 30 pés, com salvaguarda; controla até o nível dele em dados de vida; 3 + Inteligência por dia | C6; o motor não soma dados de vida: um alvo por vez; o prazo de 1 rodada por nível é escolha nossa | 241 só em morto-vivo, com 324 por nível | não |
| 1 | Toque da cova | Um vivo tocado sofre -2 no ataque e nas salvaguardas por rodadas iguais à metade do nível. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/necromancy/) | toque; abalado por metade do nível em rodadas; já abalado e com menos dados de vida, foge 1 rodada; 3 + Inteligência por dia | C6; abalado na 3.5 é -2 em ataque e salvaguarda; a fuga no segundo toque não entra, porque o motor não sabe quem já foi tocado | 54 e 325 | não |
| 6 | Servos mortos | Animar os Mortos como poder nato, 1 vez por dia, com um servo a mais e +1 de vida por nível em cada um. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Necromancy_School) | no 6, ganha Animate Dead, levanta um corpo a mais, e cada servo tem vida a mais igual ao nível | C1; 1 vez por dia porque lá a magia é do 3º círculo e aqui do 5º; a vida a mais segue a C9 a favor do kit: medir | cópia da SPWI501 com mais um 67 e servos com 18 | não |
| 10 | Acostumado à morte | Imune a dreno de nível. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Necromancy_School) | no 10, a vida máxima não pode ser reduzida | C1; na 5ª edição o toque do espectro baixa a vida máxima, na 2ª tira nível: é o mesmo ataque. O livro da 2ª (Spells & Magic, 14) dá só uma salvaguarda com -4, que o motor não sabe pedir | 101 contra 216 | não |
| 14 | Resistir aos mortos | +2 na armadura e nas salvaguardas contra mortos-vivos. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03397.htm) | no 14, +2 contra dreno de Força, paralisia e outros efeitos de mortos-vivos | o motor junta a isso 2 pontos de classe de armadura contra eles: não há como dar um sem o outro; é um pouco mais largo que o livro, que fala nos efeitos especiais dos mortos-vivos | 219 em morto-vivo | não |

**Em aberto:**
- Comandar morto-vivo: morto-vivo de história não pode mudar de lado: usar a mesma lista que protege chefes.

**Ficou de fora:**
- O +2 na salvaguarda contra a escola no nível 8 (Spells & Magic): o jogo já dá +2 desde o 1.
- Falar com os mortos (Spells & Magic, 11): não há conversa escrita para isso; inventar seria enredo.
- Colheita sombria, vida ao matar com magia (BG3, 2): o motor não avisa que a magia matou.
- Visão da vida (Pathfinder, 8): o jogo já mostra quem é morto-vivo.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Paladino de Helm (`PL_HELM`, paladino): proposta

A sentinela: ninguém o pega de surpresa, e a guarda dele vale para o grupo.

Paga com: As de todo paladino: leal e bom, dois pontos por arma no máximo.

**BG3 / 5ª edição.** Entrou: Destruição Divina (nível 2; lá, gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Curar pelas Mãos | Cura 2 pontos por nível, 1 vez por dia. | [jogo original](https://adnd2e.fandom.com/wiki/Laying_On_Hands_(CPaH)) | 2 pontos por nível, 1 vez por dia | igual ao livro | já existe | sim |
| 1 | Poderes de paladino | Detectar e Destruir o Mal, Curar Doença, Proteção contra o Mal, aura de proteção, +2 nas salvaguardas, imune a doença; imune a medo e expulsa mortos-vivos no 3; magia de sacerdote no 6. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01464.htm) | os mesmos poderes, no livro com magia do 9 em diante | números do jogo original e do Icewind Dale | já existe | sim |
| 1 | Vigília | Ninguém lhe dá golpe pelas costas. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Helm_(FA)) | o Vigilante de Helm tem +2 para não ser surpreendido | neste motor a surpresa só existe como golpe pelas costas | 292 | não |
| 2 | Destruição Divina | O próximo golpe corpo a corpo que acertar em 1 turno causa 2d8 a mais de dano mágico; 3d8 no 9 e 4d8 no 17. 2 vezes por dia; 3 no 3, 6 no 5, 7 no 7, 9 no 9, 10 no 11, 11 no 13, 12 no 15, 14 no 17 e 15 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divine_Smite) | gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2 | C1. Os espaços de magia do paladino da 5ª edição (2 no nível 2 até 15 no 19) viram usos por dia, e o dado é a média dos círculos que ele tem em cada nível. Entra para a equipe forte não depender da classe guerreiro (P341) | 248 com 12, até acertar | não |
| 3 | Glifo de proteção | Glifo de Proteção 1 vez por dia, fora as magias. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Helm_(FA)) | um glifo por dia, desde o 1, que dura 1 dia por nível | no 1 o feitiço, de 3º círculo, seria a melhor arma do grupo: chega no 3, com a expulsão | 171 com a magia que já existe | não |
| 5 | Exaltação | Toca um aliado: por 1 rodada por nível, imune a medo, sono, confusão, atordoamento e debilidade mental. 1 vez por dia. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Exaltation_(Priest_Spell)) | tira e impede medo, sono, debilidade mental, náusea e loucura por 1 rodada por nível | igual ao livro; loucura vira confusão | 101 para cada estado, mais as curas | não |
| 7 | Espada de busca | 1 vez por dia, uma lâmina de força luta por ele 2 rodadas por nível: 4 golpes por rodada de 2d4, fere como arma +4. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Seeking_Sword_(Priest_Spell)) | 4 golpes por rodada de 2d4, conta como +4, e o sacerdote fica concentrado | igual ao livro, sem a concentração: a lâmina é uma invocação com esses números | 67 com uma lâmina própria | não |
| 10 | Aura de Coragem | Aliados a até 3 metros ficam sem medo e recuperam o moral. | [jogo original](https://bg3.wiki/wiki/Paladin) | aura de coragem no 10 | números do Icewind Dale 2 | já existe | sim |

**Em aberto:**
- Espada de busca: conferir se o jogo já tem uma lâmina assim para servir de base.

**Ficou de fora:**
- Ataques a mais do sacerdote de Helm (7 e 13): o paladino já tem os de guerreiro.
- Chamar um observador (2ª edição, 10): ele guarda um lugar por anos e não segue ninguém.
- Baldur's Gate 3 não tem juramento de Helm; o da Coroa é o mais próximo e depende de regras que o motor não tem.

## Paladino de Ilmater (`PL_ILMATER`, paladino): proposta

O que sofre no lugar dos outros: as mãos dele tiram qualquer mal, não só o ferimento.

Paga com: As de todo paladino: leal e bom, dois pontos por arma no máximo.

**BG3 / 5ª edição.** Entrou: Destruição Divina (nível 2; lá, gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Curar pelas Mãos | Cura 2 pontos por nível, 1 vez por dia. | [jogo original](https://adnd2e.fandom.com/wiki/Laying_On_Hands_(CPaH)) | 2 pontos por nível, 1 vez por dia | igual ao livro | já existe | sim |
| 1 | Poderes de paladino | Detectar e Destruir o Mal, Curar Doença, Proteção contra o Mal, aura de proteção, +2 nas salvaguardas, imune a doença; imune a medo e expulsa mortos-vivos no 3; magia de sacerdote no 6. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01464.htm) | os mesmos poderes, no livro com magia do 9 em diante | números do jogo original e do Icewind Dale | já existe | sim |
| 2 | Destruição Divina | O próximo golpe corpo a corpo que acertar em 1 turno causa 2d8 a mais de dano mágico; 3d8 no 9 e 4d8 no 17. 2 vezes por dia; 3 no 3, 6 no 5, 7 no 7, 9 no 9, 10 no 11, 11 no 13, 12 no 15, 14 no 17 e 15 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divine_Smite) | gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2 | C1. Os espaços de magia do paladino da 5ª edição (2 no nível 2 até 15 no 19) viram usos por dia, e o dado é a média dos círculos que ele tem em cada nível. Entra para a equipe forte não depender da classe guerreiro (P341) | 248 com 12, até acertar | não |
| 3 | Misericórdias | Curar pelas Mãos também tira fadiga e medo; no 6, doença e atordoamento; no 9, veneno e maldição; no 12, cegueira, surdez e paralisia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/paladin/) | seis degraus de efeitos somados à cura das mãos, no 3, 6, 9, 12, 15 e 18 | C1; no livro escolhe um efeito por degrau, aqui vêm os do degrau, porque a cura é uma só por dia | cura das mãos com 161, 79, 46, 11, 75, 80 e 162 conforme o nível | não |
| 5 | Favor de Ilmater | 1 vez por dia, tira de um aliado dor, encanto, confusão, sono e debilidade, e impede por 1 turno. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Ilmater_(FA)) | tira dor, encanto, hipnose, confusão e desmaio, por 1 turno por nível | 1 turno só: por nível seria a luta inteira e a seguinte | 101 para cada estado, mais as curas | não |
| 6 | Curar mais vezes | Curar pelas Mãos 2 vezes por dia; 3 no 12 e 4 no 18. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/paladin/) | usos por dia: metade do nível mais o Carisma | C1; a cura aqui é por inteiro e não 1d6 a cada 2 níveis, então os usos crescem de 6 em 6 | 171, mais um uso por degrau | não |
| 7 | Resistência de Ilmater | 1 vez por dia, dobra os pontos de vida de quem ele toca e dá +2 nas salvaguardas, por 1 rodada mais 1 por nível. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Endurance_of_Ilmater_(Priest_Spell)) | dobra os pontos de vida, os falsos se perdem primeiro; +2 nas salvaguardas | igual ao livro | 18 com o dobro, 33 a 37 | não |
| 12 | A dor passa por ele | Imune a atordoamento. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Ilmater_(FA)) | no 12, um servo de Ilmater sente a dor no lugar dele | dor, no motor, é atordoamento | 101 do 45 | não |

**Em aberto:**
- Resistência de Ilmater: ver o que o motor faz quando o prazo acaba com a pessoa abaixo da vida falsa: não pode matar.

**Ficou de fora:**
- Lutar sem armadura (sacerdote de Ilmater): é regra do sacerdote, não dos paladinos da ordem.
- Raio de Dor (5º círculo): paladino só chega ao 4º.
- Baldur's Gate 3 não tem juramento de Ilmater; o da Devoção cura e protege, que é o que ele já faz.

## Paladino de Mystra (`PL_MYSTRA`, paladino): proposta

O paladino que enfrenta mago: resiste à magia, dissipa e lança as dele mais depressa.

Paga com: As de todo paladino: leal e bom, dois pontos por arma no máximo.

**BG3 / 5ª edição.** Entrou: Destruição Divina (nível 2; lá, gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Curar pelas Mãos | Cura 2 pontos por nível, 1 vez por dia. | [jogo original](https://adnd2e.fandom.com/wiki/Laying_On_Hands_(CPaH)) | 2 pontos por nível, 1 vez por dia | igual ao livro | já existe | sim |
| 1 | Poderes de paladino | Detectar e Destruir o Mal, Curar Doença, Proteção contra o Mal, aura de proteção, +2 nas salvaguardas, imune a doença; imune a medo e expulsa mortos-vivos no 3; magia de sacerdote no 6. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01464.htm) | os mesmos poderes, no livro com magia do 9 em diante | números do jogo original e do Icewind Dale | já existe | sim |
| 1 | Filho da Trama | +2 nas salvaguardas contra feitiço, somados aos do paladino. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Mystra_(FA)) | +2 nas salvaguardas contra qualquer magia | C2 | 37 | não |
| 2 | Destruição Divina | O próximo golpe corpo a corpo que acertar em 1 turno causa 2d8 a mais de dano mágico; 3d8 no 9 e 4d8 no 17. 2 vezes por dia; 3 no 3, 6 no 5, 7 no 7, 9 no 9, 10 no 11, 11 no 13, 12 no 15, 14 no 17 e 15 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divine_Smite) | gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2 | C1. Os espaços de magia do paladino da 5ª edição (2 no nível 2 até 15 no 19) viram usos por dia, e o dado é a média dos círculos que ele tem em cada nível. Entra para a equipe forte não depender da classe guerreiro (P341) | 248 com 12, até acertar | não |
| 5 | Dissipar Magia | 1 vez por dia, fora as magias. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Mystra_(FA)) | 1 vez por dia no 5 | igual ao livro | 171 com a magia que já existe | não |
| 7 | Conjuração rápida | As magias dele de tempo 6 ou mais saem 2 pontos mais rápidas, e as de tempo 2 a 5, 1 ponto. É o limite de tudo somado. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Mystra_(FA)) | no 7, tempo de conjuração 3 a menos, mínimo 1 | 2 em vez de 3: vale para todos o limite da magia Alacrity (Tome of Magic, p. 24, https://regalgoblins.com/2erules/TM/DD04180.htm; P340, 30/12/2026) | 189, com +2; o limite é do 2400 e da biblioteca das perícias | não |
| 15 | Imune a três feitiços | Escolhe três feitiços: não valem contra ele. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Mystra_(FA)) | no 15, imune a 3 magias à escolha | igual ao livro | 214 (menu) que aplica 206 | não |

**Em aberto:**
- Imune a três feitiços: a lista do menu: só feitiços de inimigo que o jogo usa mesmo, e fora os que servem para curar.

**Ficou de fora:**
- Andar no ar (2ª edição, 9): o motor não voa.
- Quebra-feitiço dos Cavaleiros do Fogo Místico (Champions of Valor): só achado em resumo de fã, sem número nem nível.
- Baldur's Gate 3 não tem juramento de Mystra nem de magia.

## Paladino puro (`PALADIN`, paladino): proposta

O paladino que mais vezes derruba um inimigo mau com um golpe só. Os kits trocam isso por uma especialidade.

Paga com: Tem de ser leal e bom; se cair, perde os poderes (jogo original). Não passa de dois pontos em arma nenhuma (jogo original).

**BG3 / 5ª edição.** Entrou: Destruição Divina (nível 2; lá, gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2); Golpe divino maior (nível 11; lá, no 11, todo golpe corpo a corpo soma 1d8 radiante). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Curar pelas Mãos | Cura 2 pontos por nível, 1 vez por dia. | [jogo original](https://adnd2e.fandom.com/wiki/Laying_On_Hands_(CPaH)) | 2 pontos por nível, 1 vez por dia | igual ao livro | já existe | sim |
| 1 | Aura de proteção | Inimigo mau a até 3 metros tem -1 para acertar. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Aura_of_Protection_(CPaH)) | inimigos maus a 10 pés têm -1 no ataque | igual ao livro | já existe | sim |
| 1 | Salvaguardas de paladino | +2 em todas as salvaguardas e imune a doença. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Saving-Throw_Bonus_(CPaH)) | +2 em todas desde o 1; imune a toda doença | igual ao livro | já existe | sim |
| 2 | Destruição Divina | O próximo golpe corpo a corpo que acertar em 1 turno causa 2d8 a mais de dano mágico; 3d8 no 9 e 4d8 no 17. 2 vezes por dia; 3 no 3, 6 no 5, 7 no 7, 9 no 9, 10 no 11, 11 no 13, 12 no 15, 14 no 17 e 15 no 19. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divine_Smite) | gasta um espaço de magia: 2d8 radiante, mais 1d8 por círculo acima do 1º, até 5d8, desde o nível 2 | C1. Os espaços de magia do paladino da 5ª edição (2 no nível 2 até 15 no 19) viram usos por dia, e o dado é a média dos círculos que ele tem em cada nível. Entra para a equipe forte não depender da classe guerreiro (P341) | 248 com 12, até acertar | não |
| 3 | Coragem Divina | Imune a medo. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/paladin.html) | aura de coragem no 3 | C1 | já existe | sim |
| 3 | Expulsar mortos-vivos | Expulsa como clérigo de 2 níveis a menos. | [AD&D 2ª edição](https://regalgoblins.com/2erules/PHB/DD01464.htm) | no 3, como clérigo 2 níveis abaixo | igual ao livro, lido no motor | já existe | sim |
| 5 | Destruir o Mal | O golpe que já existe, 1 vez por dia no 1: 2 no 5, 3 no 10, 4 no 15, 5 no 20, 6 no 25 e 7 no 30. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/paladin.html) | 1 vez por dia no 1, 2 no 5, 3 no 10, 4 no 15, 5 no 20, e mais 1 a cada 5 depois | C1; o dano fica o do jogo | 171, mais um uso de cdiplse por degrau | parcial |
| 11 | Golpe divino maior | Todo golpe corpo a corpo soma 1d8 de dano sagrado contra inimigos maus. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Paladin) | no 11, todo golpe corpo a corpo soma 1d8 radiante | C1; nenhuma no dado; só contra maus, como todo golpe sagrado neste jogo | 248 com 12, limitado a alinhamento mau | não |
| 14 | Aura da fé | A arma dele fere quem só arma mágica fere, como se fosse +3. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/paladin/) | no 14, as armas dele e de quem está perto contam como boas contra resistências | C1; aqui a resistência é por encanto da arma, então vira encanto | 345, com +3 | não |
| 20 | Campeão sagrado | Curar pelas Mãos e Destruir o Mal dão sempre o máximo. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/paladin/) | no 20, a cura das mãos e o dano canalizado são o máximo | C1 | troca dos dois poderes por outros de número fixo | não |

**Em aberto:**
- Golpe divino maior: os kits não recebem: é a paga por não ter especialidade.

**Ficou de fora:**
- Curar Doença mais vezes (2ª edição, 1 por semana a cada 5 níveis): no jogo já é 1 por dia, melhor que o livro.
- Graça Divina (3.5): Carisma nas salvaguardas é a mesma ideia do +2 da 2ª edição.
- Montaria: não há montaria no jogo.
- Imunidade a maldição e licantropia (High-Level Campaigns, 27): a imunidade a doença do jogo já é inteira.

## Patrulheiro (`RANGER`, patrulheiro): proposta

O caçador que conhece a presa: duas armas, furtividade, magia de druida e o melhor acerto do grupo contra quem ele escolheu caçar.

Paga com: Tem de ser bom (jogo original). Não passa de dois pontos em arma nenhuma (jogo original). Só se esconde sem armadura ou com couro, até o cravejado (jogo original e 2ª edição).

**BG3 / 5ª edição.** Entrou: Marca do Caçador (nível 1; lá, 1d6 a mais em cada golpe de arma na criatura marcada, passando a marca à próxima quando ela cai. No SRD 5.2 (https://www.dndbeyond.com/sources/dnd/free-rules/character-classes) o patrulheiro a lança desde o nível 1, sem gastar espaço, 2, 3, 4, 5 e 6 vezes por dia nos níveis 1, 5, 9, 13 e 17). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Inimigo predileto | +4 para acertar e no dano contra a raça escolhida na criação. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01466.htm) | escolhe um inimigo de espécie antes do 2º nível e nunca muda | números do jogo original | já existe | sim |
| 1 | Encantar Animal | Encanta um animal. 1 vez por dia, mais 1 a cada 2 níveis. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01466.htm) | empatia com animais, que fica mais difícil de resistir com o nível | números do jogo original | já existe | sim |
| 1 | Rastrear | Mostra na borda da tela para que lado há criaturas. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01601.htm) | segue rastros sem a penalidade que os outros têm | o jogo original não pede dado: nunca falha | já existe | sim |
| 1 | Longe da mata | Em cidade, dentro de casa e em masmorra, a chance de Esconder-se nas Sombras e de Mover-se em Silêncio cai à metade. O bônus de item não cai. | [AD&D 2ª edição](https://regalgoblins.com/2erules/PHB/DD01466.htm) | a chance de se esconder e de andar em silêncio vale inteira na natureza e metade fora dela | natureza é a área que o jogo marca como ar livre sem ser cidade; interior sem marca conta como cidade | 272 com a marca da área (atributo 262); 275 e 59 em 50% | não |
| 1 | Terreno predileto | Escolhe um terreno: cidade, subterrâneo ou mata e campo. Nele a chance vale inteira e mais 10 pontos, e ele age 1 ponto mais rápido com a arma. Escolhe outro no 8 e fica com os três no 13; no 18, 20 pontos e 2 de rapidez. Conversão nossa: no livro o primeiro vem no 3 e não apaga a metade. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/ranger/) | 1º terreno no 3, outro no 8 e a cada 5 níveis; +2 em Furtividade e iniciativa no terreno, e mais +2 num deles a cada passo | +2 em d20 na Furtividade = 10 pontos em 100; +2 de iniciativa em d20 = 1 no d10 (C4); o primeiro vem no 1 porque a penalidade também vem; os aumentos do livro (7 passos no 18) viram 6, dois em cada um dos três terrenos | menu que põe um estado; a aura de Longe da mata o lê; 275, 59 e 190 | não |
| 1 | Marca do Caçador | Todo golpe e todo tiro dele causam 1d6 a mais por 1 hora (1 turno no nível 1). 2 vezes por dia; 3 no 5, 4 no 9, 5 no 13 e 6 no 17. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Hunter%27s_Mark) | 1d6 a mais em cada golpe de arma na criatura marcada, passando a marca à próxima quando ela cai. No SRD 5.2 (https://www.dndbeyond.com/sources/dnd/free-rules/character-classes) o patrulheiro a lança desde o nível 1, sem gastar espaço, 2, 3, 4, 5 e 6 vezes por dia nos níveis 1, 5, 9, 13 e 17 | C1. A marca que passa de alvo em alvo vira dano em todo alvo; sem a concentração, que o motor não tem, dura 1 hora do jogo. No nível 1 dura 1 turno: conversão nossa, para a equipe do começo não depender do patrulheiro (P341) | 248 e 249 com 12 | não |
| 5 | Mais uma presa | Escolhe outro inimigo predileto no 5, no 10, no 15 e no 20, com os mesmos +4. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/ranger.html) | 1 inimigo no 1, 2 no 5, 3 no 10, 4 no 15 e 5 no 20 | C1; cada inimigo novo vale o +4 que o jogo já dá ao primeiro | 214 (menu) que aplica 178 e 179 da raça escolhida | não |
| 8 | Magia de druida | Lança feitiços de druida até o 3º círculo. | [jogo original](https://regalgoblins.com/2erules/PHB/DD01466.htm) | magias de sacerdote do 8 em diante | números do jogo original | já existe | sim |
| 9 | Evasão | Sopro, bola de fogo e parecidos não lhe fazem dano quando passa na salvaguarda, em vez de metade. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/ranger.html) | evasão no 9, só com armadura leve ou nenhuma | C1 e C2 | 328, estado EVASION (252), o mesmo que o ladrão já usa | não |
| 11 | Presa marcada | Marca um inimigo por 1 turno: a classe de armadura dele fica 2 pontos pior; 4 no 19. Uma presa por vez. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/ranger/) | no 11 marca uma presa e ganha +2 para acertá-la; no 19 o bônus vira +4 | C1; o motor não dá bônus contra uma pessoa só, então a presa é que perde armadura | 0 no alvo, com 321 para tirar a marca anterior | não |
| 17 | Esconder-se à vista | Esconde-se mesmo com inimigo olhando. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/ranger.html) | no 17 esconde-se sendo observado, em terreno natural | C1 | o que o motor já faz pelo Dançarino das Sombras | não |
| 20 | Mestre caçador | 1 vez por dia, o próximo golpe que ferir um inimigo predileto mata, salvo com salvaguarda contra morte com -3. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/ranger/) | no 20, um golpe contra inimigo predileto mata ou deixa inconsciente, com salvaguarda de Fortitude | C1 e C2 | 248 com 55 limitado à raça predileta | não |
| 25 | Ódio antigo | O bônus contra todos os inimigos prediletos sobe 1; sobe mais 1 no 30. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/epicClasses.html) | depois do 20, o bônus de inimigo predileto sobe 1 a cada 5 níveis | C1 | 178 e 179 | não |

**Em aberto:**
- Mais uma presa: a descrição da raça do menu tem de ser a mesma lista da criação.
- Evasão: o motor não desliga a evasão quando ele veste armadura pesada: ou se acha como, ou o texto diz que vale sempre.
- Presa marcada: a perda vale para o grupo todo, e no livro só para ele: o juiz mede se passa do ponto.
- Esconder-se à vista: não é efeito de magia: o motor parece decidir pelo kit; ler no executável antes de prometer.

**Ficou de fora:**
- Baldur's Gate 3, estilos de luta: ele já começa com o de duas armas.
- Baldur's Gate 3, Passo na Mata (8): só vale contra terreno comum; todo terreno que prende neste jogo é mágico.
- Companheiro animal (3.5, no 4): é o que separa o Mestre das Feras dele.
- Seguidores, escrutínio e pergaminhos de sacerdote (High-Level Campaigns, 21 a 27): não há fortaleza nem uso no jogo.

## Perseguidor (`STALKER`, patrulheiro): proposta

O patrulheiro da cidade e da masmorra: some, abre a luta pelas costas, acha armadilha e resiste a quem mexe com a mente.

Paga com: Não usa armadura mais pesada que couro cravejado (jogo original). Golpe pelas costas menor que o do ladrão (jogo original).

**BG3 / 5ª edição.** Entrou: Marca do Caçador (nível 1; lá, 1d6 a mais em cada golpe de arma na criatura marcada, passando a marca à próxima quando ela cai. No SRD 5.2 (https://www.dndbeyond.com/sources/dnd/free-rules/character-classes) o patrulheiro a lança desde o nível 1, sem gastar espaço, 2, 3, 4, 5 e 6 vezes por dia nos níveis 1, 5, 9, 13 e 17); Mortalha umbral (nível 3; lá, no 3, some quando está na sombra; volta num descanso curto); Emboscador (nível 3; lá, no 3, +3 de iniciativa); Mente de ferro (nível 7; lá, no 7, proficiência nas salvaguardas de Sabedoria e Inteligência); Rajada do perseguidor (nível 11; lá, no 11, quando erra um golpe, dá outro de graça). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Passo de sombra | +20 em Esconder-se nas Sombras e em Mover-se em Silêncio. | [jogo original](https://regalgoblins.com/2erules/) | Complete Ranger's Handbook, Stalker: +10% nas duas, com a chance inteira também na cidade e na masmorra | números do jogo original | já existe | sim |
| 1 | Golpe pelas costas | Dano x2 até o 8, x3 até o 16 e x4 do 17 em diante. | [jogo original](https://regalgoblins.com/2erules/) | Complete Ranger's Handbook, Stalker: quem ele surpreende tem -3 no teste de surpresa | números do jogo original | já existe | sim |
| 1 | Longe da mata | Em cidade, dentro de casa e em masmorra, a chance de Esconder-se nas Sombras e de Mover-se em Silêncio cai à metade, contando o bônus do kit. O bônus de item não cai. | [AD&D 2ª edição](https://regalgoblins.com/2erules/PHB/DD01466.htm) | a chance de se esconder e de andar em silêncio vale inteira na natureza e metade fora dela | natureza é a área que o jogo marca como ar livre sem ser cidade; interior sem marca conta como cidade | 272 com a marca da área (atributo 262); 275 e 59 em 50% | não |
| 1 | Terreno predileto | Escolhe um terreno: cidade, subterrâneo ou mata e campo. Nele a chance vale inteira e mais 10 pontos, e ele age 1 ponto mais rápido com a arma. Escolhe outro no 8 e fica com os três no 13; no 18, 20 pontos e 2 de rapidez. Conversão nossa: no livro o primeiro vem no 3 e não apaga a metade. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/ranger/) | 1º terreno no 3, outro no 8 e a cada 5 níveis; +2 em Furtividade e iniciativa no terreno, e mais +2 num deles a cada passo | +2 em d20 na Furtividade = 10 pontos em 100; +2 de iniciativa em d20 = 1 no d10 (C4); o primeiro vem no 1 porque a penalidade também vem; os aumentos do livro (7 passos no 18) viram 6, dois em cada um dos três terrenos | menu que põe um estado; a aura de Longe da mata o lê; 275, 59 e 190 | não |
| 1 | Marca do Caçador | Todo golpe e todo tiro dele causam 1d6 a mais por 1 hora (1 turno no nível 1). 2 vezes por dia; 3 no 5, 4 no 9, 5 no 13 e 6 no 17. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Hunter%27s_Mark) | 1d6 a mais em cada golpe de arma na criatura marcada, passando a marca à próxima quando ela cai. No SRD 5.2 (https://www.dndbeyond.com/sources/dnd/free-rules/character-classes) o patrulheiro a lança desde o nível 1, sem gastar espaço, 2, 3, 4, 5 e 6 vezes por dia nos níveis 1, 5, 9, 13 e 17 | C1. A marca que passa de alvo em alvo vira dano em todo alvo; sem a concentração, que o motor não tem, dura 1 hora do jogo. No nível 1 dura 1 turno: conversão nossa, para a equipe do começo não depender do patrulheiro (P341) | 248 e 249 com 12 | não |
| 3 | Olho de rua | Sem se esconder, acha sozinho as armadilhas perto dele, sem botão: 15 pontos no 3 e mais 10 por nível, até 95. Pode tentar desarmar a mecânica que achou. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/ranger/archetypes/paizo-ranger-archetypes/urban-ranger/) | no 3, o patrulheiro urbano acha e desarma armadilhas como um ladino | C1; os pontos seguem os que um ladrão poria por nível só nessa perícia, com a metade de atraso | 91, pelo mesmo caminho do sacerdote de Mask (componente 2130) | não |
| 3 | Mortalha umbral | Fica invisível até atacar. 3 vezes por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Gloom_Stalker) | no 3, some quando está na sombra; volta num descanso curto | C1 e C16 | 20 numa inata | não |
| 3 | Emboscador | A arma dele é 1 ponto mais rápida. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Gloom_Stalker) | no 3, +3 de iniciativa | C1 e C4, arredondado para baixo | 190, com +1 | não |
| 7 | Mente de ferro | +3 nas salvaguardas contra feitiço. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Gloom_Stalker) | no 7, proficiência nas salvaguardas de Sabedoria e Inteligência | C1 e C2; a proficiência no 7 vale +3 | 37, com +3 | não |
| 11 | Rajada do perseguidor | Meio ataque a mais por rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Gloom_Stalker) | no 11, quando erra um golpe, dá outro de graça | C1; quem erra 4 em 10 ganha 4 golpes a cada 10: meio ataque por rodada | 1, com +1/2 | não |
| 12 | Magia do caçador | Três feitiços de mago: Aceleração, Absorção de Feitiço Menor e Proteção contra Projéteis Normais, 1 vez por dia cada. | [jogo original](https://regalgoblins.com/2erules/) | Complete Ranger's Handbook, Stalker: não tem magia de mago; é do jogo | números do jogo original | já existe | sim |
| 17 | Truque da invisibilidade | Invisibilidade melhorada por 1 rodada por nível. 3 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/ranger/archetypes/paizo-ranger-archetypes/urban-ranger/) | no 17, invisibilidade maior em si mesmo, ação rápida, tantas vezes por dia quanto o modificador de Sabedoria | C1; o modificador vale 3, como na C6 | 20, melhorada, numa inata de velocidade 1 | não |

**Em aberto:**
- Olho de rua: o 2130 mediu que o motor zera a perícia de quem não é ladrão; vale a solução que ele achar.
- Mortalha umbral: no livro só na sombra; o motor não testa a claridade numa magia.

**Ficou de fora:**
- Memória fotográfica (2ª edição, no 10): lembrar de coisas é do jogador, não do motor.
- Interrogar (2ª edição): saber se alguém mente exigiria escrever de novo as conversas.
- O bônus de dano do primeiro turno do Baldur's Gate 3: o golpe pelas costas já faz esse papel.

## Sacerdote de Bane (`OHBANE`, clérigo): proposta

O tirano: não sente medo, e faz os outros sentirem desde o primeiro nível.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só mau, ou leal e neutro (jogo original).

**BG3 / 5ª edição.** Par de lá: [nenhuma: Bane não está entre os 23 deuses que o clérigo de lá escolhe](https://bg3.wiki/wiki/Cleric). O que dá: os outros deuses maus da lista são Gruumsh, Laduguer, Lolth, Talos, Tiamat e Vlaakith. Não entra: não há domínio dele para converter. As fontes são o Complete Priest's Handbook e a 3.5.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Sem medo | Imune a medo e a perder o moral. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Inspirar Medo | 2 vezes por dia, os inimigos num cone de 18 metros à frente dele fogem por 1 rodada por nível, salvo com salvaguarda contra feitiço. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05548.htm) | sacerdote de Mal: como a magia de medo do 4º círculo de mago, 2 vezes por dia | igual ao livro; a salvaguarda segue a C2 | 24, com a magia de medo que já existe | não |
| 1 | Fúria de batalha | 3 vezes por dia, um guerreiro, paladino ou patrulheiro do grupo ganha +2 para acertar e no dano, e não sente medo, por 6 turnos. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05577.htm) | sacerdote de Realeza: leva um guerreiro à fúria, +2 no ataque e no dano, 6 turnos; ele não foge enquanto houver inimigo | quantos quiser por dia, um por rodada, vira 3: é o que cabe num grupo | 278, 73 e 101 do 24 | não |
| 1 | Senhor dos mortos | Se for mau, comanda os mortos-vivos em vez de os afastar. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05548.htm) | sacerdote do Mal: comanda mortos-vivos como o clérigo mau | nenhuma: já é a regra da 2ª edição | tabela do jogo, pela tendência | sim |

**Ficou de fora:**
- Perceber o bem 3 vezes por dia (Complete Priest's Handbook, 1): Conhecer Tendência já é magia do jogo.
- Palavra que acalma (o mesmo livro, Rulership): Bane não acalma ninguém.
- Baldur's Gate 3 não deixa escolher Bane, e o domínio da Morte de lá não é o dele.
- Poder próprio deste deus em Faiths & Avatars: o livro ainda não foi lido para ele. Se der poder melhor que o do tema, troca. Este é um dos dois sacerdotes que mais precisam.

## Sacerdote de Helm (`HELM`, clérigo): proposta

A sentinela. Vê tudo, não é pego de surpresa e, de todos os sacerdotes, é o que mais golpeia.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só leal e bom, leal e neutro, leal e mau ou neutro (jogo original).

**BG3 / 5ª edição.** Entrou: Clarão protetor (nível 1; lá, por reação, um atacante tem desvantagem; no 6 vale para ataque contra aliado). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Vigília de Helm | 1 vez por dia, +2 na armadura de quem tocar, e mais 2 contra projéteis, por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Escudo de Helm | 1 vez por dia, +2 nas salvaguardas de quem tocar, por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Visão Verdadeira | 1 vez por dia, mais 1 a cada 5 níveis. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |
| 1 | Espada Certeira | 1 vez por dia, mais 1 a cada 10 níveis: espada de força +4, 3 ataques de 2d4. | [jogo original](https://regalgoblins.com/2erules/) | o sacerdote de Helm tem espada de busca 1 vez por dia no 7 | números do jogo original | já existe | sim |
| 1 | Sempre de guarda | Ninguém lhe dá golpe pelas costas. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Helm_(FA)) | +2 para não ser surpreendido | neste motor a surpresa só existe como golpe pelas costas | 292 | não |
| 1 | Clarão protetor | A armadura dele melhora 1 ponto; no 6, também a dos aliados a até 3 metros. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Warding_Flare) | por reação, um atacante tem desvantagem; no 6 vale para ataque contra aliado | C1, C13 e C21: -5 num ataque por rodada, contando 5 ataques por rodada contra quem está na frente | 0, e em área só de aliados do 6 em diante | não |
| 7 | Braço da guarda | Meio ataque a mais por rodada; outro meio no 13. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Helm_(FA)) | 3 ataques a cada 2 rodadas no 7 e 2 por rodada no 13 | igual ao livro | 1 | não |

**Em aberto:**
- Clarão protetor: os 5 ataques por rodada são conta minha: medir numa luta.

**Ficou de fora:**
- Glifo de Proteção e Exaltação 1 vez por dia (Faiths & Avatars, 1 e 5): já são a escolha do domínio de 3º círculo.
- Vigia invisível e Chamar um observador (Faiths & Avatars, 3 e 10): guardam um lugar por horas ou anos; o jogo não tem o que guardar.
- Cura pelas mãos (Complete Priest's Handbook, Guardianship): é o poder do sacerdote de Lathander.
- Placas de graça e a pena de só usar placas (Faiths & Avatars): dinheiro e roupa, não poder.
- Radiância do Amanhecer (Baldur's Gate 3, 2): fica com Lathander, que é o deus dela.

## Sacerdote de Ilmater (`OHILMATER`, clérigo): proposta

O que aguenta por todos: a dor não o para, e o corpo de quem ele toca aguenta o dobro.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só bom sem ser caótico, ou leal e neutro (jogo original). Não veste armadura nem escudo e não expulsa mortos-vivos (Faiths & Avatars).

**BG3 / 5ª edição.** Par de lá: [Life Domain, que lá é o de Ilmater](https://bg3.wiki/wiki/Life_Domain). O que dá: 1: cura 2 mais o círculo da magia a mais; 2: cura 3 por nível em aliados; 6: quem cura outro recupera 2 mais o círculo; 8: dano radiante no golpe. Não entra: estes poderes já são os do clérigo puro nestas fichas, e a dele tem onze, com Fôlego do mártir (dobra os pontos de vida) no lugar da cura em massa. Lá o domínio também dá armadura pesada, o contrário do voto de pobreza dele.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Toque da Dor | 1 vez por dia, a primeira criatura que acertar perde 2 de Força e 2 de Destreza por 10 rodadas. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Resistência de Ilmater | 1 vez por dia, +6 de Constituição em quem tocar, por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Tirar medo e dor | 3 vezes por dia, tira medo e atordoamento de quem tocar. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Ilmater_(FA)) | remove medo por toque e anula magia de dor ou desespero, em si e em mais 2 por dia | dor, no motor, é atordoamento; ele e mais dois são 3 usos | 161 e a cura do 45 | não |
| 1 | Mãos limpas | +2 nas salvaguardas contra veneno e morte; imune a doença. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05555.htm) | sacerdote da Cura: +2 contra todo veneno e doença | doença no jogo quase não tem salvaguarda: o +2 vira imunidade | 33 e 101 do 78 | não |
| 1 | Voto de pobreza | Não veste armadura nem escudo e não expulsa mortos-vivos. Em troca, a classe de armadura dele é 6 no nível 1, 5 no 3, 4 no 6, 3 no 9, 2 no 12, 1 no 15 e 0 no 18, e ainda melhora 1 ponto no 6, no 8, no 12, no 16 e no 18. Capacete, anel e manto somam. Conversão nossa: no livro o voto proíbe todo item mágico e dá mais que armadura. | [D&D 3.5 (SRD)](https://www.dndtools.org/feats/book-of-exalted-deeds--52/vow-of-poverty--3081/) | preço: Faiths & Avatars, Ilmater (https://adnd2e.fandom.com/wiki/Ilmater_(FA)): nenhuma armadura e não expulsa. Voto: +4 na CA no 1, +5 no 3 e +1 a cada 3 níveis; deflexão +1 no 6, +2 no 12 e +3 no 18; armadura natural +1 no 8 e +2 no 16 | C8: +4 sobre 10 vira CA 6. Só a parte da CA, porque aqui ele continua podendo usar item mágico; escudo proibido junto é leitura nossa | 181 dos tipos 2 e 12, 144 do botão 6, 0 com base e com soma | não |
| 3 | Força do mártir | 1 vez por dia, +1 em Força, Destreza e Constituição a cada 3 níveis, até +6, por 1 rodada por nível. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Draw_Upon_Holy_Might_(Priest_Spell)) | canaliza a força sagrada 1 vez por dia, sem o descanso que a magia cobra; +1 num atributo a cada 3 níveis, até +6 | o livro sobe um atributo só; aqui sobem os três da magia que o jogo já tem com este nome | 171 com a Utilizar Poder Sagrado do jogo | não |
| 5 | Favor de Ilmater | 1 vez por dia, tira de um aliado dor, encanto, confusão, sono e debilidade, e impede por 1 turno. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Favor_of_Ilmater_(Priest_Spell)) | tira dor, encanto, hipnose, confusão e desmaio, por 1 turno por nível | igual à ficha do Paladino de Ilmater: 1 turno só | 101 para cada estado, mais as curas | não |
| 7 | Fôlego do mártir | 1 vez por dia, dobra os pontos de vida de quem ele toca e dá +2 nas salvaguardas, por 1 rodada mais 1 por nível. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Endurance_of_Ilmater_(Priest_Spell)) | dobra os pontos de vida, os falsos se perdem primeiro; +2 nas salvaguardas | igual ao livro | 18 com o dobro, 33 a 37 | não |
| 9 | Raio de Dor | 1 vez por dia, à distância. A cada salvaguarda contra feitiço que falha, a vítima perde 1 ponto de vida por nível dele e fica atordoada: 2 rodadas na primeira (-5), mais 1 na segunda (-4) e mais 1 na terceira (-3). A primeira que passa encerra: 1d4+1 de dano e, por 1 rodada, metade do movimento, -2 para acertar e feitiços 3 pontos mais lentos. Morto-vivo e golem não sentem. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Blast_of_Pain_(Priest_Spell)) | os mesmos números; magia de 5º círculo própria de Ilmater, 10 jardas por nível, conjuração 5; quem passa do nível 10 ganha +1 na salvaguarda por nível a mais | no livro é magia; aqui é poder nato, no nível em que o clérigo chega ao 5º círculo. O +1 por nível do alvo não entra: na dificuldade máxima ninguém falharia | 326 com salvaguarda, 45, 12 e a próxima rolagem atrasada; 206 separa quem falhou de quem passou | não |
| 12 | A dor passa por ele | Imune a atordoamento. | [AD&D 2ª edição](https://adnd2e.fandom.com/wiki/Ilmater_(FA)) | no 12, um servo de Ilmater sente a dor no lugar dele | dor, no motor, é atordoamento | 101 do 45 | não |

**Em aberto:**
- Fôlego do mártir: o mesmo cuidado do paladino: o fim do prazo não pode matar.

**Ficou de fora:**
- Jejum e poções (o mesmo livro, 1 e 7): o jogo não tem fome, e poção já se compra.
- Tomar para si o dano do outro (Favor de Ilmater, segunda forma): o motor não passa ferida de uma pessoa para outra.

## Sacerdote de Lathander (`LATHANDER`, clérigo): proposta

O amanhecer contra o que é da noite: o melhor contra mortos-vivos, e a luz dele fere todo inimigo em volta.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só bom ou neutro (jogo original).

**BG3 / 5ª edição.** Entrou: Radiância do Amanhecer (nível 2; lá, 2d10 mais o nível em inimigos a até 9 metros, metade com Constituição). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Mão do amanhecer | Expulsa mortos-vivos como se tivesse 2 níveis a mais. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Renovação de Lathander | 1 vez por dia, cura 2 pontos de vida por nível em quem tocar. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Imobilizar Mortos-Vivos | 1 vez por dia, mais 1 a cada 5 níveis. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |
| 1 | Bênção de Lathander | 1 vez por dia, mais 1 a cada 10 níveis: +1 para acertar, no dano e nas salvaguardas, 1 ataque a mais e nenhum dreno de nível, por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |
| 1 | Vida que não se drena | Imune a dreno de nível. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05540.htm) | sacerdote do Amanhecer: passa sempre na salvaguarda contra dreno de nível de morto-vivo | quase todo dreno do jogo vem sem salvaguarda: passar sempre vira imunidade | 101 do 216 | não |
| 2 | Radiância do Amanhecer | 3 vezes por dia, 2d10 mais 1 por nível em todo inimigo a até 9 metros, metade com salvaguarda contra morte. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Radiance_of_the_Dawn) | 2d10 mais o nível em inimigos a até 9 metros, metade com Constituição | C1, C2 e C16 | 12 (dano mágico) em área só de inimigos, uma forma por nível | não |

**Em aberto:**
- Radiância do Amanhecer: no 1º jogo, três por dia limpam sala: medir no 2 e no 5.

**Ficou de fora:**
- Carruagem de fogo (Complete Priest's Handbook, 10): o jogo não tem montaria nem voo.
- Arco no lugar de clava, sem armadura e com d6 de vida (o mesmo livro): o jogo original não cobra isso; cobrar só dele o deixaria atrás de todos.
- Somar a Sabedoria aos truques (Baldur's Gate 3, 8): a 2ª edição não tem truque.
- Poder próprio deste deus em Faiths & Avatars: o livro ainda não foi lido para ele. Se der poder melhor que o do tema, troca.

## Sacerdote de Mask (`OHMASK`, clérigo): proposta

O sacerdote dos ladrões: engana, some, e faz o ladrão do grupo sumir melhor.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Nunca bom, nem leal e neutro (jogo original).

**BG3 / 5ª edição.** Entrou: Bênção do trapaceiro (nível 1; lá, um aliado por vez tem vantagem em furtividade, até o descanso longo); Duplicata (nível 2; lá, ilusão por 10 turnos; a até 3 metros dela os aliados atacam com vantagem); Manto de sombras (nível 6; lá, gasta uma carga e some na penumbra); Golpe divino (nível 8; lá, uma vez por turno, 1d8 a mais). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Dedos de Mask | +5 em Esconder-se, Silêncio e Bater Carteiras. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Bênção do trapaceiro | Um aliado tocado ganha +25 em Esconder-se e Silêncio até descansar. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Blessing_of_the_Trickster) | um aliado por vez tem vantagem em furtividade, até o descanso longo | C1 e C13: 5 em 20 são 25 em 100; um por vez | 275 e 59, por 8 horas | não |
| 1 | Sugestão | 3 vezes por dia, um inimigo luta por ele por 5 rodadas, salvo com salvaguarda contra feitiço. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05567.htm) | sacerdote de Trapaça: sugestão, 3 vezes por dia, num alvo por vez se valer em combate | a sugestão falada vira mudar de lado, como na ficha do Bardo | 5, com prazo | não |
| 2 | Duplicata | 3 vezes por dia, uma ilusão dele por 10 rodadas: aliados a até 3 metros dela ganham +5 para acertar, e o inimigo pode atacá-la. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Invoke_Duplicity) | ilusão por 10 turnos; a até 3 metros dela os aliados atacam com vantagem | C1, C13 e C16 | 67 com uma imagem sem ataque, e 278 em área que se repete | não |
| 6 | Manto de sombras | 3 vezes por dia, fica invisível por 10 rodadas ou até atacar. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Trickery_Domain) | gasta uma carga e some na penumbra | C1 e C16; o motor não mede penumbra ao lançar: vale em qualquer luz | 20 | não |
| 8 | Golpe divino | Cada golpe de arma dele causa 1d8 a mais de veneno. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Trickery_Domain) | uma vez por turno, 1d8 a mais | C1; o sacerdote tem 1 ataque por rodada, então por golpe e por turno dão no mesmo | 248 com 12 (veneno) | não |

**Em aberto:**
- Bênção do trapaceiro: sacerdote sem classe de ladrão não tem o botão de esconder-se: o poder é para o ladrão do grupo, e o +5 de hoje só serve a quem é clérigo e ladrão.
- Sugestão: no nível 1, três por dia é muito: medir contra o Encantar Pessoa do domínio.
- Duplicata: quem fica perto da ilusão tem de receber uma vez só, sem somar a cada rodada.
- Golpe divino: com Velocidade são dois golpes: medir.

**Ficou de fora:**
- Mudar de forma (Complete Priest's Handbook, 8): três bichos comuns no 8 não fazem nada por um sacerdote de cota de malha.
- Achar porta secreta (o mesmo livro, 1): Achar Armadilhas do jogo já é do ladrão que anda com ele.
- Poder próprio deste deus em Faiths & Avatars: o livro ainda não foi lido para ele. Se der poder melhor que o do tema, troca.

## Sacerdote de Oghma (`OHOGHMA`, clérigo): proposta

O que sabe tudo: identifica, convence, e ninguém lhe confunde a cabeça.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só tendência com um lado neutro (jogo original).

**BG3 / 5ª edição.** Par de lá: [Knowledge Domain, que lá é mesmo o de Oghma](https://bg3.wiki/wiki/Knowledge_Domain). O que dá: 1: proficiência dobrada em dois saberes; 2: proficiência em todas as perícias de um atributo; 6: ler pensamentos e falar com animais; 8: Sabedoria no dano do truque. Não entra: são testes de conversa e de perícia que a saga não faz, e truque não existe na 2ª edição. O Saber de Oghma (+5) e a Língua de todos já fazem esse papel.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Saber de Oghma | +5 de Conhecimento. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Identificar | 1 vez por dia, por 1 turno, abrir a descrição de um objeto o identifica. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Sugestão | 3 vezes por dia, um inimigo luta por ele por 5 rodadas, salvo com salvaguarda contra feitiço. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05561.htm) | sacerdote de Literatura: sugestão, 3 vezes por dia, num alvo por vez se valer em combate | a sugestão falada vira mudar de lado, como na ficha do Bardo | 5, com prazo | não |
| 1 | Palavra que acalma | 3 vezes por dia, tira medo e fúria de um aliado. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05561.htm) | sacerdote de Literatura: 3 vezes por dia desfaz um medo ou uma fúria, ou acalma uma multidão | a multidão fica de fora: no jogo ela é conversa | 161 e a cura do 3 (fúria) | não |
| 1 | Mente firme | Imune a confusão e a debilidade mental. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05589.htm) | sacerdote da Sabedoria: passa sempre na salvaguarda contra confusão e debilidade mental | passar sempre contra o que não fere é não sofrer nada | 101 do 128 e do 76 | não |
| 5 | Língua de todos | +1 de Conhecimento por nível, do 5 em diante. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05561.htm) | uma língua nova por nível, do 1 ao 8 | língua não existe no jogo; vira o Conhecimento que lê objeto escrito em qualquer uma | 21, uma forma por nível | não |

**Em aberto:**
- Sugestão: no nível 1, três por dia é muito: medir contra o Encantar Pessoa do domínio.
- Língua de todos: o motor já dá Conhecimento por nível a cada classe: conferir quanto dá ao clérigo antes de somar.

**Ficou de fora:**
- Ver o futuro (Complete Priest's Handbook, Wisdom, 8): é o mestre quem conta a visão; o jogo não tem mestre.
- Inspirar Medo (o mesmo livro, 5): não é papel do deus do saber, e três sacerdotes já o têm.
- Ler pensamentos, falar com animais e saber das eras (Baldur's Gate 3, 2 e 6): são testes de conversa.
- Poder próprio deste deus em Faiths & Avatars: o livro ainda não foi lido para ele. Se der poder melhor que o do tema, troca.

## Sacerdote de Selûne (`OHSELUNE`, clérigo): proposta

A lua sobre o grupo: ninguém dele fica preso, a magia escorrega, e ele enxerga no escuro.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só bom sem ser leal, ou caótico e neutro (jogo original).

**BG3 / 5ª edição.** Par de lá: [Life Domain e Knowledge Domain, os dois que lá ela tem](https://bg3.wiki/wiki/Life_Domain). O que dá: Vida, 1: cura 2 mais o círculo da magia a mais; 2: cura 3 por nível em aliados; 6: quem cura outro recupera 2 mais o círculo; 8: dano radiante no golpe. Não entra: estes poderes de cura já são os do clérigo puro nestas fichas (Discípulo da Vida, Preservar a Vida, Curandeiro abençoado), e o papel dela é a lua (nada a prende, a magia escorrega). O Conhecimento são testes de conversa.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Liberdade de Selûne | 1 vez por dia, Ação Livre em quem tocar, por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Escudo da Lua | 1 vez por dia, +15% de resistência à magia em quem tocar, por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Olhos da lua | Enxerga no escuro. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05568.htm) | sacerdote da Lua: visão de calor como a do elfo | igual ao livro | 63 | não |
| 1 | Sugestão | 3 vezes por dia, um inimigo luta por ele por 5 rodadas, salvo com salvaguarda contra feitiço. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05568.htm) | sacerdote de Lua: sugestão, 3 vezes por dia, num alvo por vez se valer em combate | a sugestão falada vira mudar de lado, como na ficha do Bardo | 5, com prazo | não |
| 5 | Inspirar Medo | 2 vezes por dia, os inimigos num cone de 18 metros à frente dele fogem por 1 rodada por nível, salvo com salvaguarda contra feitiço. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05568.htm) | sacerdote de Lua: como a magia de medo do 4º círculo de mago, 2 vezes por dia | igual ao livro; a salvaguarda segue a C2 | 24, com a magia de medo que já existe | não |

**Em aberto:**
- Sugestão: no nível 1, três por dia é muito: medir contra o Encantar Pessoa do domínio.

**Ficou de fora:**
- Carruagem de fogo (Complete Priest's Handbook, 10): o jogo não tem montaria nem voo.
- Domínio do Conhecimento (Baldur's Gate 3): lá Selûne o divide com Oghma, e os poderes dele são testes de conversa.
- Poder próprio deste deus em Faiths & Avatars: o livro ainda não foi lido para ele. Se der poder melhor que o do tema, troca. Este é um dos dois sacerdotes que mais precisam.

## Sacerdote de Talos (`TALOS`, clérigo): proposta

A tempestade em pé. Quem o golpeia leva o raio de volta, e os raios dele batem mais forte.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só mau sem ser leal, ou caótico e neutro (jogo original).

**BG3 / 5ª edição.** Entrou: Ira da tempestade (nível 1; lá, reação: 2d8 de raio ou trovão em quem o ataca, metade com salvaguarda); Ira destrutiva (nível 2; lá, gasta uma carga e o dano de raio ou trovão sai no máximo); Golpe divino (nível 8; lá, uma vez por turno, 1d8 a mais). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Pele de tempestade | 25% de resistência a eletricidade. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Golpe Destruidor | 1 vez por dia, +2 para acertar e no dano por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Raio | 1 vez por dia, mais 1 a cada 5 níveis. | [jogo original](https://regalgoblins.com/2erules/) | sacerdote do Relâmpago: chama o relâmpago 1 vez por dia desde o 1 | números do jogo original | já existe | sim |
| 1 | Escudo das Tempestades | 1 vez por dia, mais 1 a cada 10 níveis: nem eletricidade, nem fogo, nem frio, nem projétil comum, por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |
| 1 | Ira da tempestade | 1 vez por rodada, quem o golpear de perto leva 2d8 de eletricidade, metade com salvaguarda contra feitiço. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Wrath_of_the_Storm) | reação: 2d8 de raio ou trovão em quem o ataca, metade com salvaguarda | C1 e C21 | 232, na condição de ter sido ferido | não |
| 2 | Ira destrutiva | 3 vezes por dia, por 1 rodada, o dano de eletricidade dele sobe 70%. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Destructive_Wrath) | gasta uma carga e o dano de raio ou trovão sai no máximo | C1 e C16; o máximo do d6 é 6 sobre a média de 3,5: 71% | 332 na eletricidade, por 1 rodada | não |
| 5 | Inspirar Medo | 2 vezes por dia, os inimigos num cone de 18 metros à frente dele fogem por 1 rodada por nível, salvo com salvaguarda contra feitiço. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05583.htm) | sacerdote de Trovão: como a magia de medo do 4º círculo de mago, 2 vezes por dia | igual ao livro; a salvaguarda segue a C2 | 24, com a magia de medo que já existe | não |
| 8 | Golpe divino | Cada golpe de arma dele causa 1d8 a mais de eletricidade. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Tempest_Domain) | uma vez por turno, 1d8 a mais | C1; o sacerdote tem 1 ataque por rodada, então por golpe e por turno dão no mesmo | 248 com 12 (eletricidade) | não |

**Em aberto:**
- Ira da tempestade: no nível 1 mata quase tudo que o bate: medir; se passar, sobe de nível, não de dado.
- Golpe divino: com Velocidade são dois golpes: medir.

**Ficou de fora:**
- Empurrar 3 metros com raio (Baldur's Gate 3, 6): empurrão neste motor joga gente para fora do mapa andável.
- Fúria de guerreiro (Complete Priest's Handbook, Thunder): é o poder do sacerdote de Tempus.
- Poder próprio deste deus em Faiths & Avatars: o livro ainda não foi lido para ele. Se der poder melhor que o do tema, troca.

## Sacerdote de Tempus (`OHTEMPUS`, clérigo): proposta

O sacerdote que luta na primeira fila e leva os guerreiros do grupo à fúria.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só caótico ou neutro (jogo original).

**BG3 / 5ª edição.** Entrou: Sacerdote da guerra (nível 1; lá, 3 ataques a mais por dia como ação bônus; 4 no 5, 5 no 8 e 6 no 11); Golpe divino (nível 8; lá, uma vez por turno, 1d8 a mais). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma magia por dia em cada círculo, escolhida entre duas do deus, do 1 ao 17, fora as memorizadas. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/cleric.html) | uma magia de domínio em cada círculo que consegue lançar, além das outras | nenhuma: já é uma por círculo | inatas UVG, uma por círculo | sim |
| 1 | Força de Tempus | 1 vez por dia, +6 de Força em quem tocar, por 1 rodada por nível. | [jogo original](https://regalgoblins.com/2erules/) | poder que o Icewind Dale 2 dá ao clérigo deste deus | números do jogo original | já existe | sim |
| 1 | Poder Sagrado | 1 vez por dia, mais 1 a cada 5 níveis. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |
| 1 | Caos da Batalha | 1 vez por dia, mais 1 a cada 10 níveis: ajuda os aliados e atrapalha os inimigos a até 9 metros, por 1 turno; cresce a cada 6 níveis. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |
| 1 | Sacerdote da guerra | 3 vezes por dia, 1 ataque a mais por 1 rodada; 4 no 5, 5 no 8 e 6 no 11. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/War_Priest) | 3 ataques a mais por dia como ação bônus; 4 no 5, 5 no 8 e 6 no 11 | C1; igual ao livro | 1, por 1 rodada | não |
| 1 | Fúria de batalha | 3 vezes por dia, um guerreiro, paladino ou patrulheiro do grupo ganha +2 para acertar e no dano, e não sente medo, por 6 turnos. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05587.htm) | sacerdote de Guerra: leva um guerreiro à fúria, +2 no ataque e no dano, 6 turnos; ele não foge enquanto houver inimigo | quantos quiser por dia, um por rodada, vira 3: é o que cabe num grupo | 278, 73 e 101 do 24 | não |
| 5 | Inspirar Medo | 2 vezes por dia, os inimigos num cone de 18 metros à frente dele fogem por 1 rodada por nível, salvo com salvaguarda contra feitiço. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05587.htm) | sacerdote de Guerra: como a magia de medo do 4º círculo de mago, 2 vezes por dia | igual ao livro; a salvaguarda segue a C2 | 24, com a magia de medo que já existe | não |
| 8 | Golpe divino | Cada golpe de arma dele causa 1d8 a mais de dano da própria arma. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/War_Domain) | uma vez por turno, 1d8 a mais | C1; o sacerdote tem 1 ataque por rodada, então por golpe e por turno dão no mesmo | 248 com 12 (esmagamento) | não |

**Em aberto:**
- Golpe divino: com Velocidade são dois golpes: medir.

**Ficou de fora:**
- Golpe guiado e a bênção em aliado (Baldur's Gate 3, 2 e 6): ficam com Tyr; os dois deuses dividem o mesmo domínio.
- Poder próprio deste deus em Faiths & Avatars: o livro ainda não foi lido para ele. Se der poder melhor que o do tema, troca.

## Sacerdote de Tyr (`OHTYR`, clérigo): proposta

A mão da justiça: acerta quando não pode errar, e ninguém do lado dele perde a coragem.

Paga com: Só armas de contusão (Player's Handbook e jogo original). Só leal e bom, neutro e bom ou leal e neutro (jogo original).

**BG3 / 5ª edição.** Entrou: Golpe guiado (nível 2; lá, gasta uma carga e soma 10 à jogada de ataque); Bênção do deus da guerra (nível 6; lá, dá os +10 ao ataque de um aliado próximo); Golpe divino (nível 8; lá, uma vez por turno, 1d8 a mais). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Expulsar Mortos-Vivos | Afasta mortos-vivos e, com nível bastante, destrói. | [jogo original](https://regalgoblins.com/2erules/SP/DD02953.htm) | os clérigos afastam mortos-vivos e, ao subir, destroem alguns | nenhuma: já é a regra da 2ª edição | tabela do jogo | sim |
| 1 | Magias de domínio | Uma por dia em cada círculo, fora as memorizadas. 1: Proteção contra o Mal ou Armadura de Fé. 3: Ajudar ou Martelo Espiritual. 5: Proteção contra o Mal, Raio de 3 m. 7: Golpe Sagrado ou Poder Sagrado. 9: Golpe de Fogo ou Imobilizar Monstro. 11: Barreira de Lâminas. 13: Palavra Sagrada ou Palavra de Poder: Cegar. 15: Aura Sagrada ou Palavra de Poder, Atordoar. 17: Invocar Monstro IX ou Palavra de Poder, Matar. | [D&D 3.5 (SRD)](https://cayzle.com/3Esrd/clericDomains.html) | domínios do Bem e da Guerra: essas magias, no mesmo círculo; Armadura de Fé e Imobilizar Monstro vêm da Guerra do Baldur's Gate 3 (1 e 9) | só magia que o jogo já tem; onde ele não tem o segundo par (3º e 6º círculos), fica uma só | molde do dominios_iwd2.tpa: sppr107/sppr111, sppr201/sppr213, sppr408, sppr313/sppr412, sppr503/spwi507, sppr603, sppr710/spwi815, sppr745/spwi715, sppr762/spwi912; as de mago pela cópia uvw | não |
| 1 | Exaltação | 1 vez por dia, mais 1 a cada 5 níveis: tira e impede medo, sono, confusão e debilidade em quem tocar, por 1 turno. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |
| 1 | Graça Divina | 1 vez por dia, mais 1 a cada 10 níveis: +1 para acertar e no dano a cada 3 níveis, por 2 rodadas. | [jogo original](https://regalgoblins.com/2erules/) | poder do sacerdote no jogo original | números do jogo original | já existe | sim |
| 2 | Golpe guiado | 3 vezes por dia, +10 para acertar por 1 rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Guided_Strike) | gasta uma carga e soma 10 à jogada de ataque | C1 e C16 | 278, por 1 rodada | não |
| 3 | Inspirar Medo | 2 vezes por dia, os inimigos num cone de 18 metros à frente dele fogem por 1 rodada por nível, salvo com salvaguarda contra feitiço. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CPrH/DD05557.htm) | sacerdote de Justiça: como a magia de medo do 4º círculo de mago, 2 vezes por dia | igual ao livro; a salvaguarda segue a C2 | 24, com a magia de medo que já existe | não |
| 6 | Bênção do deus da guerra | O Golpe guiado também pode ir num aliado a até 9 metros. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/War_Domain) | dá os +10 ao ataque de um aliado próximo | C1; gasta os mesmos 3 usos | o alvo da magia do Golpe guiado passa a ser qualquer aliado | não |
| 8 | Golpe divino | Cada golpe de arma dele causa 1d8 a mais de dano da própria arma. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/War_Domain) | uma vez por turno, 1d8 a mais | C1; o sacerdote tem 1 ataque por rodada, então por golpe e por turno dão no mesmo | 248 com 12 (esmagamento) | não |

**Em aberto:**
- Magias de domínio: ele ficou sem domínio porque os pares dos outros nove vieram do Icewind Dale 2, e lá não há Tyr; confirmar no cenário dos Reinos (3.5) que Bem e Guerra são domínios dele: rodada 12 do Duet.
- Golpe divino: com Velocidade são dois golpes: medir.

**Ficou de fora:**
- Perceber mentira 3 vezes por dia (Complete Priest's Handbook, 1): conversa do jogo não pergunta por isso.
- Ataques a mais do Sacerdote da Guerra (Baldur's Gate 3, 1): ficam com Tempus; os dois deuses dividem o mesmo domínio.
- Poder próprio deste deus em Faiths & Avatars: o livro ainda não foi lido para ele. Se der poder melhor que o do tema, troca.

## Transmutador (`TRANSMUTER`, mago): proposta

Mago que muda o corpo, o seu e o dos outros. O mais versátil: cresce em atributo e troca de resistência a cada dia.

Paga com: Não aprende nem lança Abjuração nem Necromancia (jogo original). -15% para aprender de outras escolas (jogo original).

**BG3 / 5ª edição.** Entrou: Pedra do transmutador (nível 6; lá, no 6, faz uma pedra que dá a quem a leva: visão no escuro, +3 m de passo, resistência a um elemento ou proficiência em Constituição; uma só por vez). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Alteração | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03398.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Punho telecinético | 1d4 de impacto mais metade do nível num inimigo a até 9 metros; metade se passar na salvaguarda contra feitiço. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/transmutation/) | 1d4 + 1 a cada 2 níveis, toque à distância a 30 pés; 3 + Inteligência por dia | C6 e C15 | 12 (impacto) | não |
| 5 | Reforço físico | A cada descanso escolhe Força, Destreza ou Constituição: +1, e +2 do 15 em diante. No 20, dois atributos. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/transmutation/) | +1 num atributo físico, mais 1 a cada 5 níveis até +5 no 20; no 20 vale para dois; troca-se a cada dia | C5: a metade, para baixo; por isso começa no 5 | 214 (menu) que aplica 44, 15 ou 10 até o descanso | não |
| 6 | Pedra do transmutador | 1 vez por dia dá a si ou a um aliado, até o descanso, um destes: visão no escuro, passo um terço mais rápido, ou 50% de resistência a ácido, frio, fogo ou eletricidade. Um de cada vez. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Transmutation_School) | no 6, faz uma pedra que dá a quem a leva: visão no escuro, +3 m de passo, resistência a um elemento ou proficiência em Constituição; uma só por vez | C1 e C3; 3 m sobre os 9 m de passo são um terço; a proficiência em Constituição não entra, para não repetir o poder do abjurador | 214 (menu) que aplica 63, 176, 27, 28, 29 ou 30 | não |
| 8 | Mudar de forma | Transmutar Lançador como poder nato, 1 vez por dia, por 1 rodada por nível. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/transmutation/) | no 8, muda de forma como beast shape II ou elemental body I, por rodadas por dia iguais ao nível; melhora no 12 | C1; as rodadas soltas viram um uso só; as formas são as da magia do jogo | a SPWI416 como poder nato | não |
| 11 | Corpo que não muda | A salvaguarda contra Alteração sobe de +2 para +3. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03398.htm) | +2 no 8 e +3 no 11, também contra varinha de metamorfose | o +2 o jogo já dá; entra só o que falta | 346 na escola de Alteração | não |

**Em aberto:**
- Mudar de forma: as formas da magia não crescem: ver se servem no 20 e no 30.

**Ficou de fora:**
- Alquimia que rende em dobro (BG3, 2): o jogo não tem alquimia.
- Virar pássaro e voar (BG3, 10): o mapa não tem altura.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Vingador (`BEAST_FRIEND`, druida): proposta

Druida que ataca com magia de mago e formas venenosas. Tem de ser o druida que mais fere com magia, e pagar em corpo.

Paga com: Nenhuma armadura acima de couro (jogo original; é também a regra do druida no livro). -2 em Força e Constituição na criação (jogo original). O livro não tem esta pena, só -1 de reação: fica, porque sem ela o vingador teria tudo do druida comum e mais, sem pagar nada.

**BG3 / 5ª edição.** Entrou: Recuperação natural (nível 2; lá, no 2, recupera espaços de magia fora de combate, com 1 carga; 2 no 3, 3 no 5, 4 no 7, 5 no 9 e 6 no 11); Passo da terra (nível 6; lá, no 6, terreno difícil não atrasa e há vantagem contra plantas mágicas que prendem); Proteção da natureza (nível 10; lá, no 10, imune a veneno e doença, e elementais e fadas não o encantam nem amedrontam). Conta e link na tabela.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Magia da terra ferida | Ganha uma magia de mago por círculo, 1 vez por dia cada: Esfera Cromática no 1, Teia no 3, Raio no 5, Invisibilidade Melhorada no 7, Caos no 9 e Cadeia de Raios no 11. | [jogo original](https://bg3.wiki/wiki/Circle_of_the_Land) | círculo da Terra: do 3 ao 9, magias fora da lista do druida sempre prontas, entre elas Teia, Raio e Invisibilidade Maior | fica a lista do jogo original; o círculo da Terra só confirma que druida com magia de mago é regra de livro | 171 (SPDR101 a SPDR601) | sim |
| 1 | Arma a mais | Um ponto de perícia de arma a mais na criação, em arma que o druida possa usar. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CDH/DD05047.htm) | uma perícia de arma a mais, em qualquer uma que o ramo dele permita | nenhuma | 214 e 233, uma vez; a provar | não |
| 2 | Recuperação natural | 1 vez por dia, fora de combate, recupera magias gastas cujos círculos somem até 1; 2 no 3, 3 no 5, 4 no 7, 5 no 9 e 6 no 11. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | no 2, recupera espaços de magia fora de combate, com 1 carga; 2 no 3, 3 no 5, 4 no 7, 5 no 9 e 6 no 11 | C1 | 261 tipo 1 (sacerdote), um feitiço por degrau | não |
| 6 | Passo da terra | Teia, Enredar e Graxa não o prendem. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | no 6, terreno difícil não atrasa e há vantagem contra plantas mágicas que prendem | C1; terreno difícil vira as três magias que prendem no chão | 101 e 206 | não |
| 7 | Formas do vingador | Aranha Espada, Filhote de Serpe e Salamandra de Fogo, além das formas do druida; mais 1 uso de cada no 19. | [jogo original](https://regalgoblins.com/2erules/CDH/DD05047.htm) | não existe no livro do kit: é do Baldur's Gate 2 | fica o do jogo original | 111 e 146 (SPCL632 a SPCL634) | sim |
| 10 | Proteção da natureza | Imune a veneno e doença; seres elementais e fadas não o encantam nem amedrontam. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | no 10, imune a veneno e doença, e elementais e fadas não o encantam nem amedrontam | C1; a imunidade a veneno já vem no 9, para todo druida, do Icewind Dale | 101 e 173 (CDIDRPS); encanto e medo por raça a provar | parcial |

## Xamã (`SHAMAN`, xamã): proposta

Quem fala com os espíritos: chama-os dançando e, uma vez por dia, cada tipo deles lhe deve um favor.

Paga com: Só armadura de couro ou pele, e escudo pequeno (jogo original). Aprende poucas magias, como o feiticeiro (jogo original).

**BG3 / 5ª edição.** Par de lá: [nenhuma: não há xamã entre as classes](https://bg3.wiki/wiki/Classes). O que dá: a lista de classes de lá não o traz. Não entra: não há o que converter. As fontes são o Spells & Magic e o Complete Book of Humanoids.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Dança Xamânica | Enquanto dança, 35% mais 2% por nível, a cada rodada, de vir um espírito lutar por ele. | [jogo original](https://regalgoblins.com/2erules/) | chama espírito cantando e dançando: 10% por nível, até 90% | números do jogo original | já existe | sim |
| 1 | Magias de espírito | Uma magia só dele a cada círculo: Espírito Guardião no 1, Névoa no 4, Clareza no 6, Fogo Espiritual no 8, Chamar Espírito no 10, Prisão no 12 e Portal do Éter no 14. | [jogo original](https://regalgoblins.com/2erules/) | cada espírito empresta magias que não são da lista do xamã | números do jogo original | já existe | sim |
| 1 | Olho para a ilusão | Detectar Ilusão: 20% e mais 4% por nível, até 100% no 20. | [jogo original](https://regalgoblins.com/2erules/) | só o xamã enxerga os espíritos | números do jogo original | já existe | sim |
| 1 | Favor do espírito menor | 1 vez por dia, à escolha: Oração, do antepassado, ou Invocar Animais I, do bicho. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03427.htm) | espírito menor desde o 1: o do morto lança oração, o do animal chama animais | a dança de 1 turno com chance de falhar vira 1 uso por dia que não falha; o número de espíritos vira escolha entre os dois tipos | 214 (escolha) sobre as magias que já existem | não |
| 5 | Favor do espírito maior | 1 vez por dia, à escolha: Invocar Animais II, ou correr como o bicho, o dobro da velocidade por 1 turno. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03427.htm) | espírito maior no 5: chama animais mais fortes ou empresta o passo do animal | a mesma do favor menor; o passo do lobo é o dobro do de uma pessoa a pé | 214 sobre Invocar Animais II e 126 | não |
| 9 | Favor do grande espírito | 1 vez por dia, à escolha: Levantar os Mortos, do herói da tribo, ou Invocar Animais III, do Grande Bicho. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03427.htm) | grande espírito no 9: o do morto levanta os mortos, o do animal chama os mais fortes | a mesma do favor menor | 214 sobre as magias que já existem | não |

**Em aberto:**
- Favor do espírito menor: Oração é de 3º círculo: no nível 1 é forte, mas é uma por dia.

**Ficou de fora:**
- Expulsar mortos-vivos (Spells & Magic, se for bom): os espíritos já são a resposta dele, e a tabela do motor é por classe.
- Favores dos espíritos da natureza (o mesmo livro): vinte magias, metade sem par no jogo, e o favor só vale no lugar do espírito.
- Poderes de espírito do Pathfinder (hexes, espírito errante, espírito verdadeiro): só o quadro de níveis foi lido, não o texto de cada um.
- Reencarnar no 9 (Complete Book of Humanoids): Levantar os Mortos já faz isso sem trocar a raça.
- Baldur's Gate 3 não tem xamã.

## Sem ficha ainda

nenhuma

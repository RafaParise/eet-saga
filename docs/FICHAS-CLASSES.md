# Fichas das classes e kits (P319, P322 a P325)

Gerado por `python3 ferramentas/fichas_classes.py --md`; não editar à mão. Dados: `docs/fichas-classes.json`.
**Proposta não é jogo:** só está no jogo o que diz *sim* na última coluna. Os livros foram lidos em cópia digital, que dá a seção e não a página impressa.

Com ficha: 15. Sem ficha: 45.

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

## Abjurador (`ABJURER`, mago): proposta

Mago que protege a si e aos seus. Nenhum outro mago faz a equipe inteira apanhar menos; em troca fica sem Alteração e sem Ilusão.

Paga com: Não aprende nem lança Alteração nem Ilusão (jogo original). -15% para aprender de outras escolas (jogo original).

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

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Adivinhação | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03393.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Pressentimento | Nunca é pego de surpresa: não sofre golpe pelas costas. Lança mais rápido: 1 no 1, 2 no 8, 3 no 12, 4 no 16 e 5 no 20. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/) | sempre age na rodada de surpresa; iniciativa + metade do nível, mínimo 1 | C4: metade da metade, nível / 4. O livro da 2ª edição (Spells & Magic, magia rápida) dá só 1: se o juiz mostrar que 5 domina os outros magos, fica 1 | 292 e 189. Soma com o Robe de Vecna: medir | não |
| 1 | Sorte do adivinho | Toca um aliado, ou a si: + metade do nível (mínimo 1) no ataque e nas salvaguardas por 1 rodada. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/) | toque; bônus de insight igual a metade do nível em ataque, perícia, atributo e salvaguarda, por 1 rodada; 3 + Inteligência por dia | C6. O +10 do nível 20 é grande, mas dura 1 rodada e gasta a ação do mago | 54 e 325 por 6 segundos | não |
| 2 | Presságio | 2 vezes por dia, 3 do nível 6 em diante: um inimigo à vista falha, ou um aliado passa, na próxima salvaguarda da rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divination_School) | dois dados sorteados no descanso, um terceiro no 6; trocam a rolagem de ataque ou de salvaguarda de alguém por perto | o motor não guarda dado sorteado: vira escolha entre os dois usos, com -10 ou +10 na salvaguarda, metade do d20, porque o dado sorteado nem sempre serve | 214 (escolha) e 325 com +10 ou -10 por 1 rodada | não |
| 10 | Terceiro olho | Enxerga no escuro e enxerga o invisível. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Divination_School) | no 10, visão no escuro e ver o invisível, uma vez por descanso cada | C1; permanente no lugar de uma vez por descanso, que na prática dura o dia inteiro | 63 e 193 | não |
| 11 | Achar armadilhas | 3 vezes por dia, como o feitiço de sacerdote. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03393.htm) | no 11, find traps até 3 vezes por dia | nenhuma | feitiço Achar Armadilhas como poder nato (só acha, não desarma) | não |
| 12 | Foco mental | Por 1 rodada por nível, Inteligência, Sabedoria ou Destreza vai a 18 (12 a 16), 19 (17 a 20), 20 (21 a 25), 21 (26 a 29) ou 22 (30); as outras duas caem 2. Vale para todo mago. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01372.htm) | Mental Focus, com teste que piora 2 a cada uso no dia | o teste (sucesso com 4 ou menos, mais o ajuste) vira 1 uso por dia que não falha | 19, 49 e 15 com valor fixo, escolhidos por 214 | não |
| 12 | Escultura de feitiço | Uma magia escolhida ganha 2 dados de dano, dobro da duração, dobro do alcance ou metade do tempo. Círculo máximo: 1º no 12, 2º no 15, 3º no 18, 4º no 21, 5º no 24, 6º no 27, 7º no 30. Vale para todo mago. | [AD&D 2ª edição](https://regalgoblins.com/2erules/HLC/DD01372.htm) | Spell Sculpting, com teste e objeto de 500 po por círculo | por decidir: o motor não multiplica alcance de magia pronta | cada magia precisaria de cópia esculpida: medir o trabalho antes de prometer | não |
| 14 | Mente fechada | Imune a sondagem: Conhecer Tendência e detecção não funcionam nele. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03393.htm) | no 14, imune a ESP, know alignment e clairaudience | nenhuma | 206 contra Conhecer Tendência e 69. Quase não aparece no jogo: vale pela regra, não pela força | não |

## Conjurador (`CONJURER`, mago): proposta

Mago dos aliados chamados: os dele ficam mais tempo em campo e os do inimigo somem.

Paga com: Não aprende nem lança Invocação, nem Adivinhação do 5º círculo em diante (jogo original). -15% para aprender de outras escolas (jogo original).

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Conjuração | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03392.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Encanto do invocador | Criatura que ele chama fica mais rodadas: metade do nível, no mínimo 1. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/conjuration/) | magia de invocar dura mais metade do nível em rodadas | C1; o invocado permanente do 20 não entra: o jogo limita invocados a cinco e a luta inteira passaria a ser deles | cada magia de invocar ganha, para quem tem o kit, a duração maior (177 e 67) | não |
| 1 | Dardo de ácido | 1d6 de ácido mais metade do nível num inimigo a até 9 metros; metade se passar na salvaguarda contra feitiço. A resistência a magia não o para. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/conjuration/) | 1d6 + 1 a cada 2 níveis, toque à distância a 30 pés, ignora resistência a magia; 3 + Inteligência por dia | C6 e C15 | 12 (ácido), sem dissipar nem resistir | não |
| 6 | Transposição | Teleporta-se a um ponto à vista, 1 vez por dia. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Conjuration_School) | no 6, teleporta ou troca de lugar com um aliado, 1 vez por descanso longo; volta ao lançar conjuração | C1; a troca de lugar e a recarga caem: o motor não faz nenhuma das duas | 124 (é o da Porta Dimensional, SPWI402) | não |
| 14 | Mandar embora | Dispensa criaturas invocadas pelo inimigo: até 10 dados de vida ao todo, cada uma com 5 ou menos. 3 vezes por dia. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03392.htm) | no 14, dispensa até 10 dados de vida de invocados, cada um até 5, 3 vezes por dia, à vista, com 1 rodada de concentração | o motor não soma dados de vida: até duas criaturas de 5 dados ou menos | 68, com condição de invocado e de nível | não |

**Em aberto:**
- Encanto do invocador: quantas magias são; medir antes de prometer.
- Transposição: o jogo tirou a Porta Dimensional do jogador porque ela pula portas e gatilhos da história: só entra se o mapa provar que não se pula nada.

**Ficou de fora:**
- Lançar sem componente material (Spells & Magic, 11): o jogo não cobra componente; não mudaria nada.
- Criar água (BG3, 2): sem uso no jogo.
- Concentração que o dano não quebra (BG3, 10): nesta regra a magia já lançada não depende de concentração.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Discípulo de dragão (`DRAGON_DISCIPLE`, feiticeiro): proposta

Feiticeiro que luta de perto: troca uma magia por círculo por corpo de dragão. Tem de ficar atrás do feiticeiro em magia e à frente dele em vida, armadura, dano corpo a corpo e resistência.

Paga com: Uma magia a menos por círculo por dia (jogo original).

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
| 10 | Sentido às cegas | Enxerga quem está invisível a 9 m. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | no 5, 30 pés; no 10, 60 pés | C1: 5 + 5 = 10 | 193 deixa mirar no invisível; o motor não limita por distância: conferir se não passa do livro | não |
| 11 | Garras do elemento | As garras contam como mágicas e somam 1d6 do elemento da cor. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/sorcerer/bloodlines/bloodlines-from-paizo/draconic-bloodline/) | mágicas no 5; 1d6 no 7; +1d6 do elemento no 11 | C1; o 1d6 do 7 fica de fora para não somar duas edições no mesmo dado | efeito na arma criada | não |
| 14 | Asas | Voa até um ponto à vista e ignora efeito de chão: enredar, gordura, terremoto. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | no 9 da classe de prestígio, voo na velocidade de andar | C1: 9 + 5 = 14. No BG3 o voo do feiticeiro é ir até um ponto, que é o que o motor sabe fazer | 124 (salto até o ponto) com o desenho das asas; 206 contra cada magia de chão. O motor não tem altura: voo contínuo não existe | não |
| 15 | Apoteose | Imune a sono, a paralisia e ao elemento da cor; +2 de Força, +1 de Carisma; enxerga no escuro. | [D&D 3.5 (SRD)](https://www.dandwiki.com/wiki/SRD:Dragon_Disciple) | no 10: modelo do meio-dragão, +4 Força, +2 Carisma, armadura natural +4, visão no escuro, imune a sono, paralisia e ao elemento | C1: 10 + 5 = 15; C5; C3. O componente de hoje dá no 16 | 101 (39, 109, 175, 185), 44, 6, 63 e a resistência a 100% | parcial |
| 17 | Sopro duas e três vezes | 2 vezes por dia no 17 e 3 no 20. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/sorcerer/bloodlines/bloodlines-from-paizo/draconic-bloodline/) | 1 vez no 9, 2 no 17, 3 no 20 | C1 | tabela da classe: ganha o feitiço de novo | não |

## Druida totêmico (`TOTEMIC_DRUID`, druida): proposta

Druida que chama e comanda animais. O espírito tem de segurar a linha de frente do começo ao fim da saga; quem o protege é a magia do druida.

Paga com: Não tem as formas do druida comum, só a do próprio totem (jogo original, afrouxado pelo livro, que dá as duas). A forma do totem não cura, e a ferida dela continua no corpo humano (Complete Druid's Handbook). O totem é escolhido uma vez e não muda.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Animal espiritual | Chama por 6 turnos um urso, lobo, leão ou cobra espiritual, 1 vez por dia e mais 1 a cada 5 níveis. Cresce no 3, 5, 7 e 10. | [jogo original](https://regalgoblins.com/2erules/CDH/DD05057.htm) | não existe no livro: é do Baldur's Gate 2 | fica o do jogo original | 67 (SPCL621) | sim |
| 1 | Forma do totem | Vira o animal do totem nível/3 + 1 vezes por dia: urso (CA 7, 3 ataques, 1d3/1d3/1d6), lobo (CA 7, 1 ataque, 1d4+1), leão (CA 5, 3 ataques, 1d4/1d4/1d10) ou cobra (CA 6, 1 ataque de 1 e veneno). | [AD&D 2ª edição](https://regalgoblins.com/2erules/CDH/DD05057.htm) | vira o totem, do tamanho de um rato ao de um urso, nível/3 (para baixo) + 1 vezes por dia, sem cura | nenhuma; os números são os do urso negro, lobo, leão e cobra venenosa do Monstrous Manual | 214 (escolha do totem, uma vez), depois 111 e 146 como nas outras formas | não |
| 1 | Fala dos bichos | Animais comuns e gigantes da espécie do totem não o atacam. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CDH/DD05057.htm) | conversa livremente com a espécie do totem, como na magia falar com animais | conversa não existe no motor: vira paz com a espécie | 177 por raça, em volta do druida; a provar | não |
| 2 | Aura do espírito | 1 vez por descanso, por 1 turno: cada aliado a até 9 metros ganha 5 pontos de vida temporários, mais 1 por nível do druida. | [D&D 5ª edição](https://dnd5e.wikidot.com/druid:shepherd) | no 2, espírito do urso: 5 + nível em vida temporária a cada criatura escolhida na aura, por 1 minuto | C1; o número fica igual: é menor que o de uma magia de cura do mesmo nível | 18 em área, com duração | não |
| 6 | Invocador poderoso | Todo animal que ele chama tem 2 pontos de vida a mais por dado de vida. | [D&D 5ª edição](https://dnd5e.wikidot.com/druid:shepherd) | no 6, feras e fadas chamadas por magia ganham 2 pontos por dado e golpes mágicos | C1; o golpe mágico já existe: os espíritos ferem como arma +4 ou +6 | 18 na ficha dos animais chamados por ele | não |
| 10 | Espírito guardião | Durante a aura, o animal chamado recupera metade do nível do druida por rodada. | [D&D 5ª edição](https://dnd5e.wikidot.com/druid:shepherd) | no 10, a fera chamada que termina o turno na aura recupera metade do nível do druida | C1; turno da 5ª edição é a rodada daqui | 98 no animal, com a duração da aura | não |
| 12 | Espírito que não para de crescer | O animal espiritual ganha 2 dados de vida, -2 na CA, +1 de Força e +1 de Destreza no 12, outra vez no 15 e outra no 18. | [D&D 3.5 (SRD)](https://srd.dndtools.org/srd/classes/baseCore/druid.html) | companheiro animal: +2 dados, +2 de armadura natural e +1 em Força e Destreza a cada 3 níveis, até +12, +12 e +6 no 18 | C1, C8 e C10 (8 pontos por dado); só os três degraus depois do 9 a 11, porque até o 10 o jogo já o faz crescer | três fichas a mais por animal em SPCL621 | não |
| 14 | Chamado fiel | 1 vez por descanso, quando a vida dele fica por um fio, quatro animais surgem e o defendem. | [D&D 5ª edição](https://dnd5e.wikidot.com/druid:shepherd) | no 14, ao cair a 0 ou ficar incapaz, chama quatro feras | C1; no jogo 0 é morte, então o gatilho é vida baixa | 232 (magia por condição) e 67 | não |

## Encantador (`ENCHANTER`, mago): proposta

Mago que tira o inimigo da luta sem matá-lo. O bônus da escola some contra quem é imune à mente; por isso os poderes extras enfraquecem em vez de dominar.

Paga com: Não aprende nem lança Invocação nem Necromancia (jogo original). -15% para aprender de outras escolas (jogo original).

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

## Ilusionista (`ILLUSIONIST`, mago): proposta

Mago que não é achado. Perde as magias de matar e ganha sumir, cegar e desfazer a mentira dos outros.

Paga com: Não aprende nem lança Necromancia, Invocação nem Abjuração (jogo original). -15% para aprender de outras escolas (jogo original).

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

## Invocador (`INVOKER`, mago): proposta

Mago de dano. É o único que bate mais forte com o elemento, e paga sem Encantamento e sem Conjuração.

Paga com: Não aprende nem lança Encantamento nem Conjuração (jogo original). -15% para aprender de outras escolas (jogo original).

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

## Mestre das feras (`BEASTMASTER`, patrulheiro): proposta

Patrulheiro que luta em dupla com um animal que cresce com ele. Sozinho tem de ficar atrás do patrulheiro comum em dano; com o animal ao lado, tem de empatar com ele nos níveis 10, 20 e 30.

Paga com: Nenhuma armadura acima de couro batido (jogo original; o livro diz que ele começa só com couro). Armas: as que ele mesmo faz, machado, clava, adaga, dardo, azagaia, bordão, funda e lança (Complete Ranger's Handbook), mais os arcos que o jogo já libera. Espada, alabarda, martelo e maça-estrela seguem proibidas. A proibição de todo metal, que o jogo tem, não é do livro e sai.

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Companheiro animal | Escolhe um animal que o acompanha: urso, javali, corvo atroz, lobo ou aranha-lobo. Se cair, volta depois do descanso. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CRH/DD05709.htm) | animais comuns ou gigantes como companheiros em qualquer nível, em número pelo Carisma; o que morre se repõe | um só, para não encher a tela; a lista dos cinco é a do Baldur's Gate 3, que o dá no 3 | 214 (menu de escolha) e 67 (criatura chamada), uma ficha por animal e faixa de nível | não |
| 1 | Laço que fortalece | O animal ganha +1 ponto de vida a cada nível do mestre. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CRH/DD05709.htm) | a cada nível do mestre, todos os companheiros ganham 1 ponto de vida | nenhuma | 18 no animal, pelo nível de quem chama | não |
| 1 | Passo de bicho | +15% para se esconder e para andar em silêncio. | [jogo original](https://regalgoblins.com/2erules/CRH/DD05709.htm) | +5% para se esconder na natureza | fica o do jogo original, maior que o do livro | 59 e 275 | sim |
| 1 | Amizade com animais | Acalma e atrai animais comuns ou gigantes. | [jogo original](https://regalgoblins.com/2erules/CRH/DD05709.htm) | telepatia a 30 pés: o animal se acalma e não ataca; pode virar companheiro | fica o Enfeitiçar Animal que o jogo dá a cada 2 níveis | 5 (SPCL311) | sim |
| 5 | Laço de combate | O animal ganha -3 na CA e +3 de dano; do 9 em diante, -4 e +4. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Beast_Master) | no 5, o companheiro soma o bônus de proficiência à CA e ao dano | C1 e C8; o bônus é 3 do 5 ao 8 e 4 do 9 ao 12, e para aí porque o jogo de origem acaba no 12 | 0 e 73 no animal | não |
| 6 | Animal que cresce | O animal ganha 2 dados de vida, -2 na CA, +1 de Força e +1 de Destreza no 6 e outra vez a cada 6 níveis, até o 36. | [D&D 3.5 (SRD)](https://srd.dndtools.org/srd/classes/baseCore/druid.html) | companheiro animal: +2 dados, +2 de armadura natural e +1 em Força e Destreza a cada 3 níveis de druida, a partir do 3; o patrulheiro conta metade do nível dele | C1, C8 e C10; metade do nível faz o degrau cair a cada 6 | uma ficha por animal e faixa de nível | não |
| 8 | Invocação de animais | Lança Invocação de Animal 1 no 8, 2 no 10 e 3 no 12. | [jogo original](https://regalgoblins.com/2erules/CRH/DD05709.htm) | no 9, horda de até 100 dados de vida por nível, reunida em uma semana | fica o do jogo original: a horda é exército de campanha e não cabe numa luta de seis | 67 (SPRA304 a SPRA306) | sim |
| 11 | Fúria bestial | O animal ganha 1 ataque a mais por rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Beast_Master) | no 11, um ataque a mais para os companheiros | C1 | 1 no animal | não |

## Metamorfo (`SHAPESHIFTER`, druida): proposta

Druida que luta transformado. Na forma tem de chegar perto do guerreiro em dano e aguentar a linha de frente nos níveis 1, 10, 20 e 30; fora dela é um druida completo, sem armadura.

Paga com: Nenhuma armadura (jogo original). Só o lobisomem e o lobisomem maior: nenhuma outra forma (jogo original). Por isso as formas elementais do Baldur's Gate 3 ficam de fora. Transformado, não lança magia nem usa item. Mudar de forma não cura: só ao voltar ao corpo humano recupera 1d4 (Complete Druid's Handbook).

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Lobisomem | Vira lobisomem 1 vez por dia, mais 1 a cada 2 níveis, até 6 no 11: CA 1, Força 19, 2 ataques de 1d6, 20% de resistência à magia. | [jogo original](https://regalgoblins.com/2erules/CDH/DD05056.htm) | formas desde o 1 em vez do 7, e o dobro de vezes por dia; até o 7, só criatura com metade dos dados de vida do druida | fica o do jogo original: uma forma só, mais forte que as do livro no começo | 111 e 146 (SPCL643) | sim |
| 2 | Transformação de combate | Transformar-se não gasta a rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Moon) | no 2, assume a forma com a ação bônus | C1; ação bônus vira tempo de lançamento 0 | tempo de lançamento 0 em SPCL643 e SPCL644 | sim |
| 2 | Vida da fera | Transformado, ganha 5 pontos de vida por nível, de 10 no 2 até 60 no 12. Somem ao voltar. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Wild_Shape) | a forma tem vida própria, que sobe a cada 2 níveis: o lobo vai de 18 no 2 a 97 no 12 | C1 e C9: 18 vira 12 e 97 vira 65; arredondado para 5 por nível e parado no 12, onde o jogo de origem acaba | 18 com a duração da forma, um degrau por nível | não |
| 2 | Cura lunar | Transformado, gasta uma magia decorada e recupera 1d8 por círculo dela. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Moon) | no 2, gasta espaços de magia para recuperar 1d8 por círculo, na forma | C1; nenhuma no dado | 214 (escolha do círculo) e 17; tirar a magia decorada ainda está a provar no motor | não |
| 4 | Garras que crescem | Os golpes da forma dão 1d6 a mais; 1d8 no 8 e 1d10 no 12. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Wild_Shape) | no 4, o lobo dá 1d6 a mais; o dado sobe um tamanho no 8 e outro no 12 | C1; nenhuma no dado | uma arma de forma por degrau (hoje CDBRBRP e CDBRBRP2) | não |
| 6 | Golpe primitivo | Os golpes da forma ferem como arma +2; +3 no 9 e +4 no 11. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Moon) | no 6, os ataques na forma vencem resistência e imunidade a dano não mágico | na 2ª edição a imunidade é por encanto: o +2 já vem do jogo desde o 1; +3 e +4 nos níveis em que o druida sem kit os recebe pelo Urso Polar (9) e pelo Elemental do Fogo (11) | encanto da arma da forma | parcial |
| 7 | Garras sem mudar o corpo | Em corpo humano, 2 ataques de 1d3 mais a Força. Cada uso conta como 1 transformação. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CDH/DD05056.htm) | no 7, transforma só parte do corpo: garras de urso, 2 ataques de 1d3 mais a Força; presas com veneno; asas | só as garras; voo e veneno ficam de fora, um por não existir no motor e o outro por não ser de lobo | 111 (arma nas mãos) | não |
| 13 | Lobisomem maior | Vira lobisomem maior 1 vez por dia, mais 1 a cada 2 níveis, até 7 no 25: CA -6, Força 21, 3 ataques de 1d8, 50% contra os elementos, 40% de resistência à magia, regenera. | [jogo original](https://regalgoblins.com/2erules/CDH/DD05056.htm) | não existe no livro: é do Baldur's Gate 2 | fica o do jogo original | 111 e 146 (SPCL644) | sim |

## Monge da Velha Ordem (`OLD_ORDER`, monge): proposta

Monge que não se deixa atingir. A Velha Ordem é 'voltada à defesa', e diz-se que os mestres dela sobem de posto aguentando a surra de um ogro sem levantar a mão (descrição dos Mantos da Velha Ordem, Neverwinter Nights, 2002). A regra de mesa da ordem é só a licença de multiclasse; por isso os poderes vêm do monge da 2ª edição e da Mão Aberta, e juntá-los nesta ordem é escolha nossa.

Paga com: Só tendência leal (Icewind Dale 2). Não tem o Golpe Atordoante: os usos dele viram Postura paciente (C11).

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

## Necromante (`NECROMANCER`, mago): proposta

Mago da vida e da morte: manda em mortos-vivos, levanta os seus e não perde nível para os dos outros.

Paga com: Não aprende nem lança Ilusão nem Encantamento (jogo original). -15% para aprender de outras escolas (jogo original).

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Escola de Necromancia | Uma magia a mais por círculo; +15% para aprender da escola; +2 para resistir a ela; -2 na salvaguarda do alvo. | [jogo original](https://regalgoblins.com/2erules/SM/DD03397.htm) | vantagens normais do especialista | +2 e -2 são do jogo original; o livro dá +1 e -1, ou +2 e -2 com 8 pontos | tabelas do jogo | sim |
| 1 | Comandar morto-vivo | Um morto-vivo a até 9 metros, com dados de vida até o nível dele, salva-se contra feitiço ou obedece. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/necromancy/) | Command Undead a 30 pés, com salvaguarda; controla até o nível dele em dados de vida; 3 + Inteligência por dia | C6; o motor não soma dados de vida: um alvo por vez | 241 só em morto-vivo, com 324 por nível | não |
| 1 | Toque da cova | Um vivo tocado sofre -2 no ataque e nas salvaguardas por rodadas iguais à metade do nível. 6 vezes por dia. | [Pathfinder](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/necromancy/) | toque; abalado por metade do nível em rodadas; já abalado e com menos dados de vida, foge 1 rodada; 3 + Inteligência por dia | C6; abalado na 3.5 é -2 em ataque e salvaguarda; a fuga no segundo toque não entra, porque o motor não sabe quem já foi tocado | 54 e 325 | não |
| 6 | Servos mortos | Animar os Mortos como poder nato, 1 vez por dia, com um servo a mais e +1 de vida por nível em cada um. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Necromancy_School) | no 6, ganha Animate Dead, levanta um corpo a mais, e cada servo tem vida a mais igual ao nível | C1; 1 vez por dia porque lá a magia é do 3º círculo e aqui do 5º; a vida a mais segue a C9 a favor do kit: medir | cópia da SPWI501 com mais um 67 e servos com 18 | não |
| 10 | Acostumado à morte | Imune a dreno de nível. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Necromancy_School) | no 10, a vida máxima não pode ser reduzida | C1; na 5ª edição o toque do espectro baixa a vida máxima, na 2ª tira nível: é o mesmo ataque. O livro da 2ª (Spells & Magic, 14) dá só uma salvaguarda com -4, que o motor não sabe pedir | 101 contra 216 | não |
| 14 | Resistir aos mortos | +2 nas salvaguardas contra ataques de mortos-vivos. | [AD&D 2ª edição](https://regalgoblins.com/2erules/SM/DD03397.htm) | no 14, +2 contra dreno de Força, paralisia e outros efeitos de mortos-vivos | o motor junta a isso 2 pontos de classe de armadura contra eles: não há como dar um sem o outro | 219 em morto-vivo | não |

**Em aberto:**
- Comandar morto-vivo: morto-vivo de história não pode mudar de lado: usar a mesma lista que protege chefes.

**Ficou de fora:**
- O +2 na salvaguarda contra a escola no nível 8 (Spells & Magic): o jogo já dá +2 desde o 1.
- Falar com os mortos (Spells & Magic, 11): não há conversa escrita para isso; inventar seria enredo.
- Colheita sombria, vida ao matar com magia (BG3, 2): o motor não avisa que a magia matou.
- Visão da vida (Pathfinder, 8): o jogo já mostra quem é morto-vivo.
- Copiar magia da escola pela metade do preço (BG3, 2): o jogo não cobra para copiar.

## Transmutador (`TRANSMUTER`, mago): proposta

Mago que muda o corpo, o seu e o dos outros. O mais versátil: cresce em atributo e troca de resistência a cada dia.

Paga com: Não aprende nem lança Abjuração nem Necromancia (jogo original). -15% para aprender de outras escolas (jogo original).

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

| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |
|---|---|---|---|---|---|---|---|
| 1 | Magia da terra ferida | Ganha uma magia de mago por círculo, 1 vez por dia cada: Esfera Cromática no 1, Teia no 3, Raio no 5, Invisibilidade Melhorada no 7, Caos no 9 e Cadeia de Raios no 11. | [jogo original](https://bg3.wiki/wiki/Circle_of_the_Land) | círculo da Terra: do 3 ao 9, magias fora da lista do druida sempre prontas, entre elas Teia, Raio e Invisibilidade Maior | fica a lista do jogo original; o círculo da Terra só confirma que druida com magia de mago é regra de livro | 171 (SPDR101 a SPDR601) | sim |
| 1 | Arma a mais | Um ponto de perícia de arma a mais na criação, em arma que o druida possa usar. | [AD&D 2ª edição](https://regalgoblins.com/2erules/CDH/DD05047.htm) | uma perícia de arma a mais, em qualquer uma que o ramo dele permita | nenhuma | 214 e 233, uma vez; a provar | não |
| 2 | Recuperação natural | 1 vez por dia, fora de combate, recupera magias gastas cujos círculos somem até 1; 2 no 3, 3 no 5, 4 no 7, 5 no 9 e 6 no 11. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | no 2, recupera espaços de magia fora de combate, com 1 carga; 2 no 3, 3 no 5, 4 no 7, 5 no 9 e 6 no 11 | C1 | 261 tipo 1 (sacerdote), um feitiço por degrau | não |
| 6 | Passo da terra | Teia, Enredar e Graxa não o prendem. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | no 6, terreno difícil não atrasa e há vantagem contra plantas mágicas que prendem | C1; terreno difícil vira as três magias que prendem no chão | 101 e 206 | não |
| 7 | Formas do vingador | Aranha Espada, Filhote de Serpe e Salamandra de Fogo, além das formas do druida; mais 1 uso de cada no 19. | [jogo original](https://regalgoblins.com/2erules/CDH/DD05047.htm) | não existe no livro do kit: é do Baldur's Gate 2 | fica o do jogo original | 111 e 146 (SPCL632 a SPCL634) | sim |
| 10 | Proteção da natureza | Imune a veneno e doença; seres elementais e fadas não o encantam nem amedrontam. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Circle_of_the_Land) | no 10, imune a veneno e doença, e elementais e fadas não o encantam nem amedrontam | C1; a imunidade a veneno já vem no 9, para todo druida, do Icewind Dale | 101 e 173 (CDIDRPS); encanto e medo por raça a provar | parcial |

## Sem ficha ainda

`BARD`, `BLADE`, `JESTER`, `SKALD`, `CLERIC`, `HELM`, `LATHANDER`, `OHBANE`, `OHILMATER`, `OHMASK`, `OHOGHMA`, `OHSELUNE`, `OHTEMPUS`, `OHTYR`, `TALOS`, `DRUID`, `FIGHTER`, `BARBARIAN`, `BERSERKER`, `DWARVEN_DEFENDER`, `KENSAI`, `WIZARD_SLAYER`, `MAGE`, `WILDMAGE`, `MONK`, `DARK_MOON`, `SUN_SOUL`, `PALADIN`, `BLACKGUARD`, `CAVALIER`, `INQUISITOR`, `PL_HELM`, `PL_ILMATER`, `PL_MYSTRA`, `UNDEAD_HUNTER`, `RANGER`, `FERALAN`, `STALKER`, `SHAMAN`, `SORCERER`, `THIEF`, `ASSASIN`, `BOUNTY_HUNTER`, `SHADOWDANCER`, `SWASHBUCKLER`

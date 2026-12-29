# Fichas das classes e kits (P319, P322 a P325)

Gerado por `python3 ferramentas/fichas_classes.py --md`; não editar à mão. Dados: `docs/fichas-classes.json`.
**Proposta não é jogo:** só está no jogo o que diz *sim* na última coluna. Os livros foram lidos em cópia digital, que dá a seção e não a página impressa.

Com ficha: 3. Sem ficha: 57.

## Como se converte de uma edição para a outra

- **C1.** Nível. Baldur's Gate 3, 3.5 e Pathfinder: o nível da classe vale igual. Classe de prestígio da 3.5: nível de prestígio + 5, porque o Discípulo de Dragão pede 8 graduações numa perícia e o máximo é nível + 3.
- **C2.** Salvaguarda. Reflexos vira sopro; Fortitude vira morte ou paralisia; Vontade vira feitiço. A dificuldade numérica não passa; no lugar vale a tabela 38 do High-Level Campaigns: -1 do 13 ao 15 e mais -1 a cada 3 níveis, até -6 no 28.
- **C3.** Resistência a elemento. 5 pontos viram 25%, 10 pontos ou 'metade do dano' viram 50%, imunidade vira 100%.
- **C4.** Iniciativa. A 3.5 rola d20 e a 2ª edição rola d10: o bônus cai à metade.
- **C5.** Atributo. +2 na 3.5 vira +1 na 2ª edição: é a conta que o jogo original já fez na Constituição do discípulo.
- **C6.** '3 + modificador por dia' vale 6: modificador +3 de quem tem 16, o mínimo que o especialista precisa.
- **C7.** 'Soma o modificador de Carisma ao dano da magia' vira +15% no dano daquele elemento: +4 (Carisma 18) sobre os 28 pontos médios de 8d6.
- **C8.** Classe de armadura. A 3.5 e o BG3 sobem do 10; a 2ª desce do 10: 13 vira 7 e cada +1 natural vira -1.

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
| 8 | Invocação de animais | Lança Invocação de Animal 1 no 8, 2 no 10 e 3 no 12. | [jogo original](https://regalgoblins.com/2erules/CRH/DD05709.htm) | no 9, horda de até 100 dados de vida por nível, reunida em uma semana | fica o do jogo original: a horda é exército de campanha e não cabe numa luta de seis | 67 (SPRA304 a SPRA306) | sim |
| 11 | Fúria bestial | O animal ganha 1 ataque a mais por rodada. | [Baldur's Gate 3 (5ª edição)](https://bg3.wiki/wiki/Beast_Master) | no 11, um ataque a mais para os companheiros | C1 | 1 no animal | não |

## Sem ficha ainda

`BARD`, `BLADE`, `JESTER`, `SKALD`, `CLERIC`, `HELM`, `LATHANDER`, `OHBANE`, `OHILMATER`, `OHMASK`, `OHOGHMA`, `OHSELUNE`, `OHTEMPUS`, `OHTYR`, `TALOS`, `DRUID`, `BEAST_FRIEND`, `SHAPESHIFTER`, `TOTEMIC_DRUID`, `FIGHTER`, `BARBARIAN`, `BERSERKER`, `DWARVEN_DEFENDER`, `KENSAI`, `WIZARD_SLAYER`, `MAGE`, `ABJURER`, `CONJURER`, `ENCHANTER`, `ILLUSIONIST`, `INVOKER`, `NECROMANCER`, `TRANSMUTER`, `WILDMAGE`, `MONK`, `BROKEN_ONES`, `DARK_MOON`, `OLD_ORDER`, `SUN_SOUL`, `PALADIN`, `BLACKGUARD`, `CAVALIER`, `INQUISITOR`, `PL_HELM`, `PL_ILMATER`, `PL_MYSTRA`, `UNDEAD_HUNTER`, `RANGER`, `FERALAN`, `STALKER`, `SHAMAN`, `SORCERER`, `THIEF`, `ASSASIN`, `BOUNTY_HUNTER`, `SHADOWDANCER`, `SWASHBUCKLER`

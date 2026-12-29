# Classes e kits refeitos: fontes lidas (P319, P322, P323, P324)

Começado em 28/12/2026. Só entra o que foi lido numa página; "falta ler" é falta ler. Nada daqui está decidido nem no jogo.
As páginas foram lidas por subagente: antes de um número virar poder, abrir a página dele de novo.

## Decisão do Rafael (falas c6c8686d e 26a6f12d, 28/12/2026)
Todas as classes e kits são refeitos, unindo BG1, BG2, Icewind Dale 1 e 2, BG3, os livros e as edições atuais. A base segue a 2ª edição; o que vem de outra é convertido, com a conta escrita.
O número original deixa de ser intocável: muda quando a regra de livro escolhida der outro. Poder sem livro nem jogo oficial não entra.
Honestidade da mistura: nenhuma edição junta tudo isto. "Dentro das regras oficiais" quer dizer cada poder com a página dele e um livro de regras nosso (LIVRO-DE-REGRAS.md) sem contradição, não uma edição única.
A apoteose do discípulo de dragão é da 3.5 (d20srd, Dragon Disciple). Do BG3 (feiticeiro de linhagem dracônica) falta ler: resistência e dano do elemento, voo.

## Relatos de jogadores
| Kit | Queixa | Onde | Contraponto |
|---|---|---|---|
| Adivinhador | perde a Conjuração e ganha pouco; bônus de salvaguarda numa escola quase sem ataque | [Steam, 09/2023](https://steamcommunity.com/app/228280/discussions/0/3879344463510430109/) | na mesma conversa: tem todas as proteções |
| Abjurador, Encantador | também citados como os mais fracos: o bônus da escola não rende | idem | - |
| Especialistas | escola proibida é perda para sempre e -15% nas outras | [Beamdog 72861, 10/2018](https://forums.beamdog.com/discussion/72861/factual-class-kit-major-strengths-and-weaknesses) | - |
| Mestre das feras | sem arma de metal e só couro batido: limite "severo" | idem | - |
| Metamorfo | sem armadura, sem outra forma, e o lobisomem não cresce | idem | bom no começo; falta dano no fim |
| Totêmico | sem metamorfose | idem | os animais servem até tarde |
| Vingador | -2 em Força e Constituição, só couro | idem | paga com magia de mago |
| Druidas | pouco dano físico; magia de apoio | idem | - |
Sem acesso (bloqueiam programa): baldursgate.fandom.com, adnd2e.fandom.com, gibberlings3.net/subpages, d20srd.org.

## Magos especialistas
O Player's Handbook já está todo no jogo (CLASSES-LIVROS.md). A régua de `medir_classes.py` não enxerga escola: os nove saem iguais.

| Escola | Complete Wizard's Handbook, 2ª ed., cap. 1 | Pathfinder, Core Rulebook |
|---|---|---|
| Abjuração | 17: imune a imobilizar, +1 contra veneno, paralisia e morte; 20: CA base 9 | resistência 5 a um elemento (10 no 11, imune no 20); campo de 3 m com CA +1, e +1 a cada 5 níveis; no 6, absorve 3 x nível de dano de elemento por dia |
| Conjuração | 17: sem componente material; 20: 3 por dia, dispensa invocados do outro (até 10 DV, cada um até 5) | invocados duram + metade do nível em rodadas; dardo de ácido 1d6 + metade do nível; no 8, teleporte curto |
| Adivinhação | 17: imune a sondagem (ESP, conhecer tendência); 19: achar armadilhas 3 por dia; 20: adivinhação 1 por dia | age sempre na surpresa, iniciativa + metade do nível; toque que dá + metade do nível em ataque e salvaguarda por 1 rodada; no 8, percebe vidência |
| Encantamento | 17: imune a encanto; 20: ação livre 1 por dia, por 1 hora | toque que atordoa 1 rodada; no 8, aura de -2 em tudo nos inimigos |
| Ilusão | 18: +2 contra ilusão de não ilusionista; 20: dissipar ilusão 3 por dia, base 50% | falta ler |
| Invocação | 17: +2 na salvaguarda da escola; 20: +3 | dano + metade do nível; míssil de força 1d4 + o mesmo; no 8, muro de elemento |
| Necromancia | 17: +2 contra necromancia e mortos-vivos; 20: falar com mortos 1 por dia | falta ler |
| Alteração | 17 e 20: uma perícia comum a mais | falta ler |

Links: CWH em discmaster.textfiles.com (AD&D Core Rules 2.0, `webhelp/cwh/dd06080` a `dd06087`); Pathfinder em [d20pfsrd, classic arcane schools](https://www.d20pfsrd.com/classes/core-classes/wizard/arcane-schools/paizo-arcane-schools/classic-arcane-schools/).
Leitura disto: o livro da 2ª edição sozinho não resolve o adivinhador (chega no 17 e é pouco). Player's Option: Spells & Magic foi lido (28/12, 22h) e dá os mesmos poderes mais cedo, mas também não basta: vale no lugar do Complete Wizard's Handbook.

## Lido em 28/12/2026, 22h (abrir com `python3 ferramentas/ler_livro.py ler SIGLA NUMERO`)
| Assunto | Onde | O que dá |
|---|---|---|
| Abjurador | SM 3391 | 8: +1 contra paralisia, veneno e morte; 11: CA base 1 ponto melhor; 14: imune a imobilizar |
| Conjurador | SM 3392 | 11: sem componente material; 14: 3 por dia, dispensa até 10 dados de vida de invocados, cada um até 5 |
| Adivinho | SM 3393 | 11: achar armadilhas 3 por dia; 14: imune a sondagem |
| Encantador | SM 3394 | 11: ação livre 1 por dia, 1 hora, em si ou em outro; 14: imune a encanto |
| Ilusionista | SM 3395 | 8: +2 contra ilusão; 11: dissipar ilusão 3 por dia, 50% e 5% por nível de diferença |
| Invocador | SM 3396 | 8 e 11: +2 e +3 contra a escola; 14: imune a uma invocação até o 3º círculo |
| Necromante | SM 3397 | 8: +2 contra a escola; 11: falar com mortos; 14: +2 contra poderes de morto-vivo e salvaguarda (-4) contra dreno de nível |
| Transmutador | SM 3398 | 8 e 11: +2 e +3 contra alteração |
| Poderes avulsos de mago | SM 3416 | magia 1 mais rápida, duração maior, imunidade a uma magia, nível de conjurador maior numa escola |
| Mestre das feras | CRH 5709 | +5% furtividade; animais como companheiros desde o 1, com +1 de vida por nível dele, e nível próprio opcional (+1 ataque, +3 vida); horda no 9; armas que ele mesmo faz (machado, adaga e lança entram: a proibição de metal do jogo NÃO é do livro) |
| Metamorfo | CDH 5056 | muda de forma desde o 1, o dobro de vezes; no 7, só parte do corpo (garras, asas, presas) |
| Totêmico | CDH 5057 | vira o animal do totem nível/3 + 1 vezes por dia, além da metamorfose de druida, que o jogo tira dele |
| Vingador | CDH 5047 | uma arma a mais; o livro NÃO tira Força nem Constituição |
| Perícias de nível alto | HLC 1361, 1368, 1372, 1377 | guerreiro (golpe mortal, ataque em volta, bravura), mago (foco mental, escultura), sacerdote (eminência, vontade divina, invencível), do nível 10 ao 21 |
| Salvaguarda por nível de quem lança | HLC 1357 | -1 no 13, e mais 1 a cada 3 níveis, até -6 no 28 |
| BG3 | bg3.wiki | as 8 escolas, mestre das feras, círculos da Lua, da Terra e dos Esporos |
| Discípulo de dragão | dandwiki SRD (3.5), d20pfsrd, bg3.wiki | ver `FICHAS-CLASSES.md` |

## Lido em 28/12/2026, 22h10: mestre das feras (ficha escrita) e os três druidas (falta a ficha)
- **Fora da ficha do mestre das feras, para decidir:** choque empático do livro (-2 em tudo na rodada seguinte à ferida do animal, e por 24 h se ele morrer ligado à mente), que o motor não faz sozinho; depois do nível 12 nenhuma fonte lida faz o animal crescer além de +1 de vida por nível (a regra opcional do livro dá +1 no ataque e +3 de vida por nível próprio do animal): é o ponto a medir no 20 e no 30.
- **Metamorfo.** Jogo: lobisomem 1 vez a cada 2 níveis, lobisomem maior no 13, sem armadura. Livro (CDH 5056): formas desde o 1, o dobro de vezes; no 7, duas garras de 1d3 mais Força sem mudar o corpo todo. [BG3, Lua](https://bg3.wiki/wiki/Circle_of_the_Moon): transforma sem gastar a ação; troca magia por cura de 1d8 por círculo; golpes mágicos no 6; vida da forma sobe a cada 2 níveis; no 10, formas elementais de 90 a 103 de vida. É a vida que cresce que conserta o lobisomem no fim.
- **Totêmico.** Jogo: animal espiritual (parou de crescer no 10, com 10 dados), sem metamorfose. Livro (CDH 5057): vira o animal do totem nível/3 + 1 vezes por dia, ALÉM da metamorfose de druida.
- **Vingador (`BEAST_FRIEND`).** Jogo: seis magias arcanas, três formas a mais, -2 em Força e Constituição, só couro. Livro (CDH 5047): uma perícia de arma a mais e -1 de reação; nenhuma perda de atributo.
- **Fichas dos três escritas em 28/12, 22h30** (`FICHAS-CLASSES.md`), com os números de `KITS-FORMAS-DRUIDA.md`.

## Lido em 28/12/2026, 22h30: o que fecha as fichas dos druidas e do mestre das feras
- **O animal que não crescia depois do 12:** a 3.5 faz crescer até o 20 ([companheiro animal](https://srd.dndtools.org/srd/classes/baseCore/druid.html)): +2 dados, +2 de armadura natural e +1 em Força e Destreza a cada 3 níveis de druida. O [patrulheiro](https://www.d20srd.org/srd/classes/ranger.htm) conta metade do nível. Entrou no totêmico e no mestre das feras.
- **Vingador, a pena de -2:** quem a aplica é `ABCLSMOD.2da`, na criação. O feitiço `SPCL642` do kit vem de fábrica com 0 nos dois efeitos: não é defeito, e mexer nele não muda nada. O livro não tem a pena; fica, porque sem ela o kit tem tudo do druida comum e mais.
- **Metamorfo, o livro limita:** até o 7, só formas com metade dos dados de vida do druida, e mudar de forma não cura.
- **Druida sem kit (Player's Handbook, PHB 1493):** a transformação cura 10 a 60% do dano sofrido, 3 vezes por dia; +2 contra fogo e eletricidade. Vai na ficha dele, não na dos kits.
- **Para todo sacerdote e druida (HLC 1377):** Força divina leva Força, Sabedoria ou Carisma a 18 no 10, 19 no 15, 20 no 20, 21 no 25 e 22 no 30, por 1 rodada por nível, com -2 nos outros dois. Candidato ao fim da saga nas fichas de base.
- **Círculo do Pastor (5ª edição, Xanathar):** lido em transcrição de fã ([wikidot](https://dnd5e.wikidot.com/druid:shepherd)); conferir no livro antes de virar componente.
- **d20srd.org** abre pelo leitor de páginas da pesquisa (exa), embora bloqueie programa comum.

## Quem é dominado hoje, no jogo instalado (28/12/2026, `CLASSES-DOMINADAS.md`)
`python3 ferramentas/juiz_classes.py JOGO`: dominado = outro da mesma classe tem tudo o que ele tem e mais alguma coisa, nos níveis 1, 10, 20 e 30.
- **Clérigo puro**, por 8 sacerdócios que não pagam nada pelos poderes deles. O conserto é dar algo ao clérigo puro, não tirar dos deuses.
- **Monge dos Alquebrados NÃO é dominado** (corrigido às 22h40): tem os mesmos poderes do monge comum. O problema dele é não ter poder próprio, identidade e não força. O engano veio de `medir_classes.py`, que apagava linha de nome repetido nas tabelas de 13 classes e kits.
- Só no nível 1: guerreiro, Mão Solar, paladino de Helm, arqueiro e espadachim. Adivinho e mestre das feras NÃO saem dominados: perdem em força, não em tudo, e isso o programa não julga.
- Não vê: alinhamento e atributo exigidos, a pena de -2 do vingador, valor de cada poder.

## Falta ler
Pathfinder ilusão, necromancia e alteração; Skills & Powers por classe (SP 2929 a 2962); High-Level Campaigns, sacerdote e guerreiro até o fim (o começo foi lido); Complete Priest's Handbook, por deus; BG3 das outras classes. Monge e ladrão: `KITS-PESQUISA-MONGE-LADRAO.md`, do núcleo.

# Características de cada raça e sub-raça (P191)

Gerado por `ferramentas/racas_tracos.py`; a tabela mora em `docs/racas-tracos.json`. A sub-raça soma o que está aqui ao que a raça já dá.

## Fontes

- **bg2**: tabela do Baldur's Gate II: EE comprado (SKILLRAC, ABRACEAD, ABRACERQ, RACETHAC, RACEFEAT, SAVECNDH, SAVECNG), sem mudança; os números são os do Player's Handbook, 2ª ed.
- **phb2**: Player's Handbook, 2ª ed., cap. 2, texto oficial do CD Core Rules 2.0 (webhelp/phb: dd01445 anão, dd01447 elfo, dd01448 gnomo, dd01449 meio-elfo, dd01450 halfling, dd01451 humano)
- **cdt**: CDTweaks 2371, pedido do Rafael (toda raça pode ser qualquer classe): a classe dupla é de todos
- **dmg2**: Dungeon Master's Guide, 2ª ed., Racial Level Restrictions e Slow Advancement (dmg/dd00220, dd00221); o tamanho, 10%, é o do requisito primário no Player's Handbook, cap. 3
- **cboh**: The Complete Book of Humanoids (PHBR10), página da raça e tabela 14: entrada-duet/FONTES-RACAS-HUMANOIDES.md e docs/RACAS-JOGAVEIS.md
- **cbohbase**: o ladrão humano do jogo (15, 10, 5, 10, 5) mais o ajuste da tabela 14 do Complete Book of Humanoids
- **srd**: System Reference Document 3.5: Size Modifiers (criatura grande); Monsters, Kobold (armadura natural +1); Monsters, Dwarf, Duergar (+4 em mover-se em silêncio) e Stonecunning (+2 em achar armadilhas de pedra), com cada ponto de perícia da 3ª edição valendo 5%
- **iwd2**: manual do Icewind Dale II e tabelas do jogo (entrada-duet/DUET-SUBRACAS-AD2.md, parte 2), com a conta da casa: +2 da 3ª edição vira +1, cada nível de ajuste custa 5% da experiência, cada ponto de perícia vale 5%, resistência 5 vira 20% (5 pontos de uma Bola de Fogo de 7 dados, 24,5)
- **iwd2p**: manual do Icewind Dale II, p. 46 a 48, lido em passivas_racas.py
- **cbe**: Complete Book of Elves, The Elf Subraces, Drow: 50% de resistência à magia, Luzes Dançantes, Fogo das Fadas e Escuridão 1/dia, 20% a mais de experiência (80%), reação -4 dos outros elfos (vira -2 na reputação, que vale com todos)
- **cbd**: Complete Book of Dwarves, Duergar: os outros anões reagem com -3 e a maioria das raças desconfia (vira -1 na reputação, que vale com todos)
- **iwd2t**: Icewind Dale II: o coração-forte ganha um talento a mais no 1º nível; aqui, um ponto de perícia. O machado é a escolha do mod Subrace
- **frcs**: Forgotten Realms Campaign Setting, p. 15 (elfos), com +2 virando +1
- **rof**: Races of Faerûn, p. 31 (avariel) e p. 65 (meio-orc cinzento), com +2 virando +1 e 5% de experiência por nível de atraso
- **bg3**: Baldur's Gate 3 (bg3.wiki, página da raça)
- **phb5**: Player's Handbook, 5ª ed., halfling: Lightfoot (+1 Carisma) e Stout, que nos Reinos se chama strongheart; a infravisão é a do robusto da 2ª ed.
- **scag**: Sword Coast Adventurer's Guide, Ghostwise: +1 Sabedoria e fala silenciosa
- **cbgh**: Complete Book of Gnomes and Halflings, Svirfneblin: 20% mais 5% por nível acima do 3º, +3 nas salvaguardas, Cegueira, Borrão e Alterar-se
- **po**: Player's Option: Skills & Powers e docs/RACAS-JOGAVEIS.md
- **motm**: Monsters of the Multiverse (5ª ed.), página da raça (dnd-5e.fandom.com): bugbear p. 8, hobgoblin p. 23, kobold p. 25, homem-lagarto p. 26, com a conta em docs/fichas-racas.json
- **bg3p**: Baldur's Gate 3 (bg3.wiki: Half-Orc, Goblin, Gnoll), o poder próprio da raça, com a conta em docs/fichas-racas.json
- **sp**: Player's Option: Skills & Powers, ataque natural da raça (2ehero.app/races), com a conta em docs/fichas-racas.json

## Humano

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +15 | bg2 |
| ladrão: abrir fechaduras | +10 | bg2 |
| ladrão: achar armadilhas | +5 | bg2 |
| ladrão: mover-se em silêncio | +10 | bg2 |
| ladrão: esconder-se | +5 | bg2 |
| faixa de Força | 3 a 18 | bg2 |
| faixa de Destreza | 3 a 18 | bg2 |
| faixa de Constituição | 3 a 18 | bg2 |
| faixa de Inteligência | 3 a 18 | bg2 |
| faixa de Sabedoria | 3 a 18 | bg2 |
| faixa de Carisma | 3 a 18 | bg2 |
| dupla classe | +1 | cdt |
| experiência | +110 | dmg2 |

Do livro, e não cabe: sem limite de nível nem de classe (nenhuma raça tem limite aqui: virou o bônus de experiência; dmg2).

## Elfo

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +20 | bg2 |
| ladrão: abrir fechaduras | +5 | bg2 |
| ladrão: achar armadilhas | +5 | bg2 |
| ladrão: mover-se em silêncio | +15 | bg2 |
| ladrão: esconder-se | +15 | bg2 |
| Destreza | +1 | bg2 |
| Constituição | -1 | bg2 |
| faixa de Força | 3 a 18 | bg2 |
| faixa de Destreza | 6 a 18 | bg2 |
| faixa de Constituição | 7 a 18 | bg2 |
| faixa de Inteligência | 8 a 18 | bg2 |
| faixa de Sabedoria | 3 a 18 | bg2 |
| faixa de Carisma | 8 a 18 | bg2 |
| dupla classe | +1 | cdt |
| visão no escuro | +1 | phb2 |
| resistência a encantamento e sono | +90 | phb2 |
| acerto com longsword | +1 | bg2 |
| acerto com shortsword | +1 | bg2 |
| acerto com longbow | +1 | bg2 |
| acerto com shortbow | +1 | bg2 |

Do livro, e não cabe: achar portas secretas ao passar (o jogo acha porta secreta pelo mesmo teste de todos, sem modificador de raça; phb2).

Do livro, e não cabe: bônus de surpresa (o motor não tem surpresa; phb2).

## Meio-elfo

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +25 | bg2 |
| ladrão: abrir fechaduras | +10 | bg2 |
| ladrão: achar armadilhas | +5 | bg2 |
| ladrão: mover-se em silêncio | +10 | bg2 |
| ladrão: esconder-se | +10 | bg2 |
| faixa de Força | 3 a 18 | bg2 |
| faixa de Destreza | 6 a 18 | bg2 |
| faixa de Constituição | 6 a 18 | bg2 |
| faixa de Inteligência | 4 a 18 | bg2 |
| faixa de Sabedoria | 3 a 18 | bg2 |
| faixa de Carisma | 3 a 18 | bg2 |
| dupla classe | +1 | cdt |
| visão no escuro | +1 | phb2 |
| resistência a encantamento e sono | +30 | phb2 |

Do livro, e não cabe: achar portas secretas (igual ao elfo; phb2).

## Anão

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +15 | bg2 |
| ladrão: abrir fechaduras | +20 | bg2 |
| ladrão: achar armadilhas | +20 | bg2 |
| ladrão: mover-se em silêncio | +10 | bg2 |
| ladrão: esconder-se | +5 | bg2 |
| ladrão: detectar ilusões | +5 | bg2 |
| ladrão: armar armadilhas | +10 | bg2 |
| Destreza | -1 | bg2 |
| Constituição | +1 | bg2 |
| Carisma | -1 | phb2 |
| faixa de Força | 8 a 18 | bg2 |
| faixa de Destreza | 3 a 18 | bg2 |
| faixa de Constituição | 11 a 18 | bg2 |
| faixa de Inteligência | 3 a 18 | bg2 |
| faixa de Sabedoria | 3 a 18 | bg2 |
| faixa de Carisma | 3 a 18 | bg2 |
| dupla classe | +1 | cdt |
| visão no escuro | +1 | phb2 |
| salvamento contra morte | +5 | bg2 |
| salvamento contra varinhas | +5 | bg2 |
| salvamento contra magias | +5 | bg2 |

Do livro, e não cabe: 20% de falha com item mágico (o motor não tem falha por item; e puniria só quem usa equipamento; phb2).

Do livro, e não cabe: detectar inclinação, passagem e armadilha de pedra no subterrâneo (o jogo não tem o que detectar; achar armadilhas já traz +15; phb2).

## Halfling

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +20 | bg2 |
| ladrão: abrir fechaduras | +15 | bg2 |
| ladrão: achar armadilhas | +10 | bg2 |
| ladrão: mover-se em silêncio | +20 | bg2 |
| ladrão: esconder-se | +20 | bg2 |
| Força | -1 | bg2 |
| Destreza | +1 | bg2 |
| Sabedoria | -1 | bg2 |
| faixa de Força | 7 a 18 | bg2 |
| faixa de Destreza | 7 a 18 | bg2 |
| faixa de Constituição | 10 a 18 | bg2 |
| faixa de Inteligência | 6 a 18 | bg2 |
| faixa de Sabedoria | 3 a 18 | bg2 |
| faixa de Carisma | 3 a 18 | bg2 |
| dupla classe | +1 | cdt |
| salvamento contra morte | +5 | bg2 |
| salvamento contra varinhas | +5 | bg2 |
| salvamento contra magias | +5 | bg2 |
| acerto com sling | +1 | bg2 |
| acerto com dart | +1 | iwd2p |

Do livro, e não cabe: bônus de surpresa (o motor não tem surpresa; phb2).

Do livro, e não cabe: +1 com arma de arremesso além do dardo (adaga, machado) (a RACETHAC é por perícia: daria o bônus também no corpo a corpo; iwd2p).

## Gnomo

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +15 | bg2 |
| ladrão: abrir fechaduras | +15 | bg2 |
| ladrão: achar armadilhas | +15 | bg2 |
| ladrão: mover-se em silêncio | +15 | bg2 |
| ladrão: esconder-se | +10 | bg2 |
| ladrão: detectar ilusões | +10 | bg2 |
| ladrão: armar armadilhas | +5 | bg2 |
| Inteligência | +1 | bg2 |
| Sabedoria | -1 | bg2 |
| faixa de Força | 6 a 18 | bg2 |
| faixa de Destreza | 3 a 18 | bg2 |
| faixa de Constituição | 8 a 18 | bg2 |
| faixa de Inteligência | 6 a 18 | bg2 |
| faixa de Sabedoria | 3 a 18 | bg2 |
| faixa de Carisma | 3 a 18 | bg2 |
| dupla classe | +1 | cdt |
| visão no escuro | +1 | phb2 |
| salvamento contra varinhas | +5 | bg2 |
| salvamento contra magias | +5 | bg2 |

Do livro, e não cabe: 20% de falha com item mágico (o motor não tem falha por item; phb2).

Do livro, e não cabe: detecções no subterrâneo (o jogo não tem o que detectar; phb2).

## Meio-orc

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +15 | bg2 |
| ladrão: abrir fechaduras | +10 | bg2 |
| ladrão: achar armadilhas | +5 | bg2 |
| ladrão: mover-se em silêncio | +10 | bg2 |
| ladrão: esconder-se | +5 | bg2 |
| Força | +1 | bg2 |
| Constituição | +1 | bg2 |
| Inteligência | -2 | bg2 |
| faixa de Força | 3 a 18 | bg2 |
| faixa de Destreza | 3 a 18 | bg2 |
| faixa de Constituição | 3 a 18 | bg2 |
| faixa de Inteligência | 3 a 18 | bg2 |
| faixa de Sabedoria | 3 a 18 | bg2 |
| faixa de Carisma | 3 a 18 | bg2 |
| dupla classe | +1 | cdt |
| visão no escuro | +1 | cboh |

## Humano: aasimar

| Característica | Valor | Fonte |
|---|---|---|
| resistência a ácido | +20 | iwd2 |
| resistência a frio | +20 | iwd2 |
| resistência a eletricidade | +20 | iwd2 |
| visão no escuro | +1 | iwd2 |
| poder SRSNSCOH | +1 | iwd2 |
| experiência | +95 | iwd2 |
| Sabedoria | +1 | iwd2 |
| Carisma | +1 | iwd2 |

## Humano: tiefling

| Característica | Valor | Fonte |
|---|---|---|
| resistência a fogo | +20 | iwd2 |
| resistência a frio | +20 | iwd2 |
| resistência a eletricidade | +20 | iwd2 |
| visão no escuro | +1 | iwd2 |
| poder SRBLIND | +1 | iwd2 |
| experiência | +95 | iwd2 |
| ladrão: esconder-se | +10 | iwd2 |
| ladrão: mover-se em silêncio | +10 | iwd2 |
| Destreza | +1 | iwd2 |
| Inteligência | +1 | iwd2 |
| Carisma | -1 | iwd2 |

## Elfo: Elfo do Sol

| Característica | Valor | Fonte |
|---|---|---|
| Destreza | -1 | frcs |
| Inteligência | +1 | frcs |

## Elfo: Elfo do Bosque

| Característica | Valor | Fonte |
|---|---|---|
| Força | +1 | frcs |
| Inteligência | -1 | frcs |
| Carisma | -1 | frcs |
| ladrão: mover-se em silêncio | +5 | bg3 |
| ladrão: esconder-se | +5 | bg3 |

## Elfo: Avariel

| Característica | Valor | Fonte |
|---|---|---|
| Destreza | +1 | rof |
| Inteligência | +1 | rof |
| Sabedoria | +1 | rof |
| experiência | +85 | rof |

## Elfo: elfo da lua

| Característica | Valor | Fonte |
|---|---|---|
| poder UVDLUZ | +1 | bg3 |

## Elfo: elfo selvagem

| Característica | Valor | Fonte |
|---|---|---|
| Constituição | +1 | iwd2 |
| Inteligência | -1 | iwd2 |

## Elfo: drow

| Característica | Valor | Fonte |
|---|---|---|
| Inteligência | +1 | iwd2 |
| Carisma | +1 | iwd2 |
| salvamento contra magias | +1 | iwd2 |
| poder SRFFIRE | +3 | iwd2 |
| sob o sol | -2 | iwd2 |
| ladrão: achar armadilhas | +10 | iwd2 |
| poder UVDLUZ | +1 | cbe |
| poder UVDESC | +1 | cbe |
| resistência à magia | +50 | cbe |
| experiência | +80 | cbe |
| reputação | -2 | cbe |

## Meio-elfo: Meio-Elfo da Lua

| Característica | Valor | Fonte |
|---|---|---|
| poder UVDLUZ | +1 | bg3 |

## Meio-elfo: Meio-Elfo do Bosque

| Característica | Valor | Fonte |
|---|---|---|
| poder UVPASSO | +1 | bg3 |
| ladrão: mover-se em silêncio | +5 | bg3 |
| ladrão: esconder-se | +5 | bg3 |

## Meio-elfo: Meio-Drow

| Característica | Valor | Fonte |
|---|---|---|
| poder SRFFIRE | +1 | bg3 |
| poder UVDLUZ | +1 | bg3 |
| poder UVDESC | +1 | bg3 |
| experiência | +95 | bg3 |

## Anão: Anão do Escudo

| Característica | Valor | Fonte |
|---|---|---|
| acerto contra bugbears | +1 | iwd2p |
| acerto contra hobgoblins | +1 | iwd2p |
| acerto contra goblins | +1 | iwd2p |
| acerto contra orcs | +1 | iwd2p |
| CA contra gigantes | +2 | phb2 |

## Anão: anão dourado

| Característica | Valor | Fonte |
|---|---|---|
| acerto contra a raça 2 (aberração) | +1 | iwd2p |
| acerto contra a raça 172 (aberração) | +1 | iwd2p |
| acerto contra a raça 124 (aberração) | +1 | iwd2p |
| acerto contra a raça 116 (aberração) | +1 | iwd2p |
| acerto contra a raça 123 (aberração) | +1 | iwd2p |
| CA contra gigantes | +2 | phb2 |
| Carisma | +1 | iwd2 |

## Anão: anão cinzento

| Característica | Valor | Fonte |
|---|---|---|
| CA contra gigantes | +2 | phb2 |
| salvamento contra magias | +1 | iwd2 |
| poder SRSVINV | +1 | iwd2 |
| sob o sol | -2 | iwd2 |
| experiência | +90 | iwd2 |
| imune a paralisia | +1 | iwd2 |
| Carisma | -1 | iwd2 |
| visão no escuro | +1 | phb2 |
| ladrão: achar armadilhas | +10 | srd |
| ladrão: mover-se em silêncio | +20 | srd |
| reputação | -1 | cbd |

Do livro, e não cabe: 20% a mais de experiência da 2ª ed. (Complete Book of Dwarves) (vale a escala do IWD2, dois níveis de ajuste = 90%: aqui ele não tem o Aumentar nem a imunidade a ilusões e venenos do livro da 2ª ed.; cbd).

## Halfling: Halfling Pés-Leves

| Característica | Valor | Fonte |
|---|---|---|
| Carisma | +1 | phb5 |

## Halfling: Halfling Coração-Forte

| Característica | Valor | Fonte |
|---|---|---|
| visão no escuro | +1 | phb5 |
| perícia com machado | +1 | iwd2t |

## Halfling: Halfling Fantasma

| Característica | Valor | Fonte |
|---|---|---|
| Sabedoria | +1 | scag |
| poder SPCL412 | +1 | iwd2 |

## Gnomo: Gnomo das Rochas

| Característica | Valor | Fonte |
|---|---|---|
| acerto contra bugbears | +1 | iwd2p |
| acerto contra hobgoblins | +1 | iwd2p |
| acerto contra goblins | +1 | iwd2p |
| acerto contra kobolds | +1 | iwd2p |
| CA contra gigantes | +2 | phb2 |

## Gnomo: gnomo das profundezas

| Característica | Valor | Fonte |
|---|---|---|
| acerto contra bugbears | +1 | iwd2p |
| acerto contra hobgoblins | +1 | iwd2p |
| acerto contra goblins | +1 | iwd2p |
| acerto contra kobolds | +1 | iwd2p |
| Força | -1 | iwd2 |
| Destreza | +1 | iwd2 |
| Sabedoria | +1 | iwd2 |
| Carisma | -2 | iwd2 |
| resistência à magia | +20 | cbgh |
| resistência à magia por nível | +30 | cbgh |
| salvamento contra morte | +1 | iwd2 |
| salvamento contra varinhas | +1 | iwd2 |
| salvamento contra magias | +1 | iwd2 |
| salvamento contra sopro | +1 | iwd2 |
| salvamento contra transformação | +1 | iwd2 |
| CA contra projéteis | +2 | iwd2 |
| poder SRSVMIM | +1 | iwd2 |
| poder SRSVINV | +1 | iwd2 |
| poder SRSVBLR | +1 | iwd2 |
| experiência | +85 | iwd2 |
| indetectável | +1 | iwd2 |
| ladrão: esconder-se | +10 | iwd2 |
| ladrão: no escuro do subterrâneo | +10 | iwd2 |

Do livro, e não cabe: +3 em todas as salvaguardas (2ª ed.) (vale o do IWD2, +2 virando +1: com a resistência à magia, +3 não teria preço; cbgh).

## Meio-orc: Meio-Orc da Montanha

| Característica | Valor | Fonte |
|---|---|---|

## Meio-orc: Meio-Orc Cinzento

| Característica | Valor | Fonte |
|---|---|---|
| Constituição | -1 | rof |
| Sabedoria | +1 | rof |

## Orc

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +10 | cbohbase |
| ladrão: abrir fechaduras | +10 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +10 | cbohbase |
| ladrão: esconder-se | +10 | cbohbase |
| Força | +1 | cboh |
| Carisma | -2 | cboh |
| faixa de Força | 6 a 18 | cboh |
| faixa de Destreza | 3 a 17 | cboh |
| faixa de Constituição | 8 a 18 | cboh |
| faixa de Inteligência | 3 a 16 | cboh |
| faixa de Sabedoria | 3 a 16 | cboh |
| faixa de Carisma | 3 a 12 | cboh |
| visão no escuro | +1 | cboh |
| sob o sol | -1 | cboh |
| poder UVRPORC | +1 | bg3p |

## Goblin

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +20 | cbohbase |
| ladrão: abrir fechaduras | +10 | cbohbase |
| ladrão: achar armadilhas | +15 | cbohbase |
| ladrão: mover-se em silêncio | +15 | cbohbase |
| ladrão: esconder-se | +10 | cbohbase |
| Força | -1 | cboh |
| Carisma | -1 | cboh |
| faixa de Força | 4 a 15 | cboh |
| faixa de Destreza | 4 a 17 | cboh |
| faixa de Constituição | 5 a 16 | cboh |
| faixa de Inteligência | 3 a 18 | cboh |
| faixa de Sabedoria | 3 a 18 | cboh |
| faixa de Carisma | 3 a 12 | cboh |
| visão no escuro | +1 | cboh |
| sob o sol | -1 | cboh |
| poder UVRPGOB | +3 | bg3p |

## Hobgoblin

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +15 | cbohbase |
| ladrão: abrir fechaduras | +15 | cbohbase |
| ladrão: achar armadilhas | +10 | cbohbase |
| ladrão: mover-se em silêncio | +10 | cbohbase |
| ladrão: esconder-se | +5 | cbohbase |
| Carisma | -1 | cboh |
| faixa de Força | 6 a 18 | cboh |
| faixa de Destreza | 6 a 18 | cboh |
| faixa de Constituição | 5 a 18 | cboh |
| faixa de Inteligência | 3 a 18 | cboh |
| faixa de Sabedoria | 3 a 18 | cboh |
| faixa de Carisma | 3 a 14 | cboh |
| visão no escuro | +1 | cboh |
| poder UVRPHOB | +1 | motm |

## Kobold

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +20 | cbohbase |
| ladrão: abrir fechaduras | +10 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +15 | cbohbase |
| ladrão: esconder-se | +15 | cbohbase |
| Força | -1 | cboh |
| Constituição | -1 | cboh |
| faixa de Força | 3 a 16 | cboh |
| faixa de Destreza | 4 a 18 | cboh |
| faixa de Constituição | 4 a 15 | cboh |
| faixa de Inteligência | 3 a 17 | cboh |
| faixa de Sabedoria | 3 a 18 | cboh |
| faixa de Carisma | 3 a 14 | cboh |
| visão no escuro | +1 | cboh |
| sob o sol | -1 | cboh |
| armadura | +1 | srd |
| poder UVRPKOB | +1 | motm |

## Gnoll

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +10 | cbohbase |
| ladrão: abrir fechaduras | +5 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +10 | cbohbase |
| ladrão: esconder-se | +10 | cbohbase |
| Força | +1 | cboh |
| Inteligência | -1 | cboh |
| Carisma | -1 | cboh |
| faixa de Força | 6 a 18 | cboh |
| faixa de Destreza | 5 a 18 | cboh |
| faixa de Constituição | 5 a 18 | cboh |
| faixa de Inteligência | 3 a 14 | cboh |
| faixa de Sabedoria | 3 a 16 | cboh |
| faixa de Carisma | 3 a 14 | cboh |
| vida no nível 1 | +2 | cboh |
| acerto pelo tamanho | -1 | srd |
| armadura | -1 | srd |
| poder UVRPGNO | +1 | bg3p |

## Bugbear

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +10 | cbohbase |
| ladrão: abrir fechaduras | +5 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +20 | cbohbase |
| ladrão: esconder-se | +15 | cbohbase |
| Força | +1 | cboh |
| Inteligência | -1 | cboh |
| Carisma | -1 | cboh |
| faixa de Força | 8 a 18 | cboh |
| faixa de Destreza | 8 a 17 | cboh |
| faixa de Constituição | 8 a 18 | cboh |
| faixa de Inteligência | 3 a 16 | cboh |
| faixa de Sabedoria | 3 a 18 | cboh |
| faixa de Carisma | 3 a 14 | cboh |
| vida no nível 1 | +3 | cboh |
| visão no escuro | +1 | cboh |
| acerto pelo tamanho | -1 | srd |
| armadura | -1 | srd |
| poder UVRPBUG | +3 | motm |

Do livro, e não cabe: -3 na surpresa dos inimigos (o motor não tem surpresa; cboh).

## Meio-ogro

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +15 | cbohbase |
| ladrão: abrir fechaduras | +10 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +10 | cbohbase |
| ladrão: esconder-se | +5 | cbohbase |
| Força | +1 | cboh |
| Constituição | +1 | cboh |
| Inteligência | -1 | cboh |
| Carisma | -1 | cboh |
| faixa de Força | 14 a 18 | cboh |
| faixa de Destreza | 3 a 12 | cboh |
| faixa de Constituição | 14 a 19 | cboh |
| faixa de Inteligência | 3 a 12 | cboh |
| faixa de Sabedoria | 2 a 12 | cboh |
| faixa de Carisma | 2 a 8 | cboh |
| vida no nível 1 | +4 | cboh |
| CA natural | +2 | cboh |
| acerto pelo tamanho | -1 | srd |
| armadura | -1 | srd |
| acerto contra gnomos | -4 | cboh |
| acerto contra anões | -2 | cboh |

## Ogro

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +15 | cbohbase |
| ladrão: abrir fechaduras | +10 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +10 | cbohbase |
| ladrão: esconder-se | +5 | cbohbase |
| Força | +2 | cboh |
| Constituição | +2 | cboh |
| Inteligência | -2 | cboh |
| Carisma | -2 | cboh |
| faixa de Força | 16 a 20 | cboh |
| faixa de Destreza | 2 a 8 | cboh |
| faixa de Constituição | 14 a 20 | cboh |
| faixa de Inteligência | 2 a 8 | cboh |
| faixa de Sabedoria | 2 a 9 | cboh |
| faixa de Carisma | 2 a 8 | cboh |
| vida no nível 1 | +4 | cboh |
| CA natural | +5 | cboh |
| acerto pelo tamanho | -1 | srd |
| armadura | -1 | srd |
| acerto contra gnomos | -4 | cboh |
| acerto contra anões | -4 | cboh |

## Ogro mago

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +10 | cbohbase |
| ladrão: abrir fechaduras | +10 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +10 | cbohbase |
| ladrão: esconder-se | +5 | cbohbase |
| Força | +1 | cboh |
| Sabedoria | -2 | cboh |
| faixa de Força | 12 a 18 | cboh |
| faixa de Destreza | 7 a 18 | cboh |
| faixa de Constituição | 8 a 14 | cboh |
| faixa de Inteligência | 8 a 17 | cboh |
| faixa de Sabedoria | 3 a 16 | cboh |
| faixa de Carisma | 2 a 14 | cboh |
| vida no nível 1 | +5 | cboh |
| CA natural | +6 | cboh |
| acerto pelo tamanho | -1 | srd |
| armadura | -1 | srd |
| experiência | +50 | cboh |
| tendência livre | -1 | cboh |
| poderes por nível | +5 | cboh |

Do livro, e não cabe: voo e metamorfose em bípede (o motor não tem; cboh).

## Pixie

| Característica | Valor | Fonte |
|---|---|---|
| experiência | +50 | cboh |
| ladrão: furtar bolsos | +20 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +15 | cbohbase |
| ladrão: esconder-se | +15 | cbohbase |
| CA natural | +5 | cboh |
| poder UVPCON | +1 | cboh |
| poder UVPDIS | +1 | cboh |
| poder UVPINV | +1 | cboh |
| poder UVPTEN | +1 | cboh |
| Força | -1 | cboh |
| Destreza | +1 | cboh |
| Constituição | -1 | cboh |
| Carisma | +1 | cboh |
| faixa de Força | 3 a 14 | cboh |
| faixa de Destreza | 8 a 19 | cboh |
| faixa de Constituição | 7 a 16 | cboh |
| faixa de Inteligência | 6 a 18 | cboh |
| faixa de Sabedoria | 3 a 16 | cboh |
| faixa de Carisma | 3 a 18 | cboh |

Do livro, e não cabe: voo (o motor não tem voo; cboh).

Do livro, e não cabe: invisível por natureza (ficaria acima das outras (lei do equilíbrio): aqui é uma vez por dia; cboh).

## Homem-lagarto

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +10 | cbohbase |
| ladrão: abrir fechaduras | +5 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +15 | cbohbase |
| ladrão: esconder-se | +10 | cbohbase |
| CA natural | +5 | cboh |
| poder UVLGARS | +1 | sp |
| poder UVRPLAG | +1 | motm |
| faixa de Força | 8 a 18 | cboh |
| faixa de Destreza | 3 a 18 | cboh |
| faixa de Constituição | 6 a 18 | cboh |
| faixa de Inteligência | 3 a 17 | cboh |
| faixa de Sabedoria | 3 a 18 | cboh |
| faixa de Carisma | 3 a 16 | cboh |

Do livro, e não cabe: nado, passo 6 e pele que precisa ser molhada (o motor não cumpre; cboh).

Do livro, e não cabe: prender o fôlego (o motor não tem afogamento; motm).

## Minotauro

| Característica | Valor | Fonte |
|---|---|---|
| ladrão: furtar bolsos | +10 | cbohbase |
| ladrão: abrir fechaduras | +5 | cbohbase |
| ladrão: achar armadilhas | +5 | cbohbase |
| ladrão: mover-se em silêncio | +10 | cbohbase |
| ladrão: esconder-se | +10 | cbohbase |
| vida no nível 1 | +6 | cboh |
| CA natural | +4 | cboh |
| visão no escuro | +1 | cboh |
| imune a labirinto | +1 | cboh |
| moral | +3 | cboh |
| poder UVTCABS | +1 | sp |
| acerto pelo tamanho | -1 | srd |
| armadura | -1 | srd |
| Força | +2 | cboh |
| Constituição | +2 | cboh |
| Sabedoria | -2 | cboh |
| Carisma | -2 | cboh |
| faixa de Força | 12 a 20 | cboh |
| faixa de Destreza | 5 a 14 | cboh |
| faixa de Constituição | 12 a 20 | cboh |
| faixa de Inteligência | 5 a 14 | cboh |
| faixa de Sabedoria | 3 a 16 | cboh |
| faixa de Carisma | 3 a 16 | cboh |

Do livro, e não cabe: faro e bônus de surpresa (o motor não tem; cboh).

Do livro, e não cabe: investida (Goring Rush) (o motor não tem ação de correr; motm).

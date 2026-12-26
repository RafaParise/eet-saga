# Classes e kits: o que os livros dão e o que o jogo tem (P199)

Gerado por `python3 ferramentas/livros_classes.py JOGO --md ARQ`; não editar à mão. Fonte dos dados: `docs/classes-livros.json` e `docs/classes-fontes.json`.
Regra: classe que existe no AD&D 2 confere com o Player's Handbook, que é a regra do jogo; monge, feiticeiro e bárbaro, com o SRD 3.5. Classe fraca (medida em `CLASSES.md`) pode receber do SRD 3.5 o que o livro dá.

## FIGHTER
Livro: Player's Handbook, AD&D 2 (TSR, 1989), cap. 3. https://adnd2e.fandom.com/wiki/Fighter_(PHB)

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| especialização em armas, só do guerreiro | 1 | tem | dito na descrição da classe |
| d10 de vida | 1 | tem | dito na descrição da classe |
| ataques a mais por rodada | 7 | tem, do próprio jogo | tabela do próprio motor: meio ataque no 7 e no 13 |
| seguidores e castelo | 9 | não cabe | regra de mesa: seguidores, castelo, dízimo ou idioma não existem no jogo |

## PALADIN
Livro: Player's Handbook, AD&D 2 (TSR, 1989), cap. 3. https://adnd2e.fandom.com/wiki/Paladin_(PHB)

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| detectar o mal à vontade | 1 | tem | GA_SPCL212 |
| +2 em todas as salvaguardas | 1 | tem | dito na descrição da classe |
| imune a doenças | 1 | tem | AP_CDIPLID |
| curar pelas mãos, 2 pontos por nível, uma vez por dia | 1 | tem | GA_SPCL211 |
| curar doença | 1 | tem | GA_CDIPLCD |
| aura de proteção de 3 m: maus e invocados com -1 para acertar | 1 | tem | AP_UVPLAUR |
| círculo de poder com a espada sagrada | 1 | não cabe | é poder da espada, e a Vingadora Sagrada do jogo já dissipa e dá resistência à magia |
| repelir mortos-vivos como clérigo dois níveis abaixo | 3 | tem | dito na descrição da classe |
| cavalo de guerra | 4 | não cabe | o motor não tem montaria |
| magias de sacerdote | 9 | tem | dito na descrição da classe |
| limite de 10 itens mágicos, dízimo | 1 | não cabe | regra de mesa: seguidores, castelo, dízimo ou idioma não existem no jogo |

## RANGER
Livro: Player's Handbook, AD&D 2 (TSR, 1989), cap. 3. https://adnd2e.fandom.com/wiki/Ranger_(PHB)

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| duas armas sem penalidade | 1 | tem | dito na descrição da classe |
| rastrear | 1 | tem | GA_SPCL922 |
| esconder-se e mover-se em silêncio com couro | 1 | tem | dito na descrição da classe |
| inimigo de espécie, +4 para acertar | 1 | tem | dito na descrição da classe |
| empatia com animais | 1 | tem | GA_SPCL311 |
| magias de planta e animal | 8 | tem | dito na descrição da classe |
| seguidores | 10 | não cabe | regra de mesa: seguidores, castelo, dízimo ou idioma não existem no jogo |

## MAGE
Livro: Player's Handbook, AD&D 2 (TSR, 1989), cap. 3. https://adnd2e.fandom.com/wiki/Specialist_Wizard_(PHB)

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| especialista: uma magia a mais por círculo | 1 | tem, do próprio jogo | IsSpecialist na criação; visto na ficha |
| especialista: bônus na salvaguarda contra a própria escola | 1 | tem, do próprio jogo | CGameEffect::CheckSave soma 2 quando a escola é a do kit (o livro dá 1; é o número do jogo original) |
| especialista: alvo com penalidade contra a escola dele | 1 | tem, do próprio jogo | CSpell::GetAbilityEffect olha a escola do kit; o texto do jogo diz -2 |
| +15% para aprender a própria escola, -15% as outras | 1 | tem, do próprio jogo | CGameEffectLearnSpell olha a escola do kit |
| criar itens mágicos | 9 | não cabe | no jogo quem cria são o Cromwell, o Thalantyr e os outros artesãos |

## CLERIC
Livro: Player's Handbook, AD&D 2 (TSR, 1989), cap. 3. https://adnd2e.fandom.com/wiki/Cleric_(PHB)

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| magias de sacerdote | 1 | tem | dito na descrição da classe |
| repelir mortos-vivos | 1 | tem | dito na descrição da classe |
| magias a mais por Sabedoria | 1 | tem, do próprio jogo | tabela do jogo original (mxsplwis) |
| seguidores e templo | 8 | não cabe | regra de mesa: seguidores, castelo, dízimo ou idioma não existem no jogo |

## DRUID
Livro: Player's Handbook, AD&D 2 (TSR, 1989), cap. 3. https://adnd2e.fandom.com/wiki/Druid_(PHB)

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| +2 nas salvaguardas contra fogo e eletricidade | 1 | não cabe | o motor soma salvaguarda por escola de magia ou por criatura, nunca por elemento do dano; o que o jogo dá no lugar são resistências (níveis 15, 18, 21 e 24) |
| identificar plantas e água, passar no mato sem rastro, idiomas do bosque | 3 | não cabe | não há esses testes no jogo |
| imune ao encanto de dríades e ninfas | 7 | não cabe | elas usam o mesmo Encantamento Terrível dos magos (spwi316): bloquear daria imunidade também aos magos, mais do que o livro |
| virar mamífero, 1 vez por dia cada forma | 7 | tem | GA_SPCL611 |
| virar réptil ou ave | 7 | não cabe | nenhum dos jogos tem forma de réptil ou de ave para o jogador, com animação e números próprios |
| curar ao mudar de forma | 7 | tem, do próprio jogo | visto em jogo: 'Recebeu Cura' a cada forma do Icewind Dale (provar_druida.py) |
| imune a venenos naturais | 16; no jogo, 9 (como no original) | tem | AP_CDIDRPS |
| entrar nos planos elementais | 17 | não cabe | não há o lugar no jogo; as três formas de elemental vêm nos níveis 11, 13 e 15 |

## THIEF
Livro: Player's Handbook, AD&D 2 (TSR, 1989), cap. 3. https://adnd2e.fandom.com/wiki/Thief_(PHB)

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| habilidades de ladrão com pontos por nível | 1 | tem | dito na descrição da classe |
| golpe pelas costas, x2 a x5 | 1 | tem | dito na descrição da classe |
| ler idiomas | 4 | não cabe | não há texto cifrado no jogo |
| usar pergaminhos de mago | 10 | tem, do próprio jogo | poder de alto nível Usar Qualquer Item, do jogo original |
| seguidores | 10 | não cabe | regra de mesa: seguidores, castelo, dízimo ou idioma não existem no jogo |
| acerto de 3/4 do nível (+15 no 20) (SRD 3.5) | 4 | tem | AP_UVLBAC |
| 2º e 3º ataque (SRD 3.5) | 8 | tem | AP_UVLBAT |
| evasão (SRD 3.5) | 2; no jogo, 7 (como no original) | tem | AP_CDIEVAD |
| ataque furtivo, talentos especiais do 10 em diante (SRD 3.5) | 1 | versão 2 | P202 |
| achar armadilhas (SRD 3.5) | 1 | tem | dito na descrição da classe |
| sentir armadilhas: +1 no salvamento a cada 3 níveis (SRD 3.5) | 3 | não cabe | armadilha do jogo é uma magia lançada no alvo: o motor não separa o salvamento contra armadilha dos outros |
| esquiva sobrenatural no 4 e aprimorada no 8 (SRD 3.5) | 4 | versão 2 | P202 |

## BARD
Livro: Player's Handbook, AD&D 2 (TSR, 1989), cap. 3. https://adnd2e.fandom.com/wiki/Bard_(PHB)

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| bater carteiras | 1 | tem | dito na descrição da classe |
| escalar, ouvir ruídos, ler idiomas | 1 | não cabe | não há esses testes no jogo |
| magias de mago | 2 | tem | dito na descrição da classe |
| inspirar os aliados com a canção | 1 | tem | dito na descrição da classe |
| conhecer lendas e itens | 1 | tem | dito na descrição da classe |
| contracanção | 1; no jogo, 7 (como no original) | tem | GA_#BARD4 |
| mudar o humor da plateia | 1 | não cabe | a reação no jogo vem do Carisma e da reputação |
| usar itens de outras classes | 10 | tem, do próprio jogo | poder de alto nível Usar Qualquer Item, do jogo original |

## MONK
Livro: SRD 3.5 (Player's Handbook 3.5, cap. 3). https://www.dandwiki.com/wiki/SRD:Monk

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| rajada de golpes | 1 | tem | dito na descrição da classe |
| golpe atordoante | 1 | tem | GA_SPCL811 |
| desviar projéteis | 2 | tem | dito na descrição da classe |
| movimento rápido | 3 | tem | dito na descrição da classe |
| mente serena: contra encantos | 3; no jogo, 9 (como no original) | tem | AP_SPCL817 |
| pureza do corpo: imune a doença | 5 | tem | AP_SPCL814 |
| curar a si mesmo | 7 | tem | GA_SPCL815 |
| corpo de diamante: imune a veneno | 11 | tem | AP_SPCL818 |
| alma de diamante: resistência à magia | 13; no jogo, 14 (como no original) | tem | AP_SPCL819 |
| palma tremenda | 15; no jogo, 13 (como no original) | tem | GA_SPCL820 |
| corpo perfeito | 20 | tem | AP_SPCL821 |
| evasão, queda lenta, passo abundante, corpo vazio | 2 | versão 2 | P201 |
| golpe desarmado que cresce com o nível | 1 | tem | dito na descrição da classe |
| talento de monge do 6: desarmar ou derrubar | 6 | versão 2 | P201 |
| punho que vale como arma mágica | 4 | tem | dito na descrição da classe |
| evasão aprimorada | 9 | versão 2 | P201 |
| rajada maior: mais um ataque | 11 | tem | dito na descrição da classe |
| corpo atemporal, língua do sol e da lua | 17 | não cabe | envelhecer e falar outro idioma não existem no jogo |

## SORCERER
Livro: SRD 3.5 (Player's Handbook 3.5, cap. 3). https://www.dandwiki.com/wiki/SRD:Sorcerer

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| magias sem preparar, poucas conhecidas | 1 | tem | dito na descrição da classe |
| familiar | 1 | tem, do próprio jogo | magia Encontrar Familiar, à venda em toda loja de pergaminhos (componente 1230) |

## BARBARIAN
Livro: SRD 3.5 (Player's Handbook 3.5, cap. 3). https://www.dandwiki.com/wiki/SRD:Barbarian

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| movimento rápido | 1 | tem | dito na descrição da classe |
| fúria, uma por dia a cada 4 níveis | 1 | tem | GA_SPCL152 |
| esquiva sobrenatural: sem golpe pelas costas | 2 | tem | dito na descrição da classe |
| redução de dano | 7; no jogo, 11 (como no original) | tem | AP_SPCL153 |
| fúria maior no 11 e poderosa no 20 | 11 | versão 2 | P203 |
| analfabetismo | 1 | não cabe | desvantagem de mesa: ler idioma não existe no jogo |
| sentir armadilhas: +1 no salvamento a cada 3 níveis | 3 | não cabe | armadilha do jogo é uma magia lançada no alvo: o motor não separa o salvamento contra armadilha dos outros |
| esquiva sobrenatural aprimorada: nunca flanqueado | 5 | tem | dito na descrição da classe |
| vontade indomável: +4 contra encantamento em fúria | 14 | tem | dito na descrição da classe |
| fúria sem cansaço | 17 | tem, do próprio jogo | a fúria do jogo não cansa em nível nenhum |

## SHAMAN
Livro: classe do Baldur's Gate: Siege of Dragonspear, sem livro de AD&D. 

| Característica do livro | Nível | No jogo | Onde ou por quê |
|---|---|---|---|
| dança xamânica e magias do original | 1 | tem, do próprio jogo | fontes_classes.py compara a tabela com a do jogo original |

## Kits
A fonte de cada kit é o jogo comprado que o traz. Poder a mais do que o original tem a fonte ao lado.

| Kit | Jogos que o trazem | Poderes a mais e a fonte |
|---|---|---|
| BERSERKER | BG1, BG2, IWD1 | nenhum |
| WIZARD_SLAYER | BG1, BG2, IWD1 | nenhum |
| KENSAI | BG1, BG2, IWD1 | nenhum |
| CAVALIER | BG1, BG2, IWD1 | paladino imune a doença no 1 (igual ao IWD1); paladino imune a medo no 3 (igual ao IWD1); Golpear o Mal do paladino no 1 (igual ao IWD1); Curar Doença do paladino no 1 (igual ao IWD1) |
| INQUISITOR | BG1, BG2, IWD1 | paladino imune a doença no 1 (igual ao IWD1); paladino imune a medo no 3 (igual ao IWD1); Golpear o Mal do paladino no 1 (igual ao IWD1); Curar Doença do paladino no 1 (igual ao IWD1) |
| UNDEAD_HUNTER | BG1, BG2, IWD1 | paladino imune a doença no 1 (igual ao IWD1); paladino imune a medo no 3 (igual ao IWD1); Golpear o Mal do paladino no 1 (igual ao IWD1); Curar Doença do paladino no 1 (igual ao IWD1) |
| FERALAN | BG1, BG2, IWD1 | nenhum |
| STALKER | BG1, BG2, IWD1 | nenhum |
| BEASTMASTER | BG1, BG2, IWD1 | nenhum |
| ASSASIN | BG1, BG2, IWD1 | evasão do ladrão no 7 (igual ao IWD1); +1 para acertar nos níveis 4, 8, 12, 16 e 20, ladrão de classe única (SRD 3.5, Table: The Rogue, Base Attack Bonus (+15 no 20)); meio ataque a mais nos níveis 8 e 15, ladrão de classe única e kits (SRD 3.5, Table: The Rogue: 2º ataque no 8 (+6/+1) e 3º no 15 (+11/+6/+1)) |
| BOUNTY_HUNTER | BG1, BG2, IWD1 | evasão do ladrão no 7 (igual ao IWD1); +1 para acertar nos níveis 4, 8, 12, 16 e 20, ladrão de classe única (SRD 3.5, Table: The Rogue, Base Attack Bonus (+15 no 20)); meio ataque a mais nos níveis 8 e 15, ladrão de classe única e kits (SRD 3.5, Table: The Rogue: 2º ataque no 8 (+6/+1) e 3º no 15 (+11/+6/+1)) |
| SWASHBUCKLER | BG1, BG2, IWD1 | evasão do ladrão no 7 (igual ao IWD1); meio ataque a mais nos níveis 8 e 15, ladrão de classe única e kits (SRD 3.5, Table: The Rogue: 2º ataque no 8 (+6/+1) e 3º no 15 (+11/+6/+1)) |
| BLADE | BG1, BG2, IWD1 | canção 1 do bardo do Icewind Dale, no 1 (igual ao IWD1); canção 2 do bardo do Icewind Dale, no 3 (igual ao IWD1); canção 3 do bardo do Icewind Dale, no 5 (igual ao IWD1); canção 4 do bardo do Icewind Dale, no 7 (igual ao IWD1); canção 5 do bardo do Icewind Dale, no 9 (igual ao IWD1); canção 6 do bardo do Icewind Dale, no 11 (igual ao IWD1) |
| JESTER | BG1, BG2, IWD1 | canção 1 do bardo do Icewind Dale, no 1 (igual ao IWD1); canção 2 do bardo do Icewind Dale, no 3 (igual ao IWD1); canção 3 do bardo do Icewind Dale, no 5 (igual ao IWD1); canção 4 do bardo do Icewind Dale, no 7 (igual ao IWD1); canção 5 do bardo do Icewind Dale, no 9 (igual ao IWD1); canção 6 do bardo do Icewind Dale, no 11 (igual ao IWD1) |
| SKALD | BG1, BG2, IWD1 | canção 1 do bardo do Icewind Dale, no 1 (igual ao IWD1); canção 2 do bardo do Icewind Dale, no 3 (igual ao IWD1); canção 3 do bardo do Icewind Dale, no 5 (igual ao IWD1); canção 4 do bardo do Icewind Dale, no 7 (igual ao IWD1); canção 5 do bardo do Icewind Dale, no 9 (igual ao IWD1); canção 6 do bardo do Icewind Dale, no 11 (igual ao IWD1) |
| TOTEMIC_DRUID | BG1, BG2, IWD1 | druida imune a veneno no 9 (igual ao IWD1); resistências elementais do druida no 15 (igual ao IWD1) |
| SHAPESHIFTER | BG1, BG2, IWD1 | druida imune a veneno no 9 (igual ao IWD1); resistências elementais do druida no 15 (igual ao IWD1) |
| BEAST_FRIEND | BG1, BG2, IWD1 | forma de besouro broca no 7 (igual ao IWD1); forma de lobo do inverno no 5 (igual ao IWD1); forma de urso polar no 9 (igual ao IWD1); forma de elemental do fogo no 11 (igual ao IWD1); forma de elemental da terra no 13 (igual ao IWD1); forma de elemental da água no 15 (igual ao IWD1); druida imune a veneno no 9 (igual ao IWD1); resistências elementais do druida no 15 (igual ao IWD1) |
| TALOS | BG1, BG2, IWD1, IWD2 | nenhum |
| HELM | BG1, BG2, IWD1, IWD2 | nenhum |
| LATHANDER | BG1, BG2, IWD1, IWD2 | nenhum |
| ABJURER | BG1, BG2, IWD1, IWD2 | nenhum |
| CONJURER | BG1, BG2, IWD1, IWD2 | nenhum |
| DIVINER | BG1, BG2, IWD1, IWD2 | nenhum |
| ENCHANTER | BG1, BG2, IWD1, IWD2 | nenhum |
| ILLUSIONIST | BG1, BG2, IWD1, IWD2 | nenhum |
| INVOKER | BG1, BG2, IWD1, IWD2 | nenhum |
| NECROMANCER | BG1, BG2, IWD1, IWD2 | nenhum |
| TRANSMUTER | BG1, BG2, IWD1, IWD2 | nenhum |
| WILDMAGE | BG1, BG2, IWD1 | nenhum |
| BARBARIAN | BG1, BG2, IWD1 | nenhum |
| BLACKGUARD | BG1, BG2, IWD1 | nenhum |
| SHADOWDANCER | BG1, BG2, IWD1 | evasão do ladrão no 7 (igual ao IWD1); +1 para acertar nos níveis 4, 8, 12, 16 e 20, ladrão de classe única (SRD 3.5, Table: The Rogue, Base Attack Bonus (+15 no 20)); meio ataque a mais nos níveis 8 e 15, ladrão de classe única e kits (SRD 3.5, Table: The Rogue: 2º ataque no 8 (+6/+1) e 3º no 15 (+11/+6/+1)) |
| DWARVEN_DEFENDER | BG1, BG2, IWD1 | nenhum |
| DRAGON_DISCIPLE | BG1, BG2, IWD1 | discípulo de dragão imune a sono e paralisia no 16 (SRD 3.5, Dragon Disciple, Dragon Apotheosis: immunity to sleep and paralysis effects) |
| DARK_MOON | BG1, BG2, IWD1, IWD2 | nenhum |
| SUN_SOUL | BG1, BG2, IWD1 | nenhum |
| OHTYR | BG1, BG2, IWD1 | nenhum |
| OHTEMPUS | BG1, BG2, IWD1, IWD2 | nenhum |
| OHILMATER | IWD2 | nenhum |
| OHSELUNE | IWD2 | nenhum |
| OHOGHMA | IWD2 | Guardião do Conhecimento de Oghma: +5 de Conhecimento no 1 (IWD2: Oghma's Knowledge, +1 em Alquimia e Conhecimento Arcano) |
| OHBANE | IWD2 | Dreadmaster de Bane imune a medo (o componente 1370 tira a imunidade a encanto, que nenhum livro dá) (Faiths & Avatars (TSR, 1996), p. 38; Faiths and Pantheons (2002), p. 189) |
| OHMASK | IWD2 | nenhum |
| PL_ILMATER | IWD2 | paladino imune a doença no 1 (igual ao IWD1); paladino imune a medo no 3 (igual ao IWD1); Golpear o Mal do paladino no 1 (igual ao IWD1); Curar Doença do paladino no 1 (igual ao IWD1) |
| PL_HELM | IWD2 | Paladino de Helm: Aura de Coragem no 10, com os aliados a até 3 m imunes a medo (SRD 5.1 (Player's Handbook, 5ª edição), Paladin, Aura of Courage: at 10th level, friendly creatures within 10 feet can't be frightened); paladino imune a doença no 1 (igual ao IWD1); paladino imune a medo no 3 (igual ao IWD1); Golpear o Mal do paladino no 1 (igual ao IWD1); Curar Doença do paladino no 1 (igual ao IWD1) |
| PL_MYSTRA | IWD2 | paladino imune a doença no 1 (igual ao IWD1); paladino imune a medo no 3 (igual ao IWD1); Golpear o Mal do paladino no 1 (igual ao IWD1); Curar Doença do paladino no 1 (igual ao IWD1) |
| OLD_ORDER | IWD2 | nenhum |
| BROKEN_ONES | IWD2 | nenhum |

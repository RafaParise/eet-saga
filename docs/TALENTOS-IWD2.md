# Talentos do Icewind Dale 2 na saga (P89)

Gerado por `ferramentas/talentos_iwd2.py --gravar`; não editar à mão. As decisões ficam em `docs/talentos-iwd2.json`.

**75 talentos:** 33 sim (entra); 22 provar (entra se a prova em jogo mostrar que o motor faz); 16 coberto (a saga já tem a mesma coisa por outra regra); 2 pericia (depende das perícias (P90)); 2 nao (não entra).

## Ritmo do IWD2 [Certo: LVLFEAT.2DA e FEATCLAS.2DA do jogo]

- Um talento nos níveis 1, 3, 6, 9 e a cada 3 até o 30. O extra de classe está na FEATCLAS (guerreiro no 1, 2, 4...; mago no 1, 5...).

## Pela tela de poderes de alto nível: DESCARTADO, com prova (25/12, `_prova-d`)

- O motor abre a tela no nível 3 com `LUNUMAB.2DA` = 3 / 1 / 99 / 1 (visto: mago, guerreiro/mago e ladrão de nível 3 escolheram; controle de fábrica no nível 24 igual).
- `RATE` é multiplicador por nível, truncado a cada subida (`CRuleTables::GetNumLevelUpAbilities`): 1/3 dá zero para sempre em quem sobe um nível por vez.
- `MIN_LEV` das `LU*.2DA` NÃO é nível: o motor compara com um sinal que vale 1 e, em algumas multiclasses, soma 16 ou 32. Pôr 3, 18 ou 20 ali apaga o poder para sempre. Foi o que fez a tela não abrir nas provas anteriores.
- A lista para na primeira linha com `*` em ABILITY: linha nova depois dela não existe.
- Logo não dá para oferecer no 3 e no 6 e nada no 4 só com tabela, e quem salta níveis escolheria a mais.

## Desenho: janela nossa

- Como a janela de cores do Rupert (Lua): devidos = os da tabela do IWD2 pelo nível da pessoa, menos os já escolhidos; cada escolha é uma magia permanente na pessoa.
- Serve igual à equipe criada, aos recrutáveis, a quem salta níveis e a save já começado; os poderes de alto nível de fábrica não mudam.
- Multiclasse e classe dupla: qual nível conta ainda está por decidir. No IWD2 é o nível TOTAL da pessoa, conta que não existe igual na 2ª edição.
- Os efeitos marcados `sim` ainda têm de ser vistos em jogo, um a um; Vontade, Fortitude e Reflexos seguem a mesma conversão das magias do IWD2 (P93).

## O que o motor oferece

- 340 efeitos nos símbolos do executável (`nm -C BaldursGateII`, nomes `CGameEffect...::ApplyEffect`). Existir o nome não prova o comportamento: cada um ainda se vê em jogo.

## sim: entra

| Nº | Talento | Requisito no IWD2 | O que faz no IWD2 | Na saga |
|---|---|---|---|---|
| 0 | Aegis of Rime | You must be able to cast 4th level spells and have a Spellcraft of 10 or higher | Grants 5 Cold Resistance (permanent), and a +20% increase to all Cold Damage done. | resistência +5 e +20% no dano desse elemento; requisito de magia: lançar magia de 4º círculo (frio) |
| 1 | Ambidexterity | Dex 15+ | You ignore all penalites for using an off hand. You are neither left-handed nor right-handed. | tira a pena da mão esquerda; Des 15+ |
| 2 | Aqua Mortis | You must be able to cast 4th level spells and have a Spellcraft of 10 or higher | Grants 5 Acid Resistance (permanent), and a +20% increase to all Acid Damage done. | resistência +5 e +20% no dano desse elemento; requisito de magia: lançar magia de 4º círculo (ácido) |
| 7 | Bullheaded | Human or dwarf | You receive a +1 bonus on Will saves and a +2 bonus on Intimidate checks. | +1 nas resistências que valem por Vontade; humano ou anão; a parte de Intimidar fica com o P90 |
| 12 | Dash | nenhum | Your character moves about 15% faster than normal. | 15% mais rápido |
| 13 | Deflect Arrows | Dex 13+ | The character gains a +1 miscellanous bonus against missile weapons. | +1 na classe de armadura contra projéteis; Des 13+ |
| 15 | Discipline | nenhum | You gain a +1 bonus on Will saves and a +2 bonus on Concentration checks. | +1 nas resistências que valem por Vontade; a parte de Concentração fica com o P90 |
| 16 | Dodge | Dex 13+ | You receive a +1 dodge bonus to armor class against attacks from an opponent. | +1 na classe de armadura; Des 13+ |
| 17 | Envenom Weapon | 1 level of rogue, Alchemy 8 or greater | The first successful attack with the weapon forces a Fortitude save (20 DC) or the target temporarily loses 1d6 points of Constitution. One round later, the target must make a second Fortitude save (20 DC) or lose an additional 1d6 points of Constitution. The  | veneno na arma, como o do Assassino, com o efeito em Constituição do IWD2; ladrão |
| 19 | Expertise | Int 13+ | When you use the attack action or full attack action in melee, you can take a penalty of as much as -5 on your attack and add the same number (up to +5) to your Armor Class. This number may not exceed your base attack bonus. The changes to attack rolls and arm | modo que se liga e desliga: até -5 no acerto e +5 na armadura; Int 13+ |
| 20 | Extra Rage | 1 level of barbarian | Allows a barbarian an extra use of their rage ability one time per day. This feat may be taken up to three times. | somar uma escolha na classe certa: um uso a mais por dia, até três vezes (fúria do bárbaro) |
| 21 | Extra Wild Shape | 3 levels of druid | Allows a druid with wild shape to gain an additional use per day. This feat may be taken up to three times. | somar uma escolha na classe certa: um uso a mais por dia, até três vezes (formas do druida) |
| 22 | Extra Smiting | 2 levels of paladin | Allows a paladin to gain an additional smite evil use per day. This feat may be taken up to three times. | somar uma escolha na classe certa: um uso a mais por dia, até três vezes (castigar o mal do paladino, nos kits que o têm) |
| 24 | Fiendslayer | 8th level Paladin, Weapon Focus in Large Swords or Greatswords | Allows a paladin to gain a +2 bonus to hit and damage against chimeras, demons, dragons, and half-dragons. | +2 no acerto e no dano contra demônios, dragões, meio-dragões e quimeras; paladino de nível 8 |
| 26 | Great Fortitude | nenhum | You get a +2 bonus to all Fortitude saving throws. | +2 nas resistências que valem por Fortitude |
| 28 | Heretic's Bane | The ability to cast divine spells, base attack bonus +4 or greater | The character gains a +1 bonus to hit and damage against clerics and druids. | +1 no acerto e no dano contra clérigos e druidas; quem lança magia divina, TAC0 16 ou melhor |
| 30 | Improved Critical | Base attack bonus +8 or higher | When determining criticals, the threat range of the weapon being wielded is increased by 1. | margem de acerto crítico maior em 1; TAC0 12 ou melhor |
| 32 | Improved Initiative | nenhum | The weapon speed and casting time for all spells is reduced by 1 to a minimum of 1. | arma e magia 1 mais rápidas, mínimo 1 |
| 33 | Improved Turning | 1 level Cleric or 3 levels of paladin | After a successful turning, the character is able to rebuke or destroy 2 extra Hit Dice of undead. | expulsa como se tivesse 2 níveis a mais; clérigo, ou paladino de nível 3 |
| 34 | Iron Will | nenhum | You get a +2 bonus to all Will saving throws. | +2 nas resistências que valem por Vontade |
| 35 | Lightning Reflexes | nenhum | You get a +2 bonus to all Reflex saving throws. | +2 nas resistências que valem por Reflexos |
| 37 | Luck of Heroes | Human | You receive a +1 luck bonus on all saving throws. | +1 em todas as resistências; humano |
| 45 | Maximized Attacks | 4 ranks in Concentration and Weapon Specialization in 2 weapons | All attacks do maximum damage for 10 seconds. Usable 1/day. | dano máximo por 10 segundos, uma vez por dia; especialista em duas armas |
| 47 | Power Attack | Str 13+ | On your action, before making attack rolls for a round, you may choose to subtract a number from all melee attack rolls and add the same number to all melee damage rolls. This number may not exceed your base attack bonus. The penalty on attacks and bonus on da | modo que se liga e desliga: tira do acerto e põe no dano, só corpo a corpo; For 13+ |
| 51 | Scion of Storms | You must be able to cast 4th level spells and have a Spellcraft of 10 or higher | Grants 5 Electrical resistance (permanent) and a +20% to all electrical damage done. | resistência +5 e +20% no dano desse elemento; requisito de magia: lançar magia de 4º círculo (eletricidade) |
| 65 | Spirit of Flame | You must be able to cast 4th level spells and have a Spellcraft of 10 or higher | Grants 5 Fire Resistance (permanent), and a +20% increase to all Fire Damage done. | resistência +5 e +20% no dano desse elemento; requisito de magia: lançar magia de 4º círculo (fogo) |
| 67 | Stunning Attack | Dex 13+, Wis 13+, base attack bonus +8 or higher | When attacking with Stunning Attack, it forces a foe damaged by your unarmed attack to make a Fortitude saving throw (DC 10 + one-half you level + Wis modifier), in addition to dealing damage normally. If the defender fails his saving throw, he is stunned for  | soco que atordoa, como o do monge; Des 13+, Sab 13+, TAC0 12 ou melhor |
| 68 | Subvocal Casting | Ability to cast Arcane or Divine spells | This feat conveys the ability to cast spells while silenced. | lançar magia em silêncio, com o efeito da Vocalização que o jogo já tem |
| 69 | Toughness | nenhum | You gain +3 hit points. | +3 pontos de vida, até cinco vezes |
| 70 | Two-Weapon Fighting | nenhum | Your penalties for fighting with two weapons are reduced by 2. | tira 2 da pena das duas mãos, além do estilo de duas armas |
| 72 | Wild Shape, Boring Beetle | 5 Levels of Druid | This grants the ability to shapeshift into a Boring Beetle. | forma do besouro perfurador; druida de nível 5 |
| 73 | Wild Shape, Panther | 5 levels of Druid | This grants the incredible ability of shapeshifting into the form of a panther. | forma da pantera; druida de nível 5 |
| 74 | Wild Shape, Shambling Mound | 8 Levels of Druid | This grants the incredible ability of shapeshifting into the form of a Shambling Mound. | forma do monte trepidante; druida de nível 8 |

## provar: entra se a prova em jogo mostrar que o motor faz

| Nº | Talento | Requisito no IWD2 | O que faz no IWD2 | Na saga |
|---|---|---|---|---|
| 5 | Arterial Strike | At least one level of rogue, base attack bonus +4 or higher | Allows the rogue to sacrifice 1d6 points of sneak attack damage to inflict a bleeding wound that causes damage over many rounds. | sangramento por várias rodadas; ladrão, TAC0 16 ou melhor; o motor tem um efeito que aplica magia só na punhalada (`CGameEffectBackStabSpell`, visto nos símbolos); falta ver em jogo |
| 6 | Blind-Fight | nenhum | In melee, every time you miss because of concealment, you can reroll your miss chance percentile roll one time to see if you actually hit. An invisible attacker gets no bonus to hit you in melee. That is, you don't lose your positive Dexterity bonus to Armor C | lutar às cegas: ver se há efeito que tire só a pena contra inimigo invisível |
| 8 | Cleave | Strength 13+, Power Attack feat | If you deal enough damage with a melee weapon to kill your target, then you will get another immediate, extra melee attack against another creature in the immediate vicinity. You cannot move before making this extra attack. The attack is with the same weapon a | golpe extra ao matar: ver se o motor avisa a morte a quem bateu |
| 9 | Combat Casting | nenhum | You get a +4 bonus to Concentration checks made to cast a spell while being injured. | menos chance de perder a magia ao apanhar: ver se o motor deixa mexer nessa conta |
| 11 | Crippling Strike | 10th level rogue | Any time the character makes a successful sneak attack, the attack does its normal damage and also causes 1 point of temporary Strength damage. | tira 1 de Força; ladrão de nível 10; o motor tem um efeito que aplica magia só na punhalada (`CGameEffectBackStabSpell`, visto nos símbolos); falta ver em jogo |
| 14 | Dirty Fighting | Dex 13+, base attack bonus +2 or greater | On a critical hit, the character causes Blindness (50% chance) or Slow (50% chance) for five rounds unless a Fortitude save is made. Undead, golems, and elementals are immune to these effects. | cegueira ou lentidão no acerto crítico; Des 13+, TAC0 18 ou melhor; o motor tem `CGameEffectCriticalHitSpell`; falta ver em jogo |
| 27 | Hamstring | At least three levels of rogue | Allows a rogue character to sacrifice 2d6 points of sneak attack damage to reduce the target's movement by 50% for ten rounds. | corta o movimento pela metade por dez rodadas; ladrão de nível 3; o motor tem um efeito que aplica magia só na punhalada (`CGameEffectBackStabSpell`, visto nos símbolos); falta ver em jogo |
| 29 | Heroic Inspiration | At least one level of barbarian, bard or paladin | When the character drops below 50% hit points, he or she gains a +1 bonus to hit, damage, and saving throws. | +1 em acerto, dano e resistências abaixo de metade da vida; caminho a testar: efeito repetido com condição (`CGameEffectRepeatingApplyEffect`) |
| 31 | Improved Evasion | 10 Levels of Rogue | This ability works like evasion, except that while the rogue still takes no damage on a successful Reflex save against spells such as fireball or a breath weapon, he now takes only half damage on a failed save (the rogue's reflexes allow him to get out of harm | metade do dano mesmo ao falhar: ver o que as habilidades de alto nível do ladrão já fazem |
| 36 | Lingering Song | At least one level of bard | When a bard stops playing, the effects of his or her song last an additional 2 rounds. | canção dura 2 rodadas a mais: as canções da saga são refeitas a cada rodada |
| 48 | Precise Shot | nenhum | Reduces the to hit penalty for firing in close quarters from -8 to -4. | meia pena ao atirar de perto: ver se a pena é ajustável por pessoa |
| 49 | Rapid Shot | Dex 13+ | You can get one extra attack per round with a ranged weapon. The attack is at your highest base attack bonus, but each attack (the extra one and the normal ones) suffers -2 penalty. | um tiro a mais com -2 no acerto; o -2 só para arma de longe existe (`CGameEffectMissileTHAC0Bonus`), o ataque a mais só para ela não está achado; Des 13+ |
| 50 | Resist Poison | Gray dwarf, half-orc | You get a +4 bonus on Fortitude saving throws against poison. | +4 contra veneno: o motor separa resistência por tipo de teste, não por veneno; duergar e meio-orc, só no nível 1 |
| 58 | Slippery Mind | 10 Levels of Rogue | If you are affected by either Charm or Command enchantments and fail your saving throw, 1 round later you can attempt your saving throw again. You only get this one extra chance to succeed at your saving throw. | segunda chance contra encantamento e comando |
| 59 | Snake Blood | Human | You get a +2 bonus on Fortitude saving throws against poison and a +1 bonus on all Reflex saving throws. | +1 em Reflexos cabe; +2 contra veneno tem o limite do Resistir a Veneno; humano, só no nível 1 |
| 60 | Spell Focus, Enchantment | nenhum | Add +2 to the Difficulty Class for all saving throws against spells from this school of magic. | +2 na dificuldade contra a escola; achar no motor um efeito que valha só para as magias de quem lança |
| 61 | Spell Focus, Evocation | nenhum | Add +2 to the Difficulty Class for all saving throws against spells from this school of magic. | +2 na dificuldade contra a escola; achar no motor um efeito que valha só para as magias de quem lança |
| 62 | Spell Focus, Necromancy | nenhum | Add +2 to the Difficulty Class for all saving throws against spells from this school of magic. | +2 na dificuldade contra a escola; achar no motor um efeito que valha só para as magias de quem lança |
| 63 | Spell Focus, Transmutation | nenhum | Add +2 to the Difficulty Class for all saving throws against spells from this school of magic. | +2 na dificuldade contra a escola; achar no motor um efeito que valha só para as magias de quem lança |
| 64 | Spell Penetration | nenhum | You get a +2 bonus to caster level checks to beat a creature's spell resistance. | +2 para vencer a resistência a magia: ver se há efeito para isso |
| 66 | Strong Back | nenhum | Carry weight increased by 50%. | carregar 50% mais sem mexer na Força |
| 71 | Weapon Finesse | Proficient with small blade, base attack bonus +1 | With the selected weapon, you may use your Dexterity modifier instead of your Strength modifier on attack rolls. Since you need your second hand for balance, if you carry a shield, apply the shield's armor check penalty to your attack rolls. | Destreza no lugar da Força no acerto com lâmina curta |

## coberto: a saga já tem a mesma coisa por outra regra

| Nº | Talento | Requisito no IWD2 | O que faz no IWD2 | Na saga |
|---|---|---|---|---|
| 3 | Armor Proficiency | nenhum | When you wear a type of armor with which you are proficient, the armor check penalty applies only to Hide, Move Silently and Pick Pocket. | quem pode vestir cada armadura é regra da classe na 2ª edição |
| 18 | Exotic Weapon, Bastard Sword | nenhum | You make attack rolls with the weapon normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon Spe | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 23 | Extra Turning | 1 level of Cleric or 3 levels of Paladin | Grants a cleric or paladin an extra Turn Undead per day. This feat may be taken up to three times. | na 2ª edição expulsar mortos-vivos não tem limite por dia |
| 38 | Martial Weapon, Axe | nenhum | You make attack rolls with the weapon normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon Spe | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 39 | Martial Weapon, Bow | nenhum | You make attack rolls with the weapon normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon Spe | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 40 | Martial Weapon, Flail | nenhum | You make attack rolls with the weapon normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon Spe | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 41 | Martial Weapon, Great Sword | nenhum | You make attack rolls with the weapon normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon Spe | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 42 | Martial Weapon, Hammer | nenhum | You make attack rolls with the weapon normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon Spe | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 43 | Martial Weapon, Large Sword | nenhum | You make attack rolls with the weapon normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon Spe | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 44 | Martial Weapon, Polearm | nenhum | You make attack rolls with the weapon normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon Spe | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 52 | Shield Proficiency | nenhum | You can use a shield and suffer only the standard penalties. | usar escudo é regra da classe na 2ª edição |
| 53 | Simple Weapon, Crossbow | nenhum | You make attack rolls with simple weapons normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 54 | Simple Weapon, Mace | nenhum | You make attack rolls with simple weapons normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 55 | Simple Weapon, Missile | nenhum | You make attack rolls with simple weapons normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 56 | Simple Weapon, Quarterstaff | nenhum | You make attack rolls with simple weapons normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |
| 57 | Simple Weapon, Small Blade | nenhum | You make attack rolls with simple weapons normally. Two ranks in this feat is Weapon Focus, which grants +1 to hit. Three ranks in the feat is Weapon Specialization, which grants +2 to damage. Only characters with four or more levels of Fighter may take Weapon | os pontos de perícia com arma da 2ª edição já fazem isto (uma estrela = proficiente, duas = especialista); dar de novo somaria duas vezes |

## pericia: depende das perícias (P90)

| Nº | Talento | Requisito no IWD2 | O que faz no IWD2 | Na saga |
|---|---|---|---|---|
| 10 | Courteous Magocracy | nenhum | You receive a +2 on all Diplomacy and Spellcraft checks. | só mexe em Diplomacia e Identificar Magia |
| 25 | Forester | nenhum | You receive a +2 bonus on all Wilderness Lore checks. | só mexe em Sobrevivência |

## nao: não entra

| Nº | Talento | Requisito no IWD2 | O que faz no IWD2 | Na saga |
|---|---|---|---|---|
| 4 | Armored Arcana | The ability to cast arcane spells | Taking this feat reduces the chances of casting failure by 5%. This feat may be taken up to three times. | na 2ª edição a armadura impede a magia arcana por inteiro, sem percentual para baixar |
| 46 | Mercantile Background | Human, deep gnome, or gray dwarf | You receive a 5% discount on buying items and a 5% mark up on selling items at stores. | 5% de desconto em loja: o preço vem do Carisma, da reputação e da loja, não de um poder da pessoa |

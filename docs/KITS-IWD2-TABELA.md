# Kits do Icewind Dale 2: original, conversão e o que a saga tem (P96)

Gerado por `kits_iwd2.py`; não editar à mão. Base lida: `_leitura-24dez`.

## Poderes

| Kit | Poder | IWD2 | 2ª edição | Por quê | Na saga |
|---|---|---|---|---|---|
| OHILMATER | Pain Touch (`spin270`) | arma de toque: -2 de Força e Destreza por 70 s (10 rodadas de 7 s) | arma de toque: -2 de Força e Destreza por 60 s (10 rodadas de 6 s) | a rodada do IWD2 tem 7 s, a daqui 6 s | **falta**  |
| OHILMATER | Ilmater's Endurance (`spin267`) | +6 de Constituição, 1 rodada por nível | +6 de Constituição, 6 s por nível | só a rodada (7 s para 6 s); o atributo existe na 2ª edição | **outro número** (`ilmendu`) |
| LATHANDER | Lathander's Renewal (`spin271`) | cura 2 PV por nível | cura 2 PV por nível | igual | **falta**  |
| LATHANDER | Improved Turning (`texto:lathander`) | o talento diz: expulsa 2 dados de vida a mais | expulsa mortos-vivos como 2 níveis acima | na 2ª edição a tabela cruza nível com dado de vida | **falta**  |
| OHSELUNE | Selune's Freedom (`spin268`) | Movimentação Livre, 1 rodada por nível | os efeitos da SPPR403 da saga, 6 s por nível | só a rodada (7 s para 6 s) | **falta**  |
| OHSELUNE | Moon Shield (`spin269`) | +3 de resistência a magia, 1 rodada por nível | +15% de resistência a magia, 6 s por nível | 3ª edição: 1d20 contra a resistência, cada ponto vale 5%; na 2ª ela já é porcentagem | **falta**  |
| HELM | Helm's Watch (`spin265`) | +2 de CA e mais +2 contra projéteis, 1 rodada por nível | CA 2 pontos melhor e mais 2 contra projéteis, 6 s por nível | na 2ª edição a CA melhora para baixo; mesma chance no d20 | **falta**  |
| HELM | Helm's Shield (`spin266`) | +2 nos testes de resistência, 1 rodada por nível | +2 nos cinco testes de resistência, 6 s por nível | três testes (Fortitude, Reflexos, Vontade) viram os cinco da 2ª edição | **falta**  |
| OHOGHMA | Identify (`spin285`) | Identificar, 1 vez por dia, um objeto | +200 de Conhecimento por 1 turno, 1 vez por dia: abrir a descrição do objeto o identifica | o motor só aceita a SPWI110 memorizada na lista de mago (GetSpellIdentifyEnabled, lido no executável): como poder ela não acende o botão | **falta**  |
| OHTEMPUS | Tempus' Strength (`spin264`) | +6 de Força, 1 rodada por nível | +6 de Força, 6 s por nível | só a rodada; o motor para em 25 | **falta**  |
| OHMASK | +1 Hide, Move Silently, Pick Pockets (`texto:mask`) | +1 em três perícias | +5% em cada uma | +1 no d20 vale 5%; serve ao clérigo de Mask que vira ladrão | **falta**  |
| TALOS | Destructive Blow (`spin263`) | +2 no ataque e +2 no dano, 1 rodada por nível | TAC0 2 pontos melhor e +2 no dano, 6 s por nível | bônus de ataque vira TAC0; mesma chance no d20 | **falta**  |
| TALOS | 5/- Electrical Resistance (`texto:talos`) | tira 5 pontos de cada dano elétrico | 25% de resistência a eletricidade | o motor só tem porcentagem; mesma escala do P93 (Barreira Elemental: 15 pontos por 75%) | **falta**  |

## O que não se converte

| Kit | Poder | IWD2 | Motivo |
|---|---|---|---|
| OHMASK | Blind-Fight | talento Luta às Cegas de graça | talento: entra junto com os do P89, para todos do mesmo jeito |
| OHTEMPUS | Martial Weapon: Axe, Weapon Focus: Axe | usa machado, com +1 no ataque | clérigo não usa machado na 2ª edição, e a trava está em cada item; liberar mudaria todos os machados do jogo |
| OHBANE | Tyrant's Dictum | +1 na CD das magias de Vontade | CD não existe na 2ª edição e o motor não tem efeito que piore só o teste contra as magias de quem lança; dá para pôr -1 nas magias de domínio dele, se elas entrarem |
| OHBANE | +1 Bluff, Diplomacy, Intimidate | +1 em três perícias de conversa | perícia de conversa: entra junto com as do P90 |
| OHOGHMA | +1 Alchemy, Knowledge (Arcana) | +1 em duas perícias | já coberto: o mod dá +10 de Conhecimento por nível, mais que o original; as perícias em si são do P90 |
| PL_ILMATER PL_HELM PL_MYSTRA OLD_ORDER BROKEN_ONES DARK_MOON | ordem de paladino ou monge | multiclasse sem perder o avanço na classe | o único poder da ordem é mudar de classe e voltar, regra da 3ª edição; fora isso a ordem é a classe pura |

## Desvantagens que o IWD2 não tem

| Kit | Perdeu da classe pura | Arma com menos pontos | Classe dupla proibida |
|---|---|---|---|
| OHSELUNE | `spcl235` nível 1 | - | - |
| OHOGHMA | `spcl235` nível 1 | - | - |
| OHBANE | `spcl235` nível 1 | - | - |
| OHMASK | - | - | FIGHTER, MAGE, RANGER |
| PL_ILMATER | - | TWOHANDEDSWORD 1 em vez de 2 | - |
| PL_HELM | `spcl235` nível 1 | - | - |
| PL_MYSTRA | `spcl211` nível 1 | - | - |
| BROKEN_ONES | `spcl811` nível 1 e mais 12; `spcl815` nível 7; `spcl820` nível 13 | - | - |

## Alinhamento que o IWD2 aceita e a saga não

- OHOGHMA: N_E, N_G
- OHBANE: L_N
- OHMASK: N_N

## Poderes do mod que o IWD2 não tem (ficam: só se acrescenta)

- OHILMATER: `ilmendu`, `spcl211`
- OHSELUNE: `ohselu1`, `ohselu2`, `ohselu3`
- OHOGHMA: `ohogma1`, `ohogma2`
- OHBANE: `ohbane1`, `ohbane2`, `ohbane3`
- OHMASK: `ohmask1`, `ohmask2`, `ohmask3`, `ohmask4`, `ohmask5`, `ohmask6`
- PL_ILMATER: `ilmendu`, `ohpilm1`, `ohpilm2`, `ohpilm3`, `ohpilm4`
- PL_HELM: `ohphlm1`, `ohphlm2`, `ohphlm3`, `ohphlm4`
- PL_MYSTRA: `ohpmys1`, `ohpmys2`, `ohpmys3`, `ohpmys4`, `ohpmys5`, `ohpmys6`, `ohpmys7`
- OLD_ORDER: `ohoord1`, `ohoord2`, `spcl412`
- BROKEN_ONES: `ilmendu`, `ohbron1`, `ohpilm4`, `spcl211`

## Magias de domínio (1 por dia em cada nível, à escolha entre as duas)

| Kit | Nível | Magia | Na saga existe como | O kit dá |
|---|---|---|---|---|
| OHILMATER | 1 | Protection From Evil (`sppr107`) | `sppr107`, `spwi113` | não |
| OHILMATER | 1 | Minor Elemental Barrier (`sppr210`) | `sppr210` | não |
| OHILMATER | 2 | Aid (`sppr201`) | `sppr201` | não |
| OHILMATER | 2 | Remove Fatigue (`sppr220`) | `sppr423` | não |
| OHILMATER | 3 | Cure Serious Wounds (`sppr401`) | `sppr401` | não |
| OHILMATER | 3 | Magic Circle Against Evil (`sppr408`) | `sppr408` | não |
| OHILMATER | 4 | Holy Smite (`sppr324`) | `sppr313` | não |
| OHILMATER | 4 | Emotion: Hope (`spwi421`) | `spwi427` | não |
| OHILMATER | 5 | Holy Power (`sppr425`) | `sppr412` | não |
| OHILMATER | 5 | Feeblemind (`spwi510`) | `spwi509` | não |
| OHILMATER | 6 | Harm (`sppr611`) | `sppr608` | não |
| OHILMATER | 6 | Stoneskin (`spwi408`) | `spwi408` | não |
| OHILMATER | 7 | Impervious Sanctity of Mind (`sppr716`) | `sppr734` | não |
| OHILMATER | 7 | Holy Word (`sppr721`) | `sppr710` | não |
| OHILMATER | 8 | Symbol of Pain (`sppr714`) | `sppr716` | não |
| OHILMATER | 8 | Holy Aura (`sppr801`) | **por criar (P93)** | não |
| OHILMATER | 9 | Horrid Wilting (`spwi805`) | `spwi812` | não |
| OHILMATER | 9 | Summon Monster IX (`spwi902`) | **por criar (P93)** | não |
| LATHANDER | 1 | Sunscorch (`sppr113`) | `sppr115` | não |
| LATHANDER | 1 | Faerie Fire (`sppr116`) | `sppr116` | não |
| LATHANDER | 2 | Restoration (`sppr426`) | `sppr417` | não |
| LATHANDER | 2 | Bull's Strength (`spwi214`) | `spwi214` | não |
| LATHANDER | 3 | Negative Energy Protection (`sppr326`) | `sppr413` | não |
| LATHANDER | 3 | Aganazzar's Scorcher (`spwi217`) | `spwi217` | não |
| LATHANDER | 4 | Holy Smite (`sppr324`) | `sppr313` | não |
| LATHANDER | 4 | Shield of Lathander (`sppr514`) | `sppr520` | não |
| LATHANDER | 5 | Flame Strike (`sppr503`) | `sppr503` | não |
| LATHANDER | 5 | Raise Dead (`sppr504`) | `sppr504` | não |
| LATHANDER | 6 | Heal (`sppr607`) | `sppr607` | não |
| LATHANDER | 6 | Fire Storm (`sppr705`) | `sppr705` | não |
| LATHANDER | 7 | Sunbeam (`sppr707`) | `sppr707` | não |
| LATHANDER | 7 | Greater Restoration (`sppr725`) | `sppr713` | não |
| LATHANDER | 8 | Resurrection (`sppr712`) | `sppr712` | não |
| LATHANDER | 8 | Aura of Vitality (`sppr729`) | **por criar (P93)** | não |
| LATHANDER | 9 | Mass Heal (`sppr802`) | **por criar (P93)** | não |
| LATHANDER | 9 | Meteor Swarm (`spwi908`) | `spwi911` | não |
| OHSELUNE | 1 | Sanctuary (`sppr109`) | `sppr109` | não |
| OHSELUNE | 1 | Faerie Fire (`sppr116`) | `sppr116` | não |
| OHSELUNE | 2 | Alicorn Lance (`sppr216`) | `sppr216` | não |
| OHSELUNE | 2 | Moon Motes (`sppr226`) | **por criar (P93)** | não |
| OHSELUNE | 3 | Protection From Fire (`sppr306`) | `sppr306`, `spwi319` | não |
| OHSELUNE | 3 | Moonblade (`sppr318`) | `sppr322` | `ohselu2` |
| OHSELUNE | 4 | Ghost Armor (`spwi317`) | `spwi317` | não |
| OHSELUNE | 4 | Emotion: Rage (`spwi419`) | **por criar (P93)** | não |
| OHSELUNE | 5 | Wall of Moonlight (`sppr423`) | `sppr427` | não |
| OHSELUNE | 5 | Undead Ward (`sppr516`) | `sppr521` | não |
| OHSELUNE | 6 | Divine Shell (`sppr609`) | `sppr615` | não |
| OHSELUNE | 6 | Antimagic Field (`spwi601`) | `spwi630` | não |
| OHSELUNE | 7 | Planar Binding: Air Elemental (`spwi622`) | `spwi621` | não |
| OHSELUNE | 7 | Planar Binding: Water Elemental (`spwi629`) | `spwi633` | não |
| OHSELUNE | 8 | Planar Ally: Fire Elemental (`sppr605`) | `sppr605` | não |
| OHSELUNE | 8 | Planar Ally: Earth Elemental (`sppr702`) | `sppr702` | não |
| OHSELUNE | 9 | Elemental Legion (`sppr901`) | **por criar (P93)** | não |
| OHSELUNE | 9 | Prismatic Spray (`spwi706`) | `spwi714` | não |
| HELM | 1 | Protection From Evil (`sppr107`) | `sppr107`, `spwi113` | não |
| HELM | 1 | Armor of Faith (`sppr115`) | `sppr111` | não |
| HELM | 2 | Spell Shield (`sppr219`) | `spwi519` | não |
| HELM | 2 | Hold Person (`spwi306`) | `sppr208`, `spwi306` | não |
| HELM | 3 | Glyph of Warding (`sppr304`) | `sppr304` | não |
| HELM | 3 | Exaltation (`sppr316`) | `sppr321` | não |
| HELM | 4 | Defensive Harmony (`sppr406`) | `sppr406` | não |
| HELM | 4 | Death Ward (`sppr424`) | `sppr409` | não |
| HELM | 5 | Greater Command (`sppr518`) | `sppr512` | não |
| HELM | 5 | Dismissal (`spwi524`) | **por criar (P93)** | não |
| HELM | 6 | Circle of Blades (`sppr610`) | `sppr603` | não |
| HELM | 6 | Globe of Invulnerability (`spwi608`) | `spwi602` | não |
| HELM | 7 | Spiritual Wrath (`sppr612`) | `sppr617` | não |
| HELM | 7 | Impervious Sanctity of Mind (`sppr716`) | `sppr734` | não |
| HELM | 8 | Seven Eyes (`spwi710`) | `spwi727` | não |
| HELM | 8 | Iron Body (`spwi807`) | `spwi814` | não |
| HELM | 9 | Banishment (`spwi718`) | **por criar (P93)** | não |
| HELM | 9 | Aegis (`spwi909`) | **por criar (P93)** | não |
| OHOGHMA | 1 | Eagle's Splendor (`spwi107`) | `spwi107` | não |
| OHOGHMA | 1 | Identify (`spwi110`) | `spwi110` | não |
| OHOGHMA | 2 | Charm Person (`spwi104`) | `spwi104` | não |
| OHOGHMA | 2 | See Invisibility (`spwi203`) | `spwi203` | não |
| OHOGHMA | 3 | Find Traps (`sppr205`) | `sppr205` | não |
| OHOGHMA | 3 | Dispel Magic (`spwi302`) | `sppr303`, `spwi326` | não |
| OHOGHMA | 4 | Malison (`spwi412`) | `spwi412` | não |
| OHOGHMA | 4 | Shout (`spwi423`) | `spwi430` | não |
| OHOGHMA | 5 | Greater Command (`sppr518`) | `sppr512` | não |
| OHOGHMA | 5 | Power Word Silence (`spwi617`) | `spwi612` | não |
| OHOGHMA | 6 | Symbol of Fear (`sppr727`) | `sppr706`, `spwi811` | não |
| OHOGHMA | 6 | Power Word, Stun (`spwi705`) | `spwi715` | não |
| OHOGHMA | 7 | Symbol of Hopelessness (`sppr715`) | `sppr733` | não |
| OHOGHMA | 7 | Great Shout (`spwi806`) | `spwi806` | não |
| OHOGHMA | 8 | Symbol of Death (`sppr726`) | `sppr719`, `spwi817` | não |
| OHOGHMA | 8 | Power Word, Kill (`spwi903`) | `spwi912` | não |
| OHOGHMA | 9 | Wail of the Banshee (`spwi906`) | `spwi913` | não |
| OHOGHMA | 9 | Executioner's Eyes (`spwi910`) | **por criar (P93)** | não |
| OHTEMPUS | 1 | Bless (`sppr101`) | `sppr101` | não |
| OHTEMPUS | 1 | Magic Stone (`sppr106`) | `sppr106` | não |
| OHTEMPUS | 2 | Chant (`sppr203`) | `sppr203` | não |
| OHTEMPUS | 2 | Draw Upon Holy Might (`sppr215`) | `sppr214` | não |
| OHTEMPUS | 3 | Prayer (`sppr313`) | `sppr316` | não |
| OHTEMPUS | 3 | Animate Dead (`spwi501`) | `sppr301`, `spwi501` | não |
| OHTEMPUS | 4 | Recitation (`sppr414`) | `sppr420` | não |
| OHTEMPUS | 4 | Blood Rage (`sppr415`) | `sppr421` | não |
| OHTEMPUS | 5 | Champion's Strength (`sppr507`) | `sppr507` | não |
| OHTEMPUS | 5 | Chaotic Commands (`sppr508`) | `sppr508` | não |
| OHTEMPUS | 6 | Circle of Blades (`sppr610`) | `sppr603` | não |
| OHTEMPUS | 6 | Spiritual Wrath (`sppr612`) | `sppr617` | não |
| OHTEMPUS | 7 | Summon Monster VII (`spwi703`) | `spwi901` | não |
| OHTEMPUS | 7 | Power Word, Blind (`spwi808`) | `spwi815` | não |
| OHTEMPUS | 8 | Power Word, Stun (`spwi705`) | `spwi715` | não |
| OHTEMPUS | 8 | Summon Monster VIII (`spwi803`) | **por criar (P93)** | não |
| OHTEMPUS | 9 | Summon Monster IX (`spwi902`) | **por criar (P93)** | não |
| OHTEMPUS | 9 | Power Word, Kill (`spwi903`) | `spwi912` | não |
| OHBANE | 1 | Command (`sppr102`) | `sppr102` | não |
| OHBANE | 1 | Bane (`sppr111`) | `sppr112` | não |
| OHBANE | 2 | Silence (`sppr211`) | `sppr211` | não |
| OHBANE | 2 | Horror (`spwi205`) | `spwi205` | não |
| OHBANE | 3 | Rigid Thinking (`sppr311`) | `sppr311` | não |
| OHBANE | 3 | Dire Charm (`spwi316`) | `spwi316` | não |
| OHBANE | 4 | Cloak of Fear (`sppr409`) | `sppr416` | `ohbane2` |
| OHBANE | 4 | Emotion: Despair (`spwi411`) | `spwi411` | não |
| OHBANE | 5 | Greater Command (`sppr518`) | `sppr512` | não |
| OHBANE | 5 | Dominate Person (`spwi507`) | `spwi506` | não |
| OHBANE | 6 | Feeblemind (`spwi510`) | `spwi509` | não |
| OHBANE | 6 | Power Word Silence (`spwi617`) | `spwi612` | não |
| OHBANE | 7 | Suffocate (`spwi711`) | `spwi709` | não |
| OHBANE | 7 | Gate (`spwi905`) | `sppr703`, `spwi905` | não |
| OHBANE | 8 | Power Word, Blind (`spwi808`) | `spwi815` | não |
| OHBANE | 8 | Flaying (`spwi810`) | **por criar (P93)** | não |
| OHBANE | 9 | Summon Monster IX (`spwi902`) | **por criar (P93)** | não |
| OHBANE | 9 | Mass Dominate (`spwi911`) | **por criar (P93)** | não |
| OHMASK | 1 | Sleep (`spwi116`) | `spwi116` | não |
| OHMASK | 1 | Minor Mirror Image (`spwi120`) | `spwi120` | `ohmask2` |
| OHMASK | 2 | Blur (`spwi201`) | `spwi201` | não |
| OHMASK | 2 | Blindness (`spwi222`) | `spwi106` | não |
| OHMASK | 3 | Mirror Image (`spwi212`) | `spwi212` | não |
| OHMASK | 3 | Invisibility Sphere (`spwi321`) | `spwi307` | `ohmask4` |
| OHMASK | 4 | Improved Invisibility (`spwi405`) | `spwi405` | `ohmask5` |
| OHMASK | 4 | Emotion: Despair (`spwi411`) | `spwi411` | não |
| OHMASK | 5 | Unholy Blight (`sppr325`) | `sppr314` | não |
| OHMASK | 5 | Shadow Conjuration (`spwi418`) | `spwi432` | não |
| OHMASK | 6 | Greater Shadow Conjuration (`spwi512`) | `spwi527` | não |
| OHMASK | 6 | Phantom Blade (`spwi521`) | `spwi518` | não |
| OHMASK | 7 | Shades (`spwi613`) | `spwi632` | não |
| OHMASK | 7 | Soul Eater (`spwi619`) | `spwi628` | não |
| OHMASK | 8 | Blasphemy (`sppr722`) | `sppr715` | não |
| OHMASK | 8 | Mass Invisibility (`spwi709`) | `spwi721` | não |
| OHMASK | 9 | Black Blade of Disaster (`spwi907`) | `spwi915` | não |
| OHMASK | 9 | Executioner's Eyes (`spwi910`) | **por criar (P93)** | não |
| TALOS | 1 | Doom (`sppr114`) | `sppr113` | não |
| TALOS | 1 | Shocking Grasp (`spwi115`) | `spwi115` | não |
| TALOS | 2 | Gedlee's Electric Loop (`spwi227`) | **por criar (P93)** | não |
| TALOS | 2 | Death Armor (`spwi228`) | **por criar (P93)** | não |
| TALOS | 3 | Storm Shell (`sppr323`) | `sppr327` | não |
| TALOS | 3 | Lightning Bolt (`spwi308`) | `spwi308` | não |
| TALOS | 4 | Static Charge (`sppr523`) | `sppr419` | não |
| TALOS | 4 | Protection from Electricity (`spwi523`) | `spwi512` | não |
| TALOS | 5 | Slay Living (`sppr515`) | `sppr511` | não |
| TALOS | 5 | Ball Lightning (`spwi525`) | **por criar (P93)** | não |
| TALOS | 6 | Whirlwind (`sppr613`) | `sppr616` | não |
| TALOS | 6 | Chain Lightning (`spwi603`) | `spwi615` | não |
| TALOS | 7 | Destruction (`sppr717`) | `sppr735` | não |
| TALOS | 7 | Tremor (`sppr719`) | **por criar (P93)** | não |
| TALOS | 8 | Fire Storm (`sppr705`) | `sppr705` | não |
| TALOS | 8 | Acid Storm (`spwi708`) | `spwi706` | não |
| TALOS | 9 | Horrid Wilting (`spwi805`) | `spwi812` | não |
| TALOS | 9 | Wail of the Banshee (`spwi906`) | `spwi913` | não |

# Resistência dos inimigos por tipo de dano (P310)

Gerado por `ferramentas/defesa_por_tipo.py JOGO --md`; não editar à mão. Ordem dos números: corte / esmagamento / perfuração / projétil, em %.

Regra do componente 2390: flecha e virote são de perfuração e bala de funda é de esmagamento (*Player's Handbook*, tabela 44, https://regalgoblins.com/2erules/PHB/DD01624.htm). Ninguém resiste ao projétil mais do que à perfuração; o número só desce.
A geleia ocre passa a sofrer metade do corte (Baldur's Gate 3, https://bg3.wiki/wiki/Ochre_Jelly).

| Jogo | Inimigos | Hoje | Com o 2390 |
|---|---|---|---|
| BG1 | 395 | 3.4 / 0.7 / 4.3 / 9.2 | 3.7 / 0.7 / 4.3 / 4.1 |
| Dragonspear | 286 | 4.0 / 1.3 / 4.3 / 8.3 | 4.2 / 1.3 / 4.3 / 4.1 |
| Black Pits 2 | 84 | 5.5 / 3.9 / 5.5 / 9.5 | 5.5 / 3.9 / 5.5 / 5.5 |
| BG2 | 641 | 6.6 / 4.9 / 7.0 / 9.9 | 6.7 / 4.9 / 7.0 / 6.8 |
| Trono de Bhaal | 189 | 6.7 / 4.9 / 6.9 / 9.7 | 6.7 / 4.9 / 6.9 / 6.9 |
| Icewind Dale 1 | 325 | 9.9 / 3.4 / 10.0 / 11.7 | 10.1 / 3.4 / 10.0 / 9.7 |
| Icewind Dale 2 | 465 | 3.5 / 1.1 / 3.6 / 3.7 | 3.6 / 1.1 / 3.6 / 1.9 |

## Armadura por tipo de dano
Média dos inimigos, em pontos; positivo = mais difícil de acertar. As armaduras do jogo seguem a tabela 52 do livro (malha +2 / -2 / 0, placas completas +4 / 0 / +3, couro 0 / 0 / -2), e nelas o projétil já vale o mesmo que a perfuração.
A perfuração sai ganhando do corte: acerta mais fácil quem veste malha ou placas.

| Jogo | Inimigos | corte / esmagamento / perfuração / projétil |
|---|---|---|
| BG1 | 395 | +0.39 / +0.02 / -0.07 / -0.23 |
| Dragonspear | 286 | +0.36 / +0.02 / +0.02 / -0.09 |
| Black Pits 2 | 84 | +0.46 / +0.06 / +0.15 / -0.31 |
| BG2 | 641 | +0.39 / -0.09 / +0.02 / -0.07 |
| Trono de Bhaal | 189 | +0.60 / -0.16 / +0.12 / -0.19 |
| Icewind Dale 1 | 325 | +0.27 / -0.06 / +0.03 / +0.02 |
| Icewind Dale 2 | 465 | +0.26 / -0.08 / -0.01 / -0.04 |

## Ficha por espécie

| Espécie (raça, classe) | Nomes | Fichas | Hoje | Fica | Iguais ao original |
|---|---|---|---|---|---|
| ANKHEG, REMORHAZ | Remorhaz Rainha | 1 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 0 |
| BASILISK, BASILISK_GREATER | Basilisco Maior | 2 | 5 / 5 / 5 / 15 | **5 / 5 / 5 / 5** | 2 |
| BEAR, BEAR_BROWN | Urso Grizzly | 4 | 0 / 0 / 0 / 30 | **0 / 0 / 0 / 0** | 3 |
| BEETLE, ANKHEG | Rainha dos Besouros de Fogo | 1 | 25 / 0 / 25 / 25 | igual | 0 |
| BEETLE, NO_CLASS | Besouro Broca | 3 | 50 / 0 / 50 / 50 | igual | 0 |
| BEHOLDER, BEHOLDER | Observador | 1 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 1 |
| CAT, CAT | Gato Demoníaco | 3 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 3 |
| CHIMERA, FIGHTER | Quimera, Preciosa | 3 | 25 / 0 / 0 / 0 | igual | 0 |
| DEMONIC, IMP | Isair | 2 | 0 / 50 / 25 / 25 | igual | 0 |
| DEMONIC, IMP | Belhifet | 2 | 25 / 25 / 25 / 50 | **25 / 25 / 25 / 25** | 2 |
| DEMONIC, IMP | Madae | 2 | 50 / 0 / 50 / 25 | igual | 0 |
| DEMONIC, MAGE | Kirinhale | 1 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 1 |
| DRAGON, SHADOW_DRAGON | Abazigal | 1 | 0 / 0 / 0 / 80 | **0 / 0 / 0 / 0** | 1 |
| DRAKE, SILVER_DRAGON | Dragão Branco | 1 | 0 / 0 / 0 / 25 | **0 / 0 / 0 / 0** | 0 |
| DROW, CLERIC_MAGE | Buvai de'Naly | 1 | 0 / 0 / 0 / 25 | **0 / 0 / 0 / 0** | 0 |
| DROW, MAGE | Buvai de'Naly | 1 | 0 / 0 / 0 / 25 | **0 / 0 / 0 / 0** | 0 |
| DROW, MONK | Monge Xvimiano, Morvyn, Ormis Dohor | 3 | 10 / 0 / 10 / 10 | igual | 0 |
| ELEMENTAL, ELEMENTAL_EARTH | Elemental da Terra | 1 | 50 / -50 / 50 / 75 | **50 / -50 / 50 / 50** | 0 |
| ELEMENTAL, ELEMENTAL_FIRE | Lorde Pyros | 1 | 75 / 0 / 75 / 75 | igual | 0 |
| ELEMENTAL, ELEMENTAL_WATER | Olhydra | 1 | 50 / 0 / 20 / 20 | igual | 1 |
| ELEMENTAL, FIGHTER | Sentinela de Bronze | 1 | 50 / 0 / 50 / 80 | **50 / 0 / 50 / 50** | 1 |
| ELEMENTAL, FIGHTER_MAGE | Vylu Prehv | 1 | 25 / 0 / 25 / 0 | igual | 0 |
| ELEMENTAL, FIGHTER_MAGE | Planta Cambaleante | 1 | 50 / 100 / 50 / 50 | igual | 1 |
| ELEMENTAL, NO_CLASS | Aberração de Água Maior | 1 | 99 / 0 / 99 / 99 | igual | 1 |
| ELF, MAGE | M'darfein | 1 | -25 / 50 / -25 / 50 | **-25 / 50 / -25 / -25** | 0 |
| ETTIN, GIANT | Ettin | 3 | 10 / 10 / 10 / 100 | **10 / 10 / 10 / 10** | 3 |
| FAIRY, FIGHTER | Hamadríade, Ninfa, Torrente-invernal, Mil-folhas | 5 | 0 / 0 / 0 / 30 | **0 / 0 / 0 / 0** | 5 |
| GHOUL, FIGHTER | Afogado Putrefato | 1 | -25 / 25 / -25 / 25 | **-25 / 25 / -25 / -25** | 0 |
| GHOUL, FIGHTER | Afogado Putrefato | 1 | -25 / 50 / -25 / 25 | **-25 / 50 / -25 / -25** | 0 |
| GHOUL, FIGHTER | Afogado Putrefato | 2 | -25 / 50 / -25 / 30 | **-25 / 50 / -25 / -25** | 0 |
| GHOUL, FIGHTER | Afogador | 1 | -25 / 50 / -25 / 50 | **-25 / 50 / -25 / -25** | 0 |
| GHOUL, FIGHTER | Afogado Maior | 1 | -25 / 50 / 0 / 50 | **-25 / 50 / 0 / 0** | 0 |
| GHOUL, FIGHTER | Afogador, Afogado em Sangue | 4 | 20 / 20 / 90 / 90 | igual | 3 |
| GHOUL, FIGHTER | Afogado Putrefato | 1 | 50 / 50 / 30 / 30 | igual | 0 |
| GHOUL, GHOUL | Carniçal | 3 | 10 / 0 / 30 / 60 | **10 / 0 / 30 / 30** | 3 |
| GHOUL, GHOUL | Lorde dos Carniçais | 1 | 25 / 25 / 25 / 50 | **25 / 25 / 25 / 25** | 1 |
| GHOUL, GHOUL | Tio Lester | 1 | 30 / 0 / 50 / 70 | **30 / 0 / 50 / 50** | 1 |
| GHOUL, GHOUL_GHAST | Carniçal Terrível, Carniçal Terrível Maior, Grael | 6 | 0 / 0 / 0 / 30 | **0 / 0 / 0 / 0** | 6 |
| GHOUL, GHOUL_GHAST | Theshal, Lorde Zumbi | 4 | 0 / 0 / 50 / 80 | **0 / 0 / 50 / 50** | 4 |
| GHOUL, GHOUL_GHAST | Wight do Gelo | 3 | 10 / 0 / 20 / 20 | igual | 2 |
| GHOUL, GHOUL_REVEANT | Rei Múmia | 1 | -50 / 50 / -25 / 25 | **-50 / 50 / -25 / -25** | 0 |
| GHOUL, GHOUL_REVEANT | Múmia Maior | 1 | -25 / 50 / -25 / 25 | **-25 / 50 / -25 / -25** | 0 |
| GHOUL, GHOUL_REVEANT | Múmia | 3 | 20 / 20 / 20 / 50 | **20 / 20 / 20 / 20** | 3 |
| GHOUL, GHOUL_REVEANT | Zumbi Vingador | 5 | 20 / 25 / 20 / 80 | **20 / 25 / 20 / 20** | 5 |
| GHOUL, GHOUL_REVEANT | Múmia, Múmia Maior, Fanegonorom | 8 | 50 / 50 / 50 / 80 | **50 / 50 / 50 / 50** | 7 |
| GHOUL, WIGHT | Wight do Frio | 1 | 10 / 0 / 20 / 20 | igual | 1 |
| GHOUL, ZOMBIE_NORMAL | Zumbi Escolhido, Zumbi Ju-ju | 2 | 0 / 50 / 50 / 0 | igual | 2 |
| GHOUL, ZOMBIE_NORMAL | Zumbi Envenenado | 1 | 10 / 0 / 20 / 20 | igual | 1 |
| GIANT, FIGHTER | Verbeeg | 5 | 10 / 0 / 0 / 25 | **10 / 0 / 0 / 0** | 4 |
| GNOME, MAGE | Kalah | 1 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 1 |
| GOBLIN, FIGHTER | Filhote de Goblin | 1 | 25 / 0 / 25 / 0 | igual | 0 |
| GOBLIN, HOBGOBLIN | Filhote de Goblin, Goblin de Dekanter | 3 | 25 / 0 / 25 / 0 | igual | 0 |
| GOBLIN, MONK | Monge Xvimiano | 1 | 10 / 0 / 10 / 10 | igual | 0 |
| GOLEM, CLERIC | Estátua | 2 | 50 / 0 / 70 / 40 | igual | 2 |
| GOLEM, ELEMENTAL_FIRE | Estátua | 1 | 50 / 0 / 70 / 40 | igual | 1 |
| GOLEM, FIGHTER | Placa Possuída, Sentinela de Bronze, Sentinela Manchado | 7 | 50 / 0 / 50 / 80 | **50 / 0 / 50 / 50** | 7 |
| GOLEM, FIGHTER | Estátua | 4 | 50 / 0 / 70 / 40 | igual | 4 |
| GOLEM, GOLEM_CLAY | Golem de Cérebro | 1 | 25 / 0 / 25 / 25 | igual | 1 |
| GOLEM, GOLEM_CLAY | Golem de Barro Menor | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| GOLEM, GOLEM_CLAY | Golem de Areia | 1 | 85 / 0 / 85 / 100 | **85 / 0 / 85 / 85** | 1 |
| GOLEM, GOLEM_CLAY | Golem de Barro, Golem, Golem dos Esgotos, Golem Carcereiro | 12 | 100 / 0 / 100 / 100 | igual | 12 |
| GOLEM, GOLEM_CLAY | Golem de Barro Maior | 1 | 100 / 50 / 100 / 100 | igual | 1 |
| GOLEM, GOLEM_ICE | Campeão Golem de Gelo | 1 | 0 / -25 / 0 / 0 | igual | 0 |
| GOLEM, GOLEM_ICE | Golem de Gelo Sentinela | 3 | 25 / 0 / 25 / 50 | **25 / 0 / 25 / 25** | 3 |
| GOLEM, GOLEM_ICE | Golem de Cristal | 1 | 99 / -99 / 99 / 99 | igual | 0 |
| GOLEM, GOLEM_IRON | Horror de Batalha, Guarda da Perdição, Profeta do Apocalipse, Horror Blindado | 5 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 5 |
| GOLEM, GOLEM_IRON | Estátua | 1 | 50 / 0 / 70 / 40 | igual | 1 |
| GOLEM, GOLEM_STONE | Golem Colossal | 1 | 90 / 0 / 90 / 90 | igual | 1 |
| GOLEM, MAGE | Joia da Alma de Icasaracht | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| GOLEM, MAGE | Estátua | 1 | 50 / 0 / 70 / 40 | igual | 1 |
| GOLEM, NO_CLASS | Guarda da Perdição Anão | 1 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 1 |
| GOLEM, NO_CLASS | Sentinela de Tempus | 1 | 50 / 0 / 50 / 95 | **50 / 0 / 50 / 50** | 1 |
| GOLEM, SKELETON_BANEGUARD | Golem de Ossos, Golem de Ossos Maior | 2 | 50 / 0 / 50 / 50 | igual | 2 |
| GOLEM, THIEF | Estátua | 1 | 50 / 0 / 70 / 40 | igual | 1 |
| GOLEM, UMBERHULK | Estátua | 1 | 50 / 0 / 70 / 40 | igual | 1 |
| HALF_DRAGON, FIGHTER_MAGE | Dracein | 1 | 0 / 50 / 0 / 0 | igual | 0 |
| HALF_ELF, MONK | Monge Xvimiano | 2 | 10 / 0 / 10 / 10 | igual | 0 |
| HUMAN, CLERIC | Everard | 1 | 0 / 0 / 0 / 20 | **0 / 0 / 0 / 0** | 1 |
| HUMAN, FIGHTER | Vivick | 1 | 0 / 10 / 0 / 0 | igual | 0 |
| HUMAN, INNOCENT | Campesino(a) | 1 | 50 / 50 / 50 / 80 | **50 / 50 / 50 / 50** | 1 |
| HUMAN, MAGE | Sanik | 1 | 0 / 0 / 0 / -100 | igual | 1 |
| HUMAN, MAGE | Mago(a) Vermelho(a) | 2 | 0 / 0 / 0 / 25 | **0 / 0 / 0 / 0** | 0 |
| HUMAN, MAGE | Mago(a) Vermelho(a) | 1 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 0 |
| HUMAN, MUSTARD_JELLY | Limo Atômico | 2 | 30 / 30 / 100 / 85 | igual | 2 |
| HUMAN, NO_CLASS | Guardião do Ar | 1 | 0 / 0 / 0 / 80 | **0 / 0 / 0 / 0** | 1 |
| HUMAN, NO_CLASS | Aparição de Sziltar | 1 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 1 |
| HUMAN, SAREVOK | Sarevok, Aparição de Sarevok | 3 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 3 |
| HUMAN, THIEF | Jariel | 1 | 100 / 100 / 100 / 127 | **100 / 100 / 100 / 100** | 1 |
| KEG, NO_CLASS | Viga de Sustentação | 1 | 0 / 25 / 0 / 0 | igual | 0 |
| LICH, MAGE | Lich | 2 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 2 |
| LICH, MAGE | Vongoethe, Korkorran | 2 | 30 / 0 / 30 / 60 | **30 / 0 / 30 / 30** | 2 |
| LICH, MAGE | Nevaziah | 1 | 50 / 50 / 50 / 75 | **50 / 50 / 50 / 50** | 1 |
| LICH, MAGE | Crânio Flamejante | 2 | 75 / 0 / 75 / 75 | igual | 0 |
| LYCANTHROPE, WYVERN | Ekim Cyre | 1 | 0 / 0 / 0 / 30 | **0 / 0 / 0 / 0** | 1 |
| MEPHIT, MEPHIT | Demônio Serviçal de Korlasz | 1 | 35 / 0 / 35 / 35 | igual | 1 |
| MEPHIT, MEPHIT | Mephit da Água | 1 | 50 / 0 / 50 / 0 | igual | 1 |
| MEPHIT, MEPHIT | Mephit do Pó | 5 | 50 / 0 / 50 / 50 | igual | 4 |
| MEPHIT, MEPHIT | Mephit do Muco | 2 | 75 / 0 / 75 / 75 | igual | 2 |
| MIND_FLAYER, MIND_FLAYER | Alhoon, Goxxa, o Alhoon | 4 | 0 / 0 / 0 / 25 | **0 / 0 / 0 / 0** | 4 |
| MIND_FLAYER, MIND_FLAYER | Mithykyl, Ulitharid | 3 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 3 |
| MIND_FLAYER, NO_CLASS | Ulitharid | 3 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 3 |
| NO_RACE, FOOD_CREATURE | Vaca | 1 | 50 / 0 / 0 / 0 | igual | 1 |
| NO_RACE, NO_CLASS | Voz Etérea, Espreitador Invisível | 2 | 0 / 0 / 0 / 80 | **0 / 0 / 0 / 0** | 2 |
| NO_RACE, NO_CLASS | Horror Blindado | 1 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 1 |
| NO_RACE, NO_CLASS | Destruição Rastejante | 1 | 25 / -50 / 25 / 25 | igual | 0 |
| NO_RACE, NO_CLASS | Bloco de Pedra | 1 | 50 / 0 / 50 / 50 | igual | 0 |
| NO_RACE, NO_CLASS | Golem de Neve | 1 | 50 / 0 / 90 / 90 | igual | 1 |
| ORC, CLERIC | Sacerdote Neo-Orog | 2 | 0 / 0 / 50 / 0 | igual | 0 |
| ORC, CLERIC | Kratuuk | 1 | 0 / 25 / 0 / 25 | **0 / 25 / 0 / 0** | 0 |
| ORC, FIGHTER | Guerreiro Orc do Pavor, Gorg | 11 | 0 / 25 / 0 / 25 | **0 / 25 / 0 / 0** | 0 |
| ORC, FIGHTER | Wanmok | 1 | 0 / 50 / 0 / 0 | igual | 0 |
| ORC, FIGHTER | Blahg'mah | 1 | 0 / 50 / 0 / 50 | **0 / 50 / 0 / 0** | 0 |
| ORC, FIGHTER | Pústula, o Doente | 1 | 50 / -25 / 50 / -25 | igual | 0 |
| ORC, MONK | Ubchug Babblemug | 1 | 0 / 0 / 0 / 25 | **0 / 0 / 0 / 0** | 0 |
| OTYUGH, OTYUGH | Otyugh, Otyugh Maior | 6 | 5 / 5 / 5 / 100 | **5 / 5 / 5 / 5** | 5 |
| OTYUGH, OTYUGH | Neo-Otyugh | 1 | 10 / 10 / 10 / 100 | **10 / 10 / 10 / 10** | 1 |
| POMAB_IMAGE, THIEF | Falso Pomab | 1 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 1 |
| REPTILE, NO_CLASS | Cobra Gigante | 1 | 50 / 70 / 20 / 50 | **50 / 70 / 20 / 20** | 1 |
| REPTILE, NO_CLASS | Cobra de Pedra | 1 | 75 / 0 / 75 / 75 | igual | 1 |
| SHADOW, SHADOW | Sombra | 9 | 0 / 0 / 0 / 30 | **0 / 0 / 0 / 0** | 2 |
| SHADOW, SHADOW | Espreitador Invisível | 2 | 0 / 0 / 0 / 80 | **0 / 0 / 0 / 0** | 1 |
| SHAMBLING_MOUND, NO_CLASS | Monte Cambaleante | 1 | 50 / 90 / 50 / 50 | igual | 1 |
| SHAMBLING_MOUND, NO_CLASS | Monte Bamboleante, Planta Cambaleante | 4 | 50 / 100 / 50 / 50 | igual | 4 |
| SKELETON, CLERIC | Esqueleto Clérigo | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| SKELETON, FIGHTER | Wight de Túmulo | 1 | 50 / -50 / 50 / -50 | igual | 0 |
| SKELETON, FIGHTER | Esqueleto Guarda-ossos | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| SKELETON, FIGHTER | Esqueleto Blindado, Esqueleto Arqueiro, Esqueleto em Chamas, Esqueleto Esfarrapado | 8 | 50 / 0 / 50 / 90 | **50 / 0 / 50 / 50** | 8 |
| SKELETON, FIGHTER_CLERIC | Mytos | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| SKELETON, FIGHTER_MAGE | Esqueleto Mago | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| SKELETON, MAGE | Esqueleto Incendiário | 1 | 50 / 0 / 0 / 50 | **50 / 0 / 0 / 0** | 1 |
| SKELETON, MAGE | Esqueleto Mago | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| SKELETON, MAGE | Esqueleto Mago | 3 | 50 / 0 / 50 / 90 | **50 / 0 / 50 / 50** | 2 |
| SKELETON, NO_CLASS | Morcego Esqueleto | 1 | 50 / 0 / 50 / 90 | **50 / 0 / 50 / 50** | 1 |
| SKELETON, SKELETON | Ossos Frios | 1 | 50 / -25 / -25 / 50 | **50 / -25 / -25 / -25** | 0 |
| SKELETON, SKELETON | Ossos Frios, Esqueleto, Esqueleto Arqueiro | 6 | 50 / -25 / 50 / -25 | igual | 0 |
| SKELETON, SKELETON | Esqueleto, Ossos Frios, Esqueleto Arqueiro, Morto Inquieto | 21 | 50 / 0 / 50 / 50 | igual | 13 |
| SKELETON, SKELETON | Esqueleto, Esqueleto Arqueiro, Rick, Shane | 58 | 50 / 0 / 50 / 90 | **50 / 0 / 50 / 50** | 33 |
| SKELETON, SKELETON_BANEGUARD | Esqueleto com Lâminas | 2 | 50 / 0 / 50 / 90 | **50 / 0 / 50 / 50** | 2 |
| SKELETON, SKELETON_WARRIOR | Esqueleto Guarda-ossos, Guarda de Ossos Maior de Elite, Guarda de Ossos Maior, Guarda de Ossos Apocalíptico | 5 | 50 / -50 / 50 / -25 | igual | 0 |
| SKELETON, SKELETON_WARRIOR | Guarda de Ossos Apocalíptico, Guarda de Ossos Maior | 2 | 50 / -50 / 50 / 50 | igual | 0 |
| SKELETON, SKELETON_WARRIOR | Guarda de Ossos Apocalíptico, Esqueleto Blindado | 2 | 50 / -25 / 50 / -25 | igual | 0 |
| SKELETON, SKELETON_WARRIOR | Ossos Frios | 1 | 50 / -25 / 50 / 50 | igual | 0 |
| SKELETON, SKELETON_WARRIOR | Guardião do Templo, Esqueleto Blindado, Esqueleto Guarda-ossos, Esqueleto Guerreiro | 37 | 50 / 0 / 50 / 50 | igual | 30 |
| SKELETON, SKELETON_WARRIOR | Esqueleto Guerreiro | 26 | 50 / 0 / 50 / 60 | **50 / 0 / 50 / 50** | 6 |
| SKELETON, SKELETON_WARRIOR | Esqueleto Guerreiro | 2 | 50 / 0 / 50 / 80 | **50 / 0 / 50 / 50** | 0 |
| SKELETON, SKELETON_WARRIOR | Morto-vivo Sentinela | 1 | 50 / 0 / 50 / 90 | **50 / 0 / 50 / 50** | 1 |
| SKELETON, SKELETON_WARRIOR | Esqueleto Dentado | 1 | 50 / 0 / 50 / 100 | **50 / 0 / 50 / 50** | 1 |
| SKELETON, SKELETON_WARRIOR | Esqueleto Guerreiro | 1 | 50 / 5 / 55 / 65 | **50 / 5 / 55 / 55** | 0 |
| SKELETON, SKELETON_WARRIOR | Sombra Mortal | 1 | 50 / 25 / 50 / 50 | igual | 1 |
| SKELETON, THIEF | Esqueleto Assassino | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| SLIME, GREEN_SLIME | Limo Verde | 5 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 3 |
| SLIME, GREEN_SLIME | Limo Verde | 1 | 90 / 90 / 90 / 100 | **90 / 90 / 90 / 90** | 1 |
| SLIME, GREY_OOZE | Pudim Negro | 1 | 25 / 25 / 85 / 75 | igual | 1 |
| SLIME, MUSTARD_JELLY | Poça de Muco, Geleia Mostarda | 3 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 3 |
| SLIME, MUSTARD_JELLY | Geleia Mostarda, Limo de Fissão, Limo Atômico | 14 | 30 / 30 / 100 / 85 | igual | 11 |
| SLIME, MUSTARD_JELLY | Pudim Denso | 2 | 100 / 75 / 100 / 75 | igual | 2 |
| SLIME, NO_CLASS | Schlumpsha, o Rei do Esgoto | 1 | 0 / 0 / 75 / 100 | **0 / 0 / 75 / 75** | 1 |
| SLIME, OCRE_JELLY | Geleia Ocre | 2 | 0 / 0 / 0 / 0 | **50 / 0 / 0 / 0** | 1 |
| SLIME, OCRE_JELLY | Geleia Ocre | 8 | 0 / 0 / 0 / 100 | **50 / 0 / 0 / 0** | 6 |
| SLIME, OLIVE_SLIME | Gosma Oliva | 1 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 0 |
| SPECTRAL_UNDEAD, CLERIC | Inhein, a Que Foi Levada | 1 | 0 / 0 / -25 / 0 | **0 / 0 / -25 / -25** | 0 |
| SPECTRAL_UNDEAD, FIGHTER | Veddion Kairne | 1 | 0 / -106 / -106 / 0 | **0 / -106 / -106 / -106** | 0 |
| SPECTRAL_UNDEAD, FIGHTER | Jaiger das Estações de Presas | 1 | 0 / 0 / 50 / -106 | igual | 0 |
| SPECTRAL_UNDEAD, FIGHTER | Guthma | 1 | 0 / 0 / 50 / 50 | igual | 0 |
| SPECTRAL_UNDEAD, FIGHTER | Sherincal | 1 | 25 / -50 / 25 / 0 | igual | 0 |
| SPECTRAL_UNDEAD, FIGHTER | Lêmure Inumano | 1 | 50 / 0 / 50 / 0 | igual | 0 |
| SPECTRAL_UNDEAD, FIGHTER | Kaervas Cabeça da Morte | 1 | 99 / 0 / 99 / 99 | igual | 0 |
| SPECTRAL_UNDEAD, FIGHTER_MAGE | Harshom, o Senhor das Feras | 1 | 0 / 0 / 50 / 0 | igual | 0 |
| SPECTRAL_UNDEAD, MAGE | Atalaclys, o Perdido | 1 | 0 / 0 / 50 / 50 | igual | 0 |
| SPECTRAL_UNDEAD, MONK | Khree Quebrado | 1 | 25 / 99 / -25 / 99 | **25 / 99 / -25 / -25** | 0 |
| SPECTRAL_UNDEAD, SKELETON | Arqueiro Negro | 1 | 50 / 0 / 50 / 50 | igual | 0 |
| SPECTRAL_UNDEAD, SPECTRE | Virgem Enlutada, Mebdinga | 3 | 50 / 50 / 0 / 0 | igual | 3 |
| SPECTRE, NO_CLASS | Espreitador Invisível | 2 | 0 / 0 / 0 / 80 | **0 / 0 / 0 / 0** | 2 |
| SPECTRE, NO_CLASS | Sentinela Macabro, Sentinela Arqueiro | 2 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 2 |
| SPECTRE, SPECTRE | Rei da Cripta | 1 | 0 / 0 / 0 / 100 | **0 / 0 / 0 / 0** | 1 |
| SPIDER, SPIDER_PHASE | Lashar'ra | 1 | 0 / 0 / 0 / 50 | **0 / 0 / 0 / 0** | 1 |
| STATUE, GOLEM_STONE | Aborrecimento Rochoso | 1 | 100 / 0 / 100 / 100 | igual | 1 |
| SWORD, LONG_SWORD | Espada de Ossos | 1 | 50 / 50 / 75 / 75 | igual | 1 |
| TANARI, FIGHTER_MAGE_CLERIC | Yquog | 1 | 0 / 50 / 0 / 0 | igual | 0 |
| TANARI, FIGHTER_MAGE_CLERIC | Iyachtu Xvim | 1 | 75 / 0 / 25 / 25 | igual | 0 |
| TANARI, MONK | Monge Xvimiano | 1 | 25 / 0 / 25 / 10 | igual | 0 |
| TANARI, PALADIN | Cavaleiro Matador de Xvim | 1 | 25 / 0 / 0 / 25 | **25 / 0 / 0 / 0** | 0 |
| TREANT, NO_CLASS | Treant Sombrio | 1 | 0 / 0 / 50 / 0 | igual | 0 |
| TREANT, NO_CLASS | Ente Sombrio Maior | 1 | 10 / 10 / 60 / 10 | igual | 0 |
| TREANT, NO_CLASS | Ente Sombrio Ancião | 1 | 25 / 25 / 75 / 25 | igual | 0 |
| TROLL, TROLL | Troll do Fogo Endurecido | 2 | -50 / 50 / -25 / 50 | **-50 / 50 / -25 / -25** | 0 |
| TROLL, TROLL | Espírito Troll | 1 | 0 / 0 / 0 / 25 | **0 / 0 / 0 / 0** | 1 |
| TROLL, TROLL | Troll de Fogo | 1 | 0 / 50 / 25 / 25 | igual | 1 |
| TROLL, TROLL | Troll da Nevasca | 1 | 25 / 25 / 50 / 50 | igual | 1 |
| TROLL, TROLL_ICE | Troll do Gelo | 1 | -15 / 0 / 0 / 0 | igual | 0 |
| TROLL, TROLL_ICE | Troll do Gelo Endurecido | 2 | 50 / -50 / 50 / -25 | igual | 0 |
| WOLF, WEREWOLF | Beodaewn | 1 | 25 / 25 / 25 / 0 | igual | 0 |
| WRAITH, MIST | Aparição Vampírica | 1 | 45 / 25 / 65 / 65 | igual | 1 |
| WRAITH, WRAITH | Aparição | 1 | 0 / 30 / 50 / 80 | **0 / 30 / 50 / 50** | 1 |
| WYVERN, MAGE | Dragão-fada, O Magnífico Fil | 2 | 0 / 0 / 0 / 30 | **0 / 0 / 0 / 0** | 2 |
| WYVERN, WYVERN | Aspecto do Ar | 1 | 0 / 0 / 0 / 70 | **0 / 0 / 0 / 0** | 1 |
| WYVERN, WYVERN | Wyvern Maior | 1 | 0 / 0 / 0 / 80 | **0 / 0 / 0 / 0** | 1 |
| WYVERN, WYVERN | Wyvern Ancião | 1 | 0 / 0 / 0 / 99 | **0 / 0 / 0 / 0** | 0 |
| WYVERN, WYVERN | Mordida-gelada, Wyrm Branco | 2 | 25 / 0 / 25 / 25 | igual | 2 |
| WYVERN, WYVERN | Wyvern Matrona | 1 | 50 / 0 / 50 / 50 | igual | 1 |
| ZOMBIE, ZOMBIE_NORMAL | Zumbi Envenenado, Zumbi Lorde | 3 | -50 / 50 / -25 / 50 | **-50 / 50 / -25 / -25** | 0 |
| ZOMBIE, ZOMBIE_NORMAL | Lorde Zumbi Maior | 1 | -50 / 50 / 0 / 50 | **-50 / 50 / 0 / 0** | 0 |
| ZOMBIE, ZOMBIE_NORMAL | Zumbi | 1 | -25 / 25 / -25 / 25 | **-25 / 25 / -25 / -25** | 0 |
| ZOMBIE, ZOMBIE_NORMAL | Zumbi Escolhido | 1 | -25 / 25 / 25 / -25 | igual | 0 |
| ZOMBIE, ZOMBIE_NORMAL | Lorde Zumbi Marinho | 1 | 0 / 10 / 10 / 10 | igual | 1 |
| ZOMBIE, ZOMBIE_NORMAL | Zumbi | 4 | 0 / 50 / 50 / 25 | igual | 4 |
| ZOMBIE, ZOMBIE_NORMAL | Zumbi | 4 | 20 / 0 / 50 / 80 | **20 / 0 / 50 / 50** | 4 |
| ZOMBIE, ZOMBIE_NORMAL | Zumbi de Gelo | 1 | 50 / -25 / 50 / -25 | igual | 0 |
| ZOMBIE, ZOMBIE_NORMAL | Cadáver Possuído | 5 | 50 / 50 / 50 / 0 | igual | 0 |

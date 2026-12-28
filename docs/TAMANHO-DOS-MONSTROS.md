# Tamanho dos monstros pelo livro (P308)

Feito por `tamanho_dos_monstros.py` (univo-core); não editar à mão. 11503 criaturas da cópia de prova, 109 raças; 583 criaturas ficam sem fonte.
Tamanho: a linha SIZE da ficha (Monstrous Manual e suplementos, AD&D 2ª edição), no endereço de cada linha. T, S e M levam o dado comum; L, H e G, o dado contra grandes.
`misturada`: a raça junta tamanhos; a segunda tabela diz o que a classe separa. `depende`: nem a classe separa.

| Raça | Id | Criaturas | Tamanho | Grande? | Sem fonte | Fonte | Nota |
|---|---|---|---|---|---|---|---|
| RACA_0 | 0 | 13 | sem fonte | sem fonte | 13 |  |  |
| HUMAN | 1 | 4600 | M | não |  | https://www.completecompendium.com/about/the-monsters/ (M = man-sized, 4+' to 7') | o livro mede os outros pelo humano (M = do tamanho de um homem); a ficha do humano não tem a linha |
| ELF | 2 | 674 | M | não |  | https://www.completecompendium.com/appendix/elf/ (M (5'+ tall)) | os drow têm ficha própria, também M |
| HALF_ELF | 3 | 160 | M | não |  | https://www.completecompendium.com/appendix/elfhalf/ (M (5-6' tall)) |  |
| DWARF | 4 | 265 | S-M | não |  | https://www.completecompendium.com/appendix/dwarf/ (Hill: S to M (4' and taller)) | anão da colina S a M, da montanha M; os duergar desta raça são S |
| HALFLING | 5 | 193 | S | não |  | https://www.completecompendium.com/appendix/halfling/ (Hairfoot: S (3')) |  |
| GNOME | 6 | 117 | S | não |  | https://www.completecompendium.com/appendix/gnome/ (Gnome (Rock): S (3½')) |  |
| HALFORC | 7 | 77 | M | não |  | https://www.completecompendium.com/appendix/orc/ (Orc: M (6' tall)) | a ficha do orc trata do meio-orc, sem coluna própria |
| ANKHEG | 101 | 26 | misturada | sim |  | https://www.completecompendium.com/appendix/ankheg/ (L-H (10-20' long)) |  |
| BASILISK | 102 | 17 | misturada | depende da classe | 2 | ver as classes |  |
| BEAR | 103 | 96 | misturada | depende da classe | 4 | ver as classes |  |
| CARRIONCRAWLER | 104 | 20 | misturada | sim |  | https://www.completecompendium.com/appendix/carrcraw/ (L (9' long)) |  |
| DOG | 105 | 68 | misturada | não | 2 | ver as classes | a classe 144 aqui é o cão infernal |
| DOPPLEGANGER | 106 | 81 | misturada | depende da classe |  | https://www.completecompendium.com/appendix/doppelga/ (M) | o maior varia com a forma que toma |
| ETTERCAP | 107 | 11 | M | não |  | https://www.completecompendium.com/appendix/ettercap/ (M (6' tall)) |  |
| GHOUL | 108 | 147 | M | não |  | https://www.completecompendium.com/appendix/ghoul/ (Ghoul: M (5-6' tall)) |  |
| GIBBERLING | 109 | 39 | S-M | não |  | https://www.completecompendium.com/appendix/gibberli/ (S-M (4-5' tall)) |  |
| GNOLL | 110 | 102 | misturada | depende da classe |  | https://www.completecompendium.com/appendix/gnoll/ (Gnoll: L (7½' tall)) | o flind (M) usa a mesma classe do gnoll (L): só o nome ou o arquivo separa |
| HOBGOBLIN | 111 | 182 | M | não |  | https://www.completecompendium.com/appendix/hobgobli/ (M (6½' tall)) |  |
| KOBOLD | 112 | 234 | S | não |  | https://www.completecompendium.com/appendix/kobold/ (Kobold: S (3' tall)) |  |
| OGRE | 113 | 163 | misturada | depende da classe |  | https://www.completecompendium.com/appendix/ogre/ (Ogre: Large (9'+)) |  |
| SKELETON | 115 | 209 | M | não | 2 | https://www.completecompendium.com/appendix/skeleton/ (Skeleton: M (6' tall)) |  |
| SPIDER | 116 | 125 | misturada | depende da classe | 8 | ver as classes |  |
| WOLF | 117 | 172 | misturada | depende da classe | 5 | ver as classes |  |
| WYVERN | 118 | 104 | G, T | depende | 3 | ver as classes | dragão-fada e pseudodragão (T) usam a classe do wyvern (G): só o nome ou o arquivo separa |
| SLIME | 119 | 55 | misturada | depende da classe | 4 | ver as classes |  |
| FAIRY | 120 | 32 | M | não |  | https://www.completecompendium.com/appendix/nymph/ (M (4-6')) |  |
| DEMONIC | 121 | 253 | misturada | depende da classe | 23 | ver as classes | as classes 160 e 179 juntam demônios de todo tamanho |
| LYCANTHROPE | 122 | 94 | M | não | 2 | https://www.completecompendium.com/appendix/lycawewo/ (M (6' tall)) |  |
| BEHOLDER | 123 | 43 | misturada | depende da classe |  | https://www.completecompendium.com/appendix/beholde1/ (Beholder: M (4-6' in diameter)) | gauth (L) e diretor (H) usam a classe do observador (M) |
| MIND_FLAYER | 124 | 46 | misturada | depende da classe |  | https://www.completecompendium.com/appendix/mindflay/ (M (6' tall)) |  |
| VAMPIRE | 125 | 103 | M | não |  | https://www.completecompendium.com/appendix/vampire0/ (M (5½-6½')) |  |
| VAMPYRE | 126 | 2 | M | não |  | https://www.completecompendium.com/appendix/vamypre/ (M (6' tall)) |  |
| OTYUGH | 127 | 10 | M-L | depende |  | https://www.completecompendium.com/appendix/otyugh/ (Otyugh: M-L (6-7' diam.)) | o neo-otyugh é L |
| RAKSHASA | 128 | 42 | M | não |  | https://www.completecompendium.com/appendix/rakshasa/ (Rakshasa: M (6' tall)) |  |
| TROLL | 129 | 140 | L | sim |  | https://www.completecompendium.com/appendix/troll/ (Troll: L (9')) |  |
| UMBERHULK | 130 | 37 | L | sim |  | https://www.completecompendium.com/appendix/umbehulk/ (Umber Hulk: L (8' tall, 5' wide)) |  |
| SAHUAGIN | 131 | 78 | M-L | depende |  | https://www.completecompendium.com/appendix/sahuagin/ (M (6'), some L (9')) | M, com alguns L (o livro não diz quais) |
| SHADOW | 132 | 43 | M | não | 5 | https://www.completecompendium.com/appendix/shadow/ (M (6' tall)) |  |
| SPECTRE | 133 | 48 | misturada | depende da classe | 1 | https://www.completecompendium.com/appendix/spectre/ (M (6' tall)) |  |
| WRAITH | 134 | 21 | M | não | 1 | https://www.completecompendium.com/appendix/wraith/ (M (6' tall)) |  |
| KUO-TOA | 135 | 22 | M | não |  | https://www.completecompendium.com/appendix/kuotoa/ (M (higher levels L)) | M; os de nível alto são L |
| MIST | 136 | 22 | M | não |  | https://www.completecompendium.com/appendix/mistvamp/ (M (5-8' tall)) | a raça junta luzes, morcegos e formas gasosas |
| CAT | 137 | 95 | misturada | depende da classe | 7 | ver as classes |  |
| DUERGAR | 138 | 4 | S | não |  | https://www.completecompendium.com/appendix/dwarduer/ (Duergar: S (4')) |  |
| MEPHIT | 139 | 90 | M | não |  | https://www.completecompendium.com/appendix/mephit5/ (Dust: M (5' tall)) | as 16 fichas de mephit são M |
| MIMIC | 140 | 7 | L | sim |  | https://www.completecompendium.com/appendix/mimic/ (Killer: L) |  |
| IMP | 141 | 72 | T | não | 5 | https://www.completecompendium.com/appendix/imp/ (Imp: T (2' tall)) |  |
| GIANT | 142 | 78 | misturada | sim |  | https://www.completecompendium.com/appendix/gianfire/ (H (18')) | todos L ou H |
| ORC | 143 | 245 | M | não | 2 | https://www.completecompendium.com/appendix/orc/ (Orc: M (6' tall)) | o orog e o neo-orog também são M |
| GOLEM | 144 | 163 | misturada | depende da classe | 63 | ver as classes | golens de gelo e adamantita, monges e estátuas animadas não têm ficha |
| ELEMENTAL | 145 | 196 | misturada | depende da classe | 8 | ver as classes | os elementais menores são S a M; usam a mesma classe dos outros |
| DRAGON | 146 | 33 | misturada | sim | 5 | ver as classes | todo dragão adulto do livro é H ou G |
| GENIE | 147 | 53 | L | sim |  | https://www.completecompendium.com/appendix/genie/ (Djinni: L (10½' tall)) |  |
| ZOMBIE | 148 | 55 | M | não |  | https://www.completecompendium.com/appendix/zombie/ (Common: M (6')) | o zumbi monstro é L |
| STATUE | 149 | 14 | sem fonte | sem fonte | 14 |  |  |
| LICH | 150 | 48 | M | não |  | https://www.completecompendium.com/appendix/lich/ (Lich: M (6' tall)) |  |
| RABBIT | 151 | 48 | T | não | 35 | ver as classes | o coelho não tem tamanho na ficha |
| GITHYANKI | 152 | 29 | M | não |  | https://www.completecompendium.com/appendix/githyank/ (M (6' tall)) |  |
| TIEFLING | 153 | 18 | M | não |  | https://www.completecompendium.com/appendix/tiefling/ (M (6' tall)) | o rilmani aurumach é L |
| YUANTI | 154 | 120 | misturada | depende da classe |  | https://www.completecompendium.com/appendix/yuanti/ (M or L (10' long)) | M ou L: o livro separa pelo corpo (puro-sangue, mestiço, abominação), que a classe não mostra |
| DEMILICH | 155 | 4 | M | não |  | https://www.completecompendium.com/appendix/lich/ (Demilich: M (6' tall)) |  |
| SOLAR | 156 | 4 | L, M | depende |  | ver as classes | o solar é L e os devas, M |
| ANTISOLAR | 157 | 5 | M | não |  | https://www.completecompendium.com/appendix/aasideva/ (Astral: M (7' tall)) |  |
| PLANATAR | 158 | 8 | L | sim |  | https://www.completecompendium.com/appendix/aasiplan/ (L (8' tall)) |  |
| DARKPLANATAR | 159 | 4 | L | sim |  | https://www.completecompendium.com/appendix/aasiplan/ (L (8' tall)) |  |
| BEETLE | 160 | 32 | misturada | depende da classe |  | ver as classes | broca e rinoceronte L; bombardeiro e de fogo S: só o nome ou o arquivo separa |
| GOBLIN | 161 | 212 | S | não |  | https://www.completecompendium.com/appendix/goblin/ (Small (4' tall)) |  |
| LIZARDMAN | 162 | 47 | M | não |  | https://www.completecompendium.com/appendix/lizarman/ (Lizard Man: M (7' tall)) | o rei é L |
| SVIRFNEBLIN | 163 | 9 | S | não |  | https://www.completecompendium.com/appendix/gnome/ (Svirfneblin: S (3-3½')) |  |
| MYCONID | 164 | 24 | T-L | depende |  | https://www.completecompendium.com/appendix/myconid/ (T-L (2' per HD)) | 2 pés por dado de vida: L a partir de 4 dados |
| BUGBEAR | 165 | 20 | L | sim |  | https://www.completecompendium.com/appendix/bugbear/ (L (7' tall)) |  |
| FEYR | 166 | 14 | misturada | não |  | ver as classes |  |
| HOOK_HORROR | 167 | 7 | L | sim |  | https://www.completecompendium.com/appendix/hookhorr/ (L (9' tall)) |  |
| SHRIEKER | 168 | 5 | M | não |  | https://www.completecompendium.com/appendix/fungus/ (Shrieker: M (4-7')) |  |
| SALAMANDER | 169 | 41 | misturada | depende da classe |  | https://www.completecompendium.com/appendix/elekfire/ (Salamander: M (7' long)) |  |
| BIRD | 170 | 11 | sem fonte | sem fonte | 11 |  |  |
| MINOTAUR | 171 | 20 | L | sim |  | https://www.completecompendium.com/appendix/minotaur/ (L (7½' tall)) |  |
| DRIDER | 172 | 18 | L | sim |  | https://www.completecompendium.com/appendix/elfdrow/ (Drider: L (9' tall)) |  |
| HARPY | 174 | 11 | M | não |  | https://www.completecompendium.com/appendix/harpy/ (M (6')) |  |
| SPECTRAL_UNDEAD | 175 | 101 | M | não | 3 | https://www.completecompendium.com/appendix/specmini/ (M (5-7' tall)) |  |
| SHAMBLING_MOUND | 176 | 11 | L | sim |  | https://www.completecompendium.com/appendix/shammoun/ (L (6-9' tall)) |  |
| CHIMERA | 177 | 3 | L | sim |  | https://www.completecompendium.com/appendix/chimera/ (Chimera: L (5' tall at the shoulder)) |  |
| HALF_DRAGON | 178 | 11 | sem fonte | sem fonte | 11 |  |  |
| YETI | 179 | 19 | L | sim |  | https://www.completecompendium.com/appendix/yeti/ (L (8' tall)) |  |
| KEG | 180 | 25 | sem fonte | sem fonte | 25 |  |  |
| WILL-O-WISP | 181 | 6 | S | não |  | https://www.completecompendium.com/appendix/willowis/ (S (2-4')) |  |
| MAMMAL | 182 | 56 | misturada | depende | 18 | ver as classes |  |
| REPTILE | 183 | 9 | M, L, S | depende | 1 | ver as classes |  |
| TREANT | 184 | 5 | H | sim |  | https://www.completecompendium.com/appendix/treaevil/ (H (13-18')) |  |
| AASIMAR | 185 | 5 | M | não |  | https://www.completecompendium.com/appendix/aasimar/ (M (5½-6½' tall)) |  |
| DRAKE | 186 | 3 | H | sim |  | https://www.completecompendium.com/appendix/dragcwhi/ (H (24' base)) |  |
| SVIRFNEBLIN#189 | 189 | 9 | S | não |  | https://www.completecompendium.com/appendix/gnome/ (Svirfneblin: S (3-3½')) |  |
| TANARI | 190 | 18 | sem fonte | sem fonte | 18 |  |  |
| CHICKEN | 191 | 2 | sem fonte | sem fonte | 2 |  |  |
| BARBARIAN | 193 | 6 | M | não |  | https://www.completecompendium.com/about/the-monsters/ (M = man-sized, 4+' to 7') |  |
| POMAB_IMAGE | 194 | 1 | M | não |  | https://www.completecompendium.com/about/the-monsters/ (M = man-sized, 4+' to 7') |  |
| DJINNI | 195 | 7 | L | sim |  | https://www.completecompendium.com/appendix/genie/ (Efreeti: L (12' tall)) |  |
| DROW | 196 | 45 | M | não |  | https://www.completecompendium.com/appendix/elfdrow/ (Drow: M (5' tall)) |  |
| DWARF_UNDERDARK | 197 | 23 | S | não |  | https://www.completecompendium.com/appendix/dwarduer/ (Duergar: S (4')) | o derro também é S |
| SHAPESHIFTER | 198 | 3 | sem fonte | sem fonte | 3 |  |  |
| ETTIN | 199 | 8 | H | sim |  | https://www.completecompendium.com/appendix/gianetti/ (H (13' tall)) |  |
| SWORD | 201 | 20 | sem fonte | sem fonte | 20 |  |  |
| STAFF | 204 | 1 | sem fonte | sem fonte | 1 |  |  |
| MACE | 206 | 1 | sem fonte | sem fonte | 1 |  |  |
| LEATHER | 213 | 5 | sem fonte | sem fonte | 5 |  |  |
| CHAIN | 214 | 2 | sem fonte | sem fonte | 2 |  |  |
| PLATE | 215 | 29 | sem fonte | sem fonte | 29 |  |  |
| NO_RACE | 255 | 219 | sem fonte | sem fonte | 219 |  |  |

## Classes com ficha própria

| Raça/classe | Id | Criaturas | Tamanho | Grande? | Fonte |
|---|---|---|---|---|---|
| ANKHEG/REMORHAZ | 226 | 10 | G | sim | https://www.completecompendium.com/appendix/remorhaz/ (G (21-42' long)) |
| BASILISK/BASILISK_GREATER | 103 | 8 | L | sim | https://www.completecompendium.com/appendix/basilisk/ (Greater: L (12' long)) |
| BASILISK/BASILISK | 102 | 7 | M | não | https://www.completecompendium.com/appendix/basilisk/ (Lesser: M (7' long)) |
| BEAR/BEAR_POLAR | 107 | 22 | H | sim | https://www.completecompendium.com/appendix/bear/ (Polar: H (14'+ tall)) |
| BEAR/BEAR_BLACK | 104 | 24 | M | não | https://www.completecompendium.com/appendix/bear/ (Black: M (6'+ tall)) |
| BEAR/BEAR_CAVE | 106 | 23 | H | sim | https://www.completecompendium.com/appendix/bear/ (Cave: H (12'+ tall)) |
| BEAR/BEAR_BROWN | 105 | 23 | L | sim | https://www.completecompendium.com/appendix/bear/ (Brown: L (9'+ tall)) |
| CARRIONCRAWLER/REMORHAZ | 226 | 4 | G | sim | https://www.completecompendium.com/appendix/remorhaz/ (G (21-42' long)) |
| DOG/DOG_WILD | 109 | 32 | S | não | https://www.completecompendium.com/appendix/dog/ (Wild Dog: S (3' long)) |
| DOG/WOLF_WORG | 144 | 8 | M | não | https://www.completecompendium.com/appendix/hellhoun/ (M) |
| DOG/DOG_WAR | 110 | 26 | M | não | https://www.completecompendium.com/appendix/dog/ (War Dog: M (4-6' long)) |
| DOPPLEGANGER/DOPPLEGANGER_GREATER | 112 | 31 | M-L | depende | https://www.completecompendium.com/appendix/doppgrea/ (M-L (varies)) |
| GHOUL/GHOUL_REVEANT | 117 | 30 | M | não | https://www.completecompendium.com/appendix/mummy/ (M (6')) |
| GHOUL/WIGHT | 223 | 9 | M | não | https://www.completecompendium.com/appendix/wight/ (M (4-7')) |
| GHOUL/GHOUL_GHAST | 118 | 62 | M | não | https://www.completecompendium.com/appendix/ghoul/ (Ghast: M (5-6' tall)) |
| GHOUL/ZOMBIE_NORMAL | 198 | 6 | M | não | https://www.completecompendium.com/appendix/zombie/ (Common: M (6')) |
| GNOLL/GNOLL | 120 | 91 | L, M | depende | https://www.completecompendium.com/appendix/gnoll/ (Gnoll: L (7½' tall)); https://www.completecompendium.com/appendix/gnoll/ (Flind: M (6½' tall)) |
| KOBOLD/KOBOLD_XVART | 124 | 51 | S | não | https://www.completecompendium.com/appendix/xvart/ (S (3' tall)) |
| KOBOLD/KOBOLD_TASLOI | 123 | 16 | S | não | https://www.completecompendium.com/appendix/tasloi/ (S (2-3' tall)) |
| OGRE/OGRE_HALFOGRE | 127 | 18 | L | sim | https://www.completecompendium.com/appendix/ogrehalf/ (Half-Ogre: L (8-9' tall)) |
| OGRE/OGRE_OGRILLON | 128 | 23 | M | não | https://www.completecompendium.com/appendix/ogrehalf/ (Ogrillon: M (6-7' tall)) |
| OGRE/OGRE_MAGE | 126 | 26 | L | sim | https://www.completecompendium.com/appendix/ogre/ (Ogre Mage: Large (10½')) |
| SKELETON/SKELETON_WARRIOR | 135 | 82 | M | não | https://www.completecompendium.com/appendix/skelwarr/ (M (6-7' tall)) |
| SKELETON/SKELETON_BANEGUARD | 136 | 2 | M | não | https://www.completecompendium.com/appendix/baneguar/ (M (5-6' tall)) |
| SKELETON/GOLEM_FLESH | 183 | 2 | sem fonte | sem fonte |  |
| SPIDER/SPIDER_PHASE | 139 | 23 | H | sim | https://www.completecompendium.com/appendix/spider/ (Phase: H (14' diameter)) |
| SPIDER/SPIDER_HUGE | 138 | 22 | M | não | https://www.completecompendium.com/appendix/spider/ (Huge: M (6' diameter)) |
| SPIDER/SPIDER_SWORD | 140 | 30 | H | sim | https://www.completecompendium.com/appendix/spider/ (Sword: H (12' diameter)) |
| SPIDER/SPIDER_WRAITH | 141 | 8 | M | não | https://www.completecompendium.com/appendix/wraispid/ (M (4' diameter)) |
| SPIDER/SPIDER_GIANT | 137 | 31 | L | sim | https://www.completecompendium.com/appendix/spider/ (Giant: L (8'-12' diameter)) |
| SPIDER/FIGHTER_CLERIC | 8 | 2 | L | sim | https://www.completecompendium.com/appendix/elfdrow/ (Drider: L (9' tall)) |
| SPIDER/FIGHTER_MAGE | 7 | 1 | L | sim | https://www.completecompendium.com/appendix/elfdrow/ (Drider: L (9' tall)) |
| WOLF/WEREWOLF | 157 | 11 | M | não | https://www.completecompendium.com/appendix/lycawewo/ (M (6' tall)) |
| WOLF/WOLF | 143 | 53 | S | não | https://www.completecompendium.com/appendix/wolf/ (Wolf: S (3-4')) |
| WOLF/WOLF_WORG | 144 | 21 | M | não | https://www.completecompendium.com/appendix/wolf/ (Worg: M (4-7')) |
| WOLF/WOLF_WINTER | 146 | 28 | L | sim | https://www.completecompendium.com/appendix/wolf/ (Winter: L (7-12')) |
| WOLF/WOLF_DREAD | 148 | 16 | S | não | https://www.completecompendium.com/appendix/wolfdrea/ (S (2-4' long)) |
| WOLF/WOLF_DIRE | 145 | 28 | L | sim | https://www.completecompendium.com/appendix/wolf/ (Dire: L (7-12')) |
| WOLF/WOLF_VAMPIRIC | 147 | 9 | S | não | https://www.completecompendium.com/appendix/wolfvamp/ (S (2-3½' long)) |
| WOLF/WOLFWERE | 158 | 1 | M | não | https://www.completecompendium.com/appendix/wolfwere/ (M (4-7')) |
| WYVERN/WYVERN | 149 | 101 | G, T | depende | https://www.completecompendium.com/appendix/wyvern/ (G (35' long)); https://www.completecompendium.com/appendix/drnefadr/ (T (1-1½' long)); https://www.completecompendium.com/appendix/drnepsdr/ (T (1½' long)) |
| SLIME/OCRE_JELLY | 152 | 13 | M | não | https://www.completecompendium.com/appendix/ooslje01/ (Ochre Jelly: M (4-7')) |
| SLIME/GREEN_SLIME | 154 | 7 | S | não | https://www.completecompendium.com/appendix/ooslje01/ (Green Slime: S (2-4')) |
| SLIME/OLIVE_SLIME | 150 | 6 | S | não | https://www.completecompendium.com/appendix/ooslje00/ (Olive Slime: S (4' radius)) |
| SLIME/MUSTARD_JELLY | 151 | 21 | L | sim | https://www.completecompendium.com/appendix/ooslje00/ (Mustard Jelly: L (9-12' diam.)) |
| SLIME/GREY_OOZE | 153 | 4 | M-L | depende | https://www.completecompendium.com/appendix/ooslje01/ (Gray Ooze: M to L (4-12')) |
| FAIRY/FAIRY_DRYAD | 131 | 7 | M | não | https://www.completecompendium.com/appendix/dryad/ (M (5' tall)) |
| FAIRY/FAIRY_NEREID | 132 | 3 | M | não | https://www.completecompendium.com/appendix/elekwate/ (Nereid: M (4-5' tall)) |
| FAIRY/MAGE | 1 | 9 | M | não | https://www.completecompendium.com/appendix/sirine/ (M (5-6' tall)) |
| DEMONIC/IMP | 179 | 85 | L, M | depende | https://www.completecompendium.com/appendix/baatcorn/ (L (9' tall)); https://www.completecompendium.com/appendix/baatabis/ (Red: M (6' tall)); https://www.completecompendium.com/appendix/baatabis/ (Black: L (8' tall)); https://www.completecompendium.com/appendix/baatlemu/ (M (5' tall)); https://www.completecompendium.com/appendix/baaterin/ (M (6' tall)) |
| DEMONIC/TANARI | 160 | 141 | H, L, M, T | depende | https://www.completecompendium.com/appendix/tanatgla/ (H (15' tall)); https://www.completecompendium.com/appendix/tanatbal/ (L (12' tall)); https://www.completecompendium.com/appendix/tanagnab/ (M (7' tall)); https://www.completecompendium.com/appendix/imp/ (Quasit: T (2' tall)) |
| DEMONIC/THIEF | 4 | 4 | M | não | https://www.completecompendium.com/appendix/tanaleca/ (Major: M (6-7' tall)) |
| LYCANTHROPE/WOLFWERE | 158 | 22 | M | não | https://www.completecompendium.com/appendix/wolfwere/ (M (4-7')) |
| LYCANTHROPE/WYVERN | 149 | 2 | sem fonte | sem fonte |  |
| BEHOLDER/BEHOLDER | 161 | 40 | M, L, H | depende | https://www.completecompendium.com/appendix/beholde1/ (Beholder: M (4-6' in diameter)); https://www.completecompendium.com/appendix/beholde1/ (Gauth: L (4-6' in diameter)); https://www.completecompendium.com/appendix/beholde2/ (Director: H (8-10' in diameter)); https://www.completecompendium.com/appendix/behoelor/ (M (4-6' diameter)) |
| BEHOLDER/MAGE | 1 | 3 | H | sim | https://www.completecompendium.com/appendix/beholde2/ (Hive Mother: H (8' in diameter)) |
| MIND_FLAYER/NEOTHELID | 221 | 1 | G | sim | https://www.completecompendium.com/appendix/neotheli/ (G (120' tall)) |
| MIND_FLAYER/NO_CLASS | 255 | 3 | L | sim | https://www.completecompendium.com/appendix/ulithari/ (L (7½' tall)) |
| TROLL/TROLL_ICE | 230 | 12 | L | sim | https://www.completecompendium.com/appendix/trollice/ (L (8' tall)) |
| TROLL/SPECTRAL_TROLL | 222 | 5 | L | sim | https://www.completecompendium.com/appendix/troll/ (Spectral: L (10')) |
| SHADOW/WOLF_DIRE | 145 | 5 | sem fonte | sem fonte |  |
| SPECTRE/NO_CLASS | 255 | 9 | M, L | depende | https://www.completecompendium.com/appendix/wraith/ (M (6' tall)); https://www.completecompendium.com/appendix/invistal/ (L (8' tall)) |
| SPECTRE/GIANT | 180 | 1 | sem fonte | sem fonte |  |
| WRAITH/SPECTRE | 171 | 1 | M | não | https://www.completecompendium.com/appendix/banshee/ (M (5'-6' tall)) |
| WRAITH/MIST | 174 | 2 | M | não | https://www.completecompendium.com/appendix/mistvamp/ (M (5-8' tall)) |
| WRAITH/WIZARD_EYE | 210 | 1 | sem fonte | sem fonte |  |
| CAT/CAT | 175 | 45 | M, L, T | depende | https://www.completecompendium.com/appendix/blacpant/ (M (4-4½' long)); https://www.completecompendium.com/appendix/catgreat/ (Jaguar: L (5-6' long)); https://www.completecompendium.com/appendix/catgreat/ (Leopard: M (4-4½' long)); https://www.completecompendium.com/appendix/catsmall/ (Domestic: T (1' tall)) |
| CAT/HUNTER_CREATURE | 200 | 16 | M, L | depende | https://www.completecompendium.com/appendix/catgreat/ (Leopard: M (4-4½' long)); https://www.completecompendium.com/appendix/catgreat/ (Mountain Lion: M (4-5' long)); https://www.completecompendium.com/appendix/catgreat/ (Jaguar: L (5-6' long)) |
| CAT/THIEF | 4 | 27 | T | não | https://www.completecompendium.com/appendix/catsmall/ (Domestic: T (1' tall)) |
| IMP/NO_CLASS | 255 | 5 | sem fonte | sem fonte |  |
| GIANT/GIANT | 180 | 37 | H, L | sim | https://www.completecompendium.com/appendix/gianfros/ (H (21')); https://www.completecompendium.com/appendix/giancycl/ (Cyclops: H (20' tall)); https://www.completecompendium.com/appendix/gianhill/ (H (16' tall)); https://www.completecompendium.com/appendix/yeti/ (L (8' tall)); https://www.completecompendium.com/appendix/gianverb/ (L (8½-10' tall)) |
| ORC/OGRE | 125 | 2 | sem fonte | sem fonte |  |
| GOLEM/GOLEM_IRON | 182 | 31 | L | sim | https://www.completecompendium.com/appendix/golem1/ (Iron: L (12' tall)) |
| GOLEM/GOLEM_CLAY | 185 | 32 | L | sim | https://www.completecompendium.com/appendix/golem2/ (Clay: L (8' tall)) |
| GOLEM/GOLEM_STONE | 184 | 23 | L | sim | https://www.completecompendium.com/appendix/golem1/ (Stone: L (9½' tall)) |
| GOLEM/GOLEM_FLESH | 183 | 12 | L | sim | https://www.completecompendium.com/appendix/golem2/ (Flesh: L (7½' tall)) |
| GOLEM/SKELETON_BANEGUARD | 136 | 2 | M | não | https://www.completecompendium.com/appendix/golem3/ (Bone: M (6' tall)) |
| ELEMENTAL/ELEMENTAL_AIR | 186 | 39 | L-H | sim | https://www.completecompendium.com/appendix/element1/ (Air: L to H (8-16' tall)) |
| ELEMENTAL/ELEMENTAL_EARTH | 188 | 55 | L-H | sim | https://www.completecompendium.com/appendix/element1/ (Earth: L to H (8-16' tall)) |
| ELEMENTAL/ELEMENTAL_FIRE | 187 | 65 | L-H | sim | https://www.completecompendium.com/appendix/element2/ (Fire: L to H (8-16' tall)) |
| ELEMENTAL/ELEMENTAL_WATER | 219 | 22 | L-H | sim | https://www.completecompendium.com/appendix/element2/ (Water: L to H (8-16' tall)) |
| ELEMENTAL/MEPHIT | 177 | 7 | M | não | https://www.completecompendium.com/appendix/mephit7/ (Magma: M (5' tall)) |
| DRAGON/SHADOW_DRAGON | 191 | 9 | H | sim | https://www.completecompendium.com/appendix/dragshad/ (H (21' base)) |
| DRAGON/RED_DRAGON | 190 | 9 | G | sim | https://www.completecompendium.com/appendix/dragcred/ (G (48' base)) |
| DRAGON/GREEN_DRAGON | 220 | 3 | G | sim | https://www.completecompendium.com/appendix/dragcgre/ (G (36' base)) |
| DRAGON/SILVER_DRAGON | 192 | 7 | G | sim | https://www.completecompendium.com/appendix/dragmsil/ (G (48' base)) |
| GENIE/GENIE_DJINNI | 193 | 10 | L | sim | https://www.completecompendium.com/appendix/genie/ (Djinni: L (10½' tall)) |
| GENIE/GENIE_EFREETI | 195 | 11 | L | sim | https://www.completecompendium.com/appendix/genie/ (Efreeti: L (12' tall)) |
| GENIE/GENIE_NOBLE_DJINNI | 196 | 6 | L | sim | https://www.completecompendium.com/appendix/geninodj/ (L (12' tall)) |
| GENIE/GENIE_DAO | 194 | 19 | L | sim | https://www.completecompendium.com/appendix/genie/ (Dao: L (8-11' tall)) |
| GENIE/GENIE_NOBLE_EFREETI | 197 | 4 | L | sim | https://www.completecompendium.com/appendix/geninoef/ (L (15' tall)) |
| RABBIT/FOOD_CREATURE | 199 | 13 | T | não | https://www.completecompendium.com/appendix/rat/ (Common: T (1' long)) |
| YUANTI/NO_CLASS | 255 | 7 | M | não | https://www.completecompendium.com/appendix/yuanhist/ (M (5-6' tall)) |
| SOLAR/CLERIC | 3 | 4 | L, M | depende | https://www.completecompendium.com/appendix/aasisola/ (L (9' tall)); https://www.completecompendium.com/appendix/aasideva/ (Astral: M (7' tall)) |
| BEETLE/ANKHEG | 101 | 19 | L, S | depende | https://www.completecompendium.com/appendix/beetlegi/ (Boring: L (9' long)); https://www.completecompendium.com/appendix/beetlegi/ (Bombardier: S (4' long)); https://www.completecompendium.com/appendix/beetlegi/ (Fire: S (2½' long)) |
| BEETLE/HUNTER_CREATURE | 200 | 6 | L, S | depende | https://www.completecompendium.com/appendix/beetlegi/ (Boring: L (9' long)); https://www.completecompendium.com/appendix/beetlegi/ (Bombardier: S (4' long)); https://www.completecompendium.com/appendix/beetlegi/ (Fire: S (2½' long)) |
| BEETLE/BEETLE_RHINO | 228 | 2 | L | sim | https://www.completecompendium.com/appendix/beetlegi/ (Rhinoceros: L (12' long)) |
| BEETLE/NO_CLASS | 255 | 5 | L, S | depende | https://www.completecompendium.com/appendix/beetlegi/ (Boring: L (9' long)); https://www.completecompendium.com/appendix/beetlegi/ (Bombardier: S (4' long)) |
| FEYR/MAGE | 1 | 7 | M | não | https://www.completecompendium.com/appendix/feyr/ (Great Feyr: M (7' tall)) |
| FEYR/NO_CLASS | 255 | 7 | S, M | não | https://www.completecompendium.com/appendix/feyr/ (Feyr: S (2' tall)); https://www.completecompendium.com/appendix/feyr/ (Great Feyr: M (7' tall)) |
| SALAMANDER/SALAMANDER_FROST | 216 | 3 | L | sim | https://www.completecompendium.com/appendix/frossala/ (Frost Salamander: L (8' long)) |
| SALAMANDER/ELEMENTAL_WATER | 219 | 2 | L | sim | https://www.completecompendium.com/appendix/frossala/ (Frost Salamander: L (8' long)) |
| SPECTRAL_UNDEAD/BEAR_BLACK | 104 | 1 | sem fonte | sem fonte |  |
| SPECTRAL_UNDEAD/BEAR_POLAR | 107 | 1 | sem fonte | sem fonte |  |
| SPECTRAL_UNDEAD/WOLF | 143 | 1 | sem fonte | sem fonte |  |
| MAMMAL/NO_CLASS | 255 | 24 | L, T | depende | https://www.completecompendium.com/appendix/mammherd/ (Cattle: L (8' long)); https://www.completecompendium.com/appendix/horse/ (Riding: L); https://www.completecompendium.com/appendix/bat/ (Common: T (1')) |
| MAMMAL/FOOD_CREATURE | 199 | 14 | S, L, T | depende | https://www.completecompendium.com/appendix/boar/ (Wild: S (3' at shoulder)); https://www.completecompendium.com/appendix/mammherd/ (Cattle: L (8' long)); https://www.completecompendium.com/appendix/rat/ (Common: T (1' long)) |
| REPTILE/NO_CLASS | 255 | 8 | M, L, S | depende | https://www.completecompendium.com/appendix/snake/ (Poison (Giant): M (12' long)); https://www.completecompendium.com/appendix/snake/ (Boalisk: L (25' long)); https://www.completecompendium.com/appendix/snake/ (Poison (Normal): S (5' long)) |

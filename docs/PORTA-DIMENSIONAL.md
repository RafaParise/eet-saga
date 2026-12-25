# Porta Dimensional: onde ela pula uma barreira (P155)

Gerado por `python3 ferramentas/porta_dimensional.py JOGO --doc docs/PORTA-DIMENSIONAL.md`. Não editar à mão.

- Porta maciça fechada segura a magia: o motor exige ver o ponto. Provado em jogo (`provar_porta.py`).
- Grade, água, fosso e parapeito deixam ver, então deixam passar. É o comportamento do jogo original; o Rafael quis manter a magia (P155).
- Só atravessa quem lança. Sair da área em grupo continua pedindo a equipe reunida.
- 1298 áreas lidas: 423 atalhos em 155 áreas, 72 por uma porta presa.
- Sem mapa de busca, não lidas: bg2622, bg2623, bg2624, bg2634, bg2635, bg2636, bg2637, bg2638, bg2639, bg2640, bg2641, bg2642.
- Lugares sem saída própria e onde não se pode descansar para lançar de novo: 0.
- Não conferido por programa: o que cada script faz se o jogador chega antes da hora. Nos lugares abaixo, grave antes de pular.

## Por porta presa (49)

| Área | De | Para | Porta | O que há do outro lado |
|---|---|---|---|---|
| ar0329 | 1560,1962 | 1320,2202 | Door03 | gente: arnwar08, deadb02, deadb03, skelded |
| ar0405 | 1448,822 | 1736,570 | Door Room 2 | gente: slgirl |
| ar0405 | 2008,1158 | 2168,846 | Door Room 1 | gente: girl2, troll01 |
| ar0405 | 1544,882 | 1240,906 | Door Room 3 | gente: slboy |
| ar0602 | 3576,2778 | 3848,2646 | Cell01 |  |
| ar0602 | 3576,2778 | 3992,2730 | Cell02 |  |
| ar0603 | 2456,1242 | 2728,1422 | Door02 | bau: Container 5, Container 6, Container 7, Container 9; gente: shape |
| ar0801 | 1480,978 | 1192,798 | Door03 | bau: Chest 1, Table 1; gatilho: Spike01, Spike02, Spike03, Spike04; saida: Tran0800c>ar0800, Tran0803>ar0803 |
| ar1202 | 2136,618 | 2264,462 | Door03 |  |
| ar1202 | 2312,738 | 2424,582 | Door04 |  |
| ar1202 | 2088,1854 | 1976,1710 | Secret02 | gente: firarc01 |
| ar1202 | 2088,1854 | 2376,1998 | Secret03 | gente: firarc01 |
| ar1303 | 1064,222 | 1272,246 | Door01 |  |
| ar1512 | 824,2094 | 456,1914 | HeadDoor | saida: Door1514>ar1514 |
| ar2202 | 1480,810 | 1832,606 | Gate1 | gatilho: SpawnPit |
| ar2300 | 584,1398 | 824,1122 | Door03 | gente: sahoty01 |
| ar2300 | 3928,1830 | 3912,1782 | Door02 | gente: sahrar01 |
| ar5014 | 344,246 | 520,258 | Door02 | bau: Container 1, Container 2, Container 3, Container 4; gatilho: Switch1, Switch2, Switch3; gente: sarkis02; saida: Tran5008>ar5008 |
| bd0105 | 728,162 | 744,222 | Secret01 |  |
| bd0116 | 552,918 | 408,978 | Door01 | bau: Treasury |
| bd0120 | 2008,882 | 2008,558 | Plot_door | bau: Sarcophagus2; saida: TranBD0130>bd0130 |
| bd0120 | 1256,966 | 824,978 | Door01 | bau: Sarcophagus3, Sarcophagus4; saida: Tranbd0130rope>bd0130 |
| bd1200 | 2088,2466 | 2440,2262 | Door07 | bau: Remains_cleric, Remains_fighter1, Remains_fighter2, Remains_mage; gente: bdratnc, bdskgr04 |
| bd2000 | 1768,2382 | 1496,2130 | Gate | bau: Old_stone; gatilho: Barrel_spot, Boareskyr_bridge, Dorn Romance 1, Neera/voghiln Romance 1; gente: bdkegx, bdwell01, bearbr, pheas01 |
| bd4000 | 2648,114 | 2840,318 | Door01 | gatilho: Bark_mdd1246a; saida: TransBD4100>bd4100 |
| bd4300 | 1528,918 | 1480,630 | Door01 | saida: TransBD4100>bd4100 |
| bd5100 | 2424,1746 | 2600,1746 | Secret | saida: TranBD0113>bd0113 |
| bg0514 | 4056,774 | 4136,906 | FinalDoor | bau: Crate01; gente: claird; saida: Door0514>bg0516 |
| id8012 | 952,306 | 696,66 | AR8012HideMe | saida: To8013>id8013 |
| id9600 | 1240,546 | 1080,330 | AR9600_Door1 | saida: To9601>id9601 |
| iw2000 | 1624,18 | 2072,18 | AR2000_Door1_Bridge | saida: To2001>iw2001 |
| iw2000 | 1736,534 | 1992,498 | AR2000_Door3_Rightbarrier | bau: Container 2, Container 4; gente: 20orcach, 20orcfir, 20orcrun, 20orcshm |
| iw2101 | 152,750 | 8,1062 | AR2101_Door1_Bridge | saida: To2102>iw2102 |
| iw3000 | 3112,1890 | 3224,2202 | AR3000_Door2_SideGate | gente: 30ogrga3, 30ogrgar, 30troll; saida: To3001>iw3001 |
| iw5004 | 3304,1014 | 3464,702 | AR5004_3C, AR5004_3D | bau: Yeti_Lair; gente: 50abomin, 50bones, 50corpse, 50wyv; saida: To5005>iw5005 |
| iw5004 | 3080,1014 | 3128,930 | AR5004_2A, AR5004_2B |  |
| iw5004 | 3080,1014 | 3208,954 | AR5004_3C, AR5004_2B |  |
| iw5004 | 3080,1014 | 3384,1026 | AR5004_3C, AR5004_3D, AR5004_1D |  |
| iw5004 | 2856,666 | 3128,930 | AR5004_4A |  |
| iw5004 | 2888,726 | 3208,954 | AR5004_4A, AR5004_4B, AR5004_3C |  |
| iw5004 | 3032,822 | 3384,1026 | AR5004_3C, AR5004_3D |  |
| iw6200 | 984,1170 | 1368,1014 | AR6200_Tusk_Gate | gente: 62elfig, 62elfig2, 62tsol |
| iw6700 | 584,414 | 472,198 | AR6700_Cell2 | gente: 63mnkf, 63mnkm, 67ormis, 67ormisl |
| iw6700 | 440,450 | 248,306 | AR6700_Cell1 | gente: 67carl, 67puddy |
| iw6700 | 776,450 | 936,318 | AR6700_Cell3 | gente: 67toral |
| oh4100 | 2648,1986 | 2856,1782 | DOOR01 | saida: Tranoh4101>oh4101 |
| oh4220 | 1624,1146 | 1688,1122 | Cage | gente: ohrdwrf3, ohrhdeep |
| oh6000 | 3400,54 | 3832,6 | Bridge |  |
| oh6100 | 1912,1182 | 1576,978 | Door01 | bau: Crate01, Crate02, Crate03, Crate04; gente: bird, ohnamani, ohnbarad, ohnking |

## Sem porta, para um lugar com saída própria (37)

| Área | De | Para | Porta | O que há do outro lado |
|---|---|---|---|---|
| ar0204 | 3112,2334 | 3400,2094 | - | bau: Container 3; gatilho: Trap 1; gente: riftc01, riftc02, riftm01, riftm02; saida: Tran0203>ar0203 |
| ar0300 | 1672,1338 | 1704,1254 | - | saida: Tran0311>ar0407 |
| ar0500 | 2648,2598 | 2520,2706 | - | saida: Tran0514a>ar0514, Tran0514b>ar0514, Tran0515>ar0515 |
| ar0500 | 1784,3102 | 1928,2838 | - | saida: Tran0515>ar0515 |
| ar0500 | 1928,2958 | 2056,3186 | - | saida: Tran0513>ar0513, Tran0514a>ar0514 |
| ar0900 | 936,2322 | 1352,2202 | - | saida: Tran904b>ar0904 |
| ar1300 | 1016,1554 | 696,1326 | - | gente: icyuan01; saida: Tran1303a>ar1303 |
| ar1304 | 1016,1554 | 696,1326 | - | saida: Tran1307a>ar1307 |
| ar1404 | 4648,1158 | 4776,1422 | - | gente: rngsha02, shadel, shalt01; saida: Tran1402>ar1402 |
| ar2200 | 1448,1422 | 1896,1422 | - | saida: StairsB>ar2200, StairsC>ar2200 |
| ar2200 | 2344,906 | 2744,1050 | - | saida: StairsB>ar2200, StairsC>ar2200 |
| ar2300 | 4616,1134 | 4504,1458 | - | gente: sahrar01, sahrnt01; saida: Trigger Point 21>ar2300 |
| ar5500 | 2984,1446 | 2904,1122 | - | gente: amboy02, amfem03, amfem04, amgirl02; saida: Tran5502>ar5502, Tran5506a>ar5506, Tran5506b>ar5506, Tran5507>ar5507 |
| bd4100 | 1512,810 | 1128,882 | - | bau: Chest02, Chest03; gente: bddagf61, bdfist30, bdfist31, bdfist64; saida: TransBD4000>bd4000 |
| bg0300 | 1976,2094 | 2040,1866 | - | saida: Door0305>bg0305 |
| bg0500 | 1560,1566 | 1144,1446 | - | gente: battho, skelet_c; saida: Door050c>bg0500, Door050d>bg0500 |
| bg0512 | 760,594 | 696,690 | - | bau: Container10, Container22, Container32, Container33; gatilho: Lightning1, UrnTrap4, UrnTrap5, UrnTrap6; gente: skelded; saida: Teleport1>bg0512 |
| bg0607 | 744,606 | 792,462 | - | saida: Door0608>bg0608 |
| id2100 | 2904,438 | 3320,558 | - | gente: cow; saida: To2108E>id2108 |
| id5003 | 1608,918 | 1656,594 | - | bau: Container 2; gatilho: Monster Trap 2; gente: sdgobax2, sdgobbw2, sdogre, sdorcax1; saida: To5002a>id5002 |
| id5103 | 424,414 | 808,582 | - | saida: To5102>id5102 |
| id9200 | 3016,654 | 3096,474 | - | gente: beornen; saida: To9201d>id9201 |
| id9300 | 1208,294 | 1064,126 | - | gatilho: OnIsland; gente: hjollder; saida: To9400A>id9400 |
| iw4000 | 2520,498 | 2584,174 | - | gatilho: TreasureDome; gente: 40dogwld, 40ilium, 40rangrc, 40rangrf; saida: To4000a>iw4000 |
| iw4101 | 3032,1326 | 3112,1290 | - | saida: ToAndora>iw4000, ToChapel>iw4101, ToDen>iw4101, ToNick>iw4102 |
| iw4101 | 3032,1326 | 3208,1326 | - | gente: 41paint; saida: To4102b>iw4102, ToAltar>iw4102, ToAndora>iw4000, ToChapel>iw4101 |
| iw4101 | 3032,1326 | 3336,1386 | - | saida: To4102b>iw4102, ToAltar>iw4102, ToAndora>iw4000, ToChapel>iw4101 |
| iw4101 | 3208,1326 | 3112,1290 | - | saida: ToAndora>iw4000, ToChapel>iw4101, ToDen>iw4101, ToNick>iw4102 |
| iw4101 | 3208,1326 | 3336,1386 | - | saida: To4102b>iw4102, ToAltar>iw4102, ToAndora>iw4000, ToChapel>iw4101 |
| iw4101 | 3112,1290 | 3336,1386 | - | saida: To4102b>iw4102, ToAltar>iw4102, ToAndora>iw4000, ToChapel>iw4101 |
| iw4101 | 3336,1386 | 3112,1290 | - | saida: ToAndora>iw4000, ToChapel>iw4101, ToDen>iw4101, ToNick>iw4102 |
| iw5200 | 2584,1218 | 2648,894 | - | gente: 52mnkflx, 52mnkmlx, 52salisx; saida: To5200a>iw5200, To5201>iw5201 |
| iw6000 | 1336,450 | 1656,390 | - | saida: To6008b>iw6008 |
| iw6103 | 1656,1602 | 1528,1806 | - | bau: HighPriestTable; gatilho: DispelTrap1, TunnelHint; gente: 61efreet, 61goliro, 61thoras; saida: To6103b>iw6103 |
| iw6104 | 1656,438 | 1912,582 | - | gente: 61defree, 61firpeo, 61firpex, 61helhox; saida: To4102>iw4103, To6200>iw6200 |
| iw6800 | 664,366 | 280,438 | - | saida: To6401>iw6401 |
| oh5200 | 440,618 | 296,750 | - | saida: Tranoh5110>oh5110 |

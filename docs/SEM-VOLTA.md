# O que não tem volta (P284 e P285)

Gerado por `ferramentas/pontos_sem_volta.py`; não editar à mão. Lido nos arquivos do jogo. Em partida só foi vista uma: do BG2 ao BG1 pelo mapa (`provar_volta_mapa.py`, 26/12, saída 0). Quem já visitou Nashkel sai pelo portão de Athkatla e chega em 1 dia e 8 horas; quem nunca visitou não a vê no mapa. A marca de Nashkel foi posta no save, não veio de jogar a cena da AR0602.

1310 áreas, 2219 portas, 766 ligações do mapa, 548 caminhos de cena.

Sem volta = nem porta, nem mapa, nem outra cena leva de volta. O mapa conta aqui como aberto; quem o fecha está na segunda tabela. Condição de roteiro não é julgada.

## Entre os jogos

| De | Para | Porta | Mapa | Cena |
|---|---|---|---|---|
| BP | BG1 | - | - | oh8000>bg2600, oh8100>bg2600, oh9310>bg2600, oh9350>bg2600 e mais 1 |
| BG1 | SoD | bg0700>bd0120, bg1200>bd0120 | bg0900>bd1000 | bg0123>bd0103, bg0125>bd0103 |
| BG1 | BG2 | - | bg4800>ar0020 | bg1208>ar1204 |
| BG1 | IWD1 | - | - | bg1000>id0000, bg1001>id0000 |
| BG1 | IWD2 | - | - | bg1000>iw0000, bg1001>iw0000 |
| SoD | BG1 | - | bd1000>bg0900 | bd0035>bg0108, bd0035>bg0110, bd0035>bg0153, bd0120>bg0700 |
| SoD | BG2 | - | - | bd6100>ar0602 |
| BG2 | BG1 | - | ar0020>bg4800 | - |
| BG2 | ToB | - | ar3000>ar5200, ar3000>ar5202, ar3000>ar5203, ar3000>ar6000 e mais 13 | ar2812>ar4000 |
| BG2 | IWD1 | - | - | ar0400>id0000, ar0404>id0000, ar0406>id0000 |
| BG2 | IWD2 | - | - | ar0400>iw0000, ar0404>iw0000, ar0406>iw0000 |
| ToB | BG1 | - | - | ar4500>bg1100 |
| ToB | BG2 | - | ar5200>ar3000, ar5200>oh4200, ar5200>oh6400, ar5202>ar3000 e mais 14 | ar4500>ar3000 |
| IWD1 | BG1 | - | - | id0000>bg1001, id2100>bg1000 |
| IWD2 | BG2 | - | - | iw0000>ar0406 |

## O que os roteiros fecham no mapa

| Quem | Onde | Fecha | Marca |
|---|---|---|---|
| ar0602.bcs | ar0601, ar0602 | bd0010 | 15 |
| ar0602.bcs | ar0601, ar0602 | bg4800 | 2 |
| ar4000.bcs | ar4000, l-sar1 | ar0020 | 2 |
| ar5203.bcs | ar5203 | ar5000 | some |
| bd0120.bcs | bd0050, bd0120, bd0130, bg0700 ... | bg0900 | 2 |
| bd3000.bcs | bd3000 | bd2000 | 6 |
| bd3000.bcs | bd3000 | bd5000 | 6 |
| bd3000.bcs | bd3000 | bd7400 | 6 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg0100 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg0200 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg0300 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg0400 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg0600 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg0700 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg0800 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg1100 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg1200 | 12 |
| bdcut08.bcs | bd0010, bd0020, bd0030, bd0040 ... | bg1300 | 12 |
| bdcut30a.bcs | bd3000 | bd4000 | 12 |
| bddebug.bcs | * | bd3000 | 6 |
| bddebug.bcs | * | bd3000 | 6 |
| bddebug.bcs | * | bd5000 | 6 |
| bddebug.bcs | * | bd5000 | 6 |
| bddebug.bcs | * | bd7400 | 6 |
| bddebug.bcs | * | bd7400 | 6 |
| bddebug.bcs | * | bg0100 | 12 |
| bddebug.bcs | * | bg0200 | 12 |
| bddebug.bcs | * | bg0300 | 12 |
| bddebug.bcs | * | bg0400 | 12 |
| bddebug.bcs | * | bg0600 | 12 |
| bddebug.bcs | * | bg0700 | 12 |
| bddebug.bcs | * | bg0800 | 12 |
| bddebug.bcs | * | bg1100 | 12 |
| bddebug.bcs | * | bg1200 | 12 |
| bddebug.bcs | * | bg1300 | 12 |
| bg2600.bcs | * | ar0020 | 2 |
| cut205a.bcs | ar4000, l-sar1 | ar4000 | some |
| cut30a.bcs | ar1401, ar1402, ar1403, ar1404 | ar1404 | some |
| cutskip.bcs | * | bd4000 | 12 |
| id2000.bcs | id2000, id2001, id2003, id2004 | id1000 | some |
| iw1000.bcs | iw1000, iw1001, iw1002, iw1003 ... | xg0024 | some |
| iw1000.bcs | iw1000, iw1001, iw1002, iw1003 ... | xg0025 | some |
| iw6000.bcs | iw6000, iw6001, iw6002, iw6007 ... | id2000 | some |
| iw6000.bcs | iw6000, iw6001, iw6002, iw6007 ... | id2100 | some |
| iw6001.bcs | iw6000, iw6001, iw6004, iw6005 ... | id4000 | some |
| iw6007.bcs | iw6000, iw6007 | id2000 | some |
| iw6007.bcs | iw6000, iw6007 | id2100 | some |
| iw6201.bcs | iw6200, iw6201 | id5000 | some |
| nalia.dlg | ar1303, ar1306 | ar1300 | some |
| naliaj.dlg | * | ar1300 | some |
| ohndaxus.dlg | oh6100 | oh6100 | some |
| ohndaxus.dlg | oh6100 | oh6100 | some |
| ohndaxus.dlg | oh6100 | oh6100 | some |
| sarmel01.dlg | ar5000, ar5002 | ar5500 | some |

## Cena sem caminho de volta nenhum (36)

| Jogo | De | Para | Quem leva |
|---|---|---|---|
| BG2 | ar0013 | ar0014 | cut49c.bcs |
| BG2 | ar0307 | ar0071 | movie03b.bcs |
| BG2 | ar0311 | ar0069 | movie01a.bcs |
| BG2 | ar0312 | ar0069 | movie01a.bcs |
| BG2 | ar0400 | ar0069 | movie01a.bcs |
| BG2 | ar0509 | ar0516 | cut17c.bcs, cut17f.bcs |
| BG2 | ar0510 | ar0516 | cut17c.bcs, cut17f.bcs |
| BG2 | ar0809 | ar0071 | movie03a.bcs |
| BG2 | ar1516 | ar0072 | movie04a.bcs |
| BG2 | ar1516 | ar2100 | movie04c.bcs |
| ToB | ar4500 | ar5000 | cut220a.bcs, ppguy01.dlg |
| ToB | ar4500 | ar6200 | cut248a.bcs |
| SoD | bd0021 | bd0071 | bdcut11.bcs |
| SoD | bd0035 | c#st35 | c#stcut1.bcs |
| SoD | bd1200 | bd0070 | bdscry05.bcs |
| SoD | bd1200 | bd0071 | bdscry03.bcs |
| SoD | bd1200 | bd0118 | bdscry01.bcs |
| BG1 | bg2600 | bg2301 | bg2700.bcs |
| BG1 | bg2600 | bg2631 | ch6cut02.bcs |
| BG1 | bg2600 | bg2700 | ch1cut01.bcs |
| BG2 | oh6460 | oh6500 | ohncut31.bcs |
| BP | oh8000 | bg2600 | uvbpbg1.bcs |
| BP | oh8000 | oh8100 | ohbcut03.bcs |
| BP | oh8100 | bg2600 | uvbpbg1.bcs |
| BP | oh9310 | bg2600 | uvbpbg1.bcs |
| BP | oh9350 | bg2600 | uvbpbg1.bcs |
| BP | oh9360 | bg2600 | uvbpbg1.bcs |
| BP | oh9360 | oh9350 | bphub.bcs |
| ? | tu0015 | bd0120 | c#st2kd.bcs |
| ? | tu0015 | bd6100 | c#ebg122.bcs |
| ? | tu0015 | bg0108 | c#stcut2.bcs |
| ? | tu0015 | bg0110 | c#st2so2.bcs |
| ? | tu0015 | bg0153 | cutbelt.bcs |
| ? | tu0015 | c#st35 | c#stcut1.bcs |
| ? | tu0015 | tu0016 | ttbelt.dlg |
| ? | tu0015 | tu0017 | ttbelt.dlg |

## Cena cuja volta só existe por outra cena (233)

| Jogo | De | Para | Quem leva |
|---|---|---|---|
| BG2 | ar0012 | ar1516 | cut41i.bcs |
| BG2 | ar0028 | ar1516 | cut41i.bcs |
| BG2 | ar0400 | id0000 | idshcut1.bcs |
| BG2 | ar0400 | iw0000 | iwshcut1.bcs |
| BG2 | ar0404 | id0000 | idshcut1.bcs |
| BG2 | ar0404 | iw0000 | iwshcut1.bcs |
| BG2 | ar0406 | id0000 | idshcut1.bcs |
| BG2 | ar0406 | iw0000 | iwshcut1.bcs |
| BG2 | ar0500 | ar1008 | tran1008.bcs |
| BG2 | ar0602 | ar0603 | tele0603.bcs |
| BG2 | ar0603 | ar0602 | tele0602.bcs |
| BG2 | ar0603 | ar0700 | cut01.bcs |
| BG2 | ar1008 | ar0500 | cut84a.bcs |
| BG2 | ar1515 | ar0028 | cut41h.bcs |
| BG2 | ar1516 | ar0028 | cut41h.bcs |
| BG2 | ar2200 | ar2208 | cut52c.bcs |
| BG2 | ar2207 | ar2208 | cut52a.bcs, cut52c.bcs |
| BG2 | ar2208 | ar2200 | cut52b.bcs |
| BG2 | ar2805 | ar2900 | cut57c.bcs |
| BG2 | ar2806 | ar2900 | cut57c.bcs |
| BG2 | ar2812 | ar4000 | cut100a.bcs, cut100b.bcs |
| BG2 | ar2900 | ar2812 | cut59a.bcs |
| BG2 | ar2901 | ar2812 | cut59a.bcs |
| BG2 | ar2902 | ar2812 | cut59a.bcs |
| BG2 | ar2903 | ar2812 | cut59a.bcs |
| BG2 | ar2904 | ar2812 | cut59a.bcs |
| BG2 | ar2905 | ar2812 | cut59a.bcs |
| BG2 | ar3000 | ar3001 | cut202a.bcs |
| BG2 | ar3000 | ar3011 | cut202s.bcs |
| BG2 | ar3000 | ar3016 | cut202t.bcs |
| BG2 | ar3000 | ar3017 | cut202x.bcs |
| BG2 | ar3000 | ar3019 | cut202za.bcs |
| BG2 | ar3000 | ar3020 | cut202ze.bcs |
| BG2 | ar3001 | ar3000 | cut202b.bcs |
| BG2 | ar3001 | ar3016 | cut202q.bcs |
| BG2 | ar3003 | ar3008 | cut202h.bcs |
| BG2 | ar3003 | ar3009 | cut202i.bcs |
| BG2 | ar3003 | ar3011 | cut202k.bcs |
| BG2 | ar3003 | ar3016 | cut202q.bcs |
| BG2 | ar3004 | ar3006 | cut202f.bcs |
| BG2 | ar3004 | ar3008 | cut202h.bcs |
| BG2 | ar3004 | ar3009 | cut202i.bcs |
| BG2 | ar3004 | ar3012 | cut202l.bcs |
| BG2 | ar3005 | ar3003 | cut202c.bcs |
| BG2 | ar3005 | ar3007 | cut202g.bcs |
| BG2 | ar3005 | ar3010 | cut202j.bcs |
| BG2 | ar3006 | ar3004 | cut202d.bcs |
| BG2 | ar3006 | ar3008 | cut202h.bcs |
| BG2 | ar3006 | ar3009 | cut202i.bcs |
| BG2 | ar3006 | ar3013 | cut202m.bcs |
| BG2 | ar3006 | ar3015 | cut215a.bcs |
| BG2 | ar3007 | ar3005 | cut202e.bcs |
| BG2 | ar3007 | ar3014 | cut202n.bcs |
| BG2 | ar3008 | ar3003 | cut202c.bcs |
| BG2 | ar3008 | ar3004 | cut202d.bcs |
| BG2 | ar3008 | ar3006 | cut202f.bcs |
| BG2 | ar3008 | ar3012 | cut202l.bcs |
| BG2 | ar3009 | ar3003 | cut202c.bcs |
| BG2 | ar3009 | ar3004 | cut202d.bcs |
| BG2 | ar3009 | ar3005 | cut202e.bcs |
| BG2 | ar3009 | ar3006 | cut202f.bcs |
| BG2 | ar3010 | ar3003 | cut202c.bcs |
| BG2 | ar3010 | ar3005 | cut202e.bcs |
| BG2 | ar3010 | ar3013 | cut202m.bcs |
| BG2 | ar3011 | ar3000 | cut202u.bcs |
| BG2 | ar3011 | ar3003 | cut202c.bcs |
| BG2 | ar3012 | ar3004 | cut202d.bcs |
| BG2 | ar3012 | ar3008 | cut202h.bcs |
| BG2 | ar3013 | ar3006 | cut202f.bcs |
| BG2 | ar3013 | ar3010 | cut202j.bcs |
| BG2 | ar3014 | ar3007 | cut202g.bcs |
| BG2 | ar3014 | ar3015 | cut202o.bcs |
| BG2 | ar3015 | ar3014 | cut202zg.bcs |
| BG2 | ar3015 | ar3017 | cut202v.bcs, cut202z.bcs |
| BG2 | ar3016 | ar3000 | cut202r.bcs |
| BG2 | ar3016 | ar3003 | cut202c.bcs |
| BG2 | ar3017 | ar0500 | cut84a.bcs |
| BG2 | ar3017 | ar3000 | cut202y.bcs |
| BG2 | ar3017 | ar3019 | cut202zc.bcs |
| BG2 | ar3019 | ar0500 | cut84a.bcs |
| BG2 | ar3019 | ar3000 | cut202zb.bcs |
| BG2 | ar3019 | ar3017 | cut202zd.bcs |
| BG2 | ar3019 | ar3020 | cut202ze.bcs, cut211a.bcs |
| BG2 | ar3019 | ar3023 | scut01.bcs |
| BG2 | ar3020 | ar3000 | cut202zf.bcs |
| BG2 | ar3020 | ar3019 | cut246a.bcs |
| BG2 | ar3023 | ar3019 | scut14.bcs |
| ToB | ar4000 | ar4500 | cut205a.bcs |
| ToB | ar4500 | ar3000 | ppguy01.dlg |
| ToB | ar4500 | ar6400 | ppguy01.dlg |
| ToB | ar4500 | bg1100 | capcut04.bcs |
| ToB | ar5203 | ar4500 | cut217a.bcs |
| ToB | ar5500 | ar4500 | cut243a.bcs |
| ToB | ar5505 | ar4500 | cut243a.bcs |
| ToB | ar6001 | ar6008 | 01pool4.bcs |
| ToB | ar6003 | ar6011 | 03pool4.bcs |
| ToB | ar6004 | ar4500 | cut234a.bcs, cut235a.bcs |
| ToB | ar6005 | ar4500 | cut234a.bcs, cut235a.bcs |
| ToB | ar6008 | ar6001 | 08pool1.bcs |
| ToB | ar6011 | ar6003 | 11pool1.bcs |
| ToB | ar6107 | ar4500 | cut234a.bcs, cut235a.bcs |
| ToB | ar6108 | ar4500 | cut234a.bcs, cut235a.bcs |
| SoD | bd0010 | bd0021 | bdcut09.bcs |
| SoD | bd0020 | bd0021 | bdcut09.bcs |
| SoD | bd0021 | bd1000 | bdcut10.bcs |
| SoD | bd0030 | bd0021 | bdcut09.bcs |
| SoD | bd0035 | bd0104 | bdcut62.bcs |
| SoD | bd0035 | bd0112 | bdcut61.bcs |
| SoD | bd0035 | bd0120 | c#st2kd.bcs |
| SoD | bd0035 | bd6100 | c#ebg122.bcs |
| SoD | bd0035 | bg0108 | c#stcut2.bcs |
| SoD | bd0035 | bg0110 | c#st2so2.bcs |
| SoD | bd0035 | bg0153 | cutbelt.bcs |
| SoD | bd0040 | bd0021 | bdcut09.bcs |
| SoD | bd0050 | bd0021 | bdcut09.bcs |
| SoD | bd0100 | bd0021 | bdcut09.bcs |
| SoD | bd0101 | bd0021 | bdcut09.bcs |
| SoD | bd0104 | bd0021 | bdcut09.bcs |
| SoD | bd0106 | bd0021 | bdcut09.bcs |
| SoD | bd0109 | bd0021 | bdcut09.bcs |
| SoD | bd0111 | bd0021 | bdcut09.bcs |
| SoD | bd0112 | bd0035 | bdcut61t.bcs |
| SoD | bd0121 | bd0021 | bdcut09.bcs |
| SoD | bd0121 | bd0035 | bdcut61t.bcs |
| SoD | bd4300 | bd4400 | bdcut54a.bcs |
| SoD | bd4600 | bd4601 | bdcut55.bcs |
| SoD | bd4600 | bd4700 | bdcut55a.bcs, bdcut56.bcs |
| SoD | bd4601 | bd4700 | bdcut55a.bcs, bdcut56.bcs |
| SoD | bd4700 | bd4300 | bdcut59a.bcs |
| SoD | bd4700 | bd4400 | bdcut58.bcs |
| SoD | bd4700 | bd4601 | bdcut55.bcs |
| SoD | bd6000 | bd6100 | bdcut65.bcs |
| SoD | bd6100 | ar0602 | k#telbgt.bcs |
| SoD | bd6200 | bd6100 | bdcut65.bcs |
| SoD | bd7100 | bd0112 | bdcut61.bcs |
| BG1 | bg0506 | bg0500 | dtower.bcs |
| BG1 | bg0506 | bg0515 | dtower.bcs |
| BG1 | bg0507 | bg0506 | dtower.bcs |
| BG1 | bg0507 | bg0514 | dtower.bcs |
| BG1 | bg0507 | bg0515 | dtower.bcs |
| BG1 | bg0508 | bg0506 | dtower.bcs |
| BG1 | bg0508 | bg0514 | dtower.bcs |
| BG1 | bg0508 | bg0515 | dtower.bcs |
| BG1 | bg0509 | bg0506 | dtower.bcs |
| BG1 | bg0509 | bg0514 | dtower.bcs |
| BG1 | bg0509 | bg0515 | dtower.bcs |
| BG1 | bg0510 | bg0506 | dtower.bcs |
| BG1 | bg0510 | bg0514 | dtower.bcs |
| BG1 | bg0510 | bg0515 | dtower.bcs |
| BG1 | bg0513 | bg0506 | dtower.bcs |
| BG1 | bg0513 | bg0514 | dtower.bcs |
| BG1 | bg0513 | bg0515 | dtower.bcs |
| BG1 | bg0514 | bg0500 | dtower.bcs |
| BG1 | bg0514 | bg0515 | dtower.bcs |
| BG1 | bg0515 | bg0500 | dtower.bcs |
| BG1 | bg0515 | bg0506 | dtower.bcs |
| BG1 | bg0515 | bg0514 | dtower.bcs |
| BG1 | bg0516 | bg0500 | dtower.bcs |
| BG1 | bg0516 | bg0515 | dtower.bcs |
| BG1 | bg1000 | bg1008 | iceland.bcs |
| BG1 | bg1000 | bg2000 | islon.bcs |
| BG1 | bg1000 | id0000 | idshcut1.bcs |
| BG1 | bg1000 | iw0000 | iwshcut1.bcs |
| BG1 | bg1001 | bg2000 | islon.bcs |
| BG1 | bg1001 | id0000 | idshcut1.bcs |
| BG1 | bg1001 | iw0000 | iwshcut1.bcs |
| BG1 | bg1003 | bg2000 | islon.bcs |
| BG1 | bg1004 | bg2000 | islon.bcs |
| BG1 | bg1005 | bg2000 | islon.bcs |
| BG1 | bg1006 | bg2000 | islon.bcs |
| BG1 | bg1007 | bg2000 | islon.bcs |
| BG1 | bg1008 | bg1000 | iceland1.bcs |
| BG1 | bg1009 | bg1000 | iceland1.bcs |
| BG1 | bg1010 | bg1000 | iceland1.bcs |
| BG1 | bg1500 | bg1000 | isloff.bcs |
| BG1 | bg2614 | bg2631 | ch6cut02.bcs |
| BG1 | bg2615 | bg2301 | bg2700.bcs |
| BG1 | bg2626 | bg2631 | ch6cut02.bcs |
| BG1 | bg2631 | bg2613 | cuttetht.bcs |
| IWD1 | id0000 | bg1001 | idtoeet1.bcs |
| IWD1 | id0000 | id1006 | idto1006.bcs |
| IWD1 | id1000 | id2000 | idua2000.bcs |
| IWD1 | id1004 | id2000 | idua2000.bcs |
| IWD1 | id1006 | id2000 | idua2000.bcs |
| IWD1 | id1104 | id0000 | idtoeet.bcs |
| IWD1 | id1104 | id9100 | idtolw.bcs |
| IWD1 | id1104 | id9200 | idkutobc.bcs |
| IWD1 | id1104 | id9300 | idkutobi.bcs |
| IWD1 | id1105 | id0000 | idtoeet.bcs |
| IWD1 | id1105 | id9100 | idtolw.bcs |
| IWD1 | id1105 | id9200 | idkutobc.bcs |
| IWD1 | id1105 | id9300 | idkutobi.bcs |
| IWD1 | id2100 | bg1000 | isloff.bcs |
| IWD1 | id8013 | id1100 | ldpoquec.bcs |
| IWD1 | id9200 | id2109 | bctoku.bcs, bitoku.bcs |
| IWD1 | id9200 | id9300 | kutobi.bcs |
| IWD1 | id9200 | id9600 | bctoil.bcs, idlu9600.bcs |
| IWD1 | id9201 | id2109 | bctoku.bcs, bitoku.bcs |
| IWD1 | id9201 | id9300 | kutobi.bcs |
| IWD1 | id9201 | id9600 | bctoil.bcs |
| IWD1 | id9300 | id9100 | binedtvl.bcs |
| IWD1 | id9602 | id0000 | idtoeet.bcs |
| IWD1 | id9602 | id2109 | idlu2109.bcs |
| IWD1 | id9603 | id0000 | idtoeet.bcs |
| IWD1 | id9603 | id2109 | idlu2109.bcs |
| IWD1 | id9604 | id0000 | idtoeet.bcs |
| IWD1 | id9604 | id2109 | idlu2109.bcs |
| IWD2 | iw0000 | ar0406 | iwtoeet1.bcs |
| IWD2 | iw0000 | iw1000 | iwto1000.bcs |
| IWD2 | iw1100 | iw4001 | iwa4001a.bcs |
| IWD2 | iw1100 | iw6000 | iwa6000a.bcs |
| IWD2 | iw4001 | iw6000 | iwa6000a.bcs |
| IWD2 | iw5303 | iw6000 | iwa6000a.bcs |
| IWD2 | iw6000 | iw4001 | iwa4001a.bcs |
| IWD2 | iw6007 | iw4001 | iwa4001a.bcs |
| IWD2 | iw6300 | iw0000 | iwtoeet.bcs |
| IWD2 | iw6301 | iw0000 | iwtoeet.bcs |
| IWD2 | iw6305 | iw6300 | iwto6300.bcs |
| IWD2 | iw6702 | iw6305 | lua6303a.bcs |
| BG2 | oh5100 | oh5200 | ohdcut11.bcs |
| BG2 | oh5110 | oh5100 | ohdcut13.bcs |
| BG2 | oh5120 | oh5100 | ohdcut13.bcs |
| BG2 | oh5200 | oh5100 | ohdcut13.bcs |
| BG2 | oh6400 | oh6450 | ohncut13.bcs |
| BG2 | oh6460 | oh6400 | ohncut32.bcs, ohncut33.bcs |
| BP | oh8100 | oh8200 | ohbaren2.bcs, ohbcut23.bcs |
| BP | oh8100 | oh8300 | ohbaren3.bcs |
| BP | oh8100 | oh8400 | ohbaren4.bcs |
| BP | oh8200 | oh8100 | ohbcut30.bcs |
| BP | oh8300 | oh8100 | ohbcut30.bcs |
| BP | oh8400 | oh8100 | ohbcut30.bcs |
| BP | oh9310 | oh9360 | oh9310.bcs |
| BP | oh9360 | oh9310 | bphub.bcs |

## Levam a equipe, mas não são de um lugar so (71): olhar um a um

| Quem | Para |
|---|---|
| 01pool3.bcs | ar6003 |
| 09pool1.bcs | ar6004 |
| aeriej.dlg | ar4500 |
| anomenj.dlg | ar4500 |
| banome25.dlg | ar4500 |
| bdcut20.bcs | bd7100 |
| bdcut38a.bcs | bd3000 |
| bdcut54b.bcs | bd4300 |
| bdcut60.bcs | bd4100 |
| bdddd1a.bcs | bd0072 |
| bdddd1aa.bcs | bd0072 |
| bdddd2a.bcs | bd0072 |
| bdddd2b.bcs | bd0103 |
| bdddd3a.bcs | bd0072 |
| bdddd4a.bcs | bd0072 |
| bddebug.bcs | bd0101, bd3000, bd4300, bd7300 |
| bg2600.bcs | bg2600 |
| ch4end.bcs | bg1800 |
| cut14b.bcs | ar0403 |
| cut202p.bcs | ar3001 |
| cut202w.bcs | ar3016 |
| cut202zh.bcs | ar3020 |
| cut223a.bcs | ar5006 |
| cut238c.bcs | ar6101 |
| cut250a.bcs | ar4500 |
| cut28a.bcs | ar0011 |
| cut32a.bcs | ar1306 |
| cut32n.bcs | ar1304 |
| cut35j.bcs | ar1901 |
| cut40c.bcs | ar2002 |
| cut41c.bcs | ar1600 |
| cut41d.bcs | ar1600 |
| cut49a.bcs | ar0013 |
| cut67a.bcs | ar0084 |
| cut68a.bcs | ar0085 |
| cut69a.bcs | ar0084 |
| cut70a.bcs | ar0086 |
| cutckeep.bcs | bg2626 |
| cutd1.bcs | ar0714 |
| cutliia.bcs | bg0153 |
| cutmove1.bcs | bg2700 |
| cutmove2.bcs | bg2631 |
| cutmove3.bcs | bg2613 |
| cutobe.bcs | bg2600 |
| deathm.bcs | ar0087 |
| dornj.dlg | ar4500 |
| hexxatj.dlg | ar4500 |
| idua9101.bcs | id9101 |
| jaheiraj.dlg | ar4500 |
| k#cutbp1.bcs | oh9310 |
| k#cutbp2.bcs | oh8000 |
| keldorj.dlg | ar4500 |
| mazzyj.dlg | ar4500 |
| minscj.dlg | ar0406 |
| movie02a.bcs | ar0070 |
| ohbcutex.bcs | oh8100 |
| ohbcutx2.bcs | oh8100 |
| ohbplot.bcs | oh8100 |
| ohbpost.bcs | oh8200, oh8300, oh8400 |
| ohhcut08.bcs | ar0406 |
| ohhcut09.bcs | oh7100 |
| ohhcut10.bcs | oh7200 |
| ohhcut11.bcs | ar0800 |
| ohhcut25.bcs | oh7300 |
| ohhfin1.bcs | oh7310 |
| rasaad.bcs | oh4101 |
| rasaadj.dlg | ar4500 |
| scarcut.bcs | bg0608 |
| tbbelt.dlg | tu0016, tu0017 |
| tele0601.bcs | ar0601 |
| wwrlgv.bcs | ar1100 |

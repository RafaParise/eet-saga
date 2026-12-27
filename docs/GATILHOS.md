# Gatilhos de historia da saga (P169)

Gerado por `ferramentas/provar_gatilhos_area.py COPIA DESTINO --md docs/GATILHOS.md`. Nao editar a mao.

924 blocos de roteiro que movem a historia (cena, capitulo, tela de texto, fim de campanha). Em jogo: 713 fora do disparo por variavel, 211 disparou.

"Disparou" = o jogo aberto, as variaveis da condicao postas, e o proprio bloco marcou que rodou. Nao prova que a cena inteira termina bem.

## Defeitos conhecidos por relato publico

| Relato | Jogo | Situacao | Prova |
|---|---|---|---|
| IWD1_EET issue 35, 1: o Purvis nao aparece fora da casa do Baldemar | IWD1 | certo em jogo | provar_gatilhos_iwd.py, caso purvis |
| IWD1_EET issue 35, 2: o bando do Vaarglan some antes da luta | IWD1 | certo em jogo (26/12): recusada a ajuda, os seis ficam no mapa | provar_gatilhos_iwd.py, caso vaarglan |
| IWD1_EET issue 35, 3: Malavon morto e a saida continua trancada | IWD1 | certo em jogo | provar_gatilhos_iwd.py, caso malavon |
| IWD1_EET issue 35, 4: a porta do templo de Tempus nao abre no fim | IWD1 | certo em jogo (25/12) | provar_gatilhos_iwd.py, caso templo |
| IWD1_EET issue 29: troll do IWD que nao morre ou morre sem fogo | IWD1 | CONSERTADO no componente 1310: 6 de 10 ficavam de pe com 1 ou 2 de vida (antes), 0 depois (25/12) | provar_gatilhos_iwd.py, caso trolls |
| Gibberlings3, topico 29560: capitulo 4 do BG2 nao comeca | BG2 | consertado na versao: lido no baldur.bcs | leitura, sem partida |
| Gibberlings3, topico 27796: fim do Trono de Bhaal preso com o Ascension | ToB | nao se aplica: o ar6200 desta versao nao usa FiveDead | leitura, sem partida |
| Gibberlings3, topicos 29207 e 29449: Sarevok morto e o Dragonspear nao comeca | BG1 para SoD | CONSERTADO no componente 1330: a cena c#st2so2 prendia a tela (SetInterrupt antes do CutSceneId); com a ordem trocada chega ao Dragonspear nos 3 casos (25/12) | provar_gatilhos_iwd.py, casos sarevok, sarevok-imoen, sarevok-morta |
| Gibberlings3, topico 28879: a Skie so acorda se o sexo dela for 1 ou 2 | SoD | nao acontece aqui: o sexo testado (blocos 51 e 52 do bd0103) e o do PROTAGONISTA, e a criacao so da 1 ou 2 | leitura, sem partida |
| IWD2EE, forum (Charriu, 08/2024): entrando pelo telhado, a cena de Sherincal e Guthma leva a equipe para a porta da frente | IWD2 | existe aqui e e do Icewind Dale 2 original: 31cguth1 sempre poe os seis em [504.1170]. Nao trava: a equipe fica do lado de fora, a cena acaba e o jogo segue | leitura, sem partida |
| IWD2EE 3.4.2: M'darfein atacado antes da hora estraga a cena | IWD2 | nao achado aqui: ele nasce neutro (128) no iw6200 e so vira inimigo se for atacado (00t03et); atacar antes troca a conversa pela luta, como no original | leitura, sem partida |
| IWD2EE 3.4.2: pular a cena da ponte de Shaengarne leva a equipe a outro ponto do mapa | IWD2 | nao se aplica: o defeito e do botao de pular cena daquele mod (IEex), que nao esta aqui | notas da versao 3.4.2 |
| DUET-CHEFES-3 (I3; Beamdog, 4 topicos, 2013 a 2025): Irenicus no Inferno fica quase morto e o fim do BG2 nao vem | BG2 | DEFEITO confirmado em jogo (26/12): 6 de vida por segundo (hslaywpn), minimo 1 (jonhp1) e um bloco so, hellslay#0 com HPLT 2; com um golpe por combate o fim saiu em 16 de 31, e em 32 de 32 com HPLT 8 (1550, irenicus_fim.tph); com 25 de vida nao sai (0 de 6 nos dois) | provar_irenicus.py |
| DUET-CHEFES-1 (S1): Sarevok morto e a cena final nao vem | BG1 para SoD | e o caso do componente 1330, ja provado | provar_gatilhos_iwd.py, casos sarevok |
| DUET-CHEFES-1 (M2): Mulahey morto de uma vez vira os capitulos 3 e 4 | BG1 | o capitulo so vira no bg5404#1, com o capitulo em 2 e (cartas ou Mulahey morto): um golpe basta e o bloco nao roda duas vezes | leitura, sem partida |
| DUET-CHEFES-3 (B1): Bodhi nao vira nevoa e a estaca nao aparece | BG2 | no roteiro atual a morte dela solta o 3809 (c6bodhi#5) e o ar0809#6 so espera Dead(C6Bodhi); o c6bmist existe; falta matar em jogo com um golpe | leitura, sem partida |
| DUET-CHEFES-4 (A2): DW#BALC2 e o sonho 3 do Trono de Bhaal | ToB | nao se aplica: DW#BALC2 nao existe nesta versao; ar6005#3 e ar6108#4 cobrem as duas ordens (Abazigal ou Sendai por ultimo) | leitura, sem partida |
| DUET-CHEFES-4 (Y1): Yaga-Shura invulneravel se a conversa do coracao passa depressa | ToB | a protecao (invulner) sai no yaga01#0 assim que YagaShuraHeart passa de 0, e quem liga e a conversa da Nyalee (hgnya01); relato da v1.2, falta provar em jogo | leitura, sem partida |
| Regra tirada do caso do Irenicus: chefe com vida minima cujo gatilho de vida baixa nao vale, ou vale por menos de 1 segundo | todos | 27/12: 632 criaturas com vida minima lidas; 11 acusadas, nenhuma e defeito, por leitura dos blocos (Lassal e Sarevok tambem contam por morte; golem de gelo e mestre dos escravos sao cena; Bodhi do sonho e pocao de combate; os doentes so se curam). O programa acusa o Irenicus na versao sem o 1550 e absolve com ele. 324 nao tem roteiro que leia a vida: trolls, estatuas e figuras de cena, nao lidas uma a uma | chefes_presos.py JOGO (leitura, sem partida) |
| DUET-CHEFES-1 (D1; Beamdog 21105, 2013): Davaeorn vivo e a mina inundada: o capitulo 5 nao comeca | BG1 | DEFEITO confirmado em partida (27/12): capitulo preso no 4. Conserto: componente 1920, que vira o capitulo tambem pela mina inundada | provar_mina.py |
| DUET-CHEFES-1 (C1 e C2): a coroacao em Baldur's Gate trava, com os duques mudos ou mortos | BG1 | depois do Sarevok morto o bg0108 desta versao (Endless BG1) recria ou reposiciona o Belt, a Liia e o Eltan; nao depende de quem sobrou vivo | leitura, sem partida |
| DUET-CHEFES-5 (H1; Beamdog 573512, 2014): Icasaracht quase morta nao chama a cena | IWD1 | vida minima 1, gatilho em 1 (ildragon#0) e, se ela morrer de outro jeito, o id9604 chama a outra cena (ILDRGDED). Ela nao se regenera | leitura, sem partida |
| DUET-CHEFES-5 (Y1; Beamdog 941901, beta de 2018): a menina some e a Yxunomei nao aparece | IWD1 | d5yxung cria a Yxunomei no mesmo bloco em que a menina some, e YXUN_CAST_SPECIAL so sobe ali | leitura, sem partida |
| DUET-CHEFES-5 (P1 e P2): Poquelin fica quase morto, ou a cena trava com o heroi sozinho | IWD1 | a cena sai com menos da METADE da vida (ldpoque1#0), uma vez; ela nao usa a equipe alem de quem existe | leitura, sem partida |
| Regra tirada do Poquelin: chefe com vida minima cuja cena so sai quando a vida dele baixa (no roteiro dele, ou no da area, pelo nome), morto de uma vez por magia (morte, pedra, desintegrar, aprisionar) | todos | 27/12, em partida: Poquelin desintegrado ou em pedra prendia o jogo e o Isair aprisionado sumia sem a cena; o componente 1930 conserta os dois (saida 1 sem, 0 com). O Irenicus do Inferno nao tem o defeito: desintegrado, o fim do BG2 veio. Isair e Madae aguentaram oito Desintegrar. A ponte de cordas (61bridge) segue de pe e o cdmark e a aparicao do Marketh | chefes_morte_subita.py; provar_morte_subita.py |
| DUET-CHEFES-6 (F1): a luta final de Isair e Madae nao termina | IWD2 | a area (iw6305) le a vida dos dois pelo nome, em 50, 33 e 25 por cento, com vida minima 1: na luta comum basta UM dos dois baixar. Se um deles morrer de uma vez a cena pode faltar: so por leitura, sem prova | chefes_morte_subita.py; provar_morte_subita.py |
| DUET-CHEFES-6 (R1; GOG, 2021): a porta da Rainha Remorhaz nao responde | IWD2 | a parede de gelo cai pela morte da Rainha (iw4100, SPRITE_IS_DEADRemorhaz_Queen); a porta antes dela nao foi conferida | leitura parcial, sem partida |

## BG1 (27)

| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |
|---|---|---|---|---|
| bdsodtrn#0 | nada | movetocampaign c#stsd | - | passo de cena; quem a comeca: bg0125#8, c#st2so2#6, c#st2sod#0 |
| bg0125#8 | false | startcutscene bdsodtrn | - | depende de false |
| bg0507#2 | morte de airaspec; morte de kaldran; morte de phoenix; morte de jellspa; global(bd_ar0506_event,GLOBAL,0); combatcounter | startcutscene dtower | - | depende de combatcounter |
| bg0514#2 | global(Durtomb,GLOBAL,1); global(DurTombTele,GLOBAL,0) | startcutscene dtower | disparou |  |
| bg0514#3 | global(Viking,GLOBAL,1); global(VikingTele,GLOBAL,0) | startcutscene dtower | disparou |  |
| bg0514#4 | global(DurStatue,GLOBAL,1); global(DurStatueTele,GLOBAL,0) | startcutscene dtower | disparou |  |
| bg1000#2 | global(EnteredTheBeard,GLOBAL,0); oncreation | textscreen dwguiulb | - | depende de oncreation |
| bg1008#3 | global(iceisle,GLOBAL,0); partyhasitem | startcutscene iceland1 | - | depende de partyhasitem |
| bg1800#0 | globalgt(FLOODED,GLOBAL,0); global(Chapter,GLOBAL,4) | incrementchapter chptxt5 | disparou |  |
| bg1803#3 | morte de davaeorn; global(Chapter,GLOBAL,4); false | incrementchapter chptxt5 | - | depende de false |
| bg2600#17 | global(Chapter,GLOBAL,-1); istouchgui | incrementchapter chptxt0 | - | depende de istouchgui |
| bg2600#18 | global(Chapter,GLOBAL,-1); !istouchgui | incrementchapter chptxt0 | - | depende de !istouchgui |
| bg2626#4 | global(Teth,GLOBAL,2) | incrementchapter chptxt7 | disparou |  |
| bg4800#3 | global(Chapter,GLOBAL,1); !inpartyallowdead; inpartyallowdead; or | incrementchapter chptxt2 | - | depende de !inpartyallowdead, inpartyallowdead, or |
| bg4800#4 | global(Chapter,GLOBAL,1); !inpartyallowdead; inpartyallowdead; or | incrementchapter chptxt2 | - | depende de !inpartyallowdead, inpartyallowdead, or |
| bg4800#5 | global(Chapter,GLOBAL,1); inpartyallowdead; or | incrementchapter chptxt2 | - | depende de inpartyallowdead, or |
| bg4800#6 | global(Chapter,GLOBAL,1); !inpartyallowdead | incrementchapter chptxt2 | - | depende de !inpartyallowdead |
| bg4900#3 | global(Chapter,GLOBAL,1); !inpartyallowdead; inpartyallowdead; or | incrementchapter chptxt2 | - | depende de !inpartyallowdead, inpartyallowdead, or |
| bg4900#4 | global(Chapter,GLOBAL,1); !inpartyallowdead; inpartyallowdead; or | incrementchapter chptxt2 | - | depende de !inpartyallowdead, inpartyallowdead, or |
| bg4900#5 | global(Chapter,GLOBAL,1); inpartyallowdead; or | incrementchapter chptxt2 | - | depende de inpartyallowdead, or |
| bg4900#6 | global(Chapter,GLOBAL,1); !inpartyallowdead | incrementchapter chptxt2 | - | depende de !inpartyallowdead |
| bg5400#2 | global(Chapter,GLOBAL,1); !inpartyallowdead; inpartyallowdead; or | incrementchapter chptxt2 | - | depende de !inpartyallowdead, inpartyallowdead, or |
| bg5400#3 | global(Chapter,GLOBAL,1); !inpartyallowdead; inpartyallowdead; or | incrementchapter chptxt2 | - | depende de !inpartyallowdead, inpartyallowdead, or |
| bg5400#4 | global(Chapter,GLOBAL,1); inpartyallowdead; or | incrementchapter chptxt2 | - | depende de inpartyallowdead, or |
| bg5400#5 | global(Chapter,GLOBAL,1); !inpartyallowdead | incrementchapter chptxt2 | - | depende de !inpartyallowdead |
| bg5404#2 | morte de mulahey; global(CHAPTER,GLOBAL,2); global(CDLetterCheckscrl2v,GLOBAL,1); or | incrementchapter chptxt3 | - | depende de or |
| bg5405#3 | global(CHAPTER,GLOBAL,2); global(CDLetterCheckscrl2v,GLOBAL,1); !actuallyincombat | incrementchapter chptxt3 | - | depende de !actuallyincombat |

## BG2 (111)

| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |
|---|---|---|---|---|
| ar0015#3 | global(Deactivation0015,AR0015,0) | chapter 13; startcutscene cuttutor | disparou |  |
| ar0043#10 | morte de ohdhamms; global(OHD_PLOT,GLOBAL,5); globalgt(OHD_AMBUSH,MYAREA,11); global(cd_one_azo,MYAREA,0); !actuallyincombat | startcutscene ohdcut05 | - | depende de !actuallyincombat |
| ar0043#11 | global(OHD_PLOT,GLOBAL,6); global(OHD_gothspawn,GLOBAL,0); !actuallyincombat | startcutscene ohdcut06 | - | depende de !actuallyincombat |
| ar0311#3 | global(ShadowWork,GLOBAL,1); globallt(Movie01,AR0311,2) | textscreen scene02; startcutscene movie01a | disparou |  |
| ar0311#5 | globalgt(Linvail,GLOBAL,0); global(Movie02,GLOBAL,0); global(Movie01,AR0311,4) | textscreen scene03; startcutscene movie02a | disparou |  |
| ar0411#17 | mgteos01 vivo; global(AllGoingToDie,GLOBAL,2); global(Graduation,AR0411,0); globaltimerexpired(pear,TeolAp,0) | startcutscene cut33b | - | a variavel pear mora em TeolAp, fora do alcance do console |
| ar0411#21 | mgteos01 vivo; global(ApprentiOver,GLOBAL,1); global(Graduation,AR0411,0); globaltimerexpired(pear,TeolAp,0) | startcutscene cut33b | - | a variavel pear mora em TeolAp, fora do alcance do console |
| ar0415#2 | morte de plass01; morte de plass02; morte de plass03; morte de plass04; plgirl01 vivo; global(PaladinGirlDead,GLOBAL,0); global(PaladinGirlSpawn,GLOBAL,2); !are | startcutscene cut26b | - | depende de !areacheck |
| ar0415#6 | morte de plass01; morte de plass02; morte de plass03; morte de plass04; plgirl01 vivo; global(PaladinGirlDead,GLOBAL,0); global(PaladinGirlSpawn,GLOBAL,2); !are | startcutscene cut26b | - | depende de !areacheck |
| ar0505#4 | !globaltimerexpired(SaerkTimer,Anomen,0); global(AnomenSaerk,GLOBAL,1) | startcutscene cut38a | - | a variavel SaerkTimer mora em Anomen, fora do alcance do console |
| ar0505#5 | !globaltimerexpired(SaerkTimer,Anomen,0); global(AnomenSaerk,GLOBAL,2); global(ASCutDone,GLOBAL,0) | startcutscene cut38a | - | a variavel SaerkTimer mora em Anomen, fora do alcance do console |
| ar0510#8 | global(RaelisOpenPortal,GLOBAL,1); global(PortalCreatures,AR0510,3); globaltimerexpired(Spawn,Portal,0); !global(FightingTheTroupe,GLOBAL,1) | startcutscene cut17b | - | a variavel Spawn mora em Portal, fora do alcance do console |
| ar0510#9 | global(EvilRaelis,GLOBAL,2); global(EnteredThePortal,AR0510,1) | startcutscene cut17f | disparou |  |
| ar0510#10 | globallt(EvilRaelis,GLOBAL,2); global(EnteredThePortal,AR0510,1) | startcutscene cut17c | disparou |  |
| ar0600#3 | morte de kalahillusion; global(teleka,GLOBAL,0) | startcutscene cut86a | disparou |  |
| ar0602#59 | global(TakeImportItems,AR0602,0) | startcutscene bdsodimp; chapter 13; startcutscene newgame | disparou |  |
| ar0604#2 | morte de kalahillusion; global(teleka,GLOBAL,0) | startcutscene cut86a | disparou |  |
| ar0605#2 | morte de kalahillusion; global(teleka,GLOBAL,0) | startcutscene cut86a | disparou |  |
| ar0606#3 | morte de kalahillusion; global(teleka,GLOBAL,0) | startcutscene cut86a | disparou |  |
| ar0700#8 | global(AmaWaukeen,GLOBAL,1) | startcutscene cut24a | disparou |  |
| ar0800#6 | globalgt(BodhiJob,GLOBAL,0); global(Movie02,GLOBAL,0) | textscreen scene04; startcutscene movie02a | disparou |  |
| ar0901#7 | globaltimerexpired(01Return,Clglin,0); global(Clglin01Spawn,GLOBAL,0); global(JoinHelm,GLOBAL,1) | startcutscene cut80f | - | a variavel 01Return mora em Clglin, fora do alcance do console |
| ar0901#8 | globaltimerexpired(01Return,Cltiva,0); global(Cltiva01Spawn,GLOBAL,0); global(JoinHelm,GLOBAL,1) | startcutscene cut80e | - | a variavel 01Return mora em Cltiva, fora do alcance do console |
| ar0902#6 | globaltimerexpired(01Return,Clglin,0); global(Clglin01Spawn,GLOBAL,0); global(JoinLathander,GLOBAL,1) | startcutscene cut81f | - | a variavel 01Return mora em Clglin, fora do alcance do console |
| ar0902#7 | globaltimerexpired(01Return,Cltiva,0); global(Cltiva01Spawn,GLOBAL,0); global(JoinLathander,GLOBAL,1) | startcutscene cut81e | - | a variavel 01Return mora em Cltiva, fora do alcance do console |
| ar0903#5 | anomen vivo; hprelate vivo; global(AnomenGoesTrial,GLOBAL,1); !globalgt(AnomenTrialOnOwn,GLOBAL,0); global(AnomenIsKnight,GLOBAL,0); global(AnomenIsNotKnight,GL | startcutscene cut11a | - | depende de !statecheck, inpartyallowdead |
| ar0904#8 | clglin01 vivo; globaltimerexpired(01Return,Clglin,0); global(Clglin01Spawn,GLOBAL,0); global(JoinTalos,GLOBAL,1) | startcutscene cut82f | - | a variavel 01Return mora em Clglin, fora do alcance do console |
| ar0904#9 | cltiva01 vivo; globaltimerexpired(01Return,Cltiva,0); global(Cltiva01Spawn,GLOBAL,0); global(JoinTalos,GLOBAL,1) | startcutscene cut82e | - | a variavel 01Return mora em Cltiva, fora do alcance do console |
| ar0904#10 | clardi01 vivo; global(Clardi01Spawn,GLOBAL,1); global(JoinTalos,GLOBAL,1) | startcutscene cut82g | disparou |  |
| ar1001#4 | !globaltimerexpired(CorTimer,Anomen,0); global(AnomenCor,GLOBAL,1) | startcutscene cut36a | - | a variavel CorTimer mora em Anomen, fora do alcance do console |
| ar1204#3 | morte de firban02; morte de firban03; morte de firban04; morte de firban05; global(DidThis2,AR1204,0) | startcutscene cut21e | disparou |  |
| ar1304#5 | globaltimerexpired(Time,KPPlot,0); global(KeepPlot,GLOBAL,11); global(RoenalControl,GLOBAL,0) | startcutscene cut32l | - | a variavel Time mora em KPPlot, fora do alcance do console |
| ar1304#6 | morte de kproen01; kpdomo01 vivo; global(KeepPlot,GLOBAL,11); global(RoenalControl,GLOBAL,0) | startcutscene cut32m | disparou |  |
| ar1400#4 | global(ShadowLordDead,GLOBAL,1); global(MazzyComment,AR1400,0); inparty | startcutscene cut30b | - | depende de inparty |
| ar1404#4 | morte de shadel; morte de shalt01; morte de rngsha02; global(ShadowLordDead,GLOBAL,0); combatcounter | startcutscene cut30a | - | depende de combatcounter |
| ar1515#8 | global(freethem,AR1515,0); global(AsylumPlot,GLOBAL,53) | startcutscene cut41m | disparou |  |
| ar1515#9 | morte de ppworker; global(playerTalk,AR1515,1); global(speakWhenLonkDead,GLOBAL,1) | startcutscene cut41m | disparou |  |
| ar1516#5 | globalgt(ppDeadThief,AR1516,5); global(startcut,AR1516,0) | startcutscene cut41h | disparou |  |
| ar1600#1 | global(UVBHCON,GLOBAL,1) | startcutscene uvbhcon | disparou |  |
| ar1607#4 | global(AsylumPlot,GLOBAL,200) | startcutscene cut41zg | disparou |  |
| ar1607#5 | globaltimerexpired(mer1,GithTi,0); global(lastcut,AR1607,0) | startcutscene cut41r | - | a variavel mer1 mora em GithTi, fora do alcance do console |
| ar1613#3 | global(SleepingPotionPlot,GLOBAL,5) | startcutscene cut46d | disparou |  |
| ar2002#2 | global(Pala,GLOBAL,1); global(PalaSleeping,AR2002,0) | startcutscene cut40d | disparou |  |
| ar2207#2 | morte de jarlich; global(PortalToJarlaxle,AR2207,0); partyhasitem | startcutscene cut52c | - | depende de partyhasitem |
| ar2208#3 | morte de jarlaxle; morte de breg01; global(TOBJARLAXLE,GLOBAL,0) | startcutscene cut52b | disparou |  |
| ar2300#12 | sahpr1 vivo; global(LeavingSahuagin,AR2300,1) | startcutscene cut41zd | disparou |  |
| ar2300#13 | morte de sahpr1; global(LeavingSahuagin,AR2300,1) | startcutscene cut41ze | disparou |  |
| ar2400#11 | morte de udumb02; global(udMind,GLOBAL,1) | startcutscene cut44f | disparou |  |
| ar2400#13 | globaltimerexpired(Timer,udMind,0); global(udGithLeaderSpoke,AR2400,1); global(udGithDead,AR2400,0) | startcutscene cut44l | - | a variavel Timer mora em udMind, fora do alcance do console |
| ar2400#14 | globaltimerexpired(OgreDoor,udWait,0); global(HaveOgreOpenDoor,AR2400,0); global(udGithDead,AR2400,0); !global(udMind,GLOBAL,30) | startcutscene cut44i | - | a variavel OgreDoor mora em udWait, fora do alcance do console |
| ar2400#16 | morte de udsimyaz; morte de udgith02; morte de udgith03; morte de udgith04; global(udGithDead,AR2400,0); globalgt(udGithLeaderSpoke,AR2400,2); globallt(udMind,G | startcutscene cut44f | disparou |  |
| ar2400#19 | globaltimerexpired(Timer,udMind,0); global(udMind,GLOBAL,30); global(inPit,AR2400,0); global(udGithDead,AR2400,1) | startcutscene cut44n | - | a variavel Timer mora em udMind, fora do alcance do console |
| ar2400#20 | morte de udumb02; global(FreeOfArena,AR2400,0); !global(udMind,GLOBAL,18) | startcutscene cut44f | disparou |  |
| ar2500#8 | global(RevealMap,ar2500,0); oncreation | incrementchapter; textscreen scrtxt06 | - | depende de oncreation |
| ar2600#2 | global(ElvenCityTree,GLOBAL,1); global(DoorOpen,AR2600,0) | startcutscene cut50b | disparou |  |
| ar2700#2 | global(EnteredAR2700,AR2700,0) | startcutscene cut71a | disparou |  |
| ar2700#3 | morte de drslayer; global(DefeatedSlayer,AR2700,0) | startcutscene cut72c | disparou |  |
| ar2800#2 | global(TurnOffTrigger,AR2800,0); oncreation | incrementchapter; textscreen scrtxt08 | - | depende de oncreation |
| ar2803#2 | global(ElvenSpirits,GLOBAL,1) | startcutscene movie05a | disparou |  |
| ar2804#2 | global(StopWaterfall,GLOBAL,2) | startcutscene cut55a | disparou |  |
| ar2806#11 | global(ParasitesDead,AR2806,3); global(PartyMove,AR2806,0) | startcutscene cut57a | disparou |  |
| ar2806#12 | global(KillPartySlowly,AR2806,1) | startcutscene cut57c | disparou |  |
| ar2808#2 | global(MoonBladeFight,GLOBAL,0) | startcutscene cut56a | disparou |  |
| ar2900#15 | global(DefeatedJon,GLOBAL,1) | startcutscene cut60a | disparou |  |
| ar2900#22 | global(TearDoor,GLOBAL,5) | startcutscene cut85a | disparou |  |
| ar2906#1 | global(DefeatedJon,GLOBAL,1) | startcutscene cut60a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ar3000#4 | global(EnteredArea,AR3000,0) | textscreen scrodre | disparou |  |
| ar3000#7 | global(KnightsInKeep,GLOBAL,1); global(MoveOdrenKnights,AR3000,0) | startcutscene cut208a | disparou |  |
| ar3017#6 | global(BellJar,GLOBAL,1); global(GorCarFreed,AR3017,0) | startcutscene cut210a | disparou |  |
| ar3023#11 | global(MoveCut,AR3023,1) | startcutscene scuttoa1 | disparou |  |
| ar3023#12 | global(MoveCut,AR3023,2); global(EnterRoomB,AR3023,0) | startcutscene scuttob1 | disparou |  |
| ar3023#13 | global(MoveCut,AR3023,2); global(EnterRoomB,AR3023,1) | startcutscene scuttob2 | disparou |  |
| ar3023#14 | global(MoveCut,AR3023,3) | startcutscene scuttoc1 | disparou |  |
| ar3023#15 | global(MoveCut,AR3023,4) | startcutscene scuttod1 | disparou |  |
| ar3023#16 | global(MoveCut,AR3023,5) | startcutscene scuttoe1 | disparou |  |
| ar3023#17 | global(MoveCut,AR3023,6); global(EnterRoomF,AR3023,0) | startcutscene scuttof1 | disparou |  |
| ar3023#18 | global(MoveCut,AR3023,6); global(EnterRoomF,AR3023,1) | startcutscene scuttof2 | disparou |  |
| ar3023#19 | global(MoveCut,AR3023,7); global(EnterRoomG,AR3023,0); global(Bracers,GLOBAL,0) | startcutscene scuttog1 | disparou |  |
| ar3023#20 | global(MoveCut,AR3023,7); global(EnterRoomG,AR3023,0); global(Bracers,GLOBAL,1) | startcutscene scuttog3 | disparou |  |
| ar3023#21 | global(MoveCut,AR3023,7); global(EnterRoomG,AR3023,1) | startcutscene scuttog2 | disparou |  |
| ar3023#22 | global(MoveCut,AR3023,8) | startcutscene scuttoh1 | disparou |  |
| ar3023#23 | global(MoveCut,AR3023,9) | startcutscene scuttoi1 | disparou |  |
| ar3023#24 | global(MoveCut,AR3023,10); global(EnterRoomJ,AR3023,0) | startcutscene scuttoj1 | disparou |  |
| ar3023#25 | global(MoveCut,AR3023,10); global(EnterRoomJ,AR3023,1) | startcutscene scuttoj2 | disparou |  |
| ar3023#26 | global(MoveCut,AR3023,11) | startcutscene scuttok1 | disparou |  |
| ar3023#27 | global(MoveCut,AR3023,12); global(Helm,GLOBAL,0) | startcutscene scuttol1 | disparou |  |
| ar3023#28 | global(MoveCut,AR3023,12); global(Helm,GLOBAL,1); global(Bracers,GLOBAL,0) | startcutscene scuttol2 | disparou |  |
| ar3023#29 | global(MoveCut,AR3023,12); global(Helm,GLOBAL,1); global(Bracers,GLOBAL,1) | startcutscene scuttol2 | disparou |  |
| cut41r#0 | nada | textscreen scrtxt03 | - | passo de cena; quem a comeca: ar1607#5 |
| cut60a#1 | nada | startcutscene cut59a | - | passo de cena; quem a comeca: ar2900#15, ar2906#1 (disparou em jogo) |
| cut85a#0 | nada | startcutscene cut85b | - | passo de cena; quem a comeca: ar2900#22 (disparou em jogo) |
| movie01a#0 | nada | startcutscene movie01b | - | passo de cena; quem a comeca: ar0311#3, movie01#0 (disparou em jogo) |
| movie01b#4 | nada | startcutscene movie01c | - | passo de cena; quem a comeca: movie01a#0 |
| movie02a#0 | nada | startcutscene movie02b | - | passo de cena; quem a comeca: ar0311#5, ar0800#6 (disparou em jogo) |
| movie02b#0 | nada | startcutscene movie02c | - | passo de cena; quem a comeca: movie02a#0 |
| movie02c#1 | nada | incrementchapter | - | passo de cena; quem a comeca: movie02b#0 |
| movie05a#0 | nada | startcutscene movie05b | - | passo de cena; quem a comeca: ar2803#2 (disparou em jogo) |
| movie05b#0 | nada | startcutscene movie05c | - | passo de cena; quem a comeca: movie05a#0 |
| movie05c#1 | nada | startcutscene movie05d | - | passo de cena; quem a comeca: movie05b#0 |
| oh4101ex#0 | clicked; or; range; walkedtotrigger | startcutscene ohrcut4x | - | depende do jogador: pisar, clicar ou abrir |
| oh4200#15 | global(ohr_meems_tunnel_boom,global,4) | startcutscene ohrcut25 | disparou |  |
| oh4220#9 | global(OHR_FINALE,GLOBAL,12) | startcutscene ohrfin00 | disparou |  |
| oh4230#2 | global(OHR_FINALE,GLOBAL,16); global(OHR_CUT,OH4230,0) | startcutscene ohrcut40 | disparou |  |
| oh4230#26 | global(OHR_FINALE,GLOBAL,23) | startcutscene ohrfin01 | disparou |  |
| oh5100#5 | global(OHDJUMP,GLOBAL,1) | startcutscene ohdcut11 | disparou |  |
| oh5200#4 | global(OHDJUMP,GLOBAL,1) | startcutscene ohdcut13 | disparou |  |
| oh5500#18 | global(OHD_dornkillstree,OH5500,1) | startcutscene ohdptree | disparou |  |
| oh6010#2 | global(OHN_NEERA_RENC,GLOBAL,1) | startcutscene ohncut02 | disparou |  |
| oh6400#11 | global(OHN_TOB_PLOT,GLOBAL,5); global(ohn_vicross_plot,oh6400,3); !ifvalidforpartydialog | startcutscene ohncut13 | - | depende de !ifvalidforpartydialog |
| oh7300#6 | globaltimerexpired(aveoh7300,OHH_le,0); global(OHH_leaving,OH7300,1) | startcutscene ohhretrn | - | a variavel aveoh7300 mora em OHH_le, fora do alcance do console |
| ohrcut4x#0 | nada | startcutscene ohrcut4y | - | passo de cena; quem a comeca: oh4101ex#0 |

## BP (17)

| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |
|---|---|---|---|---|
| bphub#1 | global(SPAWN_ACTORS,GLOBAL,0) | startcutscene cutbp01 | disparou |  |
| bphub#22 | global(START_BATTLE,GLOBAL,1) | startcutscene cutbp02 | disparou |  |
| oh8000#3 | global(OHB_START_TAVERN,MYAREA,0) | startcutscene ohbcut00 | disparou |  |
| oh8000#29 | morte de ohbnajim; morte de ohbbanno; morte de ohbdorma; morte de ohbjoker; morte de ohbpol; morte de ohbthass; global(ohb_bp2_capture,global,6); or; statecheck | startcutscene ohbcut03 | - | depende de or, statecheck |
| oh8000#30 | global(ohb_bp2_capture,global,6) | startcutscene ohbcut03 | disparou |  |
| oh9310#11 | global(BPINTRO,GLOBAL,1) | startcutscene cutbp00 | disparou |  |
| ohbare1#1 | global(OHB_ENDGAME,GLOBAL,1) | startcutscene ohbcut30 | disparou |  |
| ohbare1#21 | global(ohb_bann,global,2); global(ohb_ban1,locals,1); nexttriggerobject | startcutscene ohbcut25 | - | depende de nexttriggerobject |
| ohbare1#22 | global(ohb_bann,global,2); global(ohb_ban1,locals,1); nexttriggerobject | startcutscene ohbcut25 | - | depende de nexttriggerobject |
| ohbare1#23 | global(ohb_bann,global,2); global(ohb_ban1,locals,1); nexttriggerobject | startcutscene ohbcut25 | - | depende de nexttriggerobject |
| ohbare1#24 | global(ohb_bann,global,2); global(ohb_ban1,locals,1); nexttriggerobject | startcutscene ohbcut25 | - | depende de nexttriggerobject |
| ohbare1#25 | global(ohb_bann,global,2); global(ohb_ban1,locals,1); nexttriggerobject | startcutscene ohbcut25 | - | depende de nexttriggerobject |
| ohbare1#26 | global(ohb_bann,global,2); global(ohb_ban1,locals,1); nexttriggerobject | startcutscene ohbcut25 | - | depende de nexttriggerobject |
| ohbcut30#0 | nada | startcutscene ohbcut53 | - | passo de cena; quem a comeca: ohbare1#1 (disparou em jogo) |
| ohbhub#15 | global(OHB_START_BATTLE,GLOBAL,1); global(OHB_ARENA,GLOBAL,1); global(ohb_plot_cutscene,global,0) | startcutscene ohbaren2 | disparou |  |
| ohbhub#16 | global(OHB_START_BATTLE,GLOBAL,1); global(OHB_ARENA,GLOBAL,2); global(ohb_plot_cutscene,global,0) | startcutscene ohbaren3 | disparou |  |
| ohbhub#17 | global(OHB_START_BATTLE,GLOBAL,1); global(OHB_ARENA,GLOBAL,3); global(ohb_plot_cutscene,global,0) | startcutscene ohbaren4 | disparou |  |

## IWD1 (72)

| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |
|---|---|---|---|---|
| eebeldth#0 | nada | startcutscene eebelkil | - | passo de cena; quem a comeca: id1105#13 |
| eeevealv#0 | nada | startcutscene eepeqtlk | - | passo de cena; quem a comeca: id1105#10 (disparou em jogo) |
| id0000#2 | global(PARTY_IN_ICEWIND_DALE,GLOBAL,2) | startcutscene idtoeet1 | disparou |  |
| id0000#5 | !global(IWDEET_BG1_COMPLETE,GLOBAL,1); global(PARTY_IN_ICEWIND_DALE,GLOBAL,0); !global(Play_Movei,MYAREA,1) | chapter -1 | disparou |  |
| id0000#6 | global(IWDEET_BG1_COMPLETE,GLOBAL,1); global(PARTY_IN_ICEWIND_DALE,GLOBAL,0); !global(Play_Movei,MYAREA,1) | chapter -1 | disparou |  |
| id0000#8 | global(PARTY_IN_ICEWIND_DALE,GLOBAL,0); global(PLAYER_EQUIPMENT,MYAREA,3) | startcutscene idto1006 | disparou |  |
| id1006#5 | global(CDOpeningCut,ID1006,0); global(CHAPTER_BREAK_0,GLOBAL,1) | startcutscene ehhrotht | disparou |  |
| id1006#6 | global(CHAPTER_BREAK_0,GLOBAL,0) | textscreen iwd1txt0; chapter 0 | disparou |  |
| id1010#2 | ehwolf vivo; !allegiance; exists | startcutscene ehwlfext | - | depende de !allegiance, exists |
| id1100#2 | global(ID1100_INITIALIZED,GLOBAL,0) | textscreen iwd1chp7 | disparou |  |
| id1103#3 | pomabr vivo; global(POMAB_SPOKE,MYAREA,0) | startcutscene eepomabt | disparou |  |
| id1105#5 | global(IWDEET_IWD1_COMPLETE,GLOBAL,1); !global(IWDEET_HOW_COMPLETE,GLOBAL,1); globallt(Hjollder_Quest,GLOBAL,3); global(Move_To_HoW,GLOBAL,0) | startcutscene idtolw | disparou |  |
| id1105#6 | global(IWDEET_IWD1_COMPLETE,GLOBAL,1); !global(IWDEET_HOW_COMPLETE,GLOBAL,1); globalgt(Hjollder_Quest,GLOBAL,2); globallt(Hjollder_Quest,GLOBAL,11); global(Move | startcutscene idkutobi | disparou |  |
| id1105#7 | global(IWDEET_IWD1_COMPLETE,GLOBAL,1); !global(IWDEET_HOW_COMPLETE,GLOBAL,1); globalgt(Hjollder_Quest,GLOBAL,10); global(Move_To_HoW,GLOBAL,0) | startcutscene idkutobc | disparou |  |
| id1105#8 | global(IWDEET_IWD1_COMPLETE,GLOBAL,1); global(IWDEET_HOW_COMPLETE,GLOBAL,1) | startcutscene idtoeet | disparou |  |
| id1105#10 | everard vivo; global(1105_END_STARTED,MYAREA,0); global(END_PORTAL,GLOBAL,0) | startcutscene eeevealv | disparou |  |
| id1105#11 | global(1105_END_STARTED,MYAREA,0); global(END_PORTAL,GLOBAL,0) | startcutscene eepeqtlk | disparou |  |
| id1105#12 | !global(IWDEET_IWD1_COMPLETE,GLOBAL,1); !global(BELHIFET_DEAD,GLOBAL,0) | startcutscene eebelkil | disparou |  |
| id1105#13 | !global(IWDEET_IWD1_COMPLETE,GLOBAL,1); exists; hplt | startcutscene eebeldth | - | depende de exists, hplt |
| id2100#6 | global(IWD_CHAPTER,GLOBAL,0) | textscreen iwd1txt1 | disparou |  |
| id2112#2 | morte de yxunomei; arundel vivo; global(BIG_SCARY_GLOBAL,GLOBAL,0); global(ARUNDEL_OUTSIDE,GLOBAL,0); global(FORCE_TALK,MYAREA,0); exists | startcutscene kuardtlk | - | depende de exists |
| id4000#4 | global(IWD_CHAPTER,GLOBAL,1) | textscreen iwd1txt2 | disparou |  |
| id5000#5 | global(IWD_CHAPTER,GLOBAL,2) | textscreen iwd1txt3 | disparou |  |
| id6000#4 | global(IWD_CHAPTER,GLOBAL,3) | textscreen iwd1txt4 | disparou |  |
| id7005#5 | global(IWD_CHAPTER,GLOBAL,4) | textscreen iwd1txt5 | disparou |  |
| id8001#4 | global(IWD_CHAPTER,GLOBAL,5) | textscreen iwd1txt6 | disparou |  |
| id8005#2 | callard vivo; callards_son vivo; global(Voice_No_Spawn,GLOBAL,1); global(LDD_BELL_BROKE,GLOBAL,0) | startcutscene lddblbrk | disparou |  |
| id8005#3 | callard vivo; morte de callards_son; global(Voice_No_Spawn,GLOBAL,1); global(LDD_BELL_BROKE,GLOBAL,0) | startcutscene lddblbr1 | disparou |  |
| id8005#4 | morte de callard; callards_son vivo; global(Voice_No_Spawn,GLOBAL,1); global(LDD_BELL_BROKE,GLOBAL,0) | startcutscene lddblbr2 | disparou |  |
| id8005#5 | morte de callard; morte de callards_son; global(Voice_No_Spawn,GLOBAL,1); global(LDD_BELL_BROKE,GLOBAL,0) | startcutscene lddblbr3 | disparou |  |
| id8013#0 | morte de poquelin; globallt(UVSUBITA,ID8013,2); global(UVSUBITA,ID8013,1); or; statecheck | startcutscene ldpoquec | - | depende de or, statecheck |
| id9100#10 | kierannye vivo; global(HOSTTOWER_ENCOUNTER,GLOBAL,1); global(TOWER_CUT_STAGE,MYAREA,0); inmyarea | startcutscene lwwarhom; startcutscene lwvaarct | - | depende de inmyarea |
| id9100#11 | !global(9100_FORCE_WEREWOLF,GLOBAL,0); global(WEREWOLF_ACTIVE,GLOBAL,1) | startcutscene lwwarres | disparou |  |
| id9100#12 | !global(9100_FORCE_WEREWOLF,GLOBAL,0); !global(WEREWOLF_ACTIVE,GLOBAL,1) | startcutscene lwwarhom | disparou |  |
| id9200#15 | global(BC_CUTSCENE,GLOBAL,15); global(BARBARIAN_CAMP_HOSTILE,GLOBAL,0) | startcutscene bcogatej | disparou |  |
| id9200#16 | global(BC_CUTSCENE,GLOBAL,12); global(BARBARIAN_CAMP_HOSTILE,GLOBAL,0) | startcutscene bcangtlk | disparou |  |
| id9200#21 | global(PLACED_DEAD,MYAREA,0); globalgt(HJOLLDER_QUEST,GLOBAL,10) | startcutscene bcplcded | disparou |  |
| id9201#8 | !global(ID9201_INACTIVE,MYAREA,1); global(BC_CUTSCENE,GLOBAL,11); global(ANNOUNCER_SPOKE,GLOBAL,0) | startcutscene bcanntlk | disparou |  |
| id9201#9 | !global(ID9201_INACTIVE,MYAREA,1); global(BC_CUTSCENE,GLOBAL,11); !global(ANNOUNCER_SPOKE,GLOBAL,0) | startcutscene bcwyltlk | disparou |  |
| id9600#5 | global(AREA_INIT,MYAREA,0) | startcutscene illandct | disparou |  |
| id9603#4 | global(GAME_OVER,MYAREA,0); global(IWDEET_HOW_COMPLETE,GLOBAL,1); !global(IWDEET_IWD1_COMPLETE,GLOBAL,1) | startcutscene idlu2109 | disparou |  |
| id9603#5 | global(GAME_OVER,MYAREA,0); global(IWDEET_HOW_COMPLETE,GLOBAL,1); global(IWDEET_IWD1_COMPLETE,GLOBAL,1) | startcutscene idtoeet | disparou |  |
| id9604#2 | global(ICASARACHT_SPOKE,MYAREA,0) | startcutscene ildrgtlk | disparou |  |
| id9604#3 | morte de icasaracht; global(GEM_ACTIVE,GLOBAL,0) | startcutscene ildrgded | disparou |  |
| id9604#4 | morte de iwd_gem; !global(IWDEET_HOW_COMPLETE,GLOBAL,1) | startcutscene ilgemded | disparou |  |
| id9700#6 | global(HOBART_TALK,MYAREA,0) | startcutscene cyhobtlk | disparou |  |
| id9700#10 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9701#2 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9702#5 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9703#2 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9704#5 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9705#5 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9706#7 | global(AREA_CUTSCENE,MYAREA,0) | startcutscene nehrpcut | disparou |  |
| id9706#8 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9707#3 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9708#5 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9709#8 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9710#9 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9711#10 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9712#5 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9713#10 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9714#11 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9715#8 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9716#2 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9717#2 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9718#3 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9800#5 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| id9801#2 | !global(RETURN_TO_LONELYWOOD,GLOBAL,0) | startcutscene kertrnlw | disparou |  |
| ildrgtlk#0 | nada | startcutscene ilptypos; startcutscene ilptyfce; startcutscene ildrgcam; startcutscene ilptytlk | - | passo de cena; quem a comeca: id9604#2 (disparou em jogo) |
| ilptytlk#0 | nada | startcutscene ildrgdlg | - | passo de cena; quem a comeca: ildrgtlk#0 |
| kertrnlw#0 | nada | startcutscene idua9101 | - | passo de cena; quem a comeca: id9700#10, id9701#2, id9702#5 (disparou em jogo) |
| nehrpcut#0 | nada | startcutscene nehrpmov; startcutscene cgptfcen | - | passo de cena; quem a comeca: id9706#7 (disparou em jogo) |

## IWD2 (179)

| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |
|---|---|---|---|---|
| 12caba05#2 | !global(Goblins_Attack_Palisade,GLOBAL,0); global(GOBLIN_TEAM_1_STATE,MYAREA,2); global(GOBLIN_TEAM_2_STATE,MYAREA,2); global(GOBLIN_TEAM_3_STATE,MYAREA,2) | startcutscene 12cspn1a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 12caba06#2 | !global(Goblins_Attack_Palisade,GLOBAL,0); global(Lumber_Quest_Aborted,GLOBAL,0); global(GOBLIN_TEAM_5_STATE,MYAREA,2); !isactive | startcutscene 12cspn3a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 12caba06#3 | !global(Goblins_Attack_Palisade,GLOBAL,0); !global(Lumber_Quest_Aborted,GLOBAL,0); global(GOBLIN_TEAM_7_STATE,MYAREA,2); !isactive | startcutscene 12cspn3a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 12caba07#2 | !global(Goblins_Attack_Palisade,GLOBAL,0); !global(Lumber_Quest_Aborted,GLOBAL,0); global(GOBLIN_TEAM_5_STATE,MYAREA,2) | startcutscene 12cspn2a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 12cnolan#0 | nada | startcutscene 12cnola2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 12cspn1a#0 | nada | startcutscene 12cspn1b | - | passo de cena; quem a comeca: 12caba05#2 |
| 12cspn2a#0 | nada | startcutscene 12cspn2b | - | passo de cena; quem a comeca: 12caba07#2 |
| 12cspn3a#0 | nada | startcutscene 12cspn3c; startcutscene 12cspn3b | - | passo de cena; quem a comeca: 12caba06#2, 12caba06#3 |
| 12cwar0#0 | nada | startcutscene 12cwar1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 12cwar2#0 | nada | startcutscene 12cwar1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 20pkait#0 | global(20pKait,MYAREA,0); global(2001_Emma_Orcs_Dead,GLOBAL,1); global(SR_Villagers_Dead,GLOBAL,0); isoverme | startcutscene 20ckait | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 20ptora2#0 | entered | startcutscene 20ctord2 | - | depende do jogador: pisar, clicar ou abrir |
| 20ptora3#0 | entered | startcutscene 20ctord3 | - | depende do jogador: pisar, clicar ou abrir |
| 20ptora4#0 | entered | startcutscene 20ctord4 | - | depende do jogador: pisar, clicar ou abrir |
| 30cpond0#0 | nada | startcutscene 30cpond1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 30drump1#6 | drum_1 vivo; !global(I_PLAY_DRUMS,LOCALS,0); global(PLAYING_DRUM,LOCALS,0); actionlistempty; range | startcutscene 30cdrum1; startcutscene 30cdrum1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 30drump2#6 | drum_2 vivo; !global(I_PLAY_DRUMS,LOCALS,0); global(PLAYING_DRUM,LOCALS,0); actionlistempty; range | startcutscene 30cdrum2; startcutscene 30cdrum2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 30drump3#6 | drum_3 vivo; !global(I_PLAY_DRUMS,LOCALS,0); global(PLAYING_DRUM,LOCALS,0); actionlistempty; range | startcutscene 30cdrum3; startcutscene 30cdrum3 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 30drump4#3 | drum_4 vivo; !global(I_PLAY_DRUMS,LOCALS,0); global(PLAYING_DRUM,LOCALS,0); actionlistempty; range | startcutscene 30cdrum4; startcutscene 30cdrum4 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 30drump5#3 | drum_5 vivo; !global(I_PLAY_DRUMS,LOCALS,0); global(PLAYING_DRUM,LOCALS,0); actionlistempty; range | startcutscene 30cdrum5; startcutscene 30cdrum5 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 30drump6#3 | drum_6 vivo; !global(I_PLAY_DRUMS,LOCALS,0); global(PLAYING_DRUM,LOCALS,0); actionlistempty; range | startcutscene 30cdrum6; startcutscene 30cdrum6 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 31cguth0#0 | nada | startcutscene 31cguth1 | - | passo de cena; quem a comeca: 31pgtht1#1 |
| 31cguth2#0 | nada | startcutscene 31cguth3 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 31pgtht1#1 | global(31Guthma_CS,GLOBAL,0); openstate | startcutscene 31cguth0 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 41cmolo3#0 | nada | startcutscene 41cmolo4 | - | passo de cena; quem a comeca: 41cmoloc#0 |
| 41cmoloc#0 | nada | startcutscene 41cmolo3 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 41nateiw#1 | morte de sherincal; global(41NateDestroySourceQuest,GLOBAL,4); global(WallCutscene,MYAREA,0); inmyarea | startcutscene 41cnatew | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50cdrag0#0 | nada | startcutscene 50cdrag3 | - | passo de cena; quem a comeca: 50pdrag0#1 |
| 50chann1#0 | nada | startcutscene 50climh0 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50ctwin0#0 | nada | startcutscene 50ctwin7; startcutscene 50ctwin3; startcutscene 50ctwin2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50ctwin1#0 | nada | startcutscene 50ctwin6; startcutscene 50ctwin5 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50ctwin2#0 | nada | startcutscene 50ctwin4 | - | passo de cena; quem a comeca: 50ctwin0#0 |
| 50cvenl0#0 | nada | startcutscene 50cvenl2; startcutscene 50cvenl1 | - | passo de cena; quem a comeca: iw5000#7 (disparou em jogo) |
| 50limha0#1 | global(LIHMA_OUTSIDE,GLOBAL,0); allegiance | startcutscene 50climh0 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50pcola#0 | openstate | startcutscene 50ccola | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50pcolb#0 | openstate | startcutscene 50ccolb | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50pcolc#0 | openstate | startcutscene 50ccolc | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50pcold#0 | openstate | startcutscene 50ccold | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50pdrag0#1 | ingrat vivo; globallt(50Dragon,GLOBAL,3); global(TEAM_1,MYAREA,0); entered; isactive | startcutscene 50cdrag0 | - | depende do jogador: pisar, clicar ou abrir |
| 50pdrag0#2 | morte de ingrat; globallt(50Dragon,GLOBAL,3); !global(TEAM_1,MYAREA,0); !isactive; entered; or | startcutscene 50cdrag1 | - | depende do jogador: pisar, clicar ou abrir |
| 50prok1a#0 | opened | startcutscene 50crok1a | - | depende do jogador: pisar, clicar ou abrir |
| 50prok1b#0 | opened | startcutscene 50crok1b | - | depende do jogador: pisar, clicar ou abrir |
| 50prok1c#0 | opened | startcutscene 50crok1c | - | depende do jogador: pisar, clicar ou abrir |
| 50prok1d#0 | opened | startcutscene 50crok1d | - | depende do jogador: pisar, clicar ou abrir |
| 50prok2a#0 | opened | startcutscene 50crok2a | - | depende do jogador: pisar, clicar ou abrir |
| 50prok2b#0 | opened | startcutscene 50crok2b | - | depende do jogador: pisar, clicar ou abrir |
| 50prok2c#0 | opened | startcutscene 50crok2c | - | depende do jogador: pisar, clicar ou abrir |
| 50prok2d#0 | opened | startcutscene 50crok2d | - | depende do jogador: pisar, clicar ou abrir |
| 50prok3a#0 | opened | startcutscene 50crok3a | - | depende do jogador: pisar, clicar ou abrir |
| 50prok3b#0 | opened | startcutscene 50crok3b | - | depende do jogador: pisar, clicar ou abrir |
| 50prok3c#0 | opened | startcutscene 50crok3c | - | depende do jogador: pisar, clicar ou abrir |
| 50prok3d#0 | opened | startcutscene 50crok3d | - | depende do jogador: pisar, clicar ou abrir |
| 50prok4a#0 | opened | startcutscene 50crok4a | - | depende do jogador: pisar, clicar ou abrir |
| 50prok4b#0 | opened | startcutscene 50crok4b | - | depende do jogador: pisar, clicar ou abrir |
| 50prok4c#0 | opened | startcutscene 50crok4c | - | depende do jogador: pisar, clicar ou abrir |
| 50prok4d#0 | opened | startcutscene 50crok4d | - | depende do jogador: pisar, clicar ou abrir |
| 50watch4#1 | global(TEAM_10,MYAREA,0); openstate | startcutscene 50crokfa | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50watch4#3 | global(TEAM_10,MYAREA,0); openstate | startcutscene 50crokfb | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50watch4#5 | global(TEAM_10,MYAREA,0); openstate | startcutscene 50crokfc | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 50watch4#7 | global(TEAM_10,MYAREA,0); openstate | startcutscene 50crokfd | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 51hcuts#0 | global(HARSHOM_START_CUTSCENE,MYAREA,0); attackedby; or; see | startcutscene 51chdlg | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 51hcutw#1 | global(HARSHOM_START_CUTSCENE,MYAREA,0); attackedby; or; see | startcutscene 51chdlg | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh1#1 | global(WATCHING_PLAYER,MYAREA,1); statecheck | startcutscene 52cc1r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh1#2 | global(WATCHING_PLAYER,MYAREA,2); statecheck | startcutscene 52cc1r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh1#3 | global(WATCHING_PLAYER,MYAREA,3); statecheck | startcutscene 52cc1r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh1#4 | global(WATCHING_PLAYER,MYAREA,4); statecheck | startcutscene 52cc1r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh1#5 | global(WATCHING_PLAYER,MYAREA,5); statecheck | startcutscene 52cc1r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh1#6 | global(WATCHING_PLAYER,MYAREA,6); statecheck | startcutscene 52cc1r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh2#1 | global(WATCHING_PLAYER,MYAREA,1); statecheck | startcutscene 52cc2r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh2#2 | global(WATCHING_PLAYER,MYAREA,2); statecheck | startcutscene 52cc2r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh2#3 | global(WATCHING_PLAYER,MYAREA,3); statecheck | startcutscene 52cc2r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh2#4 | global(WATCHING_PLAYER,MYAREA,4); statecheck | startcutscene 52cc2r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh2#5 | global(WATCHING_PLAYER,MYAREA,5); statecheck | startcutscene 52cc2r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh2#6 | global(WATCHING_PLAYER,MYAREA,6); statecheck | startcutscene 52cc2r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#1 | global(WATCHING_PLAYER,MYAREA,1); statecheck | startcutscene 52cc3r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#2 | global(WATCHING_PLAYER,MYAREA,2); statecheck | startcutscene 52cc3r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#3 | global(WATCHING_PLAYER,MYAREA,3); statecheck | startcutscene 52cc3r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#4 | global(WATCHING_PLAYER,MYAREA,4); statecheck | startcutscene 52cc3r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#5 | global(WATCHING_PLAYER,MYAREA,5); statecheck | startcutscene 52cc3r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#6 | global(WATCHING_PLAYER,MYAREA,6); statecheck | startcutscene 52cc3r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#7 | !global(WATCHING_PLAYER,MYAREA,0); globaltimerexpired(R_3_SHOCK_TIMER,CHAMBE,0); !statecheck | startcutscene 52cc3shk | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#8 | !global(WATCHING_PLAYER,MYAREA,0); globaltimerexpired(R_3_SHOCK_TIMER,CHAMBE,0); !statecheck; statecheck | startcutscene 52cc3sk1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh3#9 | !global(WATCHING_PLAYER,MYAREA,0); globaltimerexpired(R_3_SHOCK_TIMER,CHAMBE,0); !statecheck; statecheck | startcutscene 52cc3sk2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh4#1 | global(WATCHING_PLAYER,MYAREA,1); statecheck | startcutscene 52cc4r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh4#2 | global(WATCHING_PLAYER,MYAREA,2); statecheck | startcutscene 52cc4r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh4#3 | global(WATCHING_PLAYER,MYAREA,3); statecheck | startcutscene 52cc4r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh4#4 | global(WATCHING_PLAYER,MYAREA,4); statecheck | startcutscene 52cc4r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh4#5 | global(WATCHING_PLAYER,MYAREA,5); statecheck | startcutscene 52cc4r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh4#6 | global(WATCHING_PLAYER,MYAREA,6); statecheck | startcutscene 52cc4r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh5#1 | global(WATCHING_PLAYER,MYAREA,1); statecheck | startcutscene 52cc5r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh5#2 | global(WATCHING_PLAYER,MYAREA,2); statecheck | startcutscene 52cc5r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh5#3 | global(WATCHING_PLAYER,MYAREA,3); statecheck | startcutscene 52cc5r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh5#4 | global(WATCHING_PLAYER,MYAREA,4); statecheck | startcutscene 52cc5r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh5#5 | global(WATCHING_PLAYER,MYAREA,5); statecheck | startcutscene 52cc5r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh5#6 | global(WATCHING_PLAYER,MYAREA,6); statecheck | startcutscene 52cc5r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh6#1 | global(WATCHING_PLAYER,MYAREA,1); statecheck | startcutscene 52cc6r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh6#2 | global(WATCHING_PLAYER,MYAREA,2); statecheck | startcutscene 52cc6r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh6#3 | global(WATCHING_PLAYER,MYAREA,3); statecheck | startcutscene 52cc6r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh6#4 | global(WATCHING_PLAYER,MYAREA,4); statecheck | startcutscene 52cc6r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh6#5 | global(WATCHING_PLAYER,MYAREA,5); statecheck | startcutscene 52cc6r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh6#6 | global(WATCHING_PLAYER,MYAREA,6); statecheck | startcutscene 52cc6r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh7#1 | global(WATCHING_PLAYER,MYAREA,1); statecheck | startcutscene 52cc7r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh7#2 | global(WATCHING_PLAYER,MYAREA,2); statecheck | startcutscene 52cc7r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh7#3 | global(WATCHING_PLAYER,MYAREA,3); statecheck | startcutscene 52cc7r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh7#4 | global(WATCHING_PLAYER,MYAREA,4); statecheck | startcutscene 52cc7r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh7#5 | global(WATCHING_PLAYER,MYAREA,5); statecheck | startcutscene 52cc7r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh7#6 | global(WATCHING_PLAYER,MYAREA,6); statecheck | startcutscene 52cc7r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh8#1 | global(WATCHING_PLAYER,MYAREA,1); statecheck | startcutscene 52cc8r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh8#2 | global(WATCHING_PLAYER,MYAREA,2); statecheck | startcutscene 52cc8r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh8#3 | global(WATCHING_PLAYER,MYAREA,3); statecheck | startcutscene 52cc8r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh8#4 | global(WATCHING_PLAYER,MYAREA,4); statecheck | startcutscene 52cc8r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh8#5 | global(WATCHING_PLAYER,MYAREA,5); statecheck | startcutscene 52cc8r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52moroh8#6 | global(WATCHING_PLAYER,MYAREA,6); statecheck | startcutscene 52cc8r | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 52pbtrp0#0 | entered | startcutscene 52cbfal0 | - | depende do jogador: pisar, clicar ou abrir |
| 52ptgate#0 | global(52Ven_Loot,GLOBAL,2); opened | startcutscene 52cven0 | - | depende do jogador: pisar, clicar ou abrir |
| 53ckulda#0 | nada | startcutscene iwa6000a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 53pass#0 | entered | startcutscene 53cdrouh | - | depende do jogador: pisar, clicar ou abrir |
| 53sorn2#0 | global(Sorn_Talk,MYAREA,0); see | startcutscene 53cnadal | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 60csgrd0#0 | nada | startcutscene 60csgrd1 | - | passo de cena; quem a comeca: iw6050#4 (disparou em jogo) |
| 60csgrd1#0 | nada | startcutscene 60csgrd2 | - | passo de cena; quem a comeca: 60csgrd0#0 |
| 60csgrd2#0 | nada | startcutscene 60csgrd3 | - | passo de cena; quem a comeca: 60csgrd1#0 |
| 60dray#1 | global(Started_Cutscene,LOCALS,0); global(Start_Cutscene,MYAREA,1) | startcutscene 60chlyav | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 61archon#38 | pyros4 vivo; global(TravelStep,LOCALS,4); global(DestinationRequest,LOCALS,5); global(61CurrentDay,GLOBAL,3) | startcutscene 61cpymur | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 61izbel2#15 | global(61CurrentDay,GLOBAL,0); global(IzbelahCastSpell,MYAREA,1) | startcutscene 61cizspe | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 61lothar#5 | global(61CurrentDay,GLOBAL,3); global(LotharDestroyEmbassy,MYAREA,3); see | startcutscene 61cefsum | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 61pfexit#8 | global(PlayersAtExit,MYAREA,63) | startcutscene 61cfexit | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 61pyros#6 | global(61CurrentDay,GLOBAL,1); global(BeginTrial,MYAREA,0); see | startcutscene 61ciztri | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 62phlywr#0 | global(62cHlyWr_Started,MYAREA,0); entered | startcutscene 62chlyw0 | - | depende do jogador: pisar, clicar ou abrir |
| 62psaabg#0 | entered | startcutscene 62csaabg | - | depende do jogador: pisar, clicar ou abrir |
| 63instr2#1 | global(Anatomy_Lesson_Started,LOCALS,0); see | startcutscene 63canatl | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 63pexits#1 | global(StartCutscene_63cFB06,MYAREA,1); global(6305ExitsClicked,GLOBAL,1); numinpartylt; or; range; statecheck | startcutscene iwto6300 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 63pfood#0 | global(TEAM_1,MYAREA,0); !global(SH_Guards_Dead,GLOBAL,1); contains; hpgt | startcutscene 63cbfde2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 63pfood#1 | global(TEAM_1,MYAREA,0); !global(SH_Guards_Dead,GLOBAL,1); contains; hpgt | startcutscene 63cbfde2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 63sgmeet#1 | global(Started_Cutscene_GMeet,MYAREA,0); los; name | startcutscene 63cgmeet | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 63tgmeet#0 | zigma vivo; global(Started_Cutscene_GMeet,MYAREA,0); global(TEAM_1,MYAREA,0); entered | startcutscene 63cgmeet | - | depende do jogador: pisar, clicar ou abrir |
| 6501tele#1 | global(SaveGame,MYAREA,1) | startcutscene 65ctele | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 65c6503#0 | nada | startcutscene lua6503a | - | passo de cena; quem a comeca: 65ctele#0 |
| 65caded1#0 | nada | startcutscene 65caded0 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 65ciyac1#0 | nada | startcutscene 65ciyac0 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 65ctele#0 | nada | startcutscene 65c6503 | - | passo de cena; quem a comeca: 6501tele#1 |
| 65cyquf0#0 | nada | startcutscene 65cyquf1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 67cormi2#0 | nada | startcutscene 67cormi0 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| 67ctelpc#0 | nada | startcutscene lua6303a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| iw0000#2 | global(PARTY_IN_ICEWIND_DALE,GLOBAL,2) | startcutscene iwtoeet1 | disparou |  |
| iw0000#5 | !global(IWDEET_SOA_COMPLETE,GLOBAL,1); global(PARTY_IN_ICEWIND_DALE,GLOBAL,0); !global(Play_Movei,MYAREA,1) | chapter -1 | disparou |  |
| iw0000#6 | global(IWDEET_SOA_COMPLETE,GLOBAL,1); global(PARTY_IN_ICEWIND_DALE,GLOBAL,0); !global(Play_Movei,MYAREA,1) | chapter -1 | disparou |  |
| iw0000#8 | global(PARTY_IN_ICEWIND_DALE,GLOBAL,0); global(PLAYER_EQUIPMENT,MYAREA,3) | startcutscene iwto1000 | disparou |  |
| iw1000#6 | global(IWD_CHAPTER,GLOBAL,-1); global(START_FIRST_CUTSCENE,MYAREA,2) | textscreen iwd2txt0; startcutscene 10chedr0 | disparou |  |
| iw2000#3 | global(IWD_CHAPTER,GLOBAL,0) | textscreen iwd2txt1 | disparou |  |
| iw2101#5 | morte de support_beam_r; morte de support_beam_m; global(Played_Dam_Broke_Scene,MYAREA,0); openstate | startcutscene 21cdam0 | - | depende de openstate |
| iw2102#6 | global(StartedCutscene,MYAREA,1) | startcutscene 21corccm | disparou |  |
| iw4001#3 | global(4001Visited,MYAREA,1) | textscreen iwd2txt2 | disparou |  |
| iw4100#2 | global(4100Visited,MYAREA,0); inmyarea | startcutscene 41cmolo0 | - | depende de inmyarea |
| iw4103#5 | global(4103Visited,MYAREA,0) | startcutscene 41cfavor | disparou |  |
| iw5000#3 | global(IWD_CHAPTER,GLOBAL,2); inmyarea | textscreen iwd2txt3 | - | depende de inmyarea |
| iw5000#7 | global(ZOMBIE_ATTACK,MYAREA,1); globalgt(5000_ZOMBIE_DEAD,GLOBAL,4) | startcutscene 50cvenl0 | disparou |  |
| iw5005#7 | morte de 02_50wyrwh_01; morte de 02_50wyrwh_02; morte de 02_50wyrwh_03; morte de 02_50wyrwh_04; !global(5005_INGRATH_VISIBLE,GLOBAL,0); globallt(50Dragon,GLOBAL | startcutscene 50cdrag2 | disparou |  |
| iw5015#12 | morte de 02_50trede_01; morte de 02_50tredg_03; morte de 02_50tredg_04; morte de 02_50tredg_05; morte de 02_50treda_07; morte de 02_50treda_08; morte de 02_50tr | startcutscene 50cdtded | disparou |  |
| iw5100#2 | global(5005_INGRATH_VISIBLE,GLOBAL,1); global(50Ingrath_Attack,GLOBAL,0); !global(5100_AREA_CLEAR,MYAREA,0) | startcutscene 51cingv0 | disparou |  |
| iw5200#2 | global(IWD_CHAPTER,GLOBAL,3); inmyarea | textscreen iwd2txt4 | - | depende de inmyarea |
| iw5200#4 | global(AR5200_CHAPTER_SAVED,MYAREA,0) | startcutscene 52cview0 | disparou |  |
| iw5303#2 | global(Played_Cutscene,MYAREA,0) | startcutscene 53cmaj0 | disparou |  |
| iw6000#2 | global(IWD_CHAPTER,GLOBAL,4); inmyarea | textscreen iwd2txt5 | - | depende de inmyarea |
| iw6001#16 | global(Kuldahar_Start_Cutscene,GLOBAL,1) | startcutscene 60ccmi0 | disparou |  |
| iw6050#4 | global(Cutscene_SummonGuardian,GLOBAL,0); global(Chult_Pedestals,GLOBAL,5) | startcutscene 60csgrd0 | disparou |  |
| iw6300#2 | global(IWD_CHAPTER,GLOBAL,5) | textscreen iwd2txt6 | disparou |  |
| iw6300#3 | global(SH_LeaveSeveredHand,GLOBAL,2) | startcutscene iwtoeet | disparou |  |
| iw6301#7 | global(SH_PlaySlaveCutscene,MYAREA,0); global(SH_Free_All_Slaves,GLOBAL,1) | startcutscene 63cfslvs | disparou |  |
| iw6305#4 | global(WarpSequenceHP25,MYAREA,0); global(Final_Battle_Part2,MYAREA,1); hppercentlt; or | startcutscene 63cfb05 | - | depende de hppercentlt, or |
| iw6305#14 | global(StartCutscene_63cFB01,MYAREA,1) | startcutscene 63cfb01 | disparou |  |
| iw6305#15 | morte de serak; morte de mourn; morte de zilvar; morte de tilzen; morte de phaenxiltin; morte de chimera; morte de buvai_denaly; global(StartCutscene_63cFB03,MY | startcutscene 63cfb03 | disparou |  |
| iw6305#17 | global(StartCutscene_63cFB04,MYAREA,0); global(StartCutscene_63cFB03,MYAREA,1); openstate | startcutscene 63cfb04 | - | depende de openstate |
| iw6400#2 | oncreation | startcutscene 64cvisr | - | depende de oncreation |
| iw6400#4 | global(MT_PortalSequence,GLOBAL,6) | startcutscene lua6401a | disparou |  |
| iw6500#3 | global(RitualCutscene,MYAREA,0); global(SH_Perform_Illmater_Ritual,GLOBAL,4) | startcutscene 65cstatu | disparou |  |
| iw6501#2 | global(Started_Cutscene,MYAREA,0) | startcutscene 65cbrut0 | disparou |  |
| iw6503#4 | global(ShowCutscene,MYAREA,0); global(65Party_Teleported,GLOBAL,1) | startcutscene 65ctelea | disparou |  |
| iw6503#5 | global(ShowCutscene,MYAREA,1); global(65Party_Teleported,GLOBAL,1) | startcutscene 65cteleb | disparou |  |
| iw6703#3 | global(Started_Cutscene,MYAREA,1); globaltimerexpired(utsceneTimer,StartC,0) | startcutscene 67cnalak | - | a variavel utsceneTimer mora em StartC, fora do alcance do console |

## SoD (68)

| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |
|---|---|---|---|---|
| bd0021#3 | global(bd_plot,global,61) | startcutscene bdcut10 | disparou |  |
| bd0021#4 | global(bd_plot,global,62) | startcutscene bdcut10 | disparou |  |
| bd0021#5 | global(bd_plot,global,63) | startcutscene bdcut10 | disparou |  |
| bd0103#100 | globallt(BD_PLOT,GLOBAL,51) | textscreen dpalace; chapter 1 | disparou |  |
| bd0103#101 | global(BD_INTRO_IMOEN_CUT,BD0103,0); nearlocation; or | startcutscene bdcut02 | - | depende de nearlocation, or |
| bd0104#24 | global(chapter,global,13); globallt(bd_plot,global,615); globaltimerexpired(l_visitors_timer,bd_jai,0); global(bd_jail_visitors,bd0104,13) | startcutscene bdcut64 | - | a variavel l_visitors_timer mora em bd_jai, fora do alcance do console |
| bd0112#2 | globallt(chapter,global,13) | chapter 13 | disparou |  |
| bd0112#3 | globallt(bd_plot,global,600) | startcutscene bdcut61a | disparou |  |
| bd0120#290 | globallt(bd_plot,global,2) | startcutscene bdintro | disparou |  |
| bd0130#8 | global(BDSH_Imoen_Floor,GLOBAL,1) | startcutscene bdshcut0 | disparou |  |
| bd1000#14 | globallt(bd_plot,global,145); global(bd_plot,global,144); detect; isoverme; nexttriggerobject; or | startcutscene bdcut14 | - | depende de detect, isoverme, nexttriggerobject, or |
| bd1000#16 | globallt(bd_plot,global,160); !global(bd_caelar_timer,bd1000,0); globaltimerexpired(lar_timer,bd_cae,0) | startcutscene bdcut15 | - | a variavel lar_timer mora em bd_cae, fora do alcance do console |
| bd1000#47 | global(BD_PET_MAIN,MYAREA,80); global(bd_move_brielle,MYAREA,2); global(bd_move_vessan,MYAREA,2); global(bd_set_up,MYAREA,1); nexttriggerobject; or; range | startcutscene bdpetcut | - | depende de nexttriggerobject, or, range |
| bd2000#24 | global(bd_open_drawbridge,bd2000,2) | startcutscene bdcutdrw | disparou |  |
| bd2000#25 | global(bd_open_drawbridge,bd2000,1); global(bd_enemy_gone_hostile,bd2000,1) | startcutscene bdcutdrw | disparou |  |
| bd2000#29 | global(bd_bridgefort_plot,global,31) | startcutscene bdcutdrw | disparou |  |
| bd2000#46 | globallt(bd_plot,global,270); global(BD_bridgefort_plot,global,15) | startcutscene bdcut27 | disparou |  |
| bd2100#22 | morte de bdwynan; global(bd_205_stakeout,global,1); global(bd_205_alone,global,1); global(bd_205_stakeouts_begun,bd2100,0); statecheck | startcutscene bdc205aa | - | depende de statecheck |
| bd2100#23 | bdwynan vivo; global(bd_205_stakeout,global,1); global(bd_205_alone,global,1); global(bd_205_stakeouts_begun,bd2100,0); statecheck | startcutscene bdc205ab | - | depende de statecheck |
| bd2100#24 | global(bd_205_stakeout,global,1); global(bd_205_alone,global,0); global(bd_205_stakeouts_begun,bd2100,0); statecheck | startcutscene bdc205ac | - | depende de statecheck |
| bd3000#19 | globallt(chapter,global,10) | chapter 4; incrementchapter sodtxt10 | disparou |  |
| bd3000#20 | global(chapter,global,10); globallt(bd_plot,global,300) | startcutscene bdcut30a | disparou |  |
| bd3000#47 | global(bd_battle_failed,bd3000,0); switch | startcutscene bdcut40b; startcutscene bdcut40c; startcutscene bdcut40d | - | depende de switch |
| bd4000#5 | globalgt(bd_plot,global,400); globallt(chapter,global,11) | chapter 5; incrementchapter chptxt11 | disparou |  |
| bd4000#6 | globallt(bd_plot,global,406); global(chapter,global,11) | startcutscene bdcut41 | disparou |  |
| bd4100#6 | global(bd_plot,global,590); globallt(bd_dream_plot,bd4100,10); hppercentlt | startcutscene bdcut60a | - | depende de hppercentlt |
| bd4100#8 | global(bd_plot,global,590); globallt(bd_dream_plot,bd4100,10); globaltimerexpired(am_plot_timer,bd_dre,0); hppercent | startcutscene bdcut60a | - | depende de hppercent |
| bd4400#2 | globallt(chapter,global,12) | chapter 6; incrementchapter chptxt12 | disparou |  |
| bd4601#27 | globallt(bd_plot,global,560); global(bd_hellevator,global,3); globaltimerexpired(levator_timer,bd_hel,0); global(bd_hellevator_ambush,bd4601,6); inmyarea | startcutscene bdcut56 | - | depende de inmyarea |
| bd4601#28 | globalgt(bd_plot,global,559); global(bd_hellevator,global,3); globaltimerexpired(levator_timer,bd_hel,0); inmyarea | startcutscene bdcut55a | - | depende de inmyarea |
| bd4601#29 | global(bd_hellevator,global,4); globaltimerexpired(levator_timer,bd_hel,0); inmyarea | startcutscene bdcut55b | - | depende de inmyarea |
| bd4700#2 | globallt(bd_plot,global,560) | startcutscene bdcut57 | disparou |  |
| bd5300#6 | bdzhadro vivo; bdendles vivo; global(bd_zhadro_free,BD5300,1); !isactive; hppercentlt | startcutscene bdsdd118 | - | depende de !isactive, hppercentlt |
| bd6200#7 | global(bd_plot,global,670) | startcutscene bdcut64x | disparou |  |
| bd7100#16 | globallt(chapter,global,9) | chapter 3; incrementchapter sodtxt9 | disparou |  |
| bd7100#17 | global(chapter,global,9); globallt(bd_plot,global,200) | startcutscene bdcut20a | disparou |  |
| bd7100#24 | global(bd_fists_attack,global,3); global(BD_Liam_is_on_the_List,bd7100,0) | startcutscene bdcut25x | disparou |  |
| bd7300#3 | globalgt(bd_plot,global,384); globallt(bd_plot,global,390); inmyarea | startcutscene bdcut36 | - | depende de inmyarea |
| bdc205aa#0 | nada | startcutscene bdc205ba | - | passo de cena; quem a comeca: bd2100#22 |
| bdc205ab#0 | nada | startcutscene bdc205bb | - | passo de cena; quem a comeca: bd2100#23 |
| bdc205ba#0 | nada | startcutscene bdc205ca | - | passo de cena; quem a comeca: bdc205aa#0 |
| bdc205bb#0 | nada | startcutscene bdc205ca | - | passo de cena; quem a comeca: bdc205ab#0 |
| bdc205ca#0 | nada | startcutscene bdc205da | - | passo de cena; quem a comeca: bdc205ba#0, bdc205bb#0 |
| bdc205da#0 | nada | startcutscene bdc205dc | - | passo de cena; quem a comeca: bdc205ca#0 |
| bdcut10#0 | nada | chapter 2; incrementchapter chptxt8; startcutscene bdcut11 | - | passo de cena; quem a comeca: bd0021#3, bd0021#4, bd0021#5 (disparou em jogo) |
| bdcut11#0 | global(bdcut11_restart,global,0) | startcutscene bdcut11 | - | passo de cena; quem a comeca: bdcut10#0, bdcut11#0 |
| bdcut11#2 | global(bdcut11_restart,global,1) | startcutscene bdcut11a | - | passo de cena; quem a comeca: bdcut10#0, bdcut11#0 |
| bdcut11a#54 | global(bd_stop_bdcut11a_loop,bd0071,0) | startcutscene bdcut11a | - | passo de cena; quem a comeca: bdcut11#2, bdcut11a#54 |
| bdcut36#0 | nada | startcutscene bdcut37 | - | passo de cena; quem a comeca: bd7300#3 |
| bdcut41#6 | nada | startcutscene bdcut42 | - | passo de cena; quem a comeca: bd4000#6 (disparou em jogo) |
| bdcut56#0 | nada | startcutscene bdcut57 | - | passo de cena; quem a comeca: bd4601#27 |
| bdcut60a#0 | globallt(bdcut60a_loop,bd4100,10); !nearlocation | startcutscene bdcut60a | - | passo de cena; quem a comeca: bd4100#6, bd4100#8, bdcut60a#0 |
| bdcut60a#1 | global(bdcut60a_loop,bd4100,10); nearlocation; or | startcutscene bdcut60a | - | passo de cena; quem a comeca: bd4100#6, bd4100#8, bdcut60a#0 |
| bdcut60a#2 | global(bdcut60a_loop,bd4100,20); globallt(bdcut60a_loop2,bd4100,10); !nearlocation | startcutscene bdcut60a | - | passo de cena; quem a comeca: bd4100#6, bd4100#8, bdcut60a#0 |
| bdcut61a#2 | nada | startcutscene bdcut61t | - | passo de cena; quem a comeca: bd0112#3 (disparou em jogo) |
| bdcut64x#0 | imoen2 vivo; global(bd_party_check,bd6200,0); !inparty; numinpartylt | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#1 | morte de imoen2; global(bd_party_check,bd6200,0); inparty; numinparty; or | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#2 | minsc vivo; global(bd_party_check,bd6200,1); global(bd_move_minsc,bd6200,1); !inparty; numinpartylt | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#3 | morte de minsc; global(bd_party_check,bd6200,1); global(bd_move_minsc,bd6200,0); inparty; numinparty; or | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#4 | dynaheir vivo; global(bd_party_check,bd6200,2); global(bd_move_dynahe,bd6200,1); !inparty; numinpartylt | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#5 | morte de dynaheir; global(bd_party_check,bd6200,2); global(bd_move_dynahe,bd6200,0); inparty; numinparty; or | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#6 | khalid vivo; global(bd_party_check,bd6200,3); global(bd_move_khalid,bd6200,1); !inparty; numinpartylt | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#7 | morte de khalid; global(bd_party_check,bd6200,3); global(bd_move_khalid,bd6200,0); inparty; numinparty; or | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#8 | jaheira vivo; global(bd_party_check,bd6200,4); global(bd_move_jaheir,bd6200,1); !inparty; numinpartylt | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#9 | morte de jaheira; global(bd_party_check,bd6200,4); global(bd_move_jaheir,bd6200,0); inparty; numinparty; or | startcutscene bdcut64x | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdcut64x#10 | global(bd_party_check,bd6200,5) | startcutscene bdcut65 | - | passo de cena; quem a comeca: bd6200#7, bdcut64x#0, bdcut64x#1 (disparou em jogo) |
| bdintro#30 | global(SoD_fromimport,global,0); global(C#EBG1_ThingsForNewGame,MYAREA,0) | chapter 0 | - | passo de cena; quem a comeca: bd0120#290 (disparou em jogo) |
| bdintro#80 | nada | chapter 7 | - | passo de cena; quem a comeca: bd0120#290 (disparou em jogo) |

## ToB (76)

| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |
|---|---|---|---|---|
| ar4000#9 | global(TurnDay,AR4000,0) | chapter 20 | disparou |  |
| ar4000#13 | globaltimerexpired(raSpawnTimer,Illase,0); global(IllaseraSpawn,GLOBAL,0); levelpartylt; numinparty; or | startcutscene cut204f | - | depende de levelpartylt, numinparty, or |
| ar4000#14 | globaltimerexpired(raSpawnTimer,Illase,0); global(IllaseraSpawn,GLOBAL,0); levelpartygt; numinpartylt | startcutscene cut204f | - | depende de levelpartygt, numinpartylt |
| ar4000#15 | globaltimerexpired(raSpawnTimer,Illase,0); global(IllaseraSpawn,GLOBAL,0); levelpartylt; numinpartygt | startcutscene cut204f | - | depende de levelpartylt, numinpartygt |
| ar4000#16 | globaltimerexpired(raSpawnTimer,Illase,0); global(IllaseraSpawn,GLOBAL,0); levelpartygt; numinpartygt | startcutscene cut204f | - | depende de levelpartygt, numinpartygt |
| ar4000#20 | global(SolarDream,GLOBAL,0); globaltimerexpired(olarTimer,DreamS,0) | startcutscene cut205a | - | a variavel olarTimer mora em DreamS, fora do alcance do console |
| ar4500#52 | global(BeginChallenge1,GLOBAL,1) | startcutscene cutch1a | disparou |  |
| ar4500#92 | global(BeginChallenge1,GLOBAL,9) | startcutscene cutch1b | disparou |  |
| ar4500#95 | global(BeginChallenge2,GLOBAL,1); globalgt(Bhaal25Dream1,GLOBAL,0); gender; or; race | startcutscene cutch2a | - | depende de gender, or, race |
| ar4500#96 | global(BeginChallenge2,GLOBAL,1); globallt(Bhaal25Dream1,GLOBAL,1); gender; or; race | startcutscene cutch2b | - | depende de gender, or, race |
| ar4500#97 | global(BeginChallenge2,GLOBAL,1); globalgt(Bhaal25Dream1,GLOBAL,0); gender; or; race | startcutscene cutch2c | - | depende de gender, or, race |
| ar4500#98 | global(BeginChallenge2,GLOBAL,1); globallt(Bhaal25Dream1,GLOBAL,1); gender; or; race | startcutscene cutch2d | - | depende de gender, or, race |
| ar4500#99 | global(BeginChallenge2,GLOBAL,1); globalgt(Bhaal25Dream1,GLOBAL,0); gender; or; race | startcutscene cutch2e | - | depende de gender, or, race |
| ar4500#100 | global(BeginChallenge2,GLOBAL,1); globallt(Bhaal25Dream1,GLOBAL,1); gender; or; race | startcutscene cutch2f | - | depende de gender, or, race |
| ar4500#101 | global(BeginChallenge2,GLOBAL,1); globalgt(Bhaal25Dream1,GLOBAL,0); gender; race | startcutscene cutch2g | - | depende de gender, race |
| ar4500#102 | global(BeginChallenge2,GLOBAL,1); globallt(Bhaal25Dream1,GLOBAL,1); gender; race | startcutscene cutch2h | - | depende de gender, race |
| ar4500#103 | global(BeginChallenge2,GLOBAL,1); globalgt(Bhaal25Dream1,GLOBAL,0); gender; or; race | startcutscene cutch2i | - | depende de gender, or, race |
| ar4500#104 | global(BeginChallenge2,GLOBAL,1); globallt(Bhaal25Dream1,GLOBAL,1); gender; or; race | startcutscene cutch2j | - | depende de gender, or, race |
| ar4500#105 | global(BeginChallenge2,GLOBAL,1); globalgt(Bhaal25Dream1,GLOBAL,0); gender; or; race | startcutscene cutch2k | - | depende de gender, or, race |
| ar4500#106 | global(BeginChallenge2,GLOBAL,1); globallt(Bhaal25Dream1,GLOBAL,1); gender; or; race | startcutscene cutch2l | - | depende de gender, or, race |
| ar4500#107 | global(BeginChallenge2,GLOBAL,1); globalgt(Bhaal25Dream1,GLOBAL,0); gender; or; race | startcutscene cutch2m | - | depende de gender, or, race |
| ar4500#108 | global(BeginChallenge2,GLOBAL,1); globallt(Bhaal25Dream1,GLOBAL,1); gender; or; race | startcutscene cutch2n | - | depende de gender, or, race |
| ar4500#109 | global(BeginChallenge2,GLOBAL,1); globalgt(Bhaal25Dream1,GLOBAL,0); gender; race | startcutscene cutch2o | - | depende de gender, race |
| ar4500#110 | global(BeginChallenge2,GLOBAL,1); globallt(Bhaal25Dream1,GLOBAL,1); gender; race | startcutscene cutch2p | - | depende de gender, race |
| ar4500#113 | global(BeginChallenge3,GLOBAL,1); globalgt(Bhaal25Dream2,GLOBAL,0) | startcutscene cutch3a | disparou |  |
| ar4500#114 | global(BeginChallenge3,GLOBAL,1); globallt(Bhaal25Dream2,GLOBAL,1) | startcutscene cutch3b | disparou |  |
| ar4500#117 | global(BeginChallenge4,GLOBAL,1) | startcutscene cutch4a | disparou |  |
| ar4500#121 | global(BeginChallenge5,GLOBAL,1) | startcutscene cutch5a | disparou |  |
| ar5002#4 | global(EnteredArea,AR5002,0); global(OHD_gromnir,AR5002,2); !ifvalidforpartydialog; or | startcutscene cut225a | - | depende de !ifvalidforpartydialog, or |
| ar5203#2 | globalgt(YagaShuraHeart,GLOBAL,0); global(PlayTextScreen,AR5203,0) | textscreen scrsara | disparou |  |
| ar5203#5 | morte de yaga01; global(HadBhaal25Dream1,GLOBAL,0) | startcutscene cut217a | disparou |  |
| ar5500#4 | global(EnteredArea,AR5500,0) | chapter 21; textscreen chptxt21 | disparou |  |
| ar5505#2 | morte de balth; global(HadBhaal25Dream5,GLOBAL,0) | startcutscene cut243a | disparou |  |
| ar6005#3 | morte de abazigal; global(HadBhaal25Dream2,GLOBAL,0) | startcutscene cut234a | disparou |  |
| ar6005#4 | morte de abazigal; morte de sendai; global(HadBhaal25Dream2,GLOBAL,1); global(HadBhaal25Dream3,GLOBAL,0) | startcutscene cut235a | disparou |  |
| ar6100#9 | morte de sengua01; global(RevealDoor,AR6100,0); combatcounter; inactivearea | startcutscene cut231a | - | depende de combatcounter, inactivearea |
| ar6106#2 | global(SendaiCutScene3,GLOBAL,1) | startcutscene cut238a | disparou |  |
| ar6106#4 | morte de sengua03; global(TurnHostile,AR6106,0); global(BeholderGaesEffect,AR6106,0) | startcutscene cut232g | disparou |  |
| ar6106#6 | morte de sengua03; global(TurnHostile,AR6106,1); global(RespawnSpectator,AR6106,0); combatcounter | startcutscene cut232i | - | depende de combatcounter |
| ar6108#4 | morte de sendai2; morte de sendai3; morte de sendai4; morte de sendai5; morte de sendai6; morte de sendai7; morte de sendai8; morte de sendai; global(HadBhaal25 | startcutscene cut234a | disparou |  |
| ar6108#5 | morte de sendai2; morte de sendai3; morte de sendai4; morte de sendai5; morte de sendai6; morte de sendai7; morte de sendai8; morte de sendai; morte de abazigal | startcutscene cut235a | disparou |  |
| ar6200#1 | global(StartEndBios,AR6200,1); global(PlayerChoseEssence,GLOBAL,1); globalgt(PPEvilChoices,GLOBAL,2); !global(SarevokOath,GLOBAL,1); global(SarevokBio,GLOBAL,0) | textscreen pgsarev1 | - | depende de g, inparty |
| ar6200#2 | global(StartEndBios,AR6200,1); global(PlayerChoseEssence,GLOBAL,1); globalgt(PPEvilChoices,GLOBAL,2); global(SarevokOath,GLOBAL,1); global(SarevokBio,GLOBAL,0); | textscreen pgsarev2 | - | depende de g, inparty |
| ar6200#3 | global(StartEndBios,AR6200,1); global(PlayerChoseEssence,GLOBAL,1); !globalgt(PPEvilChoices,GLOBAL,2); !global(SarevokOath,GLOBAL,1); g; inparty | textscreen pgsarev3 | - | depende de g, inparty |
| ar6200#4 | global(StartEndBios,AR6200,1); global(PlayerChoseEssence,GLOBAL,1); !globalgt(PPEvilChoices,GLOBAL,2); global(SarevokOath,GLOBAL,1); g; inparty | textscreen pgsarev4 | - | depende de g, inparty |
| ar6200#7 | global(StartEndBios,AR6200,1); !global(AerieRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); global(AerieBio,GLOBAL,0); inparty; or | textscreen aeriend1 | - | depende de inparty, or |
| ar6200#8 | global(StartEndBios,AR6200,1); global(PlayerChoseEssence,GLOBAL,0); global(AerieRomanceActive,GLOBAL,2); global(AerieBio,GLOBAL,0); inparty | textscreen aeriend2 | - | depende de inparty |
| ar6200#9 | global(StartEndBios,AR6200,1); global(NaliaBio,GLOBAL,0); inparty | textscreen naliand | - | depende de inparty |
| ar6200#10 | global(StartEndBios,AR6200,1); !global(AnomenRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); global(AnomenBio,GLOBAL,0); inparty; or | textscreen anomend1 | - | depende de inparty, or |
| ar6200#11 | global(StartEndBios,AR6200,1); global(PlayerChoseEssence,GLOBAL,0); global(AnomenRomanceActive,GLOBAL,2); global(AnomenBio,GLOBAL,0); inparty | textscreen anomend2 | - | depende de inparty |
| ar6200#12 | global(StartEndBios,AR6200,1); !global(ViconiaRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); global(ViconiaBio,GLOBAL,0); inparty; or | textscreen viconnd1 | - | depende de inparty, or |
| ar6200#13 | global(StartEndBios,AR6200,1); global(PlayerChoseEssence,GLOBAL,0); global(ViconiaRomanceActive,GLOBAL,2); global(ViconiaBio,GLOBAL,0); inparty | textscreen viconnd2 | - | depende de inparty |
| ar6200#14 | global(StartEndBios,AR6200,1); global(ValygarBio,GLOBAL,0); inparty | textscreen valygnd | - | depende de inparty |
| ar6200#15 | global(StartEndBios,AR6200,1); global(HaerdalisBio,GLOBAL,0); inparty | textscreen haernd | - | depende de inparty |
| ar6200#16 | global(StartEndBios,AR6200,1); global(CerndBio,GLOBAL,0); inparty | textscreen cerndnd | - | depende de inparty |
| ar6200#17 | global(StartEndBios,AR6200,1); global(SarevokBio,GLOBAL,0); inparty | textscreen sarevnd | - | depende de inparty |
| ar6200#18 | global(StartEndBios,AR6200,1); global(MinscBio,GLOBAL,0); inparty | textscreen minscnd | - | depende de inparty |
| ar6200#19 | global(StartEndBios,AR6200,1); global(EdwinBio,GLOBAL,0); inparty | textscreen edwinnd | - | depende de inparty |
| ar6200#20 | global(StartEndBios,AR6200,1); global(ImoenBio,GLOBAL,0); inparty | textscreen imoennd | - | depende de inparty |
| ar6200#21 | global(StartEndBios,AR6200,1); !global(JaheiraRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); global(JaheiraBio,GLOBAL,0); inparty; or | textscreen jaheind1 | - | depende de inparty, or |
| ar6200#22 | global(StartEndBios,AR6200,1); global(PlayerChoseEssence,GLOBAL,0); global(JaheiraRomanceActive,GLOBAL,2); global(JaheiraBio,GLOBAL,0); inparty | textscreen jaheind2 | - | depende de inparty |
| ar6200#23 | global(StartEndBios,AR6200,1); global(MazzyBio,GLOBAL,0); inparty | textscreen mazzynd | - | depende de inparty |
| ar6200#24 | global(StartEndBios,AR6200,1); global(JanBio,GLOBAL,0); inparty | textscreen jannd | - | depende de inparty |
| ar6200#25 | global(StartEndBios,AR6200,1); global(KorganBio,GLOBAL,0); inparty | textscreen korgand | - | depende de inparty |
| ar6200#26 | global(StartEndBios,AR6200,1); global(KeldornBio,GLOBAL,0); inparty | textscreen keldornd | - | depende de inparty |
| ar6200#27 | global(StartEndBios,AR6200,1); !global(RasaadRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); global(ohr_tft_outcome,global,0); global(RasaadBio,GL | textscreen rasaadd1 | - | depende de inparty, or |
| ar6200#28 | global(StartEndBios,AR6200,1); !global(RasaadRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); !global(ohr_tft_outcome,global,0); global(RasaadBio,G | textscreen rasaadd2 | - | depende de inparty, or |
| ar6200#29 | global(StartEndBios,AR6200,1); global(RasaadRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,0); global(RasaadBio,GLOBAL,0); inparty | textscreen rasaadd3 | - | depende de inparty |
| ar6200#30 | global(StartEndBios,AR6200,1); global(WilsonBio,GLOBAL,0); inparty | textscreen wilsond | - | depende de inparty |
| ar6200#31 | global(StartEndBios,AR6200,1); !global(DornRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); global(OHD_bio,GLOBAL,0); inparty; or | textscreen ohddorn | - | depende de inparty, or |
| ar6200#32 | global(StartEndBios,AR6200,1); global(DornRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,0); global(OHD_bio,GLOBAL,0); inparty | textscreen ohddorn2 | - | depende de inparty |
| ar6200#33 | global(StartEndBios,AR6200,1); !global(HexxatRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); global(OHH_bio,GLOBAL,0); inparty; or | textscreen ohhhex | - | depende de inparty, or |
| ar6200#34 | global(StartEndBios,AR6200,1); global(HexxatRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,0); global(OHH_bio,GLOBAL,0); inparty | textscreen ohhhex2 | - | depende de inparty |
| ar6200#35 | global(StartEndBios,AR6200,1); !global(NeeraRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,1); global(NeeraBio,GLOBAL,0); inparty; or | textscreen neerad1 | - | depende de inparty, or |
| ar6200#36 | global(StartEndBios,AR6200,1); global(NeeraRomanceActive,GLOBAL,2); global(PlayerChoseEssence,GLOBAL,0); global(NeeraBio,GLOBAL,0); inparty | textscreen neerad2 | - | depende de inparty |
| ar6200#37 | global(StartEndBios,AR6200,1) | endcredits | disparou |  |

## de mod (374)

| Roteiro e bloco | Espera | Faz | Em jogo | Motivo |
|---|---|---|---|---|
| amasana#5 | global(MayorCutscene,AR5500,0); detect; range | startcutscene cut212a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| amcler01#1 | global(AMTemplePlotFight,AR5500,0); global(PriestMonkCutScene,AR5500,0); detect | startcutscene amprmk | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ammayor#3 | global(MayorCutscene,AR5500,0); detect; range | startcutscene cut212a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ammerc04#3 | global(MayorCutscene,AR5500,0); detect; range | startcutscene cut212a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ammonk01#1 | amcler01 vivo; global(AMTemplePlotFight,AR5500,0); global(PriestMonkCutScene,AR5500,0); detect | startcutscene amprmk2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bainvi#0 | global(BA_START_SCENE,MYAREA,0); !actuallyincombat; detect; range; xpgt | startcutscene cutba01 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2921 | global(PlayEndCredits,GLOBAL,1) | startcutscene cut101a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2923 | global(CutTest,GLOBAL,1) | startcutscene cuttest | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2924 | global(ScreenTest,GLOBAL,1) | textscreen scene01 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2925 | global(ScreenTest,GLOBAL,2) | textscreen scrtxt01 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2926 | global(ScreenTest,GLOBAL,3) | textscreen scrtxt02 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2927 | global(ScreenTest,GLOBAL,4) | textscreen scrtxt03 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2928 | global(ScreenTest,GLOBAL,5) | textscreen scrtxt04 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2929 | global(ScreenTest,GLOBAL,6) | textscreen scrtxt05 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#2981 | globalgt(KPRevolt,GLOBAL,9); global(RoenalControl,GLOBAL,0); globallt(KeepPlot,GLOBAL,12) | startcutscene cut32n | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur#3146 | global(CDLetterCheckscrl2z,GLOBAL,1); global(CHAPTER,GLOBAL,3); !actuallyincombat | incrementchapter chptxt4 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur25#3127 | global(CDLetterCheckscrl2z,GLOBAL,1); global(CHAPTER,GLOBAL,3); !actuallyincombat | incrementchapter chptxt4 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| baldur25#3180 | globalgt(KPRevolt,GLOBAL,9); global(RoenalControl,GLOBAL,0); globallt(KeepPlot,GLOBAL,12) | startcutscene cut32n | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcentbtl#0 | nada | startcutscene bcbtlprp; startcutscene bcclgate | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcgatjmp#0 | nada | startcutscene bcjmpall | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcgotowy#0 | nada | startcutscene bcptyfol; startcutscene bcwargtj; startcutscene bcluawyl | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bchjoban#1 | nada | startcutscene bchjolve | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bchjolve#2 | nada | startcutscene bcwylsnd | - | passo de cena; quem a comeca: bchjoban#1 |
| bcluawyl#0 | nada | startcutscene idlu9201 | - | passo de cena; quem a comeca: bcgotowy#0 |
| bcptyent#0 | nada | startcutscene bcptygte; startcutscene bcwargte | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcptylve#0 | nada | startcutscene bcwarhme | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcscut1a#0 | nada | startcutscene bctntfc1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcscut1d#0 | nada | startcutscene bctntfc1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcscut2a#0 | nada | startcutscene bctntfc2; startcutscene bcseetlk | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcscut2d#0 | nada | startcutscene bctntfc2; startcutscene bcscut4 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcscut3#0 | nada | startcutscene bctntfc3 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bcscut4#0 | nada | startcutscene bctntfc3 | - | passo de cena; quem a comeca: bcscut2d#0 |
| bcwylsnd#0 | nada | startcutscene bcwyllve | - | passo de cena; quem a comeca: bchjolve#2 |
| bdbaldur#2926 | switch | startcutscene d_sdd117 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdbaldur#2970 | global(CDLetterCheckscrl2z,GLOBAL,1); global(CHAPTER,GLOBAL,3); !actuallyincombat | incrementchapter chptxt4 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdbftele#2 | clicked; name; partyhasitem; range | startcutscene bdcut24 | - | depende do jogador: pisar, clicar ou abrir |
| bdbftele#3 | clicked; name; partyhasitem; range | startcutscene bdcut24a | - | depende do jogador: pisar, clicar ou abrir |
| bdboarb#0 | globallt(bd_plot,global,295); isoverme | startcutscene bdcut28 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdboarb2#0 | global(bd_plot,global,280); global(bd_bridge_plot,bd2000,2); isoverme; nexttriggerobject; or | startcutscene bdcut26 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdc205ad#0 | nada | startcutscene bdc205bc | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdc205ae#0 | nada | startcutscene bdc205bc | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdc205bd#0 | nada | startcutscene bdc205cb | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdc205be#0 | nada | startcutscene bdc205cb | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdc205cc#0 | nada | startcutscene bdc205db | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdcook#4 | global(SDD705_PANIC,GLOBAL,1) | startcutscene bdsdd705 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdcut08#4 | nada | startcutscene bdcut09 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdcut09#1 | nada | startcutscene bdcut09a | - | passo de cena; quem a comeca: bdcut08#4, cutskip#1 |
| bdcut17#0 | nada | startcutscene bdcut17b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdcut17b#0 | globallt(bd_cut17b_cycle,bd1000,10); !nearlocation | startcutscene bdcut17b | - | passo de cena; quem a comeca: bdcut17#0, bdcut17b#0 |
| bdcut24a#1 | global(BD_bridgefort_plot,global,11); global(BD_bridgefort_plot,global,13); or | startcutscene bdcut27 | - | passo de cena; quem a comeca: bdbftele#3 |
| bdcut24a#2 | global(bd_bridgefort_plot,global,22); global(bd_bridgefort_plot,global,23); global(bd_bridgefort_plot,global,25); or | startcutscene bdcut27 | - | passo de cena; quem a comeca: bdbftele#3 |
| bdcut28#2 | globallt(bd_mdd420_ot,bd2000,2); false | startcutscene bdcut28a | - | passo de cena; quem a comeca: bdboarb#0, bdcut28a#15 |
| bdcut28a#15 | nada | startcutscene bdcut28 | - | passo de cena; quem a comeca: bdcut28#2 |
| bdcut59#10 | nada | startcutscene bdcut59a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdcut59a#0 | nada | startcutscene bdcut59b | - | passo de cena; quem a comeca: bdcut59#10, cutskip#1 |
| bdcut60#0 | nada | startcutscene bdcut60x | - | passo de cena; quem a comeca: bddebug#15 |
| bdcut61#20 | nada | chapter 7; incrementchapter chptxt13 | - | passo de cena; quem a comeca: bddebug#16 |
| bddebug#7 | global(bd_debug_move_to_bg,global,1) | chapter 1; startcutscene bdcut00z | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#8 | global(bd_debug_move_to_bg_leave,global,1) | chapter 1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#9 | global(bd_debug_move_to_twc,global,1) | startcutscene bdcut10 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#10 | global(bd_debug_move_to_bf,global,1) | chapter 2; chapter 8; startcutscene bdcut20 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#11 | global(bd_debug_move_to_asc,global,1) | chapter 3; chapter 9 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#12 | global(bd_debug_move_to_dota,global,1) | chapter 4; chapter 10 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#13 | global(bd_debug_move_to_siege,global,1) | chapter 4; chapter 10 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#14 | global(bd_debug_move_to_portal,global,1) | chapter 5; chapter 11 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#15 | global(bd_debug_move_to_dream,global,1) | chapter 6; chapter 12; startcutscene bdcut60 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bddebug#16 | global(bd_debug_move_to_cell,global,1) | chapter 6; chapter 12; startcutscene bdcut61 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdelev01#6 | global(bd_hellevator,global,0); closed; opened; or | startcutscene bdcut55 | - | depende do jogador: pisar, clicar ou abrir |
| bdelev02#0 | global(bd_hellevator,global,0); globalgt(bd_plot,global,569); !numinpartygt; false; isoverme; or; statecheck | startcutscene bdcut55 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdentan2#2 | globaltimerexpired(_TIMER,SDD315,0); !global(BD_SDD315,GLOBAL,99); name | startcutscene bdsdd317 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdexitbf#1 | global(bd_enemy_gone_hostile,bd2000,0); global(bd_bridgefort_plot,global,22); global(bd_bridgefort_plot,global,23); global(bd_bridgefort_plot,global,25); isover | startcutscene bdcut27 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdffdopp#4 | global(BD_CELL_OPEN,BD0116,1); global(BD_PRISONER_TREASURE,BD0116,3); see | startcutscene bdcutdop | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdfugue#6 | morte de bdkherr; global(SDD321,GLOBAL,4); !globaltimernotexpired(_fountain,bd_use,0); global(BD_AREA_HOSTILE,BD5300,0); !range; combatcounter; ifvalidforpartyd | startcutscene bdcut322 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdhellbr#0 | globallt(bd_plot,global,530); range | startcutscene bdcut50 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdkorlas#0 | global(BD_KORLAS_FREED,BD0116,1); allegiance; areacheck | startcutscene bdcutkor | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdlicht#0 | global(BD_DOD_LICH_TRANS,MYAREA,0); isoverme; opened; openstate; or | startcutscene bddltran | - | depende do jogador: pisar, clicar ou abrir |
| bdpill04#1 | global(BD_SDDD13a_PILL,MYAREA,3); global(BD_PILL4_CLICK,MYAREA,1); clicked; nearlocation | startcutscene bdcutpil | - | depende do jogador: pisar, clicar ou abrir |
| bdport01#15 | global(bd_plot,global,495); global(bd_portal_closed,bd4300,0); clicked; or; range; walkedtotrigger | startcutscene bdcut54a | - | depende do jogador: pisar, clicar ou abrir |
| bdportal#3 | global(BD_SDDD13_PORTAL,MYAREA,1); clicked; partyhasitem; range | startcutscene bdphydes | - | depende do jogador: pisar, clicar ou abrir |
| bdrope#0 | global(C#EBG1_ChangeRopeTrigger,MYAREA,2); clicked; nearlocation | startcutscene c#st2bc | - | depende do jogador: pisar, clicar ou abrir |
| bdscry02#0 | nada | startcutscene bdscry07 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdscry03#0 | nada | startcutscene bdscry3a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdscry04#0 | nada | startcutscene bdscry4a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdscry06#0 | nada | startcutscene bdscry07 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bdscry4a#0 | nada | startcutscene bdscry07 | - | passo de cena; quem a comeca: bdscry04#0 |
| bdsddski#2 | global(Chapter,GLOBAL,8); global(bd_sddskie,MYAREA,0); combatcounter; range | startcutscene bdcskie1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bodhi#0 | globallt(AsylumPlot,GLOBAL,4); globalgt(WorkingForBodhi,GLOBAL,0); globallt(Chapter,GLOBAL,17); global(BodhiSlaughtersYou,GLOBAL,0); attackedby | startcutscene cut83a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| bphuba#0 | global(ResistedBaeloth,GLOBAL,1); areacheck; hitby; or | startcutscene cutbp05 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| c#st2so2#0 | areacheck | startcutscene c#st2so2 | - | passo de cena; quem a comeca: c#st2so2#0, c#st2so2#1, c#st2so2#2 |
| c#st2so2#1 | morte de imoen2; global(C#EBG1_MoveImoenStuff,MYAREA,0); !inmyarea; !inpartyallowdead; areacheck | startcutscene c#st2so2 | - | passo de cena; quem a comeca: c#st2so2#0, c#st2so2#1, c#st2so2#2 |
| c#st2so2#2 | imoen2 vivo; global(C#EBG1_MoveImoenStuff,MYAREA,0); !inmyarea; !inpartyallowdead; areacheck | startcutscene c#st2so2 | - | passo de cena; quem a comeca: c#st2so2#0, c#st2so2#1, c#st2so2#2 |
| c#st2so2#3 | global(C#EBG1_MoveImoenStuff,MYAREA,0); areacheck; inmyarea; inpartyallowdead | startcutscene c#st2so2 | - | passo de cena; quem a comeca: c#st2so2#0, c#st2so2#1, c#st2so2#2 |
| c#st2so2#4 | globallt(C#EBG1_MoveImoenStuff,MYAREA,2); areacheck; inmyarea | startcutscene c#st2so2 | - | passo de cena; quem a comeca: c#st2so2#0, c#st2so2#1, c#st2so2#2 |
| c#st2so2#5 | global(C#EBG1_MoveImoenStuff,MYAREA,2); areacheck; inmyarea | startcutscene c#st2so2 | - | passo de cena; quem a comeca: c#st2so2#0, c#st2so2#1, c#st2so2#2 |
| c#st2so2#6 | global(C#EBG1_MoveImoenStuff,MYAREA,3); areacheck | chapter 0; chapter 7; startcutscene bdsodtrn | - | passo de cena; quem a comeca: c#st2so2#0, c#st2so2#1, c#st2so2#2 |
| c#st2sod#0 | nada | startcutscene bdsodtrn | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cacont1#0 | global(HIDE_STATE,MYAREA,0); contains; or | startcutscene cacorcat | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cacont2#0 | global(HIDE_STATE,MYAREA,0); contains; or | startcutscene cacorcat | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cacont3#0 | global(HIDE_STATE,MYAREA,0); contains; or | startcutscene cacorcat | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cacont4#0 | global(HIDE_STATE,MYAREA,0); contains; or | startcutscene cacorcat | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cacont5#0 | global(HIDE_STATE,MYAREA,0); contains; or | startcutscene cacorcat | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cahided#2 | !global(HIDE_STATE,MYAREA,0); global(OPENED_HIDE,MYAREA,0); openstate | startcutscene cahideo | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| capcut01#0 | nada | startcutscene capcut03 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ch1cut01#1 | nada | startcutscene ch1cut02 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ch1cut02#0 | nada | startcutscene ch1cut03 | - | passo de cena; quem a comeca: ch1cut01#1, cutmove1#0 |
| ch1cut04#1 | nada | incrementchapter chptxt1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| chasel3#1 | nada | incrementchapter chptxt1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut01#0 | nada | textscreen scene01; startcutscene cut01a | - | passo de cena; quem a comeca: tele0700#0 |
| cut01a#0 | nada | startcutscene cut01b | - | passo de cena; quem a comeca: cut01#0 |
| cut01b#1 | nada | startcutscene cut01c | - | passo de cena; quem a comeca: cut01a#0 |
| cut01c#1 | nada | startcutscene cut01d | - | passo de cena; quem a comeca: cut01b#1 |
| cut01d#1 | nada | startcutscene cut01e | - | passo de cena; quem a comeca: cut01c#1 |
| cut01e#0 | nada | startcutscene cut01f | - | passo de cena; quem a comeca: cut01d#1 |
| cut01f#0 | nada | startcutscene cut01g | - | passo de cena; quem a comeca: cut01e#0 |
| cut02a#0 | nada | startcutscene cut02b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut02c#1 | nada | startcutscene cut02d | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut03a#0 | nada | startcutscene cut03b | - | passo de cena; quem a comeca: surly#0 |
| cut03b#0 | nada | startcutscene cut03c | - | passo de cena; quem a comeca: cut03a#0 |
| cut04a#0 | nada | startcutscene cut04b | - | passo de cena; quem a comeca: surly#0 |
| cut04b#0 | nada | startcutscene cut04c | - | passo de cena; quem a comeca: cut04a#0 |
| cut100a#0 | nada | movetocampaign tob | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut100b#0 | nada | movetocampaign tob | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut101b#0 | nada | endcredits | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut12a#0 | nada | startcutscene cut12b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut202z#0 | nada | startcutscene cut207a | - | passo de cena; quem a comeca: tp3017a#0 |
| cut207a#0 | nada | startcutscene cut207b | - | passo de cena; quem a comeca: cut202z#0 |
| cut207b#0 | nada | startcutscene cut207c | - | passo de cena; quem a comeca: cut207a#0 |
| cut21b#0 | nada | startcutscene cut21c | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut22a#0 | nada | startcutscene cut22b | - | passo de cena; quem a comeca: golem#8 |
| cut241a#0 | nada | startcutscene cut241b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut248a#0 | nada | chapter 22; textscreen chptxt22 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut27a#0 | nada | startcutscene cut27b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut41c#0 | nada | textscreen scrtxt01; incrementchapter | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut41d#0 | nada | textscreen scrtxt02; incrementchapter | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut41f#0 | nada | textscreen scrtxt04 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut41q#0 | nada | textscreen scrtxt05 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut44aa#0 | nada | startcutscene cut44d | - | passo de cena; quem a comeca: dwbush#0 |
| cut44s#0 | nada | startcutscene cut44s2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut49b#0 | nada | startcutscene cut49c | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut60b#0 | nada | startcutscene cut60c | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut60c#0 | nada | startcutscene cut59a | - | passo de cena; quem a comeca: cut60b#0 |
| cut68c#0 | nada | startcutscene cut68d | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cut74a#0 | nada | startcutscene cut73a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cutckeep#0 | nada | incrementchapter chptxt6 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cutd1#0 | nada | textscreen scene01; startcutscene cutd1a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cutd1a#0 | nada | startcutscene cutd1b | - | passo de cena; quem a comeca: cutd1#0 |
| cutd1b#1 | nada | startcutscene cutd1c | - | passo de cena; quem a comeca: cutd1a#0 |
| cutd1c#1 | nada | startcutscene cutd1d | - | passo de cena; quem a comeca: cutd1b#1 |
| cutd1d#1 | nada | startcutscene cutd1e | - | passo de cena; quem a comeca: cutd1c#1 |
| cutd1e#0 | nada | startcutscene cutd1f | - | passo de cena; quem a comeca: cutd1d#1 |
| cutd1f#0 | nada | startcutscene cutd1g | - | passo de cena; quem a comeca: cutd1e#0 |
| cutmove1#0 | global(BD_CUTSKIP_AREA_MOVE,GLOBAL,1) | startcutscene ch1cut02 | - | passo de cena; quem a comeca: cutskip1#1 |
| cutskip#1 | cutscenebroken; switch | startcutscene cutmove; startcutscene bdcut42; startcutscene bdcut09; startcutscene bdcut61t; startcutscene bdcut59a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cutskip1#1 | cutscenebroken; switch | startcutscene cutmove1; incrementchapter chptxt1; startcutscene cutmove2; startcutscene cutmove3 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cutskip2#1 | cutscenebroken; switch | startcutscene cut01g; incrementchapter; startcutscene cut41a; startcutscene cut41b; startcutscene movie04c | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| cyhangt#0 | global(AR9700_HANGING_MAN,GLOBAL,0); entered | startcutscene cyhangc | - | depende do jogador: pisar, clicar ou abrir |
| cyhoblve#0 | nada | startcutscene cyhrpamb; startcutscene cgptfcen; startcutscene cgptfcen | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| davcut01#0 | nada | incrementchapter chptxt5 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| digcut01#0 | nada | startcutscene digcut02 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dorn#54 | global(OHD_ritual,OH5120,6); global(OHD_ritual_azothet,OH5120,1); !areatype; areacheck; range | startcutscene ohdcut8b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dorn#55 | global(OHD_ritual,OH5120,6); global(OHD_ritual_urgothoz,OH5120,1); !areatype; areacheck; range | startcutscene ohdcut8a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dorn#56 | global(OHD_ritual_postazothet,OH5120,1); !areatype | startcutscene ohdcut9h | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dorn25#11 | global(OHD_playerkillstree,OH5500,4); !areatype | startcutscene ohdptree | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dorn25#27 | global(OHD_inscribed_dorn,GLOBAL,2); globaltimerexpired(scribed_dorn_timer,OHD_in,0); !areatype; combatcounter; ifvalidforpartydialog | startcutscene ohddorn1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dudopent#0 | global(GATE_OPEN,MYAREA,0); openstate | startcutscene dudopenc | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dulurtlk#3 | global(LUREMASTER_CUTSCENE,MYAREA,0); !allegiance; see | startcutscene dulurcut | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dulurtlk#5 | luremaster vivo; hplt; see | startcutscene dulurend | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dutrigm#1 | entered | startcutscene dutrapc | - | depende do jogador: pisar, clicar ou abrir |
| dutrigm#2 | opened | startcutscene dutrapc | - | depende do jogador: pisar, clicar ou abrir |
| dwbush#0 | global(trig1,AR2400,0); isoverme | startcutscene cut44aa | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| dwspawn1#0 | global(PlayerLooksLikeDrow,GLOBAL,0); global(spawnDrow1,AR2100,0); isoverme | startcutscene cut44a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| eebelhi1#1 | !global(IWDEET_IWD1_COMPLETE,GLOBAL,1); hplt | startcutscene eebelkil | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| eeendct3#0 | nada | startcutscene eecrnatk; startcutscene eeendct4 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| eeendct4#0 | nada | startcutscene eecrnmve | - | passo de cena; quem a comeca: eeendct3#0 |
| eeendct5#0 | nada | startcutscene eebgnbtl | - | passo de cena; quem a comeca: eepoqcng#0 |
| eeevetpl#1 | global(EVERARD_IN_TEMPLE,GLOBAL,0) | startcutscene eeevect0 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| eepomabi#0 | pomabr vivo; global(POMAB_SPOKE,MYAREA,0) | startcutscene eepomabt | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| eepoqcng#0 | nada | startcutscene eeendct5 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| eepoqct1#0 | nada | startcutscene eecrnent | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ehhrothm#0 | nada | startcutscene idua2000 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| endch4#0 | morte de davaeorn; global(Chapter,GLOBAL,4); entered | incrementchapter chptxt5 | - | depende do jogador: pisar, clicar ou abrir |
| endcrd#0 | clicked; entered; or | endcredits | - | depende do jogador: pisar, clicar ou abrir |
| ffactor1#4 | global(PlayStarted,AR0510,0); !see; allegiance; combatcounter; see | startcutscene cut15a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| fgface#0 | global(Slayer10,GLOBAL,2); clicked; range | startcutscene cut72a | - | depende do jogador: pisar, clicar ou abrir |
| finmel01#5 | global(FinalFight,AR6200,5); hplt | startcutscene cut233f | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| finmel01#6 | global(FinalFight,AR6200,7); hplt | startcutscene cut233g | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| fsspirit#0 | global(StartSpiritMaze,AR3019,0); global(SpiritRoom,GLOBAL,0); clicked; combatcounter; partyhasitem; range | startcutscene scut01 | - | depende do jogador: pisar, clicar ou abrir |
| garren#5 | global(FollowedGarren,GLOBAL,1); global(DomainAlreadyTeleported,LOCALS,0); globallt(DomainPaladinBattle,GLOBAL,4) | startcutscene cut21a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| garren#6 | global(DomainPaladinBattle,GLOBAL,3); gender | startcutscene cut20a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| garren#8 | global(DomainPaladinBattle,GLOBAL,3); gender | startcutscene cut20b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| golem#8 | global(GolemCreate,AR0411,3); global(PowerFurnace,GLOBAL,3); clicked; range | startcutscene cut22a | - | depende do jogador: pisar, clicar ou abrir |
| gorf#10 | morte de mazzy; global(GorfSurlyFight,AR0406,2) | startcutscene cut16b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| hexxa25d#0 | global(OHH_korkorran,GLOBAL,1); global(OHH_final,GLOBAL,0); !areacheck; inparty | startcutscene ohhfin1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ildragon#0 | global(GEM_ACTIVE,GLOBAL,0); hp | startcutscene ildrgdie | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ildrgatk#0 | nada | startcutscene ilwngbuf | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ildrgdie#0 | nada | startcutscene ildrgpan; startcutscene ilgemvew | - | passo de cena; quem a comeca: ildragon#0 |
| ilentgol#0 | global(GOLEM_FOLLOW_PARTY,MYAREA,1); !nearlocation | startcutscene ilgolwrp | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ilenttrg#0 | global(GOLEM_HOSTILE,MYAREA,0); entered | startcutscene ilgolenm | - | depende do jogador: pisar, clicar ou abrir |
| ilgemtrg#0 | global(GEM_TRIGGERED,MYAREA,0); opened | startcutscene ilgemeff | - | depende do jogador: pisar, clicar ou abrir |
| ilgemtrg#1 | global(GEM_TRIGGERED,MYAREA,0); unlocked | startcutscene ilgemeff | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| illairdr#1 | morte de id9600_golem_1; morte de id9600_golem_2; !global(ILLAIRDR_INACTIVE,MYAREA,1); global(OPEN_ENTERANCE,MYAREA,0) | startcutscene ildoorct | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| isloff#0 | nada | textscreen isloff | - | passo de cena; quem a comeca: ship#0 |
| islon#0 | nada | textscreen islon | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| itabport#0 | morte de abazigal; walkedtotrigger | startcutscene cut227a | - | depende do jogador: pisar, clicar ou abrir |
| itfpool1#1 | morte de finsol02; !globaltimernotexpired(imer,Pool1T,0); global(Pool1Active,AR6200,0); walkedtotrigger | startcutscene cut233b | - | depende do jogador: pisar, clicar ou abrir |
| itfpool2#1 | morte de finsol03; !globaltimernotexpired(imer,Pool2T,0); global(Pool2Active,AR6200,0); walkedtotrigger | startcutscene cut233c | - | depende do jogador: pisar, clicar ou abrir |
| itfpool3#1 | morte de finsol03; !globaltimernotexpired(imer,Pool3T,0); global(Pool3Active,AR6200,0); walkedtotrigger | startcutscene cut233d | - | depende do jogador: pisar, clicar ou abrir |
| itfsealb#0 | global(EnteredAR3020,GLOBAL,0); walkedtotrigger | startcutscene cut211a | - | depende do jogador: pisar, clicar ou abrir |
| itfsealb#1 | global(EnteredAR3020,GLOBAL,1); walkedtotrigger | startcutscene cut202ze | - | depende do jogador: pisar, clicar ou abrir |
| itheads#0 | global(ClickedHeads,AR4000,0); clicked | startcutscene cut204a | - | depende do jogador: pisar, clicar ou abrir |
| itportal#0 | morte de gorsta01; morte de gorsta02; morte de gorsta03; morte de gorsta04; morte de gorsta05; morte de gorsta06; morte de gorsta07; morte de gorsta08; morte de | startcutscene cut202q | - | depende do jogador: pisar, clicar ou abrir |
| itportal#1 | morte de gorsta01; morte de gorsta02; morte de gorsta07; morte de gorsta08; morte de gorsta09; morte de gorsta10; !globaltimernotexpired(ce3003Timer,Entran,0);  | startcutscene cut202q | - | depende do jogador: pisar, clicar ou abrir |
| itpplane#0 | global(LeavingPocketPlane,AR4500,0); globalgt(GavePocketPlane,GLOBAL,0); !globaltimernotexpired(red,Trigge,0); walkedtotrigger | startcutscene cut220a | - | depende do jogador: pisar, clicar ou abrir |
| itpplane#3 | global(LeavingPocketPlane,AR4500,1); globalgt(GavePocketPlane,GLOBAL,0); !globaltimernotexpired(red,Trigge,0); walkedtotrigger | startcutscene cut221a | - | depende do jogador: pisar, clicar ou abrir |
| k#cutbp2#0 | nada | textscreen bpenda; chapter 0 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| k#telbgt#160 | nada | movetocampaign soa | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| kehobrak#0 | global(HOBART_TRANSFORM,MYAREA,0); allegiance | startcutscene kerakrev | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| keldorn#14 | peony vivo; maria vivo; leona vivo; vesper vivo; !global(MariaFight,LOCALS,2); global(TalkedPeony,LOCALS,0); !allegiance; !areatype; inparty; see | startcutscene cut19a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ketrdoor#0 | global(RINGLUR_FOUND,MYAREA,0); partyhasitem | startcutscene keenddor | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| kryll#1 | allegiance; numberoftimestalkedto; range | startcutscene cutdn2a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ldpoque1#1 | global(DONE_HERE,LOCALS,0); hppercentlt | startcutscene ldpoquec | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| lwalpend#0 | nada | startcutscene lwfcedor | - | passo de cena; quem a comeca: lwalpkil#0 |
| lwalpkil#0 | nada | startcutscene lwpfcrnd; startcutscene lwfcedor; startcutscene lwpfcrnd; startcutscene lwfcedor; startcutscene lwfcealp; startcutscene lwalpend; startcutscene lwfcealp; startcutscene lwfcealp; startcutscene lwfcealp | - | passo de cena; quem a comeca: lwwmovd1#6 |
| lwkieran#32 | global(CDGloom,MYAREA,2) | startcutscene cdgloom | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| lwprvesc#0 | nada | startcutscene lwprvfol | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| lwprvfnd#6 | nada | startcutscene lwprvfce | - | passo de cena; quem a comeca: lwpurv5#1 |
| lwpurv5#1 | global(THURLOW_MURDER,GLOBAL,0); global(BODY_COUNT,GLOBAL,4); see | startcutscene lwprvfnd | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| lwwmovd1#6 | nada | startcutscene lwalpkil | - | passo de cena; quem a comeca: wizwar1#0, wizwar4#0 |
| machine#1 | global(Cauldron,AR1008,1); clicked; range | startcutscene cut84a | - | depende do jogador: pisar, clicar ou abrir |
| mazzy#5 | morte de gorf; global(GorfSurlyFight,AR0406,2); !areatype | startcutscene cut16b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| movie01#0 | global(Movie01,AR0311,1); clicked | textscreen scene02; startcutscene movie01a | - | depende do jogador: pisar, clicar ou abrir |
| movie03a#0 | nada | startcutscene movie03c | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| movie03b#0 | nada | startcutscene movie03d | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| movie03c#1 | nada | startcutscene cut41a | - | passo de cena; quem a comeca: movie03a#0 |
| movie03d#1 | nada | startcutscene cut41b | - | passo de cena; quem a comeca: movie03b#0 |
| movie04#0 | entered | startcutscene movie04a | - | depende do jogador: pisar, clicar ou abrir |
| movie04#1 | clicked; partyhasitem; range | startcutscene movie04a | - | depende do jogador: pisar, clicar ou abrir |
| movie04a#0 | nada | startcutscene movie04b | - | passo de cena; quem a comeca: movie04#0, movie04#1 |
| movie04b#0 | nada | startcutscene movie04c | - | passo de cena; quem a comeca: movie04a#0 |
| movie04c#0 | nada | incrementchapter; textscreen scrtxt07 | - | passo de cena; quem a comeca: cutskip2#1, movie04b#0 |
| neera#8 | !global(OHN_ENTER_REFUGE,GLOBAL,2); global(OHN_REFUGE_SCENE,LOCALS,0); !areatype; areacheck; ifvalidforpartydialog; see | startcutscene ohncut04 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| neera25d#0 | global(OHN_TOB_PLOT,GLOBAL,4); areacheck; or; timegt; timelt | startcutscene ohncut12 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| neera25d#1 | global(OHN_TOB_PLOT,GLOBAL,4); areacheck; timegt; timelt | startcutscene ohncut12 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| o_4001a#0 | nada | startcutscene iwa4001a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohbcut51#0 | nada | startcutscene ohbcut03 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohbdorma#0 | global(OHB_NAJIM,GLOBAL,1); hppercentlt | startcutscene ohbcut11 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohbmort#0 | global(OHB_SPELLS_NOT_ALLOWED,LOCALS,0); range | startcutscene ohbcut04 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohbplot#7 | global(OHB_GLENDA,GLOBAL,0); globalgt(OHB_LAST_BATTLE,GLOBAL,104); range | startcutscene ohbcut16 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohbpost#8 | global(OHB_START_BATTLE,GLOBAL,1) | startcutscene | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohbtrg01#0 | global(OHB_FOOD_FIGHT,MYAREA,2); isoverme | startcutscene ohbcut06 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohbvic01#1 | global(ohb_cutscene_exit,global,1) | startcutscene ohbcutex | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohbwing2#0 | global(OHB_WARN,GLOBAL,1); !statecheck; detect; numberoftimestalkedto | startcutscene ohbcut55 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdazoth#2 | global(OHD_ritual,OH5120,8); hplt | startcutscene ohdcut9b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdazoth#3 | global(OHD_ritual,OH5120,11); hplt | startcutscene ohdcut9f | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdtelw#2 | global(OHD_Telwyn_Slapped,LOCALS,1); global(OHD_Telwyn_Slapped,LOCALS,2); global(OHD_Telwyn_Slapped,LOCALS,3); or | startcutscene ohdcut3b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdtelw#3 | global(OHD_Telwyn_Slapped,LOCALS,99) | startcutscene ohdcut3a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdtelw#7 | global(TempleShout0901,GLOBAL,2); openstate | startcutscene ohdcut03 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdtread#2 | global(OHD_START_TREAD2,OH5100,0); hppercentlt | startcutscene ohdcut07 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdugoth#2 | global(OHD_ritual,OH5120,8); hplt | startcutscene ohdcut9a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdugoth#3 | global(OHD_ritual,OH5120,16); hplt | startcutscene ohdcut9e | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohdyarrg#1 | global(OHD_xach_alive,OH5200,1); global(OHD_xachkillsyarrow,OH5200,0); isoverme | startcutscene ohdcut12 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhchal#1 | global(OHH_kichichallenge,OH7100,3); clicked; range | startcutscene ohhcut07 | - | depende do jogador: pisar, clicar ou abrir |
| ohhfak#19 | global(OHH_hexxat,OH7000,0); !areatype; range; see | startcutscene ohhcut02 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhfdawn#0 | global(OHH_FALSE_DAWN,OH7000,0); global(OHH_HexBarrier,OH7000,2); !hasitemequipedreal; hasitem; inparty; isoverme | startcutscene ohhcut4b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhfdawn#1 | global(OHH_FALSE_DAWN,OH7000,0); global(OHH_HexBarrier,OH7000,2); !hasitem; !hasitemequipedreal; inparty; isoverme | startcutscene ohhcut4b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhfdawn#2 | global(OHH_FALSE_DAWN,OH7000,0); global(OHH_HexBarrier,OH7000,2); hasitemequipedreal; inparty; isoverme | startcutscene ohhcut4c | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhfdawn#3 | hexxat vivo; global(OHH_cloakmissing,OH7000,2); global(OHH_FALSE_DAWN,OH7000,0); global(OHH_HexBarrier,OH7000,2); !allegiance; !inparty; isoverme; partyhasitem | startcutscene ohhcut4a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhkork#0 | hexxat vivo; global(OHH_KorkorranDeath,LOCALS,0); detect; hplt; ifvalidforpartydialog; or | startcutscene ohhcutkl | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhkork#1 | morte de hexxat; global(OHH_KorkorranDeath,LOCALS,0); !detect; hplt; or | startcutscene ohhcutkd | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhkork#3 | global(OHH_hexxatmortal,GLOBAL,1) | startcutscene ohhmortl | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhkork#5 | global(OHH_cabkorkleave,GLOBAL,1); global(leave,LOCALS,0) | startcutscene ohhfin2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohhtmbhx#0 | global(OHH_Sleeper,OH7000,0); clicked; range | startcutscene ohhcut02 | - | depende do jogador: pisar, clicar ou abrir |
| ohhtmbwk#0 | global(OHH_Tombwalking,AR0811,2); global(OHH_cabrina,GLOBAL,0); clicked; range | startcutscene ohhcut01 | - | depende do jogador: pisar, clicar ou abrir |
| ohnbridg#0 | global(OHN_BRIDGE_NEERA,OH6000,0); global(OHN_BRIDGE_CLEAR,OH6000,0); inparty; range | startcutscene ohncut03 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohngncap#0 | ohngnel1 vivo; ohngnel2 vivo; global(OHN_GNOLL_SCENE,LOCALS,0); !statecheck; detect; see | startcutscene ohncut40 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohnmeret#0 | global(OHN_MER_INTRO,LOCALS,0); global(UV_NEERA_CENA,AR0500,1); areacheck; detect; or | startcutscene ohncut01 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ohrssm01#0 | rasaad vivo; global(OHRCUT01,AR2000,0); range | startcutscene ohrcut01 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| pc_5200a#0 | nada | startcutscene iwa5200a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| pirmur04#2 | global(SleepingPotionPlot,GLOBAL,2); detect | startcutscene cut46c | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#0 | globaltimerexpired(ream1,ImoenD,0); global(HadImoenDream1,GLOBAL,0); globallt(Chapter,GLOBAL,16) | startcutscene cut28a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#1 | globalgt(DrowTalk,GLOBAL,3); global(HadSlayerDream,GLOBAL,0); globalgt(AsylumPlot,GLOBAL,54) | startcutscene cut49a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#2 | globaltimerexpired(am1,JonDre,0); global(HadJonDream1,GLOBAL,0); globallt(Chapter,GLOBAL,16) | startcutscene cut67a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#3 | globaltimerexpired(am2,JonDre,0); global(HadJonDream2,GLOBAL,0); globallt(Chapter,GLOBAL,16) | startcutscene cut69a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#4 | globaltimerexpired(meDream1,Ellesi,0); global(HadEllesimeDream1,GLOBAL,0) | startcutscene cut68a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#6 | globalgt(chapter,global,7); globallt(chapter,global,13); !globaltimernotexpired(am_timer,bd_dre,0); global(bd_ddd,global,0) | startcutscene bdddd1a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#7 | globalgt(chapter,global,8); globallt(chapter,global,13); !globaltimernotexpired(am_timer,bd_dre,0); global(bd_ddd,global,1) | startcutscene bdddd2a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#8 | globalgt(chapter,global,9); globallt(chapter,global,13); !globaltimernotexpired(am_timer,bd_dre,0); global(bd_ddd,global,2) | startcutscene bdddd3a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#9 | globalgt(chapter,global,10); globallt(chapter,global,13); !globaltimernotexpired(am_timer,bd_dre,0); global(bd_ddd,global,3) | startcutscene bdddd4a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#10 | globalgt(bd_jail_visitors,bd0104,11); globallt(bd_plot,global,615); areacheck | startcutscene bdcut64 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| player1d#11 | globaltimerexpired(meDream2,Ellesi,0); global(HadEllesimeDream2,GLOBAL,0) | startcutscene cut70a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ppjon#0 | global(AsylumPlot,GLOBAL,20); global(PPJonRevealed,GLOBAL,0); inparty | startcutscene u!cut41g | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ppjon#1 | global(AsylumPlot,GLOBAL,20); global(PPJonRevealed,GLOBAL,0); !inparty | startcutscene cut41g | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ppjon#2 | global(AsylumPlot,GLOBAL,20) | startcutscene cut41g | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ppjon#3 | global(HostileIn,AR1515,1); areacheck | startcutscene cut41g | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ppjoye2#1 | global(DaceCutScene,GLOBAL,0); detect; range | startcutscene cut75a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ptbalth#0 | global(BalthazarEncounter,AR5505,0); isoverme | startcutscene cut242a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ptgorion#0 | global(StartedGorionCutscene,AR5202,0); range | startcutscene cut218a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| rasaad_#16 | globaltimerexpired(OON_AMBUSH,DARK_M,0); global(DARK_MOON_AMBUSH_START,LOCALS,0); global(RASAAD_PLOT,GLOBAL,2); !areatype; areacheckobject | startcutscene cutrs1b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| rebelfgt#2 | morte de sahkng01; morte de sahcpt01; morte de sahgrd01; morte de sahgrd02; morte de sahbar03; global(RebelsAttack,AR2300,1); globaltimerexpired(Attack,Prince,0 | startcutscene cut41z | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| saerk1#0 | anomen vivo; global(AnomenDecide,GLOBAL,2); global(FirstSaerkPlot,AR0505,0); inpartyallowdead; isoverme | startcutscene cut05a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| sarcol02#0 | global(MistressTalk,AR5010,0); detect | startcutscene cut230a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| scarcut#2 | nada | startcutscene scarcut2 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| scmdoort#0 | global(9502_DOOR_OPEN,MYAREA,0); entered; or; partyhasitem | startcutscene scmdoorc | - | depende do jogador: pisar, clicar ou abrir |
| seworo01#0 | sewdue01 vivo; global(SewerCutScene,AR5013,0); detect | startcutscene cut247a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| ship#0 | morte de kaishwlf; global(DMWWNoKillKaishas,GLOBAL,1); clicked; or; partyhasitem | startcutscene isloff | - | depende do jogador: pisar, clicar ou abrir |
| simmeon#0 | !global(sim_combat,BG0900,1); detect | startcutscene cutdn3a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| st_1000a#0 | nada | startcutscene iwa1000a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| st_1100a#0 | nada | startcutscene iwa1100a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| st_1200a#0 | nada | startcutscene iwa1200a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| st_1200b#0 | nada | startcutscene iwa1200b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| stcut222#0 | global(INFORMPLOTCUTACTIVE,GLOBAL,0); detect | startcutscene cut222a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| suelfw9#3 | global(Scene2,AR2800,0); global(Scene2b,AR2800,0); detect; see | startcutscene cut65a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| suelfw9#4 | global(Scene2,AR2800,0); global(Scene2b,AR2800,1); detect; see | startcutscene cut65b | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| suelhan#1 | global(TalkedToElhan,AR2800,1) | startcutscene cut66a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| surly#0 | global(SurlyFight,AR0406,1) | startcutscene cut03a; startcutscene cut04a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| surly#1 | global(GorfSurlyFight,AR0406,1) | startcutscene cut16a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| sustatue#0 | global(CDNoRepeat,AR2803,0); contains | startcutscene cut54a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| tele0700#0 | clicked; range | startcutscene cut01 | - | depende do jogador: pisar, clicar ou abrir |
| tp3000a#0 | partyhasitem; walkedtotrigger | startcutscene cut202b | - | depende do jogador: pisar, clicar ou abrir |
| tp3000b#0 | partyhasitem; walkedtotrigger | startcutscene cut202r | - | depende do jogador: pisar, clicar ou abrir |
| tp3000c#0 | partyhasitem; walkedtotrigger | startcutscene cut202u | - | depende do jogador: pisar, clicar ou abrir |
| tp3000d#0 | partyhasitem; walkedtotrigger | startcutscene cut202y | - | depende do jogador: pisar, clicar ou abrir |
| tp3000e#0 | partyhasitem; walkedtotrigger | startcutscene cut202zb | - | depende do jogador: pisar, clicar ou abrir |
| tp3000f#0 | partyhasitem; walkedtotrigger | startcutscene cut202zf | - | depende do jogador: pisar, clicar ou abrir |
| tp3001a#0 | partyhasitem; walkedtotrigger | startcutscene cut202a | - | depende do jogador: pisar, clicar ou abrir |
| tp3001b#0 | walkedtotrigger | startcutscene cut202p | - | depende do jogador: pisar, clicar ou abrir |
| tp3003#0 | partyhasitem; walkedtotrigger | startcutscene cut202c | - | depende do jogador: pisar, clicar ou abrir |
| tp3003b#0 | walkedtotrigger | startcutscene cut202c | - | depende do jogador: pisar, clicar ou abrir |
| tp3003c#0 | walkedtotrigger | startcutscene cut202c | - | depende do jogador: pisar, clicar ou abrir |
| tp3004#0 | walkedtotrigger | startcutscene cut202d | - | depende do jogador: pisar, clicar ou abrir |
| tp3005#0 | walkedtotrigger | startcutscene cut202e | - | depende do jogador: pisar, clicar ou abrir |
| tp3006#0 | walkedtotrigger | startcutscene cut202f | - | depende do jogador: pisar, clicar ou abrir |
| tp3007#0 | walkedtotrigger | startcutscene cut202g | - | depende do jogador: pisar, clicar ou abrir |
| tp3008#0 | walkedtotrigger | startcutscene cut202h | - | depende do jogador: pisar, clicar ou abrir |
| tp3009#0 | walkedtotrigger | startcutscene cut202i | - | depende do jogador: pisar, clicar ou abrir |
| tp3010#0 | walkedtotrigger | startcutscene cut202j | - | depende do jogador: pisar, clicar ou abrir |
| tp3011#0 | walkedtotrigger | startcutscene cut202k | - | depende do jogador: pisar, clicar ou abrir |
| tp3011b#0 | partyhasitem; walkedtotrigger | startcutscene cut202s | - | depende do jogador: pisar, clicar ou abrir |
| tp3012#0 | walkedtotrigger | startcutscene cut202l | - | depende do jogador: pisar, clicar ou abrir |
| tp3013#0 | walkedtotrigger | startcutscene cut202m | - | depende do jogador: pisar, clicar ou abrir |
| tp3014#0 | walkedtotrigger | startcutscene cut202n | - | depende do jogador: pisar, clicar ou abrir |
| tp3014b#0 | walkedtotrigger | startcutscene cut202zg | - | depende do jogador: pisar, clicar ou abrir |
| tp3015#0 | walkedtotrigger | startcutscene cut202o | - | depende do jogador: pisar, clicar ou abrir |
| tp3016#0 | walkedtotrigger | startcutscene cut202q | - | depende do jogador: pisar, clicar ou abrir |
| tp3016b#0 | partyhasitem; walkedtotrigger | startcutscene cut202t | - | depende do jogador: pisar, clicar ou abrir |
| tp3016c#0 | partyhasitem; walkedtotrigger | startcutscene cut202w | - | depende do jogador: pisar, clicar ou abrir |
| tp3017a#0 | global(Portal3017Used,AR3015,0); partyhasitem; walkedtotrigger | startcutscene cut202z | - | depende do jogador: pisar, clicar ou abrir |
| tp3017a#1 | global(Portal3017Used,AR3015,1); partyhasitem; walkedtotrigger | startcutscene cut202v | - | depende do jogador: pisar, clicar ou abrir |
| tp3017b#0 | partyhasitem; walkedtotrigger | startcutscene cut202x | - | depende do jogador: pisar, clicar ou abrir |
| tp3017c#0 | walkedtotrigger | startcutscene cut202zd | - | depende do jogador: pisar, clicar ou abrir |
| tp3019#0 | global(StairButton,GLOBAL,1); walkedtotrigger | startcutscene cut202zc | - | depende do jogador: pisar, clicar ou abrir |
| tp3019b#0 | partyhasitem; walkedtotrigger | startcutscene cut202za | - | depende do jogador: pisar, clicar ou abrir |
| tp3019c#0 | walkedtotrigger | startcutscene cut246a | - | depende do jogador: pisar, clicar ou abrir |
| tp3020#0 | partyhasitem; walkedtotrigger | startcutscene cut202ze | - | depende do jogador: pisar, clicar ou abrir |
| tp6001#0 | partyhasitem; walkedtotrigger | startcutscene cut228a | - | depende do jogador: pisar, clicar ou abrir |
| tp6109#0 | morte de senken01; global(SendaiCutScene1,GLOBAL,0); walkedtotrigger | startcutscene cut236a | - | depende do jogador: pisar, clicar ou abrir |
| tp6109#1 | walkedtotrigger | startcutscene cut236d | - | depende do jogador: pisar, clicar ou abrir |
| tp6110a#0 | morte de senlich; global(SendaiCutScene2,GLOBAL,0); walkedtotrigger | startcutscene cut237a | - | depende do jogador: pisar, clicar ou abrir |
| tp6110a#1 | walkedtotrigger | startcutscene cut237d | - | depende do jogador: pisar, clicar ou abrir |
| tu0015#1 | global(Deactivation0015,TU0015,0) | chapter 1; startcutscene cuttutor | disparou |  |
| udglobe#3 | global(GlobeClick,AR2400,2); global(FreeOrDeadSlave,AR2400,0); clicked; partyhasitem; range | startcutscene cut44ab | - | depende do jogador: pisar, clicar ou abrir |
| udsola01#8 | global(cd_must_summon,LOCALS,1) | startcutscene cut44v | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| uvbpbg1#0 | nada | chapter -1; movetocampaign bg1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| vaelasa#0 | global(SummonDryads,AR1200,1) | startcutscene cut23a | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wizwar1#0 | nada | startcutscene lwwrpcta; startcutscene lwstpasd; startcutscene lwwmovd1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wizwar3#0 | nada | startcutscene lwwrpct1; startcutscene lwfcedor; startcutscene lwpfcrnd | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wizwar4#0 | nada | startcutscene lwwrpct1; startcutscene lwstpasd; startcutscene lwwmovd1 | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wtgcut2#0 | nada | startcutscene wtkerjmp | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wwbill#0 | wwvivi vivo; global(WWBooGone,GLOBAL,1); global(WWBillySeen,GLOBAL,2); global(WWMoveToV,LOCALS,0); !range; areacheck; detect; see | startcutscene wwcut | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wwcall#0 | nada | startcutscene wwcall2 | - | passo de cena; quem a comeca: wwelle#7 |
| wwelle#6 | global(WWFightElle,GLOBAL,0); attackedby | startcutscene wwctel | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wwelle#7 | global(WWFightElle,GLOBAL,1); global(WWBodyGuard,LOCALS,0) | startcutscene wwcall | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wwvivi#4 | global(WWFightIsOn,GLOBAL,1); !global(WWThugFight,GLOBAL,1); hppercentlt | startcutscene wwover | - | roteiro de criatura ou do jogo todo, fora do disparo por area |
| wwvivi#5 | global(WWFightIsOn,GLOBAL,1); hppercentlt; or | startcutscene wwover | - | roteiro de criatura ou do jogo todo, fora do disparo por area |

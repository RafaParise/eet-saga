# Desenho de cada magia: a saga e o Icewind Dale (P344)

Gerado por `ferramentas/desenho_da_magia.py`; não editar à mão. Projétil; depois o que se desenha em quem recebe.

**Regra do componente 2340** (folhas olhadas em 29/12/2026): só se troca clarão, que dura até 6 s; o desenho que dura com a magia fica. O específico do Icewind Dale toma o lugar do nosso. O genérico dele, um por escola, toma o lugar do brilho por número; a figura própria da saga (o olho, as asas, a pedra) fica, e o genérico vai junto. Alvo, salvaguarda e chance são os de antes. Projétil: raio, alvos, velocidade e repetições são os nossos, e só a figura vem do Icewind Dale. Figura de área com outro raio entra redimensionada pela razão dos raios, nunca abaixo de 35% (senão não se vê); a coluna de luz do Raio de Sol fica do tamanho dela.

**O que fica como está, e por quê:** tipo de projétil diferente (o dele atinge uma área e o nosso uma pessoa, ou o contrário: trocar mudaria quem é atingido), como em parte dos Dissipar Magia de criatura, na Cadeia de Raios e em Abençoar de item; círculo contra cone (Jato de Cores de criatura, Lança de Ruptura); explosão feita por outro projétil; figura de raio 256 numa área de 2000 (Visão Verdadeira de criatura). Os raios do observador ficam com a figura do observador, porque o Escudo do Observador os reflete pelo número. Flecha de Fogo e Pedra Mágica já têm a mesma figura: só o som ou a marca mudam. Na Nuvem Incendiária vêm as peças e a figura, sem o segundo projétil dela. A lista por par sai em `desenhos_do_iwd.py conferir`.

| Magia | Arquivo | No IWD | Situação | Na saga | No Icewind Dale | Falta |
|---|---|---|---|---|---|---|
| Abençoar | sppr101 | sppr101 | diferente | uvpr005; blessh | idpro236; blessh |  |
| Abrir | spwi207 | spwi207 | diferente | sparklbl; alterh | nenhum; alterh |  |
| Absorção de Feitiço | spwi618 |  | sem par | nenhum; toque 14 |  |  |
| Absorção de Feitiço | spwi802 |  | sem par | nenhum; toque 14 |  |  |
| Absorção de Feitiço Menor | spwi318 |  | sem par | nenhum; toque 14 |  |  |
| Aceleração | spwi305 | spwi305 | diferente | uvpr018; alterh | idpro247; alterh |  |
| Aceleração Melhorada | spwi613 | spwi613 | diferente | uvpr007; alterh | idpro228; alterh |  |
| Aceleração em Massa | spwi635 |  | sem par | uvma20; toque 4 |  |  |
| Achar Armadilhas | sppr205 |  | sem par | inareans; toque 30 |  |  |
| Adaga de Gelo | spwi122 |  | sem par | idpro251; nada em quem recebe |  |  |
| Agilidade Física de Daer'Ragh | spwi349 |  | sem par | nenhum; nada em quem recebe |  |  |
| Agilidade Mental de Daer'Ragh | spwi249 |  | sem par | nenhum; nada em quem recebe |  |  |
| Ajudar | sppr201 |  | sem par | nenhum; sphlybls, toque 2 |  |  |
| Amigos | spwi107 |  | sem par | nenhum; spfriend |  |  |
| Animar os Mortos | sppr301 | sppr301 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Animar os Mortos | spwi501 | sppr301 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Antifrangador | spwi989 |  | sem par | sparklch; nada em quem recebe |  |  |
| Aperto Chocante | spwi115 | spwi115 | diferente | nenhum; sphanda2 | nenhum; nada em quem recebe |  |
| Aprisionamento | spwi910 | spwi910 | diferente | uvpr042; spmaze1, spmaze2 | idpro227; spmaze1, spmaze2 |  |
| Arma Encantada | spwi417 | spwi417 | diferente | nenhum; enchah, spcrtwpn | nenhum; enchah |  |
| Armadilha da Caveira | spwi313 | spwi313 | diferente | trapskul; necroh | idpro96; necroh |  |
| Armadilha da Caveira | spwi950 | spwi313 | diferente | trapskul; necroh | idpro96; necroh |  |
| Armadilha de Feitiço | spwi902 | spwi902 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Armadura | spwi102 | spwi102 | igual | nenhum; armorh | nenhum; armorh |  |
| Armadura Espiritual | spwi414 | spwi414 | igual | nenhum; sarmorh | nenhum; sarmorh |  |
| Armadura Fantasma | spwi317 | spwi317 | igual | nenhum; garmorh | nenhum; garmorh |  |
| Armadura da Morte | spwi227 |  | sem par | nenhum; necroh |  |  |
| Armadura de Fé | sppr111 | sppr111 | diferente | nenhum; abjurh, spsarmor | nenhum; abjurh |  |
| Assustar | spwi125 | spwi125 | diferente | uvpr114; illush | idpro233; illush |  |
| Ataque de Feitiço | spwi321 | spwi321 | diferente | uvpr015; abjurh, spattck1 | idpro227; abjurh |  |
| Atividade Melhorada | spwi921 |  | sem par | 79; spuseany |  |  |
| Aura Sagrada | sppr745 |  | sem par | uvma20; abjurh |  |  |
| Aura de Morte Flamejante | sppr730 |  | sem par | nenhum; nada em quem recebe |  |  |
| Aura de Vitalidade | sppr743 |  | sem par | uvma5; alterh |  |  |
| Ação Livre | sppr403 | sppr403 | igual | nenhum; factioh | nenhum; factioh |  |
| Banimento | sppr620 |  | sem par | uvmt15; abjurh |  |  |
| Banimento | spwi729 |  | sem par | uvmt15; abjurh |  |  |
| Barreira Elemental | sppr749 |  | sem par | nenhum; abjurh |  |  |
| Barreira Elemental | spwi731 |  | sem par | nenhum; abjurh |  |  |
| Barreira Elemental Menor | sppr223 |  | sem par | nenhum; abjurh |  |  |
| Barreira Elemental Menor | spwi232 |  | sem par | nenhum; abjurh |  |  |
| Barreira de Lâminas | sppr603 | sppr603 | diferente | nenhum; spbldbtm, spbldtop | nenhum; bbarrh1, bbarrh2 |  |
| Barreira de Lâminas | sppr698 | sppr603 | diferente | nenhum; spbldbtm, spbldtop | nenhum; bbarrh1, bbarrh2 |  |
| Bastão Mágico | spwi216 | spwi216 | igual | nenhum; invoch | nenhum; invoch |  |
| Beleza da Natureza | sppr704 | sppr704 | diferente | inareanp; icclkfr2, illush, toque 18 | inareanp; icclkfr2, illush |  |
| Bola de Fogo | spwi304 | spwi304 | diferente | uvpr004; nada em quem recebe | fireball; nada em quem recebe |  |
| Bola de Fogo | spwi957 | spwi304 | diferente | uvpr024; nada em quem recebe | fireball; nada em quem recebe |  |
| Bola de Fogo de Explosão Retardada | spwi712 | spwi712 | diferente | uvpr124; nada em quem recebe | dfirebl; nada em quem recebe |  |
| Bolas de Neve de Snilloc | spwi204 | spwi204 | diferente | uvpr115; nada em quem recebe | idpro217; nada em quem recebe |  |
| Bruma de Eldath | sppr737 | sppr736 | igual | idpro307; nada em quem recebe | idpro307; nada em quem recebe |  |
| Bênção de Selûne | spwi954 |  | sem par | nenhum; nada em quem recebe |  |  |
| Cacodemônio | spwi707 | spwi707 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Cadeia de Contingência | spwi908 | spwi908 | igual | nenhum; spcontin | nenhum; spcontin |  |
| Cadeia de Raios | spwi615 | spwi615 | diferente | lightcha; nada em quem recebe | idpro210; nada em quem recebe |  |
| Cajado | spwi484 | spwi484 | diferente | nenhum; toque 22 | nenhum; nada em quem recebe |  |
| Campo de Teletransporte | spwi421 |  | sem par | pfield; toque 6 |  |  |
| Caos | spwi508 | spwi508 | diferente | uvpr050; confush, spconfus | idpro264; confush |  |
| Capa de Medo | sppr416 |  | sem par | sparmanp; icclkfr, toque 20 |  |  |
| Carapaça da Tempestade | sppr327 | sppr327 | igual | nenhum; #storm | nenhum; #storm |  |
| Carga Estática | sppr419 | sppr420 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Carne para Pedra | spwi604 | spwi604 | diferente | uvpr122; alterh, spfleshs | idpro228; alterh |  |
| Casco de Tartaruga | sppr334 |  | sem par | nenhum; abjurh, tshellc |  |  |
| Causar Doença | sppr320 | sppr320 | igual | nenhum; cdiseah | nenhum; cdiseah |  |
| Causar Ferimentos Críticos | sppr510 | sppr510 | diferente | nenhum; toque 2 | nenhum; ccdamah |  |
| Causar Ferimentos Críticos | sppr524 | sppr510 | igual | nenhum; ccdamah | nenhum; ccdamah |  |
| Causar Ferimentos Leves | sppr114 | sppr114 | igual | nenhum; cldamah | nenhum; cldamah |  |
| Causar Ferimentos Leves em Massa | sppr523 | sppr523 | diferente | uvpr089; cldamah | idpro241; cldamah |  |
| Causar Ferimentos Moderados | sppr218 | sppr220 | igual | nenhum; cmdamah | nenhum; cmdamah |  |
| Causar Ferimentos Médios | sppr328 | sppr330 | igual | nenhum; cidamah | nenhum; cidamah |  |
| Causar Ferimentos Sérios | sppr414 | sppr414 | diferente | nenhum; toque 2 | nenhum; csdamah |  |
| Causar Ferimentos Sérios | sppr428 | sppr414 | igual | nenhum; csdamah | nenhum; csdamah |  |
| Cegueira | spwi106 | spwi106 | diferente | sparklma; illush | nenhum; illush |  |
| Chamar Espírito | sppr550 | sppr550 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Chamar Serpe | spwi619 |  | sem par | nenhum; nada em quem recebe |  |  |
| Chicote de Proteções de Khelben | spwi705 | spwi705 | diferente | uvpr015; abjurh, spattck1 | idpro227; abjurh |  |
| Chuva de Meteoros | spwi911 | spwi911 | diferente | uvpr014; nada em quem recebe | metswarm; nada em quem recebe |  |
| Clareza Espiritual | sppr350 | sppr350 | igual | sparklgo; bdspclar | sparklgo; bdspclar |  |
| Clarividência | spwi301 | spwi301 | diferente | nenhum; divinh, sptrusee | nenhum; divinh |  |
| Cometa | spwi925 | spwi925 | igual | comet; nada em quem recebe | comet; nada em quem recebe |  |
| Cone de Frio | spwi503 | spwi503 | diferente | uvpr011; nada em quem recebe | idpro25; nada em quem recebe |  |
| Confusão | sppr709 | sppr709 | diferente | uvpr054; confush, spconfus | idpro275; confush |  |
| Confusão | sppr983 | sppr709 | diferente | sparklgo; confush, spconfus | idpro275; confush |  |
| Confusão | spwi401 | sppr709 | diferente | uvpr119; confush, spconfus | idpro275; confush |  |
| Conhecer Alinhamento | sppr209 | sppr209 | diferente | sparklst; divinh | nenhum; divinh |  |
| Conhecer Alinhamento | spwi208 | sppr209 | diferente | sparklst; divinh | nenhum; divinh |  |
| Conjurar Animais | sppr604 | sppr604 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Conjurar Elemental da Terra | sppr702 | sppr702 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Conjurar Elemental da Terra | spwi622 | sppr702 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Conjurar Elemental da Terra Menor | spwi521 | spwi521 | diferente | nenhum; nada em quem recebe | nenhum; spelemnd |  |
| Conjurar Elemental da Água | spwi633 | spwi527 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Conjurar Elemental da Água Menor | spwi526 |  | sem par | nenhum; nada em quem recebe |  |  |
| Conjurar Elemental do Ar | spwi621 | spwi534 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Conjurar Elemental do Ar Menor | spwi520 | spwi520 | diferente | nenhum; nada em quem recebe | nenhum; spelemnd |  |
| Conjurar Elemental do Fogo | sppr605 | sppr605 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Conjurar Elemental do Fogo | spwi620 | sppr605 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Conjurar Elemental do Fogo Menor | spwi516 | spwi516 | diferente | nenhum; nada em quem recebe | nenhum; spelemnd |  |
| Contingência | spwi617 | spwi617 | igual | nenhum; spcontin | nenhum; spcontin |  |
| Contingência - Imagem de Espelho | spwi298 |  | sem par | nenhum; nada em quem recebe |  |  |
| Controlar Mortos-vivos | spwi720 | spwi720 | diferente | uvpr048; necroh | holdnecr; necroh |  |
| Contágio | spwi409 | spwi409 | diferente | nenhum; magres4, necroh | nenhum; necroh |  |
| Convocar Raios | sppr302 | sppr302 | diferente | 85; nada em quem recebe | 91; nada em quem recebe |  |
| Convocar Raios | sppr987 | sppr302 | diferente | 85; nada em quem recebe | 91; nada em quem recebe |  |
| Convocar Seres do Bosque | sppr410 | sppr410 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Convocar Sombra | spwi525 | spwi526 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Corpo de Ferro | spwi814 | spwi814 | igual | nenhum; alterh | nenhum; alterh |  |
| Crescimento de Espinhos | sppr324 | sppr324 | igual | idpro300; nada em quem recebe | idpro300; nada em quem recebe |  |
| Cura Completa em Massa | sppr746 |  | sem par | uvma30; sphealin |  |  |
| Cura em Massa | sppr514 |  | sem par | sparblpa; sphealin |  |  |
| Curar | sppr607 |  | sem par | nenhum; sphealin |  |  |
| Curar Doença | sppr317 | sppr317 | igual | nenhum; npoisoh | nenhum; npoisoh |  |
| Curar Ferimentos Críticos | sppr502 | sppr502 | igual | nenhum; ccwounh | nenhum; ccwounh |  |
| Curar Ferimentos Leves | sppr103 | sppr103 | igual | nenhum; clwounh | nenhum; clwounh |  |
| Curar Ferimentos Moderados | sppr215 | sppr217 | igual | nenhum; cmwounh | nenhum; cmwounh |  |
| Curar Ferimentos Médios | sppr315 | sppr315 | igual | nenhum; ciwounh | nenhum; ciwounh |  |
| Curar Ferimentos Sérios | sppr401 | sppr401 | igual | nenhum; cswounh | nenhum; cswounh |  |
| Círculo de Ossos | sppr323 | sppr323 | igual | nenhum; cobonh1, cobonh2 | nenhum; cobonh1, cobonh2 |  |
| Dardos de Osso | spwi627 | spwi630 | igual | nenhum; necroh | nenhum; necroh |  |
| Dedo da Morte | sppr708 | sppr708 | diferente | sparklic; fodeath | nenhum; fodeath |  |
| Dedo da Morte | spwi713 | sppr708 | diferente | sparklic; fodeath | nenhum; fodeath |  |
| Dedos de Gelo | sppr119 |  | sem par | ffinger; nada em quem recebe |  |  |
| Definhar | sppr739 | sppr740 | igual | nenhum; harmh, witherh | nenhum; harmh, witherh |  |
| Desacelerar Veneno | sppr212 | sppr212 | igual | nenhum; spoisoh | nenhum; spoisoh |  |
| Desejo | spwi919 | spwi919 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Desejo Limitado | spwi722 | spwi722 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Desintegrar | spwi616 | spwi616 | diferente | uvpr058; disinth | idpro268; disinth |  |
| Destruição | sppr735 | sppr734 | igual | nenhum; destruh | nenhum; destruh |  |
| Destruição Rastejante | sppr717 | sppr717 | diferente | insec3; icinhit | nenhum; nada em quem recebe |  |
| Desvio de Feitiço | spwi701 | spwi618 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Desvio de Feitiço Menor | spwi522 | spwi318 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Detectar Ilusões | spwi322 |  | sem par | inareanp; sptrusee, toque 30 |  |  |
| Detectar Invisibilidade | spwi203 | spwi203 | diferente | bignarea; divinh, sptrusee | idpro240; divinh |  |
| Detectar o Mal | sppr104 | sppr104 | diferente | uvpr046; divinh | idpro239; divinh |  |
| Detectar o Mal | spwi202 | sppr104 | diferente | uvpr046; divinh | idpro239; divinh |  |
| Deterioração Dolorosa | sppr610 | sppr610 | diferente | uvpr007; necroh, poison | idpro228; necroh |  |
| Devorador de Almas | spwi628 | spwi631 | diferente | uvpr029; seaterh | idpro299; seaterh |  |
| Diminuir Resistência | spwi514 | spwi514 | diferente | uvpr045; mtouchh | idpro228; mtouchh |  |
| Diminuir Velocidade | spwi312 | spwi312 | diferente | uvpr056; alterh | idpro248; alterh |  |
| Dispensar | sppr432 |  | sem par | nenhum; abjurh |  |  |
| Dispensar | spwi530 |  | sem par | nenhum; abjurh |  |  |
| Dispensar Criatura | spwi966 |  | sem par | 66; nada em quem recebe |  |  |
| Dispensar Criatura | spwi984 |  | sem par | nenhum; toque 24, toque 25, toque 26 |  |  |
| Dispensar Criatura | spwi985 |  | sem par | 195; nada em quem recebe |  |  |
| Dissipar Invisibilidade | sppr309 | sppr309 | diferente | bignarea; divinh, sptrusee | idpro240; divinh |  |
| Dissipar Magia | sppr303 | sppr303 | diferente | uvpr047; abjurh, spdispma | idpro246; abjurh |  |
| Dissipar Magia | spwi326 | sppr303 | diferente | uvpr047; abjurh, spdispma | idpro246; abjurh |  |
| Doença Profana | sppr314 | sppr314 | igual | punhlst; harmh | punhlst; harmh |  |
| Dominação | spwi506 | spwi506 | diferente | sparklgo; enchah, spnwchrm | nenhum; enchah |  |
| Dominação Mental | sppr405 | sppr405 | diferente | sparklgo; enchah, spnwchrm | nenhum; enchah |  |
| Dominação em Massa | spwi936 |  | sem par | uvmi20; enchah |  |  |
| Dormir | spwi116 |  | sem par | sleep; toque 8 |  |  |
| Drenagem Menor de Larloch | spwi119 | spwi119 | diferente | uvpr051; nada em quem recebe | idpro230; nada em quem recebe |  |
| Dreno de Energia | sppr714 | sppr739 | igual | nenhum; necroh | nenhum; necroh |  |
| Dreno de Energia | spwi914 | sppr739 | igual | nenhum; necroh | nenhum; necroh |  |
| Dreno de Energia | spwi928 | sppr739 | igual | nenhum; necroh | nenhum; necroh |  |
| Dweomer Descuidado de Nahal | spwi124 | spwi124 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Emaranhar | sppr105 | sppr105 | diferente | uvpr063; nada em quem recebe | entangle; nada em quem recebe |  |
| Embaçar | spwi201 | spwi201 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Emoção | spwi411 |  | sem par | spargonp; nada em quem recebe |  |  |
| Emoção: Coragem | spwi426 | spwi427 | igual | idpro407; enchah | idpro407; enchah |  |
| Emoção: Esperança | spwi427 | spwi429 | igual | idpro407; enchah | idpro407; enchah |  |
| Emoção: Fúria | spwi434 |  | sem par | uvmt10; enchah |  |  |
| Emoção: Medo | spwi428 | spwi428 | diferente | uvpr120; enchah | idpro255; enchah |  |
| Encantamento Terrível | sppr982 | sppr982 | diferente | sparklgo; enchah, spnwchrm | sparklgo; enchah |  |
| Encantamento Terrível | spwi316 | sppr982 | diferente | sparklgo; enchah, spnwchrm | sparklgo; enchah |  |
| Encantamento Terrível | spwi943 | sppr982 | diferente | sparklgo; enchah, spnwchrm | sparklgo; enchah |  |
| Encantar Pessoa | spwi104 | spwi104 | diferente | sparklgo; enchah, spnwchrm | nenhum; enchah |  |
| Encantar Pessoa | spwi929 | spwi104 | diferente | sparklgo; enchah, spnwchrm | nenhum; enchah |  |
| Encantar Pessoa | spwi930 | spwi104 | diferente | sparklch; enchah, spnwchrm | nenhum; enchah |  |
| Encantar Pessoa ou Mamífero | sppr204 | sppr204 | diferente | sparklgo; enchah, spnwchrm | nenhum; enchah |  |
| Encontrar Demônio Serviçal | spwi123 | spwi123 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Enganar | spwi607 | spwi607 | igual | nenhum; spproimg | nenhum; spproimg |  |
| Errar Magia | sppr310 | sppr310 | diferente | sparklgo; mmagich | nenhum; mmagich |  |
| Errar Magia | sppr986 | sppr310 | diferente | sparklgo; mmagich | nenhum; mmagich |  |
| Escudo | spwi114 | spwi114 | diferente | nenhum; icarmor, invoch | nenhum; invoch |  |
| Escudo Antimagia | spwi630 | spwi610 | igual | nenhum; #antishl | nenhum; #antishl |  |
| Escudo Entrópico | sppr615 | sppr615 | igual | nenhum; #entropy, abjurh | nenhum; #entropy, abjurh |  |
| Escudo de Feitiço | spwi519 | spwi519 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Escudo de Fogo (Azul) | spwi403 | spwi403 | diferente | nenhum; nada em quem recebe | nenhum; spfiresa, spfiresb |  |
| Escudo de Fogo (Vermelho) | spwi418 | spwi418 | diferente | nenhum; nada em quem recebe | nenhum; spfiresr, spfirest |  |
| Escudo de Lathander | sppr520 | sppr520 | igual | nenhum; #latshl1, #latshl2 | nenhum; #latshl1, #latshl2 |  |
| Escudo de Lathander Maior | sppr736 | sppr735 | igual | nenhum; #latshg1, #latshg2 | nenhum; #latshg1, #latshg2 |  |
| Escudo do Caos | spwi222 | spwi222 | igual | sparklpu; cshieldh | sparklpu; cshieldh |  |
| Escudo do Caos Melhorado | spwi723 | spwi723 | igual | sparklpu; cshieldh | sparklpu; cshieldh |  |
| Escudo dos Arcontes | sppr701 | sppr701 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Escuridão, Raio de 4,5 metros | spwi228 |  | sem par | bddark15; nada em quem recebe |  |  |
| Esfera Congelante de Otiluke | spwi626 | spwi628 | igual | idpro269; ofspheh | idpro269; ofspheh |  |
| Esfera Cromática | sppr984 | spwi118 | diferente | uvpr006; invoch | chromorb; invoch |  |
| Esfera Cromática | spwi118 | spwi118 | diferente | uvpr006; invoch, toque 39 | chromorb; invoch |  |
| Esfera Resistente de Otiluke | spwi413 | spwi413 | diferente | nenhum; nada em quem recebe | idpro261; nada em quem recebe |  |
| Esfera Resistente de Otiluke | spwi853 | spwi413 | diferente | nenhum; nada em quem recebe | idpro261; nada em quem recebe |  |
| Esfera Solar Cáustica | sppr614 | sppr614 | diferente | nenhum; nada em quem recebe | ssorb; ssorbh |  |
| Esfera Vitriólica | spwi431 | spwi432 | igual | idpro316; vspherx | idpro316; vspherx |  |
| Esfera de Caos | spwi711 | spwi711 | diferente | uvpr123; alterh | pfield; alterh, confush, disinth |  |
| Esferas de Relâmpago | spwi529 |  | sem par | nenhum; invoch |  |  |
| Esfolar | spwi821 |  | sem par | nenhum; necroh |  |  |
| Espada Curta | spwi486 | spwi486 | diferente | nenhum; toque 22 | nenhum; nada em quem recebe |  |
| Espada Longa | spwi485 | spwi485 | diferente | nenhum; toque 22 | nenhum; nada em quem recebe |  |
| Espada de Mordenkainen | spwi716 | spwi716 | igual | nenhum; invoch | nenhum; invoch |  |
| Espada de Selûne | spwi952 |  | sem par | nenhum; nada em quem recebe |  |  |
| Espelho Físico | sppr525 | sppr613 | igual | nenhum; alterh | nenhum; alterh |  |
| Espelho Físico | sppr613 | sppr613 | igual | nenhum; alterh | nenhum; alterh |  |
| Esplendor da Águia | spwi231 |  | sem par | nenhum; alterh |  |  |
| Espreitador | sppr738 | sppr737 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Espreitador Invisível | spwi601 | spwi601 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Espírito Guardião | sppr150 | sppr150 | diferente | nenhum; abjurh, bdspward | nenhum; abjurh |  |
| Etéreo | spwi927 |  | sem par | nenhum; nada em quem recebe |  |  |
| Exaltação | sppr321 | sppr321 | igual | nenhum; exaltah | nenhum; exaltah |  |
| Explosão Final | spwi980 |  | sem par | fireball; toque 32 |  |  |
| Fagulhas da Lua | sppr260 |  | sem par | uvmfagu; wowispt |  |  |
| Falso Amanhecer | sppr609 | sppr609 | igual | fdawn; nada em quem recebe | fdawn; nada em quem recebe |  |
| Feitiço da Morte | spwi605 | spwi605 | diferente | uvpr057; dspellh | idpro267; dspellh |  |
| Fender | spwi513 | spwi513 | diferente | uvpr015; abjurh, spattck1 | idpro227; abjurh |  |
| Ferir | sppr608 | sppr608 | diferente | nenhum; toque 2 | nenhum; harmh |  |
| Ferir | sppr649 | sppr608 | igual | nenhum; harmh | nenhum; harmh |  |
| Ferir | sppr699 | sppr608 | igual | nenhum; harmh | nenhum; harmh |  |
| Flecha de Fogo | spwi303 | spwi303 | diferente | arrowflm; nada em quem recebe | #idflmar; nada em quem recebe |  |
| Flecha de Fogo | spwi888 | spwi303 | diferente | arrowflm; nada em quem recebe | #idflmar; nada em quem recebe |  |
| Flecha Ácida de Melf | spwi211 | spwi211 | diferente | arrowflg; shacid | arrowflg; nada em quem recebe |  |
| Fogo Espiritual | sppr450 | sppr450 | diferente | bdspfire; nada em quem recebe | bdspfire; conjuh |  |
| Fogo Solar | spwi523 | spwi523 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Fogo das Fadas | sppr116 |  | sem par | inareasm; spschgi, toque 22 |  |  |
| Forma de Aparição | spwi315 | spwi315 | igual | nenhum; illush | nenhum; illush |  |
| Forma de Guarda Fênix | spwi983 |  | sem par | nenhum; toque 32 |  |  |
| Forma de Homem-lobo | spwi949 |  | sem par | nenhum; toque 1 |  |  |
| Forma de Lobisomem | spwi944 |  | sem par | nenhum; toque 1 |  |  |
| Forma de Lobisomem | spwi948 |  | sem par | nenhum; toque 1 |  |  |
| Forma de Loup-garou | spwi945 |  | sem par | nenhum; toque 1 |  |  |
| Forma de Tanar'ri | spwi932 |  | sem par | nenhum; nada em quem recebe |  |  |
| Força | spwi214 | spwi214 | diferente | sparklbl; strengh | nenhum; strengh |  |
| Força do Campeão | sppr507 | sppr507 | diferente | sparklbl; cstrenh | nenhum; cstrenh |  |
| Força do Touro | sppr222 |  | sem par | nenhum; alterh |  |  |
| Força do Touro | spwi230 |  | sem par | nenhum; alterh |  |  |
| Força Única | sppr312 | sppr312 | diferente | uvpr035; sooneh | idpro252; sooneh |  |
| Frutas Boas | sppr207 | sppr207 | igual | nenhum; invoch | nenhum; invoch |  |
| Fuga Rápida | spwi109 | spwi126 | igual | nenhum; alterh | nenhum; alterh |  |
| Fúria Animal | sppr522 | sppr522 | igual | nenhum; enchah | nenhum; enchah |  |
| Fúria Espiritual | sppr617 | sppr616 | diferente | idpro312; invoch, shair | 508; invoch |  |
| Fúria Virtuosa dos Fiéis | sppr518 | sppr518 | igual | idpro266; nada em quem recebe | idpro266; nada em quem recebe |  |
| Fúria de Malavon | spwi726 | spwi709 | diferente | uvpr030; mrageh | idpro209; mrageh |  |
| Garra Feral | sppr217 | sppr219 | igual | nenhum; alterh | nenhum; alterh |  |
| Gatilho de Feitiço | spwi809 | spwi809 | igual | nenhum; spcontin | nenhum; spcontin |  |
| Glifo de Proteção | sppr304 | sppr304 | igual | trapglyp; nada em quem recebe | trapglyp; nada em quem recebe |  |
| Globo de Invulnerabilidade | spwi602 | spwi602 | diferente | nenhum; nada em quem recebe | nenhum; #globinv | #globinv |
| Globo de Invulnerabilidade Menor | spwi406 | spwi406 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Globo de Lâminas | sppr725 | sppr725 | igual | nenhum; spglbbld | nenhum; spglbbld |  |
| Golpe Mortal | spwi999 |  | sem par | skybolt; nada em quem recebe |  |  |
| Golpe Sagrado | sppr313 | sppr313 | igual | pholyst; harmh | pholyst; harmh |  |
| Golpe de Feitiço | spwi903 | spwi903 | diferente | uvpr015; abjurh, spattck1 | idpro227; abjurh |  |
| Golpe de Fogo | sppr503 | sppr503 | diferente | nenhum; spflast2, spflsrin | idpro67; nada em quem recebe |  |
| Golpe de Fogo | sppr985 | sppr503 | diferente | nenhum; spflast2, spflsrin | idpro67; nada em quem recebe |  |
| Golpe de Fogo | spwi979 | sppr503 | diferente | nenhum; spflast2, spflsrin | idpro67; nada em quem recebe |  |
| Grande Grito | spwi806 | spwi806 | diferente | uvpr031; nada em quem recebe | idpro319; nada em quem recebe |  |
| Graxa | spwi101 | spwi101 | diferente | uvpr112; nada em quem recebe | idpro101; nada em quem recebe |  |
| Graça Felina | spwi225 | spwi225 | igual | nenhum; alterh | nenhum; alterh |  |
| Graça de Ilmater | sppr329 | sppr331 | diferente | uvpr069; nada em quem recebe | idpro230; nada em quem recebe |  |
| Grito | spwi430 | spwi431 | diferente | uvpr028; nada em quem recebe | idpro315; nada em quem recebe |  |
| Harmonia Defensiva | sppr406 | sppr406 | diferente | uvpr017; enchah, spdhrmny | idpro257; enchah |  |
| Horror | spwi205 | spwi205 | diferente | uvpr089; cdhorror, necroh, spfearef | idpro241; necroh |  |
| Identificar | spwi110 | spwi110 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Imagem Refletida | spwi120 | spwi120 | igual | nenhum; illush | nenhum; illush |  |
| Imagem de Espelho | spwi212 | spwi212 | igual | nenhum; illush | nenhum; illush |  |
| Imbecilidade | spwi509 | spwi509 | diferente | sparklgo; cdfeeble, enchah | nenhum; enchah |  |
| Imobilizar Animal | sppr305 | sppr305 | diferente | uvpr067; paralh, spmindat | idpro249; paralh |  |
| Imobilizar Monstro | spwi507 | spwi507 | diferente | uvpr121; paralh, spmindat | idpro263; paralh |  |
| Imobilizar Mortos-vivos | spwi324 | spwi324 | diferente | uvpr048; cdunhvis, paralh | holdnecr; paralh |  |
| Imobilizar Pessoa | sppr208 | sppr208 | diferente | uvpr066; paralh, spmindat | hold; paralh |  |
| Imobilizar Pessoa | sppr989 | sppr208 | diferente | sparklgo; paralh, spmindat | hold; paralh |  |
| Imobilizar Pessoa | spwi306 | sppr208 | diferente | uvpr066; paralh, spmindat | hold; paralh |  |
| Implosão | sppr728 | sppr728 | igual | nenhum; spimpfr, spimppt | nenhum; spimpfr, spimppt |  |
| Imunidade Absoluta | spwi907 | spwi907 | diferente | nenhum; abjurh, spprotec | nenhum; abjurh |  |
| Imunidade a Feitiços | spwi510 | spwi510 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Imunidade: Abjuração | spwi590 | spwi590 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Imunidade: Adivinhação | spwi592 | spwi592 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Imunidade: Alteração | spwi597 | spwi597 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Imunidade: Conjuração | spwi591 | spwi591 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Imunidade: Encantamento | spwi593 | spwi593 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Imunidade: Evocação | spwi595 | spwi595 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Imunidade: Ilusão | spwi594 | spwi594 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Imunidade: Necromancia | spwi596 | spwi596 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Incinerador de Agannazar | spwi217 | spwi217 | diferente | scorcher; nada em quem recebe | idpro109; nada em quem recebe |  |
| Incinerador de Agannazar | spwi940 | spwi217 | diferente | 79; nada em quem recebe | idpro109; nada em quem recebe |  |
| Infravisão | spwi111 | spwi111 | igual | nenhum; divinh | nenhum; divinh |  |
| Inseto Gigante | sppr429 | sppr418 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invisibilidade | spwi206 | spwi206 | igual | nenhum; illush | nenhum; illush |  |
| Invisibilidade Melhorada | spwi405 | spwi405 | igual | nenhum; illush | nenhum; illush |  |
| Invisibilidade em Massa | spwi721 | spwi721 | diferente | uvpr125; illush | idpro273; illush |  |
| Invisibilidade, Raio de 3 m | spwi307 |  | sem par | invis10; toque 16 |  |  |
| Invocar Aliado da Natureza I | sppr118 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Aliado da Natureza II | sppr220 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Aliado da Natureza III | sppr331 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Aliado da Natureza IV | sppr431 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Aliado da Natureza IX | sppr742 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Aliado da Natureza V | sppr527 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Aliado da Natureza VI | sppr619 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Aliado da Natureza VII | sppr740 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Aliado da Natureza VIII | sppr741 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Deva | sppr726 | sppr726 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocar Deva Caído | sppr727 | sppr727 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocar Djinn | spwi718 |  | sem par | nenhum; nada em quem recebe |  |  |
| Invocar Efreet | spwi717 |  | sem par | nenhum; nada em quem recebe |  |  |
| Invocar Hakeashar | spwi719 | spwi719 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocar Insetos | sppr319 | sppr319 | igual | insec1; icinhit | insec1; icinhit |  |
| Invocar Monstro I | sppr117 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro I | spwi121 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro II | sppr219 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro II | spwi226 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro III | sppr330 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro III | spwi328 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro IV | sppr430 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro IV | spwi433 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro IX | sppr762 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro IX | spwi904 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro V | sppr526 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro V | spwi528 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro VI | sppr618 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro VI | spwi634 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro VII | sppr760 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro VII | spwi728 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro VIII | sppr761 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Monstro VIII | spwi820 |  | sem par | nenhum; spmonsum |  |  |
| Invocar Nishruu | spwi624 | spwi624 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocar Planetariano | spwi923 |  | sem par | nenhum; nada em quem recebe |  |  |
| Invocar Planetariano Sombrio | spwi924 |  | sem par | nenhum; nada em quem recebe |  |  |
| Invocar Vaca | spwi248 | spwi299 | diferente | nenhum; nada em quem recebe | 189; nada em quem recebe |  |
| Invocar Vaca | spwi299 | spwi299 | diferente | nenhum; nada em quem recebe | 189; nada em quem recebe |  |
| Invocar Vermes | spwi623 | spwi623 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocar Ínfero | spwi807 |  | sem par | nenhum; nada em quem recebe |  |  |
| Invocação de Animal I | sppr402 | sppr402 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Animal II | sppr501 | sppr501 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Animal III | sppr602 | sppr602 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Elementais | sppr723 |  | sem par | nenhum; nada em quem recebe |  |  |
| Invocação de Elementais Maior | sppr724 |  | sem par | nenhum; nada em quem recebe |  |  |
| Invocação de Monstro I | spwi309 | spwi309 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Monstro II | spwi407 | spwi407 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Monstro III | spwi504 | spwi504 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Monstro IV | spwi610 | spwi627 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Monstro V | spwi724 | spwi706 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Monstro VI | spwi819 | spwi801 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Invocação de Monstro VII | spwi901 | spwi901 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Ira Sanguinária | sppr421 | sppr422 | igual | nenhum; alterh | nenhum; alterh |  |
| Jato Prismático | spwi714 | spwi714 | diferente | uvpr055; conjuh | idpro272; conjuh |  |
| Jato de Cores | spwi105 | spwi105 | igual | cspray; alterh | cspray; alterh |  |
| Jato de Espinhos | sppr426 | sppr427 | igual | idpro303; nada em quem recebe | idpro303; nada em quem recebe |  |
| Labirinto | spwi813 | spwi813 | diferente | uvpr009; spspmaze | idpro231; spspmaze |  |
| Lamento da Banshee | spwi913 | spwi913 | diferente | inareanp; destruh | idpro321; destruh |  |
| Lança de Alicórnio | sppr216 | sppr218 | igual | idpro298; nada em quem recebe | idpro298; nada em quem recebe |  |
| Lança de Gelo | spwi323 | spwi327 | diferente | uvpr025; nada em quem recebe | idpro251; nada em quem recebe |  |
| Lança de Ruptura | spwi327 | spwi328 | igual | idpro313; invoch | idpro313; invoch |  |
| Laço Elétrico de Gedlee | spwi229 |  | sem par | eloop; geloopx |  |  |
| Legião Elemental | sppr744 |  | sem par | nenhum; spmonsum |  |  |
| Levantar Vários Mortos | sppr729 |  | sem par | nenhum; nada em quem recebe |  |  |
| Levantar os Mortos | sppr504 | sppr504 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Levantar os Mortos | sppr999 | sppr504 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Liberdade | spwi917 | spwi917 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Louvação | sppr203 | sppr203 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Luzes Dançantes | spwi126 |  | sem par | sparklpu; nada em quem recebe |  |  |
| Lâmina Fantasma | spwi518 | spwi518 | diferente | nenhum; invoch, spflmbld | nenhum; invoch |  |
| Lâmina Negra do Desastre | spwi915 | spwi915 | diferente | nenhum; invoch, spflmbld | nenhum; invoch |  |
| Lâmina da Lua | sppr322 | sppr322 | diferente | nenhum; cdmoon, invoch | nenhum; invoch |  |
| Lâmina de Fogo | sppr206 | sppr206 | diferente | nenhum; invoch, spflmbld | nenhum; invoch |  |
| Lâmina de Força de Mordenkainen | spwi725 |  | sem par | nenhum; spflmbld |  |  |
| Lâmina de Gelo | sppr221 |  | sem par | nenhum; invoch |  |  |
| Lâmina de Gelo | sppr332 |  | sem par | nenhum; invoch |  |  |
| Lâminas de Energia | sppr721 | sppr721 | diferente | nenhum; conjuh | spenbld; conjuh |  |
| Lâminas de Energia | spwi920 | sppr721 | diferente | nenhum; conjuh | spenbld; conjuh |  |
| Machado | spwi487 | spwi487 | diferente | nenhum; toque 22 | nenhum; nada em quem recebe |  |
| Magia Virtuosa | sppr513 | sppr513 | igual | 255; nada em quem recebe | 255; nada em quem recebe |  |
| Maldição | sppr112 | sppr112 | diferente | uvpr064; curseh | idpro237; curseh |  |
| Maldição Maior | spwi412 | spwi412 | diferente | uvpr003; enchah, gldusth | idpro256; enchah |  |
| Maldição de Selûne | spwi953 |  | sem par | fireblic; nada em quem recebe |  |  |
| Manto | spwi708 | spwi708 | diferente | nenhum; abjurh, spprotec | nenhum; abjurh |  |
| Manto Melhorado | spwi808 | spwi808 | diferente | nenhum; abjurh, spprotec | nenhum; abjurh |  |
| Martelo Espiritual | sppr213 | sppr213 | diferente | nenhum; invoch, spcrtwpn | nenhum; invoch |  |
| Matar os Vivos | sppr511 | sppr511 | diferente | nenhum; toque 2 | nenhum; slivinh |  |
| Matar os Vivos | sppr599 | sppr511 | igual | nenhum; slivinh | nenhum; slivinh |  |
| Maça | spwi488 | spwi488 | diferente | nenhum; toque 22 | nenhum; nada em quem recebe |  |
| Maça-Estrela | spwi483 |  | sem par | nenhum; toque 22 |  |  |
| Mente Inviolável | sppr734 | sppr733 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Mente Vazia | spwi801 | spwi802 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Metamorfose | spwi916 |  | sem par | nenhum; polyback, sppolymp |  |  |
| Meteoros Miúdos de Melf | spwi325 | spwi325 | igual | nenhum; alterh | nenhum; alterh |  |
| Monstros Semi-Sombras | spwi527 | spwi525 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Monstros das Sombras | spwi432 | spwi426 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Monte Cambaleante | sppr747 |  | sem par | nenhum; spmonsum |  |  |
| Mortalha de Fogo | spwi524 | spwi524 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Mudança de Forma: Aranha | spwi495 |  | sem par | nenhum; nada em quem recebe |  |  |
| Mudança de Forma: Flind | spwi493 | spwi493 | diferente | nenhum; nada em quem recebe | nenhum; alterh |  |
| Mudança de Forma: Forma Natural | spwi490 | spwi489 | diferente | nenhum; nada em quem recebe | nenhum; alterh |  |
| Mudança de Forma: Forma Natural | spwi491 | spwi489 | diferente | nenhum; nada em quem recebe | nenhum; alterh |  |
| Mudança de Forma: Forma Natural (Transmutar Lançador) | spwi489 |  | sem par | nenhum; toque 6 |  |  |
| Mudança de Forma: Gosma Mostarda | spwi496 |  | sem par | nenhum; nada em quem recebe |  |  |
| Mudança de Forma: Lobo | spwi499 | spwi499 | diferente | nenhum; nada em quem recebe | nenhum; alterh |  |
| Mudança de Forma: Ogro | spwi494 | spwi494 | diferente | nenhum; nada em quem recebe | nenhum; alterh |  |
| Mudança de Forma: Urso Marrom | spwi497 | spwi497 | diferente | nenhum; nada em quem recebe | nenhum; alterh |  |
| Mudança de Forma: Urso Negro | spwi498 | spwi498 | diferente | nenhum; nada em quem recebe | nenhum; alterh |  |
| Muralha de Fogo | sppr528 |  | sem par | wofire; nada em quem recebe |  |  |
| Muralha de Fogo | spwi435 |  | sem par | wofire; nada em quem recebe |  |  |
| Murchamento Horrendo de Abi-Dalzim | spwi812 | spwi812 | diferente | uvpr012; adhwilh | idpro318; adhwilh |  |
| Mão Esmagadora de Bigby | spwi918 | spwi918 | igual | nenhum; spbgbfs1, spbgbfst | nenhum; spbgbfs1, spbgbfst |  |
| Mãos Flamejantes | spwi103 | spwi103 | diferente | uvpr113; nada em quem recebe | burnhand; nada em quem recebe |  |
| Neutralizar Veneno | sppr404 | sppr404 | igual | nenhum; npoisoh | nenhum; npoisoh |  |
| Nuvem Assassina | spwi502 | spwi502 | diferente | cloudkil; cloudkr | idpro187; cloudkr |  |
| Nuvem Fedorenta | spwi213 | spwi213 | diferente | cloud; nada em quem recebe | idpro95; nada em quem recebe |  |
| Nuvem Incendiária | spwi810 | spwi810 | diferente | uvpr013; nada em quem recebe | idpro214; nada em quem recebe |  |
| Nuvem de Pestilência | sppr422 | sppr423 | igual | idpro309; nada em quem recebe | idpro309; nada em quem recebe |  |
| Não Detecção | spwi310 | spwi310 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Névoa Corrosiva de Malavon | spwi937 | spwi904 | diferente | uvpr032; nada em quem recebe | idpro212; nada em quem recebe |  |
| Névoa da Contração | sppr250 | sppr250 | diferente | writhing; coldh, toque 6 | writhing; coldh |  |
| Névoa da Morte | spwi614 | spwi614 | diferente | uvpr023; toque 2 | idpro212; nada em quem recebe |  |
| Olho do Mago | spwi425 | spwi425 | igual | nenhum; alterh | nenhum; alterh |  |
| Olhos do Carrasco | spwi935 |  | sem par | uvma15; divinh |  |  |
| Onda Esmagadora | sppr425 | sppr426 | igual | idpro302; swaveh | idpro302; swaveh |  |
| Oração | sppr316 | sppr316 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Ordem | sppr102 | sppr102 | diferente | sparklgo; enchah, spcomend, spcomstt | nenhum; enchah |  |
| Ordem Maior | sppr512 | sppr512 | diferente | uvpr070; enchah, spcomend, spcomstt | idpro339; enchah |  |
| Ordens Caóticas | sppr508 | sppr508 | diferente | sparklbl; ccommah | nenhum; ccommah |  |
| Oráculo | spwi515 | spwi515 | diferente | bignarea; #gendivi, divinh, sptrusee | bignarea; #gendivi, divinh |  |
| Palavra Profana | sppr715 | sppr715 | diferente | inareans; conjuh, spunholy | idpro341; conjuh |  |
| Palavra Sagrada | sppr710 | sppr710 | diferente | inareanp; conjuh, spholy | idpro340; conjuh |  |
| Palavra Secreta | spwi419 | spwi419 | diferente | uvpr015; abjurh, spattck1 | idpro227; abjurh |  |
| Palavra de Poder, Atordoar | spwi715 | spwi715 | igual | nenhum; pwstunh | nenhum; pwstunh |  |
| Palavra de Poder, Atordoar | spwi959 | spwi715 | igual | nenhum; pwstunh | nenhum; pwstunh |  |
| Palavra de Poder, Matar | spwi912 | spwi912 | diferente | nenhum; conjuh, sppowwrd | idpro278; conjuh |  |
| Palavra de Poder, Matar | spwi960 | spwi912 | diferente | nenhum; conjuh, sppowwrd | idpro278; conjuh |  |
| Palavra de Poder: Cegar | spwi815 |  | sem par | smllnpc; sppowwrd |  |  |
| Palavra de Poder: Cegar | spwi958 |  | sem par | smllnpc; sppowwrd |  |  |
| Palavra de Poder: Dormir | spwi220 |  | sem par | nenhum; sppowwrd |  |  |
| Palavra de Poder: Silenciar | spwi612 |  | sem par | nenhum; sppowwrd |  |  |
| Parar o Tempo | spwi909 | spwi909 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Parede de Luz Lunar | sppr427 | sppr428 | igual | womoon; nada em quem recebe | womoon; nada em quem recebe |  |
| Pedra Mágica | sppr106 | sppr106 | diferente | bullet; enchah | idpro17; enchah |  |
| Pedra para Carne | spwi625 | spwi625 | diferente | uvpr007; alterh, spfleshs | idpro228; alterh |  |
| Pele de Casca de Árvore | sppr202 | sppr202 | igual | nenhum; alterh | nenhum; alterh |  |
| Pele de Pedra | spwi408 | spwi408 | diferente | nenhum; alterh, spstones | nenhum; alterh |  |
| Peles de Ferro | sppr506 | sppr506 | diferente | nenhum; alterh, spstones | nenhum; alterh |  |
| Pensamento Rígido | sppr311 | sppr311 | diferente | sparklgo; enchah | nenhum; enchah |  |
| Perdição | sppr113 | sppr113 | diferente | sparklbl; alterh | nenhum; alterh |  |
| Perfurar Escudo | spwi805 | spwi805 | diferente | uvpr015; abjurh, mtouchh | idpro227; abjurh, mtouchh |  |
| Perfurar Magia | spwi608 | spwi608 | diferente | uvpr015; abjurh, mtouchh | idpro227; abjurh, mtouchh |  |
| Picada de Cobra | sppr333 |  | sem par | nenhum; alterh |  |  |
| Piscar | spwi329 |  | sem par | nenhum; alterh |  |  |
| Poder Sagrado | sppr412 | sppr412 | diferente | 255; toque 24 | 255; nada em quem recebe |  |
| Porrete de Carvalho | sppr110 | sppr110 | diferente | nenhum; alterh, spcrtwpn | nenhum; alterh |  |
| Porrete de Metal Estelar | sppr424 | sppr425 | igual | nenhum; conjuh | nenhum; conjuh |  |
| Porta Dimensional | spwi402 | spwi402 | igual | nenhum; ddoorh | nenhum; ddoorh |  |
| Porta Dimensional | spwi926 | spwi402 | igual | nenhum; ddoorh | nenhum; ddoorh |  |
| Porta Dimensional | spwi982 | spwi402 | igual | nenhum; ddoorh | nenhum; ddoorh |  |
| Porta Dimensional | spwi994 | spwi402 | igual | nenhum; ddoorh | nenhum; ddoorh |  |
| Porta Dimensional | spwi995 | spwi402 | igual | nenhum; ddoorh | nenhum; ddoorh |  |
| Porta das Sombras | spwi505 | spwi505 | igual | nenhum; ddoorh | nenhum; ddoorh |  |
| Portal do Éter | sppr750 | sppr750 | igual | sparklbl; bdether | sparklbl; bdether |  |
| Portão | sppr703 |  | sem par | nenhum; nada em quem recebe |  |  |
| Portão | spwi905 |  | sem par | nenhum; nada em quem recebe |  |  |
| Praga de Insetos | sppr517 | sppr517 | diferente | uvpr071; #insects, icinhit | idpro216; #insects |  |
| Prisão Espiritual | sppr650 | sppr650 | diferente | sparklgo; bdsplock, cdfeeble, enchah | sparklgo; enchah |  |
| Produzir Fogo | sppr418 | sppr419 | igual | idpro215; nada em quem recebe | idpro215; nada em quem recebe |  |
| Projetar Imagem | spwi703 | spwi703 | igual | nenhum; spproimg | nenhum; spproimg |  |
| Projéteis Potentes de Mordenkainen | spwi429 | spwi430 | igual | mfmiss2; mfmissx | mfmiss2; mfmissx |  |
| Projétil Mágico | spwi112 | spwi112 | igual | 72; invoch | 72; invoch |  |
| Projétil Mágico | spwi998 | spwi112 | diferente | 73; invoch | 72; invoch |  |
| Prole de Aranhas | spwi423 | spwi423 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Proteção Contra Mortos | sppr521 | sppr521 | diferente | uvpr088; nada em quem recebe | uward; nada em quem recebe |  |
| Proteção contra Armas Mágicas | spwi611 | spwi611 | diferente | nenhum; abjurh, spprotec | nenhum; abjurh |  |
| Proteção contra Armas Normais | spwi511 | spwi511 | diferente | nenhum; abjurh, spprotec | nenhum; abjurh |  |
| Proteção contra Eletricidade | spwi512 | spwi512 | diferente | nenhum; abjurh, icrmpari | nenhum; abjurh |  |
| Proteção contra Energia | spwi803 | spwi803 | diferente | nenhum; abjurh, sprotect | nenhum; abjurh |  |
| Proteção contra Energia Mágica | spwi606 | spwi606 | diferente | nenhum; abjurh, sprotect | nenhum; abjurh |  |
| Proteção contra Frio | spwi320 | spwi320 | diferente | nenhum; abjurh, icrmpari | nenhum; abjurh |  |
| Proteção contra Morte | sppr409 | sppr409 | diferente | nenhum; iccswoui, necroh | nenhum; necroh |  |
| Proteção contra Projéteis Normais | spwi311 | spwi311 | diferente | sparklgr; nada em quem recebe | nenhum; nada em quem recebe |  |
| Proteção contra Raios | sppr407 |  | sem par | nenhum; icrmpari |  |  |
| Proteção contra a Petrificação | spwi108 |  | sem par | nenhum; icrmpari |  |  |
| Proteção contra o Bem, Raio de 3 metros | sppr449 |  | sem par | spprot10; sprotect |  |  |
| Proteção contra o Fogo | sppr306 |  | sem par | nenhum; icrmpari |  |  |
| Proteção contra o Fogo | spwi319 |  | sem par | nenhum; icrmpari |  |  |
| Proteção contra o Mal | sppr107 | sppr107 | diferente | nenhum; abjurh, sprotect | nenhum; abjurh |  |
| Proteção contra o Mal | spwi113 | sppr107 | diferente | nenhum; abjurh, sprotect | nenhum; abjurh |  |
| Proteção contra o Mal, Raio de 3 m | sppr408 |  | sem par | spprot10; sprotect |  |  |
| Proteção contra o Plano Negativo | sppr413 | sppr413 | diferente | nenhum; abjurh, spstrenh | nenhum; abjurh |  |
| Proteção contra os Elementos | spwi702 | spwi702 | diferente | nenhum; abjurh, sprotect | nenhum; abjurh |  |
| Proteção contra Ácido | spwi517 | spwi517 | diferente | nenhum; abjurh, icrmpari | nenhum; abjurh |  |
| Punho Cerrado de Bigby | spwi818 | spwi818 | igual | nenhum; spbgbfs1, spbgbfst | nenhum; spbgbfs1, spbgbfst |  |
| Purificação da Alma de Daer'Ragh | spwi449 |  | sem par | nenhum; nada em quem recebe |  |  |
| Pó Brilhante | spwi224 | spwi224 | diferente | uvpr044; gldusth | gldust; gldusth |  |
| Pó de Duende | sppr516 | sppr516 | diferente | sparmapa; illush | inareapa; illush |  |
| Raio | spwi308 | spwi308 | diferente | lightb; nada em quem recebe | idpro40; nada em quem recebe |  |
| Raio | spwi399 | spwi308 | diferente | uvpr118; nada em quem recebe | idpro40; nada em quem recebe |  |
| Raio | spwi938 | spwi308 | diferente | 85; nada em quem recebe | idpro40; nada em quem recebe |  |
| Raio | spwi997 | spwi308 | diferente | lightb; nada em quem recebe | idpro40; nada em quem recebe |  |
| Raio Abrasador | sppr115 | sppr115 | diferente | uvpr065; nada em quem recebe | sunscoh; nada em quem recebe |  |
| Raio Rubi de Reversão | spwi704 | spwi704 | diferente | uvpr045; alterh, spattck1 | idpro228; alterh |  |
| Raio de Enfraquecimento | spwi221 | spwi221 | diferente | uvpr053; enchah | idpro231; enchah |  |
| Raio de Sol | sppr707 | sppr707 | diferente | uvpr091; spfdawn | idpro274; nada em quem recebe |  |
| Rebento de Nuvens | sppr325 | sppr325 | igual | idpro301; cloudbh | idpro301; cloudbh |  |
| Recitação | sppr420 | sppr421 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Recordação Extraordinária | sppr611 | sppr611 | igual | nenhum; spcontin | nenhum; spcontin |  |
| Redemoinho | sppr616 | sppr617 | igual | whirlw; nada em quem recebe | whirlw; nada em quem recebe |  |
| Regeneração | sppr711 | sppr711 | igual | nenhum; healh, regenerh | nenhum; healh, regenerh |  |
| Remover Magia | spwi302 | spwi302 | diferente | uvpr043; abjurh, spdispma | rmagic; abjurh |  |
| Remover Maldição | sppr307 | sppr307 | diferente | nenhum; abjurh, sprmcurs | nenhum; abjurh |  |
| Remover Maldição | spwi410 | sppr307 | diferente | nenhum; abjurh, sprmcurs | nenhum; abjurh |  |
| Remover Paralisia | sppr308 | sppr308 | diferente | uvpr068; rparalh | idpro250; rparalh |  |
| Remover o Medo | sppr108 | sppr108 | diferente | uvpr016; abjurh | idpro238; abjurh |  |
| Repelir Mortos-vivos | sppr515 | sppr515 | diferente | inareasm; abjurh | nenhum; abjurh |  |
| Resistir ao Fogo/Frio | sppr210 | sppr210 | igual | nenhum; icrmpari | nenhum; icrmpari |  |
| Resistir ao Medo | spwi210 | spwi210 | diferente | uvpr117; abjurh | idpro242; abjurh |  |
| Resistência à Magia | sppr509 | sppr509 | igual | nenhum; exaltah | nenhum; exaltah |  |
| Ressurreição | sppr712 | sppr712 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Restauração Maior | sppr713 | sppr713 | igual | nenhum; grestorh | nenhum; grestorh |  |
| Restauração Menor | sppr417 | sppr417 | igual | nenhum; lrestorh | nenhum; lrestorh |  |
| Retribuição Etérea | sppr751 | sppr751 | igual | bdethret; bdethreh | bdethret; bdethreh |  |
| Revelar a Verdadeira Forma | spwi961 |  | sem par | nenhum; toque 0, toque 1, toque 2 |  |  |
| Revelar a Verdadeira Forma | spwi962 |  | sem par | nenhum; toque 0, toque 1, toque 2 |  |  |
| Revelar a Verdadeira Forma | spwi963 |  | sem par | nenhum; toque 0, toque 1, toque 2 |  |  |
| Revelar a Verdadeira Forma | spwi964 |  | sem par | nenhum; toque 0, toque 1, toque 2 |  |  |
| Revelar a Verdadeira Forma | spwi965 |  | sem par | nenhum; toque 0, toque 1, toque 2 |  |  |
| Revelar a Verdadeira Forma | spwi990 |  | sem par | nenhum; toque 0, toque 1, toque 2 |  |  |
| Revelar a Verdadeira Forma | spwi992 |  | sem par | nenhum; toque 0, toque 1, toque 2 |  |  |
| Revelar a Verdadeira Forma | spwi993 |  | sem par | nenhum; toque 0, toque 1, toque 2 |  |  |
| Rochas Pontiagudas | sppr519 | sppr519 | igual | idpro213; nada em quem recebe | idpro213; nada em quem recebe |  |
| Sangue Ardente de Beltyn | spwi422 | spwi422 | igual | nenhum; necroh | nenhum; necroh |  |
| Santuário | sppr109 | sppr109 | igual | nenhum; abjurh | nenhum; abjurh |  |
| Sementes de Fogo | sppr606 | sppr606 | igual | nenhum; conjuh | nenhum; conjuh |  |
| Sequenciador Menor | spwi420 | spwi420 | igual | nenhum; spcontin | nenhum; spcontin |  |
| Sequenciador de Feitiços | spwi710 | spwi710 | igual | nenhum; spcontin | nenhum; spcontin |  |
| Serviçal Aéreo | sppr601 | sppr601 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Seta da Glória | sppr612 | sppr612 | igual | bglry; bglryh | bglry; bglryh |  |
| Sete Olhos | spwi727 | spwi725 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Silêncio, Raio 5 m | sppr211 |  | sem par | spklarbl; toque 6 |  |  |
| Silêncio, Raio 5 m | sppr988 |  | sem par | sparklbl; toque 4 |  |  |
| Simulacro | spwi804 | spwi804 | igual | nenhum; spproimg | nenhum; spproimg |  |
| Sombras | spwi632 | spwi629 | igual | nenhum; nada em quem recebe | nenhum; nada em quem recebe |  |
| Sopro do Dragão | spwi922 |  | sem par | spdrbrth; spdrgnbr |  |  |
| Sorte | spwi209 | spwi209 | diferente | uvpr116; enchah | idpro232; enchah |  |
| Sufocar | spwi709 | spwi726 | igual | idpro317; nada em quem recebe | idpro317; nada em quem recebe |  |
| Surdez | spwi223 | spwi223 | diferente | sparklma; illush | nenhum; illush |  |
| Símbolo, Atordoar | sppr718 | sppr718 | igual | iceglyp; conjuh | iceglyp; conjuh |  |
| Símbolo, Atordoar | spwi816 | sppr718 | igual | iceglyp; conjuh | iceglyp; conjuh |  |
| Símbolo, Atordoar | spwi898 | sppr718 | diferente | ohsymbol; conjuh | iceglyp; conjuh |  |
| Símbolo, Desesperança | sppr733 | sppr716 | igual | idpro277; paralh | idpro277; paralh |  |
| Símbolo, Dor | sppr716 | sppr714 | igual | iceglyp; conjuh | iceglyp; conjuh |  |
| Símbolo, Dor | spwi955 | sppr714 | diferente | uvpr126; conjuh | iceglyp; conjuh |  |
| Símbolo, Medo | sppr706 | sppr706 | igual | iceglyp; conjuh | iceglyp; conjuh |  |
| Símbolo, Medo | spwi811 | sppr706 | igual | iceglyp; conjuh | iceglyp; conjuh |  |
| Símbolo, Medo | spwi899 | sppr706 | diferente | ohsymbol; conjuh | iceglyp; conjuh |  |
| Símbolo, Medo | spwi956 | sppr706 | diferente | uvpr126; conjuh | iceglyp; conjuh |  |
| Símbolo, Morte | sppr719 | sppr719 | diferente | iceglyp; toque 20 | iceglyp; nada em quem recebe |  |
| Símbolo, Morte | spwi817 | sppr719 | diferente | iceglyp; toque 20 | iceglyp; nada em quem recebe |  |
| Símbolo, Morte | spwi897 | sppr719 | diferente | ohsymbol; toque 20 | iceglyp; nada em quem recebe |  |
| Teia | spwi215 | spwi215 | diferente | uvpr049; nada em quem recebe | web; nada em quem recebe |  |
| Teletransporte Sem Erro | spwi931 |  | sem par | nenhum; toque 2 |  |  |
| Tempestade da Vingança | sppr722 |  | sem par | strmveng; spfinger |  |  |
| Tempestade de Fogo | sppr705 | sppr705 | diferente | uvpr090; fstormx | idpro92; fstormx |  |
| Tempestade de Gelo | spwi404 | spwi404 | diferente | uvpr026; nada em quem recebe | idpro98; nada em quem recebe |  |
| Tempestade Ácida | spwi706 | spwi724 | igual | idpro211; nada em quem recebe | idpro211; nada em quem recebe |  |
| Terremoto | sppr720 | sppr720 | diferente | inarea; nada em quem recebe | idpro306; nada em quem recebe |  |
| Toque Macabro | spwi117 | spwi117 | diferente | nenhum; necroh, sphandat | nenhum; necroh |  |
| Toque Mofado | sppr326 | sppr326 | igual | nenhum; mtouchh | nenhum; mtouchh |  |
| Toque do Carniçal | spwi218 | spwi218 | diferente | nenhum; necroh, sphandat | nenhum; necroh |  |
| Toque do Lich | spwi631 | spwi626 | igual | nenhum; necroh | nenhum; necroh |  |
| Toque do Vampiro | spwi314 |  | sem par | nenhum; nada em quem recebe |  |  |
| Transformação Drow | spwi149 |  | sem par | nenhum; spanisum, toque 36 |  |  |
| Transformação de Tenser | spwi603 | spwi603 | diferente | 66; alterh, sptenstb, sptenstt | nenhum; alterh |  |
| Transformação em Elemental da Terra | sppr732 | sppr732 | diferente | nenhum; nada em quem recebe | nenhum; alterh |  |
| Transformação em Elemental do Fogo | sppr731 |  | sem par | nenhum; nada em quem recebe |  |  |
| Transmutar Lançador | spwi416 | spwi416 | diferente | sparklbl; alterh, polyback, sppolymp | sparklbl; alterh |  |
| Transmutar Outro | spwi415 | spwi415 | diferente | uvpr007; alterh | idpro228; alterh |  |
| Tremor | sppr748 |  | sem par | uvmivis; nada em quem recebe |  |  |
| Utilizar Poder Sagrado | sppr214 | sppr214 | igual | 66; nada em quem recebe | 66; nada em quem recebe |  |
| Veneno | sppr411 | sppr411 | diferente | pskullt; poisonh | nenhum; poisonh |  |
| Vigor Inesgotável | sppr423 | sppr424 | diferente | nenhum; necroh, shair | nenhum; necroh |  |
| Vigor Troll | spwi629 | spwi632 | igual | nenhum; necroh | nenhum; necroh |  |
| Visão Verdadeira | sppr505 | sppr505 | diferente | bignarea; #gendivi, divinh, sptrusee | bignarea; #gendivi, divinh |  |
| Visão Verdadeira | sppr950 | sppr505 | diferente | bignarea; nada em quem recebe | bignarea; #gendivi, divinh |  |
| Visão Verdadeira | spwi609 | sppr505 | diferente | bignarea; #gendivi, divinh, sptrusee | bignarea; #gendivi, divinh |  |
| Visão de Longa Distância | sppr415 | sppr415 | diferente | nenhum; divinh, sptrusee | nenhum; divinh |  |
| Visão de Longa Distância | spwi424 | sppr415 | diferente | nenhum; divinh, sptrusee | nenhum; divinh |  |
| Vocalizar | spwi219 | spwi219 | igual | nenhum; alterh | nenhum; alterh |  |
| Vômito de Víboras | spwi730 |  | sem par | nenhum; conjuh |  |  |
| Zona de Ar Puro | sppr318 | sppr318 | igual | nenhum; firecold | nenhum; firecold |  |
| Égide | spwi906 |  | sem par | nenhum; abjurh |  |  |

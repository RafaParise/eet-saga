# As 12 fontes do Duet que ninguém citava (triagem de 01/01/2027)

Das 67 `entrada-duet/FONTES-*.md`, 12 não apareciam em documento nenhum da EET nem do univo-core. Lidas: as duas primeiras por inteiro nas tabelas; das outras dez, só as seções de achados, divergências e faltas. Nada foi instalado.

| Fonte | Pedido | O que muda | Próximo passo |
|---|---|---|---|
| EFEITOS-DO-MOTOR | P391, P168 | Lista valores de efeito que fecham o jogo. Virou `ferramentas/efeitos_que_fecham.py`: leva 21 em 0 (317.732 efeitos; 41 mil dos tipos perigosos). A fonte erra no 140: a IESDP diz que fecham os tipos 1 a 8, não só o 8 | pôr na auditoria única e rodar na versão final |
| EFEITOS-DO-MOTOR | P391, P138 | O efeito 239 (Visão de Longa Distância) é dado como sem função no motor 2.5. Usam: `sppr415`, `spwi424`, `uvba05fd`, `uvclari`. SUSPEITA: a página não fala do nosso motor, 2.7 | FECHADO 01/01: FUNCIONA. Partida na leva 20 com controle: com a magia, o mapa abre e o ponto clicado acende; sem ela, nada. A fonte não vale para o motor 2.7 |
| COMBINACOES-MODS 3 | P176 | EET 14 com EE Fixpack: o Raio Gélido do Guardião Insone (BD0130, começo do SoD) fechava o jogo; "consertou" ao pôr o Fixpack nos dois jogos e subir para a 14.1, dito só por quem relatou | FECHADO 01/01: NÃO fecha o jogo. 6 raios no Abdel e 12 na equipe de seis, com dano e lentidão na tela (leva 20, `provar_visao_e_raio.py`, saída 0). O raio também mata direito: a Dynaheir, com 4 de vida, levou 4 e morreu no lugar; o Xan que fala em seguida estava fora da equipe, ao lado, e se oferece para a vaga |
| COMBINACOES-MODS 4 | P82, P176 | A emboscada do Gorion ia para a AR2700, visto também no Linux. Na leva 21, por leitura, nenhum roteiro `cut*`, `bg*`, `ar26*` e `ar27*` junta a AR2700 com Gorion ou com áreas do BG1 | nada; a rodada 34 pede a causa |
| COMBINACOES-MODS 2, 7, 20 | P176 | CONFERIDO. 2 (música do menu do BG1) e 7 (Korlasz) já estão no `BUGS-CONHECIDOS.md` como relatos 288 e 268 do Fixpack, ainda por medir em jogo. 20 (experiência alta no prólogo do IWD2) não se aplica: é do componente 130 da IWD_EET_Integration, e aqui só o 100 está instalado | medir 288 e 268 |
| PUNHO-DO-MONGE | P324, P139 | Dano do punho por nível em cada jogo e edição; o IWD2 conta os ataques por rodada de outro jeito | usar como fonte na ficha do monge |
| BARDOS, BARDOS-2 | P322, P139, P391 | CONFERIDO contra o livro, abaixo. Um defeito: o texto da habilidade Canção do Escaldo dizia +2 e +4; a canção dá +1, +2 no 8 e +3 no 14. Corrigido no `setup.tra`, com teste | entra na próxima montagem |
| PALADINOS-2, GUERREIROS-2 | P322 | Lidas em 01/01 contra o `CLASSES-LIVROS.md`. Paladino: doença, salvaguarda, cura pelas mãos e expulsar já entram pelo 2190. Kensai da Dragon 189: +1 a cada 3 níveis e iniciativa -1 a cada 4, como no jogo; os tetos do livro (+5 e -3) ENFRAQUECERIAM. Mestre no Combat & Tactics: já no ESTADO | nada |
| MAGIAS-LIVROS | P336 | 115 diferenças contra o livro | nada: o Rafael disse "por enquanto não vamos mexer" (FALAS.md:703) |
| QUEBRAS-DE-REGRA-3, GUIA-PROVAS-SEM-PARTIDA | P270, P275 | já têm dono no univo-core (`ORDEM-DE-TRABALHO.md` e as provas de lá) | nada aqui |
| PATRULHEIROS, PATRULHEIROS-2 | P334, P322 | O livro do patrulheiro não tem arqueiro: o `FERALAN` do livro é outra coisa. O Archer élfico é kit de guerreiro | citar a fonte certa na ficha do Arqueiro |
| XAMA-2, XAMA-FEITICEIRO | P322 | Três livros, três preços para o xamã. A 2ª edição lida não tem conjurador espontâneo | escolher um livro e escrever qual |
| MAGIA-SELVAGEM | P322, P148 | As duas tabelas do Tome of Magic; a de variação de nível para no 9 | comparar com a tabela de surtos do jogo |
| CRIATURAS-DA-EQUIPE | P374, P318 | Ajuste, armadura, movimento e vida de 11 raças. Cuidado: limites com `*` vêm da Dragon 205, não do livro | fonte das raças novas |
| GHOSTWISE | P84, P191 | Fala telepática: 20 pés na 3ª, 30 na 5ª, com língua em comum, uma pessoa por vez | só texto da raça |

## Espadachim (Blade) e Escaldo (Skald) contra o Complete Bard's Handbook (leva 21, por leitura)

| Kit | No livro | No jogo | Situação |
|---|---|---|---|
| Blade | Weapons Display: inimigos -2 na moral, aliados +1 no ataque, 1 vez por encontro | Exibição de armas: aliados +1 para acertar, 3 por dia, no 3 | falta só a moral dos inimigos |
| Blade | Defensive Spin: armadura melhora metade do nível; quem o ataca pode levar dano | Giro Defensivo: +1 por nível, até +10, preso ao chão | número do Baldur's Gate, mais forte que o livro |
| Blade | Offensive Spin: assusta um alvo | Giro Ofensivo: +2, um ataque a mais, dano máximo | só o nome é igual |
| Blade | Trick Throw: a pena do tiro mirado cai 1 a cada 5 níveis | não há | o motor não tem tiro mirado |
| Blade | luta como ladino, sem bônus de ataque nem dano | Sede de lâmina até +5 e ataque extra, vindos de outra fonte | escolha nossa, já feita |
| Skald | Battle Chant: +1 no ataque e no dano | +1 para atingir e dano com toda arma | igual; no livro, o dano só com espada larga, machado ou lança |
| Skald | War Chant: vida igual aos dados de vida dele, +1 em ataque, dano, salvaguarda e armadura | Canto de guerra, Canto antes da batalha | falta o +1 de salvaguarda; a vida usa o nível do aliado |
| Os dois | perdem, no 10, o uso de itens mágicos escritos | não perdem | DECISÃO da EET: o livro tira, o original não; tirar enfraquece (P320, P341) |

## Duas fontes de 01/01/2027, 10h29, contra a leva 21 (só por leitura)

**MAGIAS-TEXTO-E-EFEITO (P154).** O EE Fixpack (Core Fixes) já está instalado. Conferidas no arquivo e certas: Veneno (60 s; 2 a 6 por rodada), Convocar Raios (cresce até o 20), Graxa, Ordem, Proteção contra o Mal, Invisibilidade de 3 m, Detectar Ilusões (4 m), Dissipar Invisibilidade (36 m), Armadura Fantasma, Armadura Espiritual, Emoção: Medo, Esfera Vitriólica. Sobra:

| Magia | O que há | Situação |
|---|---|---|
| Mortalha de Fogo (3 textos) | "podagras de fogo saem do corpo": podagra é a doença gota | CORRIGIDO em `correcoes_tlk.json` e no `consertos_textos`: "jatos de fogo" |
| Esfera Cromática `spwi118` | no nível 7 o texto diz paralisa; o efeito é atordoar (45) por 2 turnos. Os níveis 2 e 6 não dizem a duração (10 s e 1 turno) | CORRIGIDO em `correcoes_tlk.json`, com os dois prazos |
| Emoção: Coragem e Esperança `spwi426`, `spwi427` | os textos dizem 3 m e 2 m; as duas usam o mesmo projétil, raio 128 (o da Emoção: Medo, 2,5 m) | CORRIGIDO em `correcoes_tlk.json`: 2,5 m nos dois (128 pontos = 2,25 m pela escala das outras magias) |
| Invocação de Animal I `sppr402` | o texto dizia 2 ou 3 | CORRIGIDO em `correcoes_tlk.json`: 1 ou 2 (10 lançamentos limpos na leva 20: 5 com 1, 5 com 2) |
| Invocação de Animal II `sppr501`, III `sppr602`, Conjurar Animais `sppr604` | 1 a 3, 2 ou 3, 1 ou 2 | CERTOS, nenhum fora do texto (01/01, `provar_animais.py`, saída 0): II deu 1 duas vezes e 2 cinco (3 não saiu); III deu 2 quatro vezes e 3 uma; Conjurar deu 2 nas seis |
| Invocação de Monstro I a VII, Convocar Sombra, Espreitador, Inseto Gigante | contagem do texto contra o efeito 331 | CERTO por leitura: 2d3, 1d6, 1d4, 1d3, 1d3, 1d3, 1d2; 3; 2; 1 mais 1d2 |
| Hobgoblin e kobold invocados `hobgobsu`, `koboldsu` | a ficha diz 0 ataques por rodada | com o arco, certo: ele põe 2 (efeito 1). Mas são 20 flechas (10 rodadas) e a Invocação III dura 13 ou mais; depois sobra a espada, com 0 ataques. DEFEITO, 3 partidas em 3 (01/01): sem flecha o hobgoblin tirou 4 a 6 e o kobold 0; com 1 ataque na ficha, 74 a 89 e 34 a 40. Conserto: componente 2880 |

**PROVA-DA-SAGA (P176).** Lidos os relatos que tocam o que está instalado:

| Relato | Na leva 21 |
|---|---|
| A1, Dorn recusado volta com a fala do BG2 | não se aplica: a recusa grava `DORNP_`, a fala do BG1 |
| A2, EET 210, postura do Defensor Anão | consertado: `consertos_relatos.tph`, e o `bugs_conhecidos.py` confere (eet-210) |
| A8, Imoen some no fim do SoD com "ToB-Style NPCs" | Causa de 2017 consertada no EET. O EndlessBG1 destrói a Imoen no fim do BG1, mas o `BD0103` cria outra (`bdimoen`) e o registro antigo fica no save com área vazia. 1ª partida: o epílogo a trouxe nos três casos ("Ei! Aqui!"); a conversa não abriu NEM no controle, porque a prova deixava o herói longe. Refeita com ele ao lado (01/01, rodada 5): controle e `fora` andam (BD_PLOT 665); `membro` parou, mas a prova pulava o palácio (BD0103, plot 54), que cria a Imoen nova. Com essa passagem (rodada 9): `fora` anda e `membro` para de novo (660; 2 em 2), mesmo com a Imoen do palácio respondendo lá. Partindo do SAVE feito no palácio, como quem joga (rodada 11): `fora` e `membro` andam (665, Imoen na área). NÃO é defeito: era a prova, que mandava tudo numa partida só |
| A12 e A13, textos 31809 e 262086 | certos: `BPENDA` usa 231809 e `MOVIDESC` usa 62086 |
| A14 e A15, o Plano de Bolso some ao recarregar | CERTO em partida (01/01, leva 20, `provar_plano_de_bolso.py`): a carga TIRA mesmo o poder (com a variável em 0 ele não volta) e o `baldur25` o devolve, um só, pronto e funcionando; vale também para o save feito dentro do Plano. Falta só um detalhe: na 2ª visita o jogo recusou a gravação logo na chegada; repetindo 19 s depois |
| A17, Minsc ou Dynaheir morto no acampamento | certo na `BD1000`: as condições do conserto estão lá |
| B6, rakshasas cedo demais (SCS 8050, instalado) | certo: o roteiro pede capítulo maior que 17, já na conta da EET |

## Três fontes sobre nomes, deuses e companheiros, contra a leva 21 (01/01/2027, só por leitura)

Nada do que muda enredo entrou. As trocas de texto estão em `traducao/correcoes_tlk.json` e valem na próxima vez que o `corrigir_textos.py` rodar; em memória, sobre a leva 21, elas mudam 67 textos e não sobra nenhum.

**FONTES-DEUSES-E-TITULOS.** A fonte dá o nome de cada clero. No jogo, os textos do Icewind Dale 2 traduziam metade deles e deixavam a outra em inglês.

| Achado | Pedido | Situação |
|---|---|---|
| Dreadmaster, Stormlord, Morninglord e Painbearer em inglês, com a tradução já usada em outra fala | P19 | CORRIGIDO: Mestre do Terror (67900), Senhor das Tempestades (286958), Senhor da Manhã (287625), Portador da Dor (297123) |
| Silverstar e Battleguard em inglês, sem tradução em lugar nenhum | P19 | CORRIGIDO com tradução nossa: Estrela de Prata, Guarda de Batalha |
| Fala 290441: "Minha deusa é a *mãe* de Auril", dita por um sacerdote de Talos | P19 | CORRIGIDO: o original diz "My god is the *master* of Auril" |
| Ilmater, Mask e Tempus tratados no feminino; "Demarca de Máscara" | P19 | CORRIGIDO: são deuses, e Mask é nome |
| Kit `BROKEN_ONES`: o nome diz "Monge dos Que Estão Quebrados", a descrição diz "Alquebrados" | P19, P316 | CORRIGIDO: Monge dos Alquebrados |
| Selune sem acento (19 textos contra 386), Myrkulyte, Moonblade, "Moça da Lua", Guardiões do Conhecimento | P19 | CORRIGIDO pela forma que o jogo mais usa. "Emma Moonblade" é sobrenome e fica. O texto 284405 também, por trechos só dele |
| O título da Astrid, "Vigília de Helm", é também o nome de um poder do kit Sacerdote de Helm (305861) | P385 | DECIDIDO pelo Rafael em 01/01/2027: o título passa a "Vigilante de Helm", o nome que o jogo já dá a esse clero (287627) |
| "Clériga da Guerra" (Branwen) e "Vigilante de Helm" | P385, P387 | CONFERE: Warpriest e Watcher são postos do livro |
| Bane e Bhaal estão mortos na época do Baldur's Gate, e o kit Sacerdote de Bane se escolhe lá | P322 | nada: o kit vem do Icewind Dale 2, que se passa antes; mudar seria enredo |
| Arma favorecida | P308 | nada: só existe na 3ª edição; o jogo segue a 2ª, que não tem esse campo |

**FONTES-NOMES-DOS-REINOS.**

| Achado | Pedido | Situação |
|---|---|---|
| Nomes das seis biografias que estão nas listas desta fonte: Lureene, Evendur Amblecrown, Malark Greycastle, Ielenia, Meliamne, Murithi Ankhalab, Underbough, Andry, Merric, Corrin Thorngage, Krusk, Shautha, Dench, Feng, Gell, Ront, Thokk, Hornraven, Eberk Ungart | P362, P364 | CONFERE: povo e sexo certos em todos |
| Nomes svirfneblin, duergar e drow, e Thamior, Silaqui e Vadania | P364 | a fonte não os traz; continua valendo a do `BIOGRAFIAS.md` |
| **Luth Hornraven e Bodil Hornraven têm o mesmo sobrenome**, e nenhum texto explicava | P362, P286 | DECIDIDO pelo Rafael em 01/01/2027: são parentes, ela é sobrinha-bisneta dele. Nenhum sobrenome muda. A cena está escrita em `docs/CENA-LUTH-BODIL.md` e espera a leitura dele |

**FONTES-COMPANHEIROS-PELOS-LIVROS.** Tendência e classe dos recrutáveis que a fonte descreve, lidas nas fichas.

| Achado | Pedido | Situação |
|---|---|---|
| Jaheira Neutra e Boa nas 11 fichas; a fonte diz Neutra | P387 | não é defeito: é o componente 4050 do Tweaks Anthology, já escrito em `fichas-wiki-motivos.json` |
| Os outros | P387 | CONFERE: tendência e classe iguais às da fonte |
| Romances, quadrinhos e 5ª edição: mortes, traições, Jaheira de Mielikki, Yoshimo de Kozakura, Xzar e Montaron a serviço de Sarevok | nenhum | fora: contradizem o jogo e mudam enredo |
| Fichas da Dragon 262 (Jaheira e Sarevok) | P386 | a fonte não achou os números; nada a usar |

**MESMA-CRIATURA-EM-CADA-JOGO, contra a leva 21 (01/01/2027, por leitura).** Um corpo por golem em todos os jogos: carne, pedra, areia, cérebro, osso, magia, neve e colossal têm corpo próprio; ferro e adamantita dividem o `GOLEM_IRON`, como no BG2. Gigante da colina com `GIANT_HILL` (o verbeeg do BG:EE não aparece). Nenhum defeito de corpo.
Nomes errados achados no caminho, CORRIGIDOS em `correcoes_tlk.json`: 269185 "Golem de Água Menor" (o inglês é Lesser Water Elemental, 6 fichas) e 226705 e 226706 "Elemental do Fogo" (Lesser Fire Elemental, 14 fichas).

**RASTROS-E-PROJETEIS, contra a leva 21.** O que trava o jogo não existe nela: cor de faísca 0 ou 13 em diante (efeito 41 em 4 arquivos e 88 projéteis com faísca, todos de 1 a 12); cometa só no `comet`, do jogo original. O resto é consulta para desenho novo.

**ALINHAMENTO-POR-ATOS.** Nada a mudar: nos jogos da saga só a reputação muda por atos. A troca de alinhamento (2200) é regra nossa, sem número de jogo para comparar; o único mod que faz o mesmo (Virtue) não publica os números.

## Entregas antigas que ninguém citava, contra a leva 21 (01/01/2027, só por leitura)

| Fonte e achado | Pedido | Situação |
|---|---|---|
| CONTRAFEITICOS, o texto de quem derruba proteção | P154 | Novo `ferramentas/remocoes_no_texto.py`: 12 magias, a lista do texto contra o que o arquivo tira (tipo, nível e o poder que atravessa imunidade). Eram 6 erradas: Raio Rubi, Perfurar Escudo e Golpe de Feitiço com a lista velha colada na nova (oito nomes repetidos), resto solto no Chicote de Khelben, Invisibilidade em Massa ausente nas duas Visão Verdadeira. CORRIGIDO em `correcoes_tlk.json`: com ele, 0. As listas do Fender, da Palavra Secreta, do Ataque de Feitiço, do Perfurar Magia, do Oráculo e do Detectar Ilusões estão certas |
| CONTRAFEITICOS 4, Palavra Secreta é do 4º e o efeito tem poder 5 | P154 | é de propósito: com poder 4 o Globo de Invulnerabilidade a barraria. O Golpe de Feitiço tem poder 10 e por isso é o único que tira o Escudo Antimagia (imune aos poderes 1 a 9); o texto não dizia, agora diz |
| ESTADO-ESQUECIDO N1, a missão do Rasaad para quando o romance vence o prazo | P176 | consertado: as duas conversas da missão pedem `!Global("RASAAD_ROMANCE","GLOBAL",1)` |
| ESTADO-ESQUECIDO N2, Neira morta antes da conversa deixa o Rasaad sem enredo | P176 | consertado: há uma fala para `Dead("NEIRA")`, e ela põe `RASAAD_PLOT` em 1 |
| ESTADO-ESQUECIDO N3, o capítulo pula para 8 ainda no Baldur's Gate 1 | P176 | NÃO há caminho por roteiro: dos 31 arquivos que avançam o capítulo, só o `BDCUT10` (abertura do Siege of Dragonspear) vai do 7 ao 8, e quem o chama é o `BD0021`, com `bd_plot` de 61 a 63; os do BG1 pedem o capítulo anterior ou gastam a própria condição |
| ESTADO-ESQUECIDO N4 e N5, variáveis de quem morre e dias da Jaheira | P176 | relatos de 2013 na versão 1.2; N4 só se vê em partida, N5 é só texto |
| DEFESA-DOS-MONSTROS, ANIMAIS-2, POCOES-E-VARINHAS-2, MAGIAS-FRACAS-2 | P310, P338, P336 | dão número de livro, não defeito: servem a quem faz as tabelas desses pedidos |

## Revisões do Duet de 27 e 28/12 que ninguém tinha lido (01/01/2027, só por leitura)

**DUET-REVISAO-INTERFACE.** Quatro achados, conferidos no código de hoje:

| Achado | Situação |
|---|---|
| 1. O que ficou por entregar (talento, perícia, cor, ouro do Rupert) caía no save carregado depois, em quem tivesse o mesmo nome | CORRIGIDO: o botão Carregar esquece a fila (`uvAparCarregou`), menos ao importar personagem. Com teste; falta ver em jogo |
| 2. Trocar o filtro da janela de talentos trocava o talento escolhido | CORRIGIDO: a escolha acompanha o talento. Com teste |
| 3. Quatro opções da LeUI sem tradução em Jogabilidade | NÃO é defeito: elas só existem na lista de Gráficos, que as traduz ao abrir |
| 4. Na interface clássica a janela do diário (1760) abre sem fundo | ABERTO, com a EET: o código confirma, só atinge quem desinstalar a `iwd2_ui` |

As cinco suspeitas da revisão continuam por medir em jogo.

**DUET-RECRUTAMENTO-SEM-PROVA.** O item 4, recusar o convite, não tinha prova nenhuma. Novo `ferramentas/recusas_de_recrutavel.py`: segue cada "não" até o fim da conversa e diz o que a pessoa faz. Na leva 21, 198 conversas com convite; em 11 casos alguém vai embora, e os 11 têm motivo escrito no programa. O último foi provado em partida:

| Caso | Pedido | Situação |
|---|---|---|
| Aerie, na tenda, com o Kalah vivo: "Estou indo embora" (falas 3 e 50) | P35, P151 | CERTO em partida (01/01, leva 20, `provar_aerie_recusada.py`): recusada, ela sai, e o roteiro da AR0607 a traz de volta ao circo depois do Kalah, igual a quem respondeu "espere aqui" |

Sem prova ainda, do mesmo arquivo: briga entre dois quando um é convidado, quem espera quando a saga troca de jogo, romance com dispensa no meio, casal com uma vaga só, morto enquanto espera.
**CONSERTO-PAGINAS-DA-MORTE** já está aplicado no `univo_vidente` (@623). **DUVIDAS-P293 e REGRAS-QUE-FALTAM** são do univo-core; não conferidas aqui. **DUET-MODS-HISTORIA 1 a 5** são conteúdo novo: versão 2.

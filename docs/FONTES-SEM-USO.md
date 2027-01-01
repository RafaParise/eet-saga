# As 12 fontes do Duet que ninguém citava (triagem de 01/01/2027)

Das 67 `entrada-duet/FONTES-*.md`, 12 não apareciam em documento nenhum da EET nem do univo-core. Lidas: as duas primeiras por inteiro nas tabelas; das outras dez, só as seções de achados, divergências e faltas. Nada foi instalado.

| Fonte | Pedido | O que muda | Próximo passo |
|---|---|---|---|
| EFEITOS-DO-MOTOR | P391, P168 | Lista valores de efeito que fecham o jogo. Virou `ferramentas/efeitos_que_fecham.py`: leva 21 em 0 (317.732 efeitos; 41 mil dos tipos perigosos). A fonte erra no 140: a IESDP diz que fecham os tipos 1 a 8, não só o 8 | pôr na auditoria única e rodar na versão final |
| EFEITOS-DO-MOTOR | P391, P138 | O efeito 239 (Visão de Longa Distância) é dado como sem função no motor 2.5. Usam: `sppr415`, `spwi424`, `uvba05fd`, `uvclari`. SUSPEITA: a página não fala do nosso motor, 2.7 | FECHADO 01/01: FUNCIONA. Partida na leva 20 com controle: com a magia, o mapa abre e o ponto clicado acende; sem ela, nada. A fonte não vale para o motor 2.7 |
| COMBINACOES-MODS 3 | P176 | EET 14 com EE Fixpack: o Raio Gélido do Guardião Insone (BD0130, começo do SoD) fechava o jogo; "consertou" ao pôr o Fixpack nos dois jogos e subir para a 14.1, dito só por quem relatou | FECHADO 01/01: NÃO fecha o jogo. 6 raios no Abdel e 12 na equipe de seis, com dano e lentidão na tela (leva 20, `provar_visao_e_raio.py`, saída 0) |
| COMBINACOES-MODS 4 | P82, P176 | A emboscada do Gorion ia para a AR2700, visto também no Linux. Na leva 21, por leitura, nenhum roteiro `cut*`, `bg*`, `ar26*` e `ar27*` junta a AR2700 com Gorion ou com áreas do BG1 | nada; a rodada 34 pede a causa |
| COMBINACOES-MODS 2, 7, 20 | P176 | CONFERIDO. 2 (música do menu do BG1) e 7 (Korlasz) já estão no `BUGS-CONHECIDOS.md` como relatos 288 e 268 do Fixpack, ainda por medir em jogo. 20 (experiência alta no prólogo do IWD2) não se aplica: é do componente 130 da IWD_EET_Integration, e aqui só o 100 está instalado | medir 288 e 268 |
| PUNHO-DO-MONGE | P324, P139 | Dano do punho por nível em cada jogo e edição; o IWD2 conta os ataques por rodada de outro jeito | usar como fonte na ficha do monge |
| BARDOS, BARDOS-2 | P322, P139, P391 | CONFERIDO contra o livro, abaixo. Um defeito: o texto da habilidade Canção do Escaldo dizia +2 e +4; a canção dá +1, +2 no 8 e +3 no 14. Corrigido no `setup.tra`, com teste | entra na próxima montagem |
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
| Esfera Cromática `spwi118` | no nível 7 o texto diz paralisa; o efeito é atordoar (45) por 2 turnos. Os níveis 2 e 6 não dizem a duração (10 s e 1 turno) | POR FAZER: texto, pelo `consertos_textos.py` |
| Emoção: Coragem e Esperança `spwi426`, `spwi427` | os textos dizem 3 m e 2 m; as duas usam o mesmo projétil, raio 128 (o da Emoção: Medo, 2,5 m) | POR FAZER: 2,5 m nos dois textos |
| Invocação de Animal I `sppr402` | o texto diz 2 ou 3; a wiki diz que vêm 1 ou 2. O arquivo pede 14 níveis, de lobo (4) e cão (2) | SUSPEITA: uma partida, contar os animais |

**PROVA-DA-SAGA (P176).** Lidos os relatos que tocam o que está instalado:

| Relato | Na leva 21 |
|---|---|
| A1, Dorn recusado volta com a fala do BG2 | não se aplica: a recusa grava `DORNP_`, a fala do BG1 |
| A2, EET 210, postura do Defensor Anão | já no `BUGS-CONHECIDOS.md`; não conferido aqui |
| A8, Imoen some no fim do SoD com "ToB-Style NPCs" | O COMPONENTE ESTÁ INSTALADO (cdtweaks 4020). Ele exclui 4 fichas da Imoen; falta ler o epílogo ou passar por ele em partida |
| A12 e A13, textos 31809 e 262086 | certos: `BPENDA` usa 231809 e `MOVIDESC` usa 62086 |
| A14 e A15, o Plano de Bolso some ao recarregar | há conserto: o `baldur25` devolve o `SPIN649` a quem não o tem; falta a partida |
| A17, Minsc ou Dynaheir morto no acampamento | certo na `BD1000`: as condições do conserto estão lá |
| B6, rakshasas cedo demais (SCS 8050, instalado) | certo: o roteiro pede capítulo maior que 17, já na conta da EET |

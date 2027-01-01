# Decisões que mudam o alinhamento, com cor nas respostas (P182 e P183, 25/12/2026)

## O que o motor permite [lido na versão final]
- Ação 159 `ChangeAlignment(Object, Align)`: existe e já é usada pelo `bddebug`. Falta ver em jogo se ela vale para o personagem criado e o que faz com kit, itens e magias.
- A lista de respostas é desenhada pelo menu (`worldPlayerDialogChoices[i].text`), que é Lua: dá para colorir sem tocar no texto do jogo. O Lua recebe só o texto e o marcador, não o número da resposta: a tabela teria de ser por texto, e texto igual em lugares diferentes precisa de cuidado.

## O tamanho [contado]
- 4.740 diálogos, 95.820 respostas, 60.047 textos diferentes.
- Só 67 respostas mexem na reputação e 9 no alinhamento, e parte dessas é do `bddebug`, a ferramenta de teste. Todo o resto teria de ser classificado pelo que a resposta DIZ e pelo que ela FAZ (roubo, ameaça, ajuda sem paga, morte).

## Desenho proposto
1. Contador por eixo (bem e mal), com peso pequeno por escolha e faixa larga: uma grosseria não derruba um paladino. A ordem e o caos ficam de fora na primeira vez.
2. Só leva cor quem tem peso, ou a tela vira árvore de Natal: "adeus" não é azul. Azul = escolha moral neutra de verdade.
3. Classificação por lote, com a consequência no roteiro como primeira prova e a leitura do texto como segunda; amostra conferida à mão e taxa de erro escrita.
4. Nada do enredo muda: só se acrescenta (contador, cor e a mudança).

## Prova barata antes de tudo
Numa cópia, só um diálogo: três respostas coloridas, contador, `ChangeAlignment` no personagem criado, foto da ficha antes e depois, com um paladino e um item preso ao alinhamento.

## P212: a fala que você não pode escolher também aparece (pedido de 25/12/2026, 21h39)
Contado na `_prova-p195` (gatilho da resposta, só leitura): **7.144 respostas com requisito do personagem, em 762 conversas**. Classe 2.455, carisma 1.723, kit 1.253, alinhamento 962, raça 640, inteligência 540, força 535, sexo 404, sabedoria 261, constituição 114, destreza 114, reputação 105 (uma resposta pode ter mais de um).
- **O exemplo dele:** na conversa da Icasaracht (`dicasa.dlg`) o único requisito do personagem é o alinhamento: 21 respostas para quem é mau e 21 para quem não é. Não há fala de discípulo de dragão nela, nem gatilho de kit com esse nome em conversa nenhuma da saga. Conferir nos jogos originais antes de dizer que falta: pode ser gatilho escrito de outra forma. Não inventar a fala.
- **Desenho proposto (nada provado):** o motor não entrega à tela a resposta cujo gatilho falha. Então cada uma ganha uma gêmea com o requisito NEGADO e o resto do gatilho igual (missão, item, momento), com o texto apagado e o requisito na frente: `[Carisma 18]`, `[Só Discípulo de Dragão]`, `[Elfo]`. A tela recusa o clique e a tecla dela.
- **Cuidados:** (1) gatilho com OR ou com requisito misturado a estado do enredo: negar só a parte do personagem; o que depende do enredo NÃO aparece, senão conta o que ainda vai acontecer. (2) Par de gêmeas do próprio jogo (mau e não mau com a mesma ideia): mostrar as duas dobra a lista; decidir com foto. (3) Resposta apagada não pode mudar o número das outras no teclado nem prender a conversa que só tenha ela. (4) Fala que o NPC diz (gatilho do estado) é outra conta, ainda não medida.
- **Cor:** a cor do P183 vale na liberada; na bloqueada, a mesma cor apagada. Vermelho é só alinhamento mau, nunca "bloqueado".
- **Prova barata:** a mesma da de cima, na mesma conversa: um personagem com carisma 18 e um com 10, duas fotos.

## P333 e P182: a régua, com fonte (proposta de 29/12/2026, nada instalado)

### O que o jogo faz hoje [Certo, lido no executável e nos dados]
- **Matar pesa pouco e só às vezes.** `CGameSprite::ApplyTriggers` só desconta reputação pela morte de cinco classes (INNOCENT, FLAMING_FIST, CANDLEKEEP_WATCHER, AMNISH_SOLDIER, TOWN_GUARD) ou de quem traz peso próprio na ficha (byte 0x7f: 17 fichas).
- **Roubar não pesa nada.** `STEAL`, `INJURE_INNOCENT`, `MONEY_BEGGAR` e `KILL_EVIL` são colunas da `reputati.2da` que o executável nunca lê.
- **Nos dois Icewind Dale nada pesa.** O Icewind Dale original tem 162 atores INNOCENT postos nas áreas (99 fichas); na saga, zero. O autor do iwd1_eet trocou a classe por NO_CLASS, de propósito (nota dele no `Main_Component.tph`). Ele também deixou uma tabela zerada (`idreput.2da`), mas nada a usa: a campanha `ID1` aponta para a `REPUTATI` comum. Basta a classe para o peso voltar (componente 2210, 108 fichas com as que o roteiro cria).
- **O Icewind Dale 2 conta e joga fora:** 65 respostas mexem na conta `Good` e 63 na `Law`; nada as lê.
- Toda mudança de reputação passa por uma função só: `CInfGame::ReputationAdjustment(short, int)`. A doação ao templo entra por `CScreenStore::OnDonateButtonClick`, então dá para saber a origem.

### A régua proposta (mod Virtue v19, SimDing0, https://www.pocketplane.net/virtue/; roda no BG2 desde 2004)
| Regra | Valor | Fonte |
|---|---|---|
| Conta à parte da reputação, 1 a 20; o bom começa em 14, o neutro em 11, o mau em 7 | igual | Virtue, ET_BALDR.BAF |
| Abaixo de 7 vira mau; de 9 a 12, neutro; acima de 14, bom. 7, 8, 13 e 14 são folga: ninguém muda por um ato pequeno | igual | Virtue, ET_BALDR.BAF; Dungeon Master's Guide, "Charting the Changes": ato pequeno muda aos poucos |
| A ordem ou o caos do personagem não muda | igual | Virtue |
| Ato que já mexe na reputação: o mesmo peso na conta | igual | Virtue, setup-virtue.tp2, linhas 482 a 527 |
| Doação ao templo: não conta | 0 | Virtue: só os atos dos roteiros e conversas contam, e bondade não se compra |
| Matar inocente ou guarda | o peso da `reputati.2da` | tabela do próprio jogo |
| Bater carteira ou roubar loja, com sucesso | -1 | `reputati.2da`, STEAL = -10, que o motor deixou de ler |
| Exigir pagamento adiantado de quem está em perigo | -1 | Virtue, UHMAY01 |
| Atacar quem não é inimigo, pela conversa | -1 | Virtue, GORMAD1 |
| Mandar matar, ou deixar matar quem se podia salvar | -2 | Virtue, COR, ANOMENJ e VICONI |
| Recusar a recompensa | +1 | jogo, aewimer1 |
| Libertar ou poupar | +1 | jogo (reputação por libertar) e Virtue, ET_DJINNI |
| Respostas do Icewind Dale 2 | o +1 e o -1 que elas já somam em `Good` | jogo original |

### O que NÃO entra
- A regra do livro que dobra a experiência do nível seguinte a quem muda de alinhamento (Dungeon Master's Guide, "Effects of Changing Alignment"): mexe na dificuldade.
- A felicidade dos companheiros pela conta nova (o Virtue troca): mudaria quem fica e quem vai embora.
- Texto original reescrito. A mudança aparece como aviso no alto do personagem e na ficha.

### Decisão do Rafael: LIGADA (30/12/2026: "Pode fazer o que mais recomenda tem o meu sim")
- **A queda do título é outra opção, "Queda do Paladino e do Patrulheiro", e nasce LIGADA** (sim do Rafael em 01/01/2027): cai na hora quem já deixou o bem (`UVVIRTF`). Desligada, o alinhamento muda e o título fica. O que quem cai ganha em troca: `QUEM-CAI.md`.
- A troca nasce ligada e se desliga em Todas as Opções, "Alinhamento Pelos Atos" (`virtude_troca.lua` põe `UVVIRTD` em 1). Desligada, a conta segue andando; o que já mudou fica.
- Paladino que deixa de ser bom e ordeiro, e patrulheiro que deixa de ser bom, perdem o título, como o próprio jogo faz nas provas do Inferno (`ar2901.bcs`: `RemovePaladinHood`, `RemoveRangerHood`). A diferença a favor do jogador: o título volta quando os atos o trazem de volta (conta acima de 14, reputação acima de 9 e experiência que já pague o nível na tabela do título). O título perdido no Inferno não volta por aqui.
- As outras classes e os kits não perdem poder: o jogo original não cobra. O item que recusa o novo lado passa a ser recusado (`ALINHAMENTO-PRESO.md`).
- Prova em partida: `ferramentas/provar_troca.py`.
- **O que a partida mostrou (30/12/2026):** paladino vira neutro ou mau e cai (o jogo escreve "Seus feitiços de sacerdote foram desativados"); volta ao bem e recupera o título e os poderes; patrulheiro igual; druida que vira bom não perde nada. **O item que recusa o novo lado e já está vestido continua vestido** (Carsomyr e o Medalhão da Purificação, no save).

### O que foi proposto antes da decisão
- Paladino: no Virtue ele cai no segundo ato mau. Hoje cai só pela reputação. Proponho manter o motor (reputação) e somar a queda quando o alinhamento sair de leal e bom, que é a regra da classe em qualquer edição.
- Item e kit presos ao alinhamento: com a mudança, o jogo passa a recusar o item, como recusa a qualquer um. Provar em partida antes de instalar.

### A lista, e o que ela vale (29/12/2026)
- `python3 ferramentas/atos_morais.py JOGO PASTA_DO_TEXTO` (~20 s): 95.593 respostas filtradas por palavra e por efeito; 912 candidatas, todas lidas. **339 deviam pesar e hoje não pesam**, em 116 conversas: 128 de +1, 168 de -1 e 43 de -2 (eram 213 até a leitura das azuis, 29/12, 12h). Candidata sem veredito reprova. Tabela: `docs/ATOS-MORAIS.md`.
- Já pesam 438 atos de conversa e roteiro: 274 `ReputationInc`, 26 `ReputationSet`, 10 `ChangeAlignment` e 128 das contas do Icewind Dale 2.
- Limite: a busca é por regra. Ato dito de um jeito que nenhuma regra prevê não aparece; a lista não prova que as outras respostas são neutras, e o P182 pede 100% classificadas.

### Vantagem de ser mau (P331): o que a conta mostra
- Pelo ALINHAMENTO, o mau quase não perde: 3 conversas sem troca (`jatermin`: broche da Jaheira com reputação baixa; `orduli`: 583 de experiência por pessoa e 3 itens, exige reputação 15; `slilmat`: consertada no 2180) e 9 em que ganha mais.
- Pela ESCOLHA na mesma fala: das 149 respostas más, 8 rendem menos que a melhor honesta em experiência, ouro e itens. A maior é mandar executar por furto na torre (`kpdomo01` f58), 2.583 de experiência por pessoa a menos.
- Fora da conta: a missão que a escolha honesta abre e que paga capítulos depois. Por isso **não está provado** que o caminho mau compensa no total.
- A perda grande não está nas conversas: loja a 10 vezes o preço com reputação 1 ou 2, e a 70% com 20 (`repmodst.2da`, original).

### Componentes
1. **Conta de virtude e os 339 atos** (juntos): ESCRITO, componente 2200. `virtude.tph` + `virtude_atos.tph` (gerado): cada `ReputationInc` soma o mesmo na conta, a conta `Good` do Icewind Dale 2 soma junto, os 339 atos entram uma vez por conversa (a chantagem de `bdmaxwel`, `bdtherto` e `bdaraya` conta como uma só), e o alto do roteiro de cada campanha avisa e troca o alinhamento. `virtude.so` (`ferramentas/virtude/virtude.c`) soma morte e furto. Testado com o WeiDU em pasta temporária; **nada visto em partida**.
2. **O que a partida tem de mostrar:** a conta subir e descer com cada tipo de ato (conversa, morte, carteira, loja), a doação não somar, a ficha antes e depois, e o que o motor faz sozinho com kit e item preso ao alinhamento.
3. **Moradores do Vale**: ESCRITO, componente 2210 (`moradores_do_vale.tph`): a classe INNOCENT de volta nas 108 fichas do Icewind Dale 1, com o jogo original como fonte. PROVADO em partida (abaixo). O Icewind Dale 2 fica sem fonte.
4. **Vantagem do mau (P331)**: ESCRITO, `mau_bem_pago.tph`, componente 2220; PROVADO em partida (abaixo), menos Errard e Viekang, só por leitura. Em sete missões do BG2 o lado mau pagava menos; os valores são os do componente 270 do aTweaks v4.53 (aVENGER e Wisp, https://github.com/FredrikLindgren/aTweaks), licença CC BY-NC-SA 3.0, que passa para o nosso arquivo. Só números: nenhuma fala nova. Testado com o WeiDU em pasta temporária.

5. **Cores nas respostas (P183)**: ESCRITO, componente 2240 (`cores_da_fala.tph`), depois do 2200. Verde soma, vermelho tira, azul é a irmã da mesma fala que não muda nada; fala em que nada pesa fica como sempre foi. A cor sai da própria ação que soma na conta, sem segunda lista. Opção de desligar na página Todas as Opções. Confere: `ferramentas/cores_da_fala.py` (29/12, 95.821 respostas: 196 verdes, 312 vermelhas, 863 azuis; 0 cor diferente da ação, 0 palavra mudada).

### O que a partida mostrou (29/12/2026, `ferramentas/provar_virtude.py`, cópia da leva)
| Ato | Conta | Resto |
|---|---|---|
| Resposta boa (`11elytha` f44) | 14 para 15 | |
| Resposta má (`10firtha` f3) | 15 para 14 | |
| Soltar quem se rendeu (`palern` f0 r1) | 15 para 16 | verde na tela, com aviso (leva 6d, 13h46) |
| Chantagem (`bdmaxwel` f5 r1) | 16 para 15 | vermelha na tela, com aviso |
| A mesma chantagem no outro arquivo (`bdtherto` f6 r1) | não muda | resposta dada, sem aviso novo: desconta uma vez só |
| Carteira batida com sucesso (`virtude.so`) | 14 para 13 | |
| Lehtin e Bodhi pelo lado mau | não muda | 70.750 de experiência por pessoa, o que o 2220 promete |
| Ovos do dragão, Trademeet, Garren, Cragmoon e Elgea (`provar_paga.py`) | não medida | 25.000 e 74.500; 37.500 e 3.000 de ouro; 44.500 por pessoa; 10.000 e 15.000 divididos pela equipe |
| Nalia ou Cernd na despedida (leva 6, digital 5aceef8b) | não medida | 25.000 por pessoa; com o 2220 de antes do 33c297b era 0 (controle) |
| Furto em loja, pelo botão FURTAR | 14 para 13 | o objeto vem e o ouro não muda; o botão só existe para ladrão, bardo e combinação com ladrão |
| Compra na mesma loja (controle) | não muda | gasta 15 de ouro |
| Doação de 20.000 ao templo | não muda | reputação de 11 para 12 |
| Morador do Vale morto, com a classe do 2210 | desce 4 | reputação de 11 para 7, com aviso na tela |
| A mesma ficha com a classe de antes (controle) | não muda | reputação não muda |

Cores (29/12/2026, `ferramentas/provar_cores.py`, saída 0): uma conversa do BG1, uma de cada Icewind Dale, uma de Dragonspear, uma do BG2 e uma do Trono, cada uma com as cores que a lista manda e nenhuma outra; com a opção desligada, todas voltam à cor de sempre.

**As 863 azuis foram lidas (29/12/2026, 12h).** As fotos tinham mostrado azul que o olho não aceita (`charle` f21 r3 ataca, `daslave1` f5 r2 manda os escravos à morte). Resultado: 126 respostas a mais pesam, contando as gêmeas (mesmo texto em outra fala, que a busca por palavra tinha pulado). Regras da leitura: recusar ajuda não pesa, omissão só pesa quando deixa presos para a morte; mentira só pesa quando dá lucro; se a fala seguinte já desconta, a resposta fica em zero (`bddosia` f25, `welther` f1 r2). Simulado sobre a lista nova: 258 verdes, 374 vermelhas, 758 azuis, e **nenhuma azul sem leitura**. Vistas em partida, cor e conta: `palern`, `bdmaxwel` e `bdtherto` (tabela acima); as outras, só por leitura.

Falta em partida: as conversas de ponta a ponta (a prova abre a conversa já na fala certa).

### O que a pesquisa do P331 deixou para o Rafael decidir
- **Preço de loja para quem tem má fama.** Existe pronto no Tweaks Anthology v18, que a saga já usa: "Change Effect of Reputation on Store Prices", opção "low reputation store discount". Sem desconto entre 8 e 13; cada ponto fora disso dá 5%, até 35% com 1 e com 20. Hoje a reputação 1 ou 2 paga dez vezes. Muda a dificuldade, então espera o sim dele.
- **Furto.** O manual oficial (Adventurer's Guide, Beamdog, "Criminal Acts") dá "Theft -1" a quem rouba e é pego. O 2200 tira 1 da conta de virtude no furto que dá certo, porque a conta mede o ato, não a fama. A reputação continua sem perder nada.
- BG1, Dragonspear, Trono e os dois Icewind Dale: nenhuma fonte achada para recompensa maior ao lado mau. O aTweaks só cobre o BG2 (e o Errard, no Trono).

### Fontes lidas em 30/12/2026 (FONTES-ALINHAMENTO do Duet, conferidas pelo univo-core; transcrições de fã, sem número de página)
- **A régua acima está de acordo com a 2ª edição:** um deslize só não muda ninguém, são precisas "várias ocasiões", e atos fiéis ao alinhamento puxam de volta ([Player's Handbook, cap. 4](https://adnd2e.fandom.com/wiki/Alignment_(PHB)#Changing_Alignment)). Ato grave muda na hora ([Dungeon Master's Guide, cap. 4](https://adnd2e.fandom.com/wiki/Changing_Alignment_(DMG))).
- **Paladino, para a decisão do Rafael:** ato mau consciente e de vontade própria tira os poderes na hora e para sempre; vira guerreiro do mesmo nível. Ato mau sob controle mágico: perde e recupera com uma missão. Ato caótico: confissão e penitência com um clérigo leal e bom de nível 7 ou mais ([PHB, Paladin](https://adnd2e.fandom.com/wiki/Paladin_(PHB))).
- **Patrulheiro:** ato mau intencional, perde o status para sempre ([PHB, Ranger](https://adnd2e.fandom.com/wiki/Ranger_(PHB))). Mesma decisão do paladino: a proposta de cair quando o alinhamento sai do permitido serve aos dois.
- **Volta:** a magia Atonement (sacerdote, 5º círculo) só apaga ato sem querer ou sob controle, nunca o deliberado.
- 3.5 e 5ª edição: sem regra geral de mudança nas páginas abertas.

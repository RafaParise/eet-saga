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
- **Nos dois Icewind Dale nada pesa.** O Icewind Dale original tem 162 atores INNOCENT postos nas áreas (99 fichas); na saga, zero. O autor do iwd1_eet trocou a classe por NO_CLASS e deu ao Vale uma tabela de reputação zerada (`idreput.2da`), de propósito: lá a reputação fica fixa e na volta vale a da saga.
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

### Decisão que é do Rafael
- Paladino: no Virtue ele cai no segundo ato mau. Hoje cai só pela reputação. Proponho manter o motor (reputação) e somar a queda quando o alinhamento sair de leal e bom, que é a regra da classe em qualquer edição.
- Item e kit presos ao alinhamento: com a mudança, o jogo passa a recusar o item, como recusa a qualquer um. Provar em partida antes de instalar.

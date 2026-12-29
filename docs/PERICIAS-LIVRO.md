# As outras perícias e poderes de classe diante do livro (P327)

Completa `PERICIAS-E-PASSIVAS.md` (Esconder-se, Silêncio, Armadilhas e Bater Carteiras: P328 a P330). Quem tem cada uma: `PASSIVAS-TABELA.md`, gerada do jogo.
Lido em 29/12/2026: "motor" = executável 2.7 ou tabela da `_prova-final-r`; "livro" = página aberta no dia. Nada daqui está no jogo; a coluna "o que fazer" é proposta.

| Perícia | O que faz hoje | O que o livro diz | O que fazer |
|---|---|---|---|
| Abrir Fechaduras | abre se perícia + 0 a 9 (sorte entra) for maior que a dificuldade; dificuldade 100 não abre; tenta quantas vezes quiser (`PickLock` 0x4481d0) | dado de 100 contra a perícia; uma tentativa por fechadura a cada nível; leva 1d10 rodadas ([Player's Handbook](https://regalgoblins.com/2erules/PHB/DD01505.htm)) | **fica igual**: no jogo cada fechadura já tem a sua dificuldade. Uma tentativa por nível fecharia baú de missão para sempre |
| Detectar Ilusões | perícia do ladrão, do Lua Negra, do Dançarino das Sombras e do xamã; a conta do dado **não foi lida** no executável | o ladrão enxerga a ilusão como uma névoa translúcida, à vista, a até 90 pés ([Skills & Powers](https://regalgoblins.com/2erules/SP/DD02937.htm)) | **fica igual** no ladrão; no xamã, ver P329 |
| Armar Armadilhas | 1d100 contra a perícia, sem inimigo à vista; falhou, 1 em cada 4 vezes a armadilha pega quem armou (`CGameEffectSetSnare` 0x1b3e93) | as páginas de ladrão lidas (Player's Handbook e Skills & Powers) **não têm** esta perícia: é do jogo | **fica igual**: sem livro, sem mudança |
| Golpe pelas costas | x2 no 1, x3 no 5, x4 no 9, x5 no 13 (`backstab.2da`) | os mesmos multiplicadores ([tabela 30](https://regalgoblins.com/2erules/PHB/DD01506.htm)); +4 para acertar por trás e com surpresa ([Skills & Powers](https://regalgoblins.com/2erules/SP/DD02937.htm)) | **fica igual** |
| Canção do bardo | as seis do Icewind Dale 1 e a de cada kit; vale enquanto canta | +1 para acertar, ou +1 nas salvaguardas, ou +2 de moral; 3 rodadas cantando antes da luta; 10 pés por nível; 1 rodada por nível ([Player's Handbook](https://regalgoblins.com/2erules/PHB/DD01508.htm)) | **fica igual**: as do jogo original são mais fortes que a do livro, e o Rafael quer sempre mais |
| Contracanção | poder do bardo no 7 | desde o 1º nível, a até 30 pés; o bardo precisa passar numa salvaguarda contra feitiço (mesma página) | **fica igual**, como no Icewind Dale 1 |
| Conhecimento (Lore) | por nível: bardo 10, ladrão e mago 3, os outros 1 (`lore.2da`); Inteligência e Sabedoria somam (`lorebon.2da`) | só o bardo: 5% por nível de saber a história e a natureza geral do item, nunca o bônus exato (mesma página) | **fica igual**: no jogo é a única forma de identificar sem magia |
| Expulsar Mortos-Vivos | clérigo pelo nível; paladino como clérigo de 2 níveis a menos (`GetTurnUndeadLevel` 0x475ff0) | paladino desde o 3º, como clérigo 2 níveis abaixo ([Paladin](https://regalgoblins.com/2erules/PHB/DD01464.htm)); o clérigo mau controla ([Cleric](https://regalgoblins.com/2erules/PHB/DD01480.htm)) | **fica igual**: confere |
| Rastrear | o patrulheiro vê setas na borda da tela para onde há criaturas (`spcl922`); 836 áreas têm texto próprio | teste de Sabedoria com ajuste de terreno, noite e chuva; quem não é patrulheiro tem -6 ([Tracking](https://regalgoblins.com/2erules/PHB/DD01601.htm)) | **fica igual**: o do jogo nunca falha, melhor que o livro |
| Esconder-se e Silêncio do patrulheiro | igual em todo lugar | **metade da chance fora da natureza** (cripta, cidade); nada em armadura acima do couro batido ([Ranger](https://regalgoblins.com/2erules/PHB/DD01466.htm)) | **diferença de livro que cabe na P328**: decidir com o Rafael, porque tira poder do patrulheiro na cidade |
| Evasão do ladrão (passiva no 7) | funciona: 151 feitiços consultam o estado `EVASION` pela linha 63 da `splprot.2da` | anula o que daria metade do dano ([High-Level Campaigns](https://regalgoblins.com/2erules/HLC/DD01387.htm)) | **consertar dois**: abaixo |

## O que está errado no jogo hoje (lista para o `univo_eet`)
1. **Texto do druida, do Amigo das Feras e do Metamorfo.** Eles ganham 10% de resistência a fogo, frio, eletricidade e ácido nos níveis 18, 21 e 24 (`spcl925`, `spcl926`, `spcl927`), e a descrição não diz. A frase existe no BG2 comprado: "nível 18: ganha 10% de resistência ao frio, fogo, eletricidade e ácido; ganha 10% de resistência adicional nos níveis 21 e 24."
2. **Texto do Dançarino das Sombras.** Começa com +10 em Esconder-se e +10 em Silêncio (`spsd01`) e a descrição não diz. No jogo original também não dizia.
3. **Evasão perdida em dois feitiços.** Golpe Sagrado (`sppr313`) e Doença Profana (`sppr314`) consultam a evasão no Icewind Dale comprado e não consultam na saga. Conferir no original antes de escrever: mesma linha 63.

Conferir de novo depois de montar: `python3 ferramentas/passivas_tabela.py JOGO` tem de sair 0.

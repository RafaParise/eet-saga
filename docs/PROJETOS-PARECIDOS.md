# Projetos parecidos com este (P177)

Fonte: `entrada-duet/DUET-PROJETOS-PARECIDOS.md` (26/12/2026, só fóruns públicos: 26 pessoas, 9 ordens de instalação, com link de cada uma) e a colheita do GitHub em `BUGS-CONHECIDOS.md`.
Medido na candidata `_prova-iwd2ui` em 26/12/2026. "Arquivo" = lido por programa no jogo instalado; "em jogo" = a prova citada roda a partida.

## O que os outros são
- Ninguém publicou uma jogada completa BG1 > IWD1 > SoD > BG2 > IWD2 > ToB. O mais longe foi Parexian (300 h, parou no começo do ToB). Só the_sextein jogou o IWD1 inteiro na dificuldade máxima com o Stratagems.
- Nenhum relato diz usar o EET 15.0 nem o motor 2.7.3, os nossos.

## A ordem deles e a nossa
| Regra que se repete | Nossa ordem (`WeiDU.log`) | Situação |
|---|---|---|
| IWD1_EET e IWD2_EET cedo, logo depois do EET | EET, missões do BG1 e BG2, IWD1_EET, IWD2_EET, interface, magias, Stratagems | igual |
| `IWD_EET_End` e a integração antes do `EET_end` | nesta ordem | igual |
| Nunca o `ICEWIND_EET` antigo junto do `IWD_EET_End` (Bill Bisco) | só o novo | não acontece |
| Sub-raças depois do Stratagems (guia do tipun) | `subrace` antes; o nosso `univo_subracas` depois | diferente: as provas de sub-raça passam assim |
| Mapa do mundo depois do `EET_end` | `BP-BGT-Worldmap` depois | igual |
| EEex, NWN no BG, BP_IN_BG | não temos | não se aplica |

## Os defeitos deles, medidos aqui
| Relato | Medida | Resultado |
|---|---|---|
| Fim do IWD1 ou do HoW sem saída (5 pessoas) | em jogo: `viagem`, `fimdovale` e `chefes-iwd` (porta do templo) | passou em cópias anteriores; na candidata, na fila de 26/12 |
| `PARTY_IN_ICEWIND_DALE` preso em 1: a Neera anda dois passos e para | arquivo: a volta grava 2 e o `idtoeet1` a trata | a olhar no save da prova `viagem` |
| Severed Hand sem porta no capítulo 6 (2 pessoas) | arquivo: a saída "To5001" existe, vai ao `ID5001`, sem chave, e nenhum roteiro ou conversa a fecha | não acontece por esse caminho; **caso `mao`, a ler** |
| Fundos do IWD2 por cima dos do BG2 (2 pessoas) | arquivo: 9 dos 216 `.pvrz` soltos têm nome igual a um do jogo; 6 são o `OH5000` do EE Fixpack e 3 da interface | não acontece |
| Números repetidos em `projectl.ids` (Shield Bash) | `conferir_foruns.py` | não acontece |
| Trolls e revenants que não morrem | `conferir_foruns.py` e `chefes-iwd`; o componente 8130 do Stratagems não está instalado | não acontece; o 1310 cuida do anel |
| Passagem SoD > BG2 falhou | em jogo: `sarevok` em 0 na candidata; `passagem` | `passagem` na fila de 26/12 |
| `iwd1_pdialog` quebra a conversa de recrutar | o arquivo ainda vem no `iwd_eet_end` 1.0; as falas dele só valem com `PARTY_IN_ICEWIND_DALE` em 1, e a volta grava 2 | falta ver o 2 no save da prova `viagem` |
| Poções bebidas com o jogo parado | `conferir_foruns.py` | não acontece |
| Itens que não saem do personagem | P196 | medido lá |
| Battle Square: monstros somem | arquivo: as 109 criaturas da arena existem; o próprio roteiro (`41parena`) tira o adversário aos 60 segundos e dá a derrota | em parte é regra do jogo; em jogo: o adversário fica na luta e a rodada fecha, certo na `_prova-boo` (26/12); falta na candidata |
| Fell Woods sem a perícia do caminho | arquivo: nenhum roteiro nem saída do bosque (`IW5001` a `IW5030`) pede perícia; a saída `IW5015` > `IW5004` abre com as árvores negras mortas (`AR5003_DARK_TREE_CLEAR`) | não acontece por esse caminho; falta andar em jogo |
| Ponte de Shaengarne | arquivo: limpa com cinco capitães, dois ogros e 25 goblins mortos | em jogo: certo na `_prova-boo` (26/12); falta na candidata |
| Ice Wall: aldeões de Andora parados | arquivo: 28 aldeões do `IW4000` têm o roteiro da cidade (`40andora`), que os torna inimigos quando um é atacado | **caso `andora` do `provar_gatilhos_iwd.py`, a ler** |
| Marketh some e a Ginafae repete a conversa (Lower Dorn's Deep) | arquivo: ele foge na 1ª conversa e só volta um dia depois de a Ginafae receber a cópia do anel (`Marketh_Ring` 5, depois 6); até lá ela repete "volte mais tarde", como no original | em jogo: Marketh volta, certo na `_prova-boo` (26/12); a Ginafae ficou sem prova |

## O que vale trazer
Nenhum mod ou ordem nova: as listas deles têm os mesmos mods de base, e o que têm a mais acrescenta enredo ou depende do EEex. Vale trazer os casos em negrito para a lista de partidas.

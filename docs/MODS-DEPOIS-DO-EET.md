# Mods depois do EET: os 138 componentes do BG:EE dele, filtrados pelo pedido de 19/12 22h15

Pedido do Rafael (ao Hermes, 19/12/2026 22h15): "instale todos os mods do EE Setup, mas não instale nenhum que adicione ou
modifique itens, magias, missões, lugares; quero apenas os que complementam as versões originais, como restaurar o nível 2
da Ilha de Gelo, amarrar pontas soltas e itens que ficam sem uso".
Classificação do Claude (20/12/2026, 8ª sessão), componente a componente, do `WeiDU.log` do BG:EE modado (referência do gosto
dele). Todos estes vão DEPOIS do EET, no `~/Jogos/EET/eet` [Certo: lista de compatibilidade, `docs/PESQUISA.md` seção 3].
BG1UB (17 componentes) e EE Fixpack ficam ANTES, no `bgee/`: já feitos (o EET foi refeito em 20/12 para importar o BG1UB).

## SIM (não mexem em item, magia, missão nem lugar)
| Mod | Componentes | O que são |
|---|---|---|
| BGEE Classic Movies | 0, 3, 6 | vídeos, telas de capítulo e logos do BG1 de 1998 (também é o Pedido 3) |
| Tweaks Anthology (CDTweaks v16) | 60, 70, 100, 110, 130, 140, 160, 171, 190, 200 | visual e ícones |
| idem | 1100, 1270, 3190, 3191, 3197, 3292, 3300, 3310, 3354, 4140 | mapa, descanso, salvamento, câmera, IA do grupo |
| idem | 2090, 2140, 2211, 2357, 2360, 2371, 2380, 2391, 2401, 2410, 2581, 2620, 3010, 3030 | regras de classe, raça, XP, PV (tabelas, não magias novas) |
| idem | 3121, 3125, 4000, 4020, 4031, 4041, 4050, 4061, 4071, 4170 | comportamento e atributos dos NPCs |
| Sword Coast Stratagems (35.21) | 4000, 4020, 4115, 5080, 5900, 6000, 6010, 6030, 6040, 6200, 6300, 6310, 6320, 7000 a 7900 (os 21 do log) | IA, encontros e telas de texto |
| IWDification | 130 | animações de dano do IWD (visual) |
| Lighting Pack | 2, 102 | luz e cor (visual) |
| PPE, Portraits Everywhere | 0, 100, 10 | retratos |
| Hidden Gameplay Options | 0, 103 | opções escondidas do motor e teclas |
| Subrace | 200 | sub-raças na criação do personagem [Provável: não está na lista do EET, mas se declara EET; testar na foto] |

## NÃO (adicionam ou modificam itens, magias, missões ou lugares)
- CDTweaks 1080 e 3040 (Bolsas de Carregamento: item novo); 3230 (mais Armadura de Ankheg à venda); 2330 (tira o atraso das
  magias de armadilha: muda magia; achado na 9ª sessão, faltava nas três listas).
- IWDification 60 (machados de duas mãos: itens novos).
- MSFM 10, 12, 13, 16 (tiaras, chapéu, porta-varinhas, mantos: itens novos).
- Thrown Hammers 0, 25, 35, 50 (martelos de arremesso e itens mágicos novos).
- Rupert the Dye Merchant 0 (mercador novo: personagem e loja).

## DÚVIDA (cabe nas duas leituras do pedido; só o Rafael decide)
1. **Endless BG1** (15 componentes): é EXATAMENTE "amarrar pontas soltas" do fim do BG1 até o SoD, mas faz isso com missões,
   lugares (residência no palácio) e itens (os de Sarevok, a espada). Sugestão: só os componentes de texto e homenagem
   (0, 2, 9, 12) ou nada.
2. **CDTweaks 3200, Sellable Items**: "itens que ficam sem uso" passam a ser vendáveis (muda o item, mas é o espírito do pedido).
3. **CDTweaks 150** (tira o "+x" do nome dos itens únicos: só o nome) e **4150** (Boo vira item na mochila do Minsc).
4. **SCS 3015** (devolve a Poção de Cura Extra do jogo original) e **6100** (inimigos usam poções: muda a IA, não o item).

## Versões que vão entrar (9ª sessão, 20/12/2026; baixadas e conferidas pelo `preparar_eet.py`)
CDTweaks v18 (o dele: v16), IWDification v11 (v7), Hidden Gameplay Options v5.3 (4.7), Lighting Pack v3.2 (3.0), SCS 35.21,
Subrace 0.3.1 e PPE 1.01 (as mesmas), Classic Movies 2.4.1 (2.3.1). Conferido com `weidu --list-components`: TODOS os números
da lista SIM existem nas versões novas com o mesmo nome [Certo]. O HGO dele foi instalado em português (#4 no log).

## Ordem e cuidados (para a instalação)
- Cada mod numa FOTO do `eet` (`cp -a --reflink=always`) e `testar_jogo.py` depois; o EET_end por último [Certo: readme do EET].
- Ordem sugerida [Provável: regra geral da lista do EET, "conteúdo, depois tweaks, depois IA"; conferir a fase de cada mod na
  lista antes de instalar]: Classic Movies → IWDification → PPE → Subrace → CDTweaks → SCS → Hidden Gameplay Options →
  Lighting Pack → EET_end.
- Pastas: cada mod com o `.tp2` NA PASTA DO MOD dentro do jogo (`eet/cdtweaks/setup-cdtweaks.tp2`). Pasta a mais no meio
  (`iwdification/iwdification/`, `bg1classicmovies/BGEEClassicMovies/`) faz o WeiDU dar "UNDEFINED STRING" ou "End_of_file":
  foi o que travou o Hermes em 20/12, e NÃO defeito do WeiDU 251 (ele lista o CDTweaks v16 sem erro).
- O `.exe` dos mods (setup-*.exe) é do Windows: no Linux, roda o `weidu` com o `.tp2`.
- Baixar o que falta (SCS, PPE, Lighting Pack, Hidden Gameplay Options, Subrace) com versão fixa e SHA-256 no
  `ferramentas/preparar_eet.py`, como os outros.

## Conferências do Duet para a leva do P78 (24/12/2026, `DUET-SAGA-LONGA.md`)
- **Kits:** o motor só aguenta kit de classe única até a linha 255 do `kitlist.2da`. Hoje há 52 (medido). Contar de novo depois da leva; teto de trabalho 240.
- **Passagem entre jogos:** mod de personagem sem `EET_NPC_TRANSITION` no `.tp2` pede prova própria (`provar_passagem.py`) antes de entrar na final.
- **Romances:** vários podem ser instalados (é o pedido), mas a Bodhi leva o par do último mod instalado com romance ativo [relato de fórum]. A instalação não corta romance de ninguém; o aviso ao Rafael é: um romance ativo por partida.
- **EET_end:** está na posição 210 de 263, com os nossos componentes depois. É de propósito (acréscimo que não cria conversa de entrada); mod de PERSONAGEM entra ANTES dele.

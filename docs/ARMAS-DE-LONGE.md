# Armas de longe: o que está desequilibrado e o que o livro manda (P342 e P340, 29/12/2026, versão 3)

Medida: `python3 ferramentas/armas_de_longe.py JOGO --lote 200 --cenarios 18: 22: 18:pressa` (~10 s; provas em `test_armas_de_longe.py`). Rodada na `_prova-congelada` (leva 8). É conta, não partida.
A mesma ficha (guerreiro sem kit, Destreza 18, 5 pontos na perícia) com a melhor arma e munição que se compra à vontade em cada momento. Número = dano por rodada; entre parênteses, quanto é do melhor. Quem usa uma mão só tem um segundo número, com o escudo (supõe ser atacado em metade das rodadas: suposição nossa).
A armadura dos inimigos é a que eles vestem, com a Destreza deles.

## Hoje (leva 8, com o componente 2270: arco 2, 2 1/2 e 3; teto na arma mágica)
Força 18:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 7.5 (70%) | 4.7 (44%) | 6.1 (57%) | 4.9 (46%) | 4.5 (42%; 44%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 32.8 (84%) | 31.0 (80%) | 34.6 (89%) | 38.9 (100%) | 25.0 (64%; 68%) | 34.8 (90%; 95%) | 27.2 (70%; 74%) | 21.7 (56%; 59%) | 20.6 (53%; 56%) | 19.6 (51%; 53%) |
| Dragonspear, nível 10 | 40.0 (93%) | 34.8 (81%) | 39.7 (92%) | 43.1 (100%) | 28.2 (65%; 80%) | 40.5 (94%; 114%) | 33.7 (78%; 95%) | 32.4 (75%; 91%) | 23.2 (54%; 66%) | 22.9 (53%; 64%) |
| Icewind Dale 1, nível 12 | 48.4 (100%) | 45.9 (95%) | 28.3 (58%) | 26.2 (54%) | 27.6 (57%; 69%) | 34.5 (71%; 87%) | 27.0 (56%; 68%) | 20.9 (43%; 52%) | 20.7 (43%; 52%) | 19.4 (40%; 49%) |
| Icewind Dale 2, nível 16 | 59.5 (100%) | 53.3 (90%) | 46.6 (78%) | 49.8 (84%) | 41.2 (69%; 84%) | 54.7 (92%; 112%) | 38.5 (65%; 79%) | 35.5 (60%; 72%) | 48.7 (82%; 99%) | 29.7 (50%; 61%) |
| BG2, nível 20 | 47.3 (93%) | 45.5 (90%) | 44.5 (88%) | 50.6 (100%) | 38.4 (76%; 139%) | 43.8 (87%; 159%) | 48.2 (95%; 175%) | 30.2 (60%; 109%) | 43.7 (86%; 158%) | 27.7 (55%; 100%) |
| Trono de Bhaal, nível 30 | 59.3 (100%) | 59.5 (100%) | 51.9 (87%) | 58.2 (98%) | 43.9 (74%; 135%) | 53.4 (90%; 165%) | 43.2 (73%; 133%) | 39.6 (67%; 122%) | 44.7 (75%; 138%) | 33.1 (56%; 102%) |

Força 22 (cinto de gigante):

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 7.5 (26%) | 4.7 (16%) | 6.1 (21%) | 4.9 (17%) | 8.2 (28%; 30%) | 29.1 (100%; 106%) | 21.4 (74%; 78%) | 14.8 (51%; 54%) | 14.4 (49%; 52%) | 13.6 (47%; 49%) |
| BG1, nível 7 | 32.8 (49%) | 31.0 (46%) | 34.6 (52%) | 38.9 (58%) | 36.9 (55%; 58%) | 66.9 (100%; 106%) | 51.5 (77%; 81%) | 38.7 (58%; 61%) | 37.8 (56%; 60%) | 36.0 (54%; 57%) |
| Dragonspear, nível 10 | 40.0 (54%) | 34.8 (47%) | 39.7 (54%) | 43.1 (59%) | 42.0 (57%; 69%) | 73.5 (100%; 121%) | 58.6 (80%; 97%) | 57.3 (78%; 95%) | 40.2 (55%; 66%) | 39.5 (54%; 65%) |
| Icewind Dale 1, nível 12 | 48.4 (76%) | 45.9 (72%) | 28.3 (44%) | 26.2 (41%) | 41.8 (66%; 80%) | 63.6 (100%; 121%) | 48.9 (77%; 93%) | 35.9 (56%; 68%) | 36.5 (57%; 70%) | 34.2 (54%; 65%) |
| Icewind Dale 2, nível 16 | 59.5 (67%) | 53.3 (60%) | 46.6 (52%) | 49.8 (56%) | 59.9 (67%; 82%) | 89.1 (100%; 121%) | 65.9 (74%; 90%) | 55.8 (63%; 76%) | 77.6 (87%; 106%) | 49.4 (55%; 67%) |
| BG2, nível 20 | 47.3 (62%) | 45.5 (59%) | 44.5 (58%) | 50.6 (66%) | 56.0 (73%; 134%) | 76.5 (100%; 183%) | 73.8 (96%; 177%) | 48.9 (64%; 117%) | 67.9 (89%; 163%) | 45.8 (60%; 110%) |
| Trono de Bhaal, nível 30 | 59.3 (68%) | 59.5 (68%) | 51.9 (60%) | 58.2 (67%) | 62.1 (71%; 131%) | 87.0 (100%; 183%) | 69.3 (80%; 146%) | 58.4 (67%; 123%) | 69.5 (80%; 146%) | 51.8 (60%; 109%) |

O arco deixou de liderar sozinho com Força 18. Com Força 22 o dardo ainda manda em quase toda a saga: soma +10 em até 5 ataques. É o que o 2280 corrige.

## Com a pressa comum
Medido em partida (núcleo, 29/12): o número de ataques vira a parte inteira mais 1. O meio ataque se perde: 2 1/2 dá 3; 3 e 3 1/2 dão 4; 4 dá 5. `--regra pressa` faz essa conta.
O arco de 3 ataques dobra a vantagem sobre a besta de 2 1/2: com pressa, a besta cai no Icewind Dale 2 para 67% e 72% do arco longo (Força 18).

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 11.3 (92%) | 7.1 (58%) | 8.2 (67%) | 6.6 (54%) | 6.0 (49%; 52%) | 12.2 (100%; 106%) | 9.7 (80%; 84%) | 8.3 (68%; 71%) | 7.6 (63%; 66%) | 7.3 (59%; 63%) |
| BG1, nível 7 | 39.3 (76%) | 37.2 (72%) | 46.1 (89%) | 51.9 (100%) | 37.5 (72%; 76%) | 43.5 (84%; 89%) | 36.3 (70%; 74%) | 32.5 (63%; 66%) | 30.8 (59%; 63%) | 29.5 (57%; 60%) |
| Dragonspear, nível 10 | 48.0 (84%) | 41.8 (73%) | 52.9 (92%) | 57.4 (100%) | 42.3 (74%; 89%) | 50.7 (88%; 107%) | 44.9 (78%; 95%) | 43.2 (75%; 91%) | 34.9 (61%; 74%) | 34.3 (60%; 73%) |
| Icewind Dale 1, nível 12 | 55.3 (100%) | 52.4 (95%) | 37.7 (68%) | 39.4 (71%) | 41.4 (75%; 91%) | 43.1 (78%; 95%) | 35.9 (65%; 79%) | 31.4 (57%; 69%) | 31.0 (56%; 68%) | 29.1 (53%; 64%) |
| Icewind Dale 2, nível 16 | 79.3 (100%) | 71.1 (90%) | 53.2 (67%) | 56.9 (72%) | 49.4 (62%; 76%) | 60.8 (77%; 93%) | 44.0 (55%; 67%) | 42.6 (54%; 65%) | 55.6 (70%; 85%) | 35.7 (45%; 55%) |
| BG2, nível 20 | 61.4 (100%) | 60.6 (99%) | 50.9 (83%) | 57.9 (94%) | 46.1 (75%; 138%) | 48.7 (79%; 145%) | 55.1 (90%; 165%) | 36.3 (59%; 108%) | 50.0 (81%; 149%) | 33.2 (54%; 99%) |
| Trono de Bhaal, nível 30 | 74.1 (100%) | 74.4 (100%) | 59.3 (80%) | 66.5 (89%) | 52.7 (71%; 130%) | 59.3 (80%; 146%) | 49.3 (66%; 122%) | 47.6 (64%; 117%) | 51.1 (69%; 126%) | 39.8 (53%; 98%) |

## De onde vem a diferença
1. **O treino dá ao arco os mesmos ataques do corpo a corpo:** 2 viram 3,5. Os dois livros oficiais discordam:
   - Player's Handbook: "Bow specialists do not gain any additional attacks per round" (https://regalgoblins.com/2erules/PHB/DD01532.htm): 2 ataques sempre.
   - Combat & Tactics, capítulo 4, que diz substituir a regra do anterior (https://regalgoblins.com/2erules/CT/DD02637.htm, tabela em .../DD02639.htm): 2, 3 e 4 ataques nos níveis 1, 7 e 13. O jogo está entre os dois.
2. **Flechas da Detonação** (`arow06`): não são causa. A primeira versão deste estudo errou: a loja `test`, de depuração, vende tudo sem fim e entrava na conta. Fora dela o estoque é pequeno (12 lotes no BG1, 5 no Icewind Dale). Achado da sessão parise-linux.
3. **Cadência de arma mágica:** o Arco Longo Martelo tem 4 ataques de base e o Repetidor 3 (normal: 2); as bestas de repetição e a do Inferno têm 3 (normal: 1). Não existe funda, machado nem azagaia assim.
4. **O `godbow`** (arquivo do próprio jogo): Arco Curto com 5 ataques e +99 de dano. É [Provável] o "arco de deus" do P340. Nenhuma área, loja, criatura nem roteiro o entrega; só a conversa de depuração do Dragonspear (`bddebug`) o cita.

## O que o livro diz, em ataques por rodada do especialista (tabela 35, https://regalgoblins.com/2erules/PHB/DD01527.htm)
| Nível | Besta leve | Besta pesada | Faca | Dardo | Outra (funda, machado, azagaia) | Arco (tabela 45, sem aumento) |
|---|---|---|---|---|---|---|
| 1 a 6 | 1 | 1/2 | 3 | 4 | 3/2 | 2 |
| 7 a 12 | 3/2 | 1 | 4 | 5 | 2 | 2 |
| 13 em diante | 2 | 3/2 | 5 | 6 (o motor para em 5) | 5/2 | 2 |

## A Força nas armas de longe (Combat & Tactics, https://regalgoblins.com/2erules/CT/DD02745.htm)
- O livro trata do caso pelo nome, "The 16th-level Dart Specialist": o dano da Força no arremesso miúdo não passa do dado cheio da arma. Dardo comum, 1d3: no máximo +3.
- Arco, besta e funda normalmente não somam Força, mas o arco pode ser feito para a Força do dono, até o limite daquele arco (DD02743.htm).

## O que o Combat & Tactics diz da besta e da funda (https://regalgoblins.com/2erules/CT/DD02743.htm)
- O próprio livro faz a queixa do Rafael: "Under the PHB rules, characters have little reason to ever use a crossbow when a short bow is handy".
- Besta leve e pesada: de perto, a armadura do alvo de armadura vale 5 pontos menos; a meia distância, 2. A de repetição não tem isso.
- Virote leve 1d6+1 (1d8+1 contra grandes), pesado 1d8+1 (1d10+1). Bala de funda 1d4+1 (1d6+1 contra grandes).
- Ataques do especialista: besta de repetição 2, 5/2 e 3; funda e azagaia 3/2, 2 e 5/2.

## Regras novas que servem (5ª edição, livre, https://www.dndbeyond.com/sources/dnd/br-2024/equipment)
Dado: arco longo 1d8, arco curto 1d6, besta leve 1d8, besta pesada 1d10, funda 1d4, dardo 1d4, azagaia 1d6. Vantagem própria de cada uma: arco longo, besta leve, funda e azagaia **atrasam** o alvo; besta pesada **empurra**; arco curto, dardo e machadinha dão **vantagem no próximo ataque** ao mesmo alvo; adaga e martelo leve, **golpe extra**.

## Simulado: o componente 2280 (`--regra funda,miudas,composto`), sobre a leva 8
Força da funda, do dardo, da faca e do arco pelo dado ou pelo limite (itens 2, 3 e 5 da proposta). Sem o +5 da besta, que o motor não tem.

Força 18:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 9.1 (85%) | 6.0 (56%) | 6.2 (58%) | 5.0 (46%) | 6.0 (56%; 59%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 36.4 (93%) | 34.5 (89%) | 34.7 (89%) | 39.0 (100%) | 31.4 (80%; 85%) | 34.9 (89%; 94%) | 27.3 (70%; 74%) | 21.7 (56%; 59%) | 20.6 (53%; 56%) | 19.7 (50%; 53%) |
| Dragonspear, nível 10 | 43.8 (100%) | 38.6 (88%) | 39.3 (90%) | 42.7 (97%) | 34.9 (80%; 97%) | 40.7 (93%; 113%) | 33.8 (77%; 94%) | 32.5 (74%; 90%) | 23.3 (53%; 65%) | 22.9 (52%; 64%) |
| Icewind Dale 1, nível 12 | 52.3 (100%) | 49.5 (95%) | 28.1 (54%) | 26.1 (50%) | 34.3 (66%; 80%) | 34.3 (66%; 80%) | 26.8 (51%; 62%) | 20.8 (40%; 48%) | 20.6 (39%; 48%) | 19.3 (37%; 45%) |
| Icewind Dale 2, nível 16 | 65.0 (100%) | 58.7 (90%) | 46.6 (72%) | 49.8 (77%) | 49.4 (76%; 92%) | 54.7 (84%; 102%) | 38.5 (59%; 72%) | 35.5 (55%; 66%) | 48.7 (75%; 91%) | 29.7 (46%; 56%) |
| BG2, nível 20 | 54.6 (100%) | 50.9 (93%) | 44.7 (82%) | 50.9 (93%) | 46.3 (85%; 156%) | 44.1 (81%; 148%) | 48.5 (89%; 163%) | 30.3 (56%; 102%) | 43.9 (80%; 147%) | 27.8 (51%; 93%) |
| Trono de Bhaal, nível 30 | 66.3 (100%) | 66.5 (100%) | 51.7 (78%) | 58.0 (87%) | 52.5 (79%; 145%) | 53.2 (80%; 147%) | 43.0 (65%; 119%) | 39.5 (59%; 109%) | 44.6 (67%; 123%) | 33.0 (50%; 91%) |

Força 22:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 10.7 (66%) | 7.2 (44%) | 6.2 (38%) | 5.0 (30%) | 7.2 (44%; 47%) | 16.3 (100%; 106%) | 13.6 (83%; 88%) | 14.8 (91%; 96%) | 14.3 (88%; 93%) | 13.6 (83%; 88%) |
| BG1, nível 7 | 40.1 (91%) | 38.0 (86%) | 34.7 (79%) | 39.0 (89%) | 35.0 (80%; 84%) | 43.3 (98%; 104%) | 44.0 (100%; 106%) | 38.7 (88%; 93%) | 37.8 (86%; 91%) | 36.0 (82%; 86%) |
| Dragonspear, nível 10 | 47.8 (84%) | 42.4 (74%) | 39.3 (69%) | 42.7 (75%) | 39.2 (68%; 83%) | 47.4 (83%; 101%) | 53.0 (93%; 113%) | 57.2 (100%; 121%) | 40.2 (70%; 85%) | 39.5 (69%; 84%) |
| Icewind Dale 1, nível 12 | 57.0 (100%) | 53.9 (95%) | 28.1 (49%) | 26.1 (46%) | 39.7 (70%; 85%) | 41.0 (72%; 87%) | 36.1 (63%; 77%) | 35.6 (63%; 76%) | 36.5 (64%; 78%) | 34.0 (60%; 72%) |
| Icewind Dale 2, nível 16 | 70.5 (91%) | 64.2 (83%) | 46.6 (60%) | 49.8 (64%) | 55.3 (71%; 87%) | 59.4 (77%; 93%) | 58.1 (75%; 91%) | 55.8 (72%; 87%) | 77.6 (100%; 121%) | 49.4 (64%; 77%) |
| BG2, nível 20 | 61.7 (90%) | 56.2 (82%) | 44.7 (66%) | 50.9 (75%) | 51.7 (76%; 139%) | 48.6 (71%; 130%) | 67.8 (99%; 182%) | 49.1 (72%; 132%) | 68.2 (100%; 183%) | 46.1 (68%; 124%) |
| Trono de Bhaal, nível 30 | 73.5 (100%) | 73.7 (100%) | 51.7 (70%) | 58.0 (79%) | 57.9 (79%; 144%) | 57.5 (78%; 143%) | 49.6 (67%; 123%) | 58.1 (79%; 145%) | 69.2 (94%; 172%) | 51.6 (70%; 128%) |

Força 18, com pressa:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 13.7 (100%) | 9.0 (65%) | 8.2 (60%) | 6.6 (48%) | 9.0 (65%; 69%) | 12.2 (89%; 94%) | 9.7 (71%; 75%) | 8.2 (60%; 64%) | 7.6 (56%; 59%) | 7.3 (53%; 56%) |
| BG1, nível 7 | 43.7 (84%) | 41.5 (80%) | 46.2 (89%) | 52.0 (100%) | 37.7 (72%; 76%) | 43.6 (84%; 88%) | 36.3 (70%; 74%) | 32.5 (62%; 66%) | 30.8 (59%; 63%) | 29.5 (57%; 60%) |
| Dragonspear, nível 10 | 52.5 (92%) | 46.3 (81%) | 52.5 (92%) | 56.9 (100%) | 41.9 (74%; 89%) | 50.8 (89%; 108%) | 45.1 (79%; 96%) | 43.3 (76%; 93%) | 35.0 (61%; 75%) | 34.4 (60%; 73%) |
| Icewind Dale 1, nível 12 | 59.8 (100%) | 56.6 (95%) | 37.5 (63%) | 39.1 (65%) | 41.2 (69%; 84%) | 42.8 (72%; 87%) | 35.7 (60%; 73%) | 31.1 (52%; 63%) | 30.9 (52%; 63%) | 28.9 (48%; 59%) |
| Icewind Dale 2, nível 16 | 86.6 (100%) | 78.3 (90%) | 53.2 (61%) | 56.9 (66%) | 65.9 (76%; 92%) | 60.8 (70%; 85%) | 44.0 (51%; 62%) | 42.6 (49%; 60%) | 55.6 (64%; 78%) | 35.7 (41%; 50%) |
| BG2, nível 20 | 68.8 (100%) | 67.9 (99%) | 51.1 (74%) | 58.2 (85%) | 61.8 (90%; 165%) | 49.0 (71%; 130%) | 55.4 (81%; 148%) | 36.4 (53%; 97%) | 50.2 (73%; 134%) | 33.4 (49%; 89%) |
| Trono de Bhaal, nível 30 | 82.8 (100%) | 83.1 (100%) | 59.1 (71%) | 66.3 (80%) | 70.0 (84%; 154%) | 59.1 (71%; 130%) | 49.1 (59%; 108%) | 47.4 (57%; 105%) | 51.0 (61%; 112%) | 39.6 (48%; 87%) |

Força 22, com pressa:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 16.1 (81%) | 10.9 (55%) | 8.2 (42%) | 6.6 (33%) | 10.9 (55%; 58%) | 18.7 (95%; 100%) | 16.3 (83%; 87%) | 19.8 (100%; 106%) | 19.1 (97%; 102%) | 18.2 (92%; 97%) |
| BG1, nível 7 | 48.1 (82%) | 45.6 (78%) | 46.2 (79%) | 52.0 (89%) | 42.0 (72%; 76%) | 54.1 (92%; 97%) | 58.7 (100%; 106%) | 58.1 (99%; 104%) | 56.7 (97%; 102%) | 54.0 (92%; 97%) |
| Dragonspear, nível 10 | 57.3 (75%) | 50.9 (67%) | 52.5 (69%) | 56.9 (75%) | 47.0 (62%; 75%) | 59.2 (78%; 94%) | 70.7 (93%; 113%) | 76.3 (100%; 121%) | 60.3 (79%; 96%) | 59.3 (78%; 94%) |
| Icewind Dale 1, nível 12 | 65.1 (100%) | 61.6 (95%) | 37.5 (58%) | 39.1 (60%) | 47.7 (73%; 89%) | 51.3 (79%; 96%) | 48.1 (74%; 90%) | 53.5 (82%; 100%) | 54.7 (84%; 102%) | 51.0 (78%; 95%) |
| Icewind Dale 2, nível 16 | 93.9 (100%) | 85.6 (91%) | 53.2 (57%) | 56.9 (61%) | 73.8 (79%; 95%) | 66.0 (70%; 85%) | 66.4 (71%; 86%) | 66.9 (71%; 86%) | 88.7 (94%; 115%) | 59.3 (63%; 77%) |
| BG2, nível 20 | 77.1 (99%) | 74.9 (96%) | 51.1 (66%) | 58.2 (75%) | 68.9 (88%; 162%) | 54.0 (69%; 127%) | 77.5 (99%; 182%) | 58.9 (76%; 138%) | 78.0 (100%; 183%) | 55.3 (71%; 130%) |
| Trono de Bhaal, nível 30 | 91.9 (100%) | 92.2 (100%) | 59.1 (64%) | 66.3 (72%) | 77.2 (84%; 154%) | 63.9 (69%; 127%) | 56.7 (62%; 113%) | 69.8 (76%; 139%) | 79.1 (86%; 157%) | 62.0 (67%; 123%) |

Arqueiro, Força 18 (a Mira do kit vale para toda arma de longe):

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 9.1 (85%) | 6.0 (56%) | 6.2 (58%) | 5.0 (46%) | 6.0 (56%; 59%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 43.7 (93%) | 41.8 (89%) | 42.4 (90%) | 47.1 (100%) | 38.0 (81%; 85%) | 44.9 (95%; 101%) | 34.9 (74%; 78%) | 27.2 (58%; 61%) | 26.1 (55%; 58%) | 24.9 (53%; 56%) |
| Dragonspear, nível 10 | 52.5 (96%) | 47.7 (87%) | 49.4 (90%) | 52.6 (96%) | 43.0 (78%; 95%) | 54.8 (100%; 121%) | 44.7 (81%; 99%) | 43.3 (79%; 96%) | 30.7 (56%; 68%) | 30.2 (55%; 67%) |
| Icewind Dale 1, nível 12 | 65.6 (100%) | 64.6 (99%) | 41.2 (63%) | 34.7 (53%) | 44.0 (67%; 81%) | 51.7 (79%; 96%) | 40.0 (61%; 74%) | 30.0 (46%; 56%) | 30.3 (46%; 56%) | 28.3 (43%; 52%) |
| Icewind Dale 2, nível 16 | 79.1 (100%) | 73.5 (93%) | 63.2 (80%) | 66.4 (84%) | 63.7 (80%; 98%) | 76.5 (97%; 117%) | 56.5 (71%; 87%) | 49.4 (62%; 76%) | 67.9 (86%; 104%) | 42.7 (54%; 66%) |
| BG2, nível 20 | 76.0 (100%) | 68.8 (91%) | 63.4 (83%) | 69.6 (92%) | 62.3 (82%; 150%) | 68.9 (91%; 166%) | 68.0 (89%; 164%) | 45.0 (59%; 109%) | 62.5 (82%; 151%) | 41.7 (55%; 101%) |
| Trono de Bhaal, nível 30 | 95.3 (100%) | 95.7 (100%) | 77.1 (81%) | 83.4 (87%) | 74.2 (78%; 142%) | 86.9 (91%; 167%) | 69.2 (72%; 133%) | 58.2 (61%; 112%) | 69.3 (72%; 133%) | 51.8 (54%; 99%) |

Aplicar só a tabela 35 do Player's Handbook não resolve: o arco desce, e o dardo e a faca viram os novos obrigatórios (simulado na versão 1, `--regra livro`).

## Proposta (1, 6 e 7 instalados no 2270; 2, 3 e 5 são o 2280, a escrever; 4 fora: o motor não tem receita)
1. **Arco:** 2 ataques, 2 1/2 no nível 7 e 3 no 13 pelo treino. **Conversão nossa:** a média das duas tabelas oficiais.
2. **Arco feito para a Força do dono:** soma o dano da Força até +4. O livro deixa cada arco ter o seu limite; o 4 é nosso.
3. **Dardo, faca e funda:** o dano da Força para no dado cheio (dardo comum +3, faca +4). O livro cita o arremesso miúdo; estender à funda é nosso.
4. **Besta leve e pesada:** +5 de perto contra quem veste armadura (Combat & Tactics). Pesa pouco na conta: poucos inimigos fortes vestem armadura. A de repetição não ganha.
5. **Funda:** meio ataque a mais com 2 pontos ou mais (proposta da parise-linux: no SRD 5.1 a funda não tem a propriedade Loading, que prende a besta a um tiro).
6. **Arma mágica de cadência:** no máximo 1 ataque acima do normal do tipo (os 4 do Martelo viram 3; as de repetição ficam em 2). Regra nossa de equilíbrio.
7. **Arqueiro:** hoje só chega a 5 pontos em arcos e besta; funda e dardo param em 2. Para o P342, a funda tem de chegar a 5.
8. **Limite:** nenhum tipo mais de 25% abaixo do melhor no mesmo momento, com 5 pontos.

## O que a proposta ainda não resolve
- **Nível 1:** o dardo lidera, e besta, funda e arco curto ficam em torno da metade.
- **Bestas no Icewind Dale 1** (cerca de metade) e, com Força 22 ou com pressa, também no Icewind Dale 2: falta arma boa à venda, e a pressa come o meio ataque.
- **Machado, martelo e azagaia com Força 18:** um ataque só. Com 22 chegam perto. São também arma de mão.
- **Vantagem própria de cada tipo** (5ª edição): a estudar.

## O que esta conta não vê
Velocidade, alcance, a munição que acaba e efeito que não é dano. A Força é fixa do nível 1 ao 30: a de 22 no nível 1 não existe em jogo e está ali só pela tabela.

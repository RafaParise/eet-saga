# Armas de longe: o que está desequilibrado e o que o livro manda (P342 e P340, 29/12/2026, versão 3)

Medida: `python3 ferramentas/armas_de_longe.py JOGO --lote 200 --cenarios 18: 22: 18:pressa` (~10 s; provas em `test_armas_de_longe.py`). Rodada na `_prova-congelada`. É conta, não partida.
A mesma ficha (guerreiro sem kit, Destreza 18, 5 pontos na perícia) com a melhor arma e munição que se compra à vontade em cada momento. Número = dano por rodada; entre parênteses, quanto é do melhor. Quem usa uma mão só tem um segundo número, com o escudo (supõe ser atacado em metade das rodadas: suposição nossa).
A armadura dos inimigos é a que eles vestem, com a Destreza deles.

## Hoje (leva 9, com o 2270 e o 2280: Força com limite nas armas miúdas, na funda e no arco)
Medido na `_prova-congelada` em 29/12/2026, 16h20. É conta, não partida.

Força 18:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 9.1 (85%) | 6.0 (56%) | 6.2 (58%) | 5.0 (46%) | 6.0 (56%; 59%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 36.4 (93%) | 34.5 (89%) | 34.7 (89%) | 39.0 (100%) | 31.4 (80%; 85%) | 34.9 (89%; 94%) | 27.3 (70%; 74%) | 21.7 (56%; 59%) | 20.6 (53%; 56%) | 19.7 (50%; 53%) |
| Dragonspear, nível 10 | 44.2 (100%) | 38.9 (88%) | 39.8 (90%) | 43.1 (98%) | 35.3 (80%; 97%) | 40.7 (92%; 112%) | 33.8 (77%; 93%) | 32.5 (74%; 89%) | 23.3 (53%; 64%) | 23.0 (52%; 63%) |
| Icewind Dale 1, nível 12 | 52.5 (100%) | 49.8 (95%) | 28.3 (54%) | 26.2 (50%) | 34.5 (66%; 80%) | 34.5 (66%; 80%) | 27.0 (51%; 62%) | 20.9 (40%; 48%) | 20.7 (39%; 48%) | 19.4 (37%; 45%) |
| Icewind Dale 2, nível 16 | 65.0 (100%) | 58.7 (90%) | 46.6 (72%) | 49.8 (77%) | 49.4 (76%; 92%) | 54.7 (84%; 102%) | 38.5 (59%; 72%) | 35.5 (55%; 66%) | 48.7 (75%; 91%) | 29.7 (46%; 56%) |
| BG2, nível 20 | 54.6 (100%) | 50.9 (93%) | 44.7 (82%) | 50.9 (93%) | 46.3 (85%; 156%) | 44.1 (81%; 148%) | 48.5 (89%; 163%) | 30.3 (56%; 102%) | 43.9 (80%; 147%) | 27.8 (51%; 93%) |
| Trono de Bhaal, nível 30 | 66.5 (100%) | 66.7 (100%) | 51.9 (78%) | 58.2 (87%) | 52.7 (79%; 145%) | 53.4 (80%; 147%) | 43.2 (65%; 119%) | 39.6 (59%; 109%) | 44.7 (67%; 123%) | 33.1 (50%; 91%) |

Força 22 (cinto de gigante):

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 10.7 (66%) | 7.2 (44%) | 6.2 (38%) | 5.0 (30%) | 7.2 (44%; 47%) | 16.3 (100%; 106%) | 13.6 (83%; 88%) | 14.8 (91%; 96%) | 14.3 (88%; 93%) | 13.6 (83%; 88%) |
| BG1, nível 7 | 40.1 (93%) | 38.0 (88%) | 34.7 (80%) | 39.0 (90%) | 35.0 (81%; 85%) | 43.3 (100%; 106%) | 36.3 (84%; 88%) | 38.7 (90%; 94%) | 37.8 (87%; 92%) | 36.0 (83%; 88%) |
| Dragonspear, nível 10 | 48.2 (84%) | 42.8 (75%) | 39.8 (69%) | 43.1 (75%) | 39.6 (69%; 84%) | 47.4 (83%; 101%) | 41.9 (73%; 89%) | 57.3 (100%; 121%) | 40.2 (70%; 85%) | 39.5 (69%; 84%) |
| Icewind Dale 1, nível 12 | 57.2 (100%) | 54.2 (95%) | 28.3 (49%) | 26.2 (46%) | 39.9 (70%; 85%) | 41.2 (72%; 88%) | 34.5 (60%; 73%) | 35.8 (63%; 76%) | 36.5 (64%; 78%) | 34.2 (60%; 73%) |
| Icewind Dale 2, nível 16 | 70.5 (91%) | 64.2 (83%) | 46.6 (60%) | 49.8 (64%) | 55.3 (71%; 87%) | 59.4 (77%; 93%) | 46.4 (60%; 73%) | 55.8 (72%; 87%) | 77.6 (100%; 121%) | 49.4 (64%; 77%) |
| BG2, nível 20 | 61.7 (90%) | 56.2 (82%) | 44.7 (66%) | 50.9 (75%) | 51.7 (76%; 139%) | 48.6 (71%; 130%) | 55.3 (81%; 148%) | 49.1 (72%; 132%) | 68.2 (100%; 183%) | 46.1 (68%; 124%) |
| Trono de Bhaal, nível 30 | 73.8 (100%) | 74.0 (100%) | 51.9 (70%) | 58.2 (79%) | 58.2 (79%; 144%) | 57.7 (78%; 143%) | 49.8 (67%; 123%) | 58.4 (79%; 145%) | 69.5 (94%; 172%) | 51.8 (70%; 128%) |

Força 18, com a pressa comum:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 13.7 (100%) | 9.0 (65%) | 8.2 (60%) | 6.6 (48%) | 9.0 (65%; 69%) | 12.2 (89%; 94%) | 9.7 (71%; 75%) | 8.2 (60%; 64%) | 7.6 (56%; 59%) | 7.3 (53%; 56%) |
| BG1, nível 7 | 43.7 (84%) | 41.5 (80%) | 46.2 (89%) | 52.0 (100%) | 37.7 (72%; 76%) | 43.6 (84%; 88%) | 36.3 (70%; 74%) | 32.5 (62%; 66%) | 30.8 (59%; 63%) | 29.5 (57%; 60%) |
| Dragonspear, nível 10 | 53.0 (92%) | 46.6 (81%) | 53.0 (92%) | 57.4 (100%) | 42.4 (74%; 90%) | 50.9 (89%; 108%) | 45.1 (79%; 95%) | 43.4 (76%; 92%) | 35.0 (61%; 74%) | 34.4 (60%; 73%) |
| Icewind Dale 1, nível 12 | 60.0 (100%) | 56.9 (95%) | 37.8 (63%) | 39.3 (66%) | 41.4 (69%; 84%) | 43.1 (72%; 87%) | 36.0 (60%; 73%) | 31.4 (52%; 63%) | 31.0 (52%; 63%) | 29.1 (49%; 59%) |
| Icewind Dale 2, nível 16 | 86.6 (100%) | 78.3 (90%) | 53.2 (61%) | 56.9 (66%) | 65.9 (76%; 92%) | 60.8 (70%; 85%) | 44.0 (51%; 62%) | 42.6 (49%; 60%) | 55.6 (64%; 78%) | 35.7 (41%; 50%) |
| BG2, nível 20 | 68.8 (100%) | 67.9 (99%) | 51.1 (74%) | 58.2 (85%) | 61.8 (90%; 165%) | 49.0 (71%; 130%) | 55.4 (81%; 148%) | 36.4 (53%; 97%) | 50.2 (73%; 134%) | 33.4 (49%; 89%) |
| Trono de Bhaal, nível 30 | 83.2 (100%) | 83.4 (100%) | 59.3 (71%) | 66.5 (80%) | 70.3 (84%; 154%) | 59.3 (71%; 130%) | 49.3 (59%; 108%) | 47.6 (57%; 105%) | 51.1 (61%; 112%) | 39.8 (48%; 87%) |

O que mudou: com Força 22 o dardo liderava nos sete momentos; agora só nos dois do BG1, e o arco longo, que ia de 26% a 75% do melhor, vai de 66% a 100%. O que ainda destoa: BG1 no nível 1; as bestas no Icewind Dale 1 (46% a 66%) e no 2 (60% a 77%), que o 2310 trata na leva 10; no Trono de Bhaal, a faca (59% a 67%) e a besta leve (70% a 78%); com Força 22, o martelo e o machado de arremesso, que levam a Força toda, lideram em três momentos.

## Antes (leva 8, com o componente 2270: arco 2, 2 1/2 e 3; teto na arma mágica)
Força 18:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 7.5 (71%) | 4.7 (44%) | 6.2 (58%) | 5.0 (46%) | 4.5 (42%; 44%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 32.8 (84%) | 31.1 (80%) | 34.7 (89%) | 39.0 (100%) | 25.1 (64%; 68%) | 34.9 (89%; 94%) | 27.3 (70%; 74%) | 21.7 (56%; 59%) | 20.6 (53%; 56%) | 19.7 (50%; 53%) |
| Dragonspear, nível 10 | 40.1 (93%) | 34.9 (81%) | 39.8 (92%) | 43.1 (100%) | 28.2 (66%; 80%) | 40.7 (94%; 115%) | 33.8 (79%; 95%) | 32.5 (76%; 92%) | 23.3 (54%; 66%) | 23.0 (53%; 65%) |
| Icewind Dale 1, nível 12 | 47.8 (100%) | 45.4 (95%) | 28.3 (59%) | 26.2 (55%) | 27.6 (58%; 70%) | 34.5 (72%; 88%) | 27.0 (56%; 68%) | 20.9 (44%; 53%) | 20.7 (43%; 52%) | 19.4 (41%; 49%) |
| Icewind Dale 2, nível 16 | 59.5 (100%) | 53.3 (90%) | 46.6 (78%) | 49.8 (84%) | 41.2 (69%; 84%) | 54.7 (92%; 112%) | 38.5 (65%; 79%) | 35.5 (60%; 72%) | 48.7 (82%; 99%) | 29.7 (50%; 61%) |
| BG2, nível 20 | 47.6 (93%) | 45.6 (90%) | 44.7 (88%) | 50.9 (100%) | 38.6 (76%; 139%) | 44.1 (87%; 159%) | 48.5 (95%; 175%) | 30.3 (60%; 109%) | 43.9 (86%; 158%) | 27.8 (55%; 100%) |
| Trono de Bhaal, nível 30 | 59.3 (100%) | 59.5 (100%) | 51.9 (87%) | 58.2 (98%) | 43.9 (74%; 135%) | 53.4 (90%; 165%) | 43.2 (73%; 133%) | 39.6 (67%; 122%) | 44.7 (75%; 138%) | 33.1 (56%; 102%) |

Força 22 (cinto de gigante):

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 7.5 (26%) | 4.7 (16%) | 6.2 (21%) | 5.0 (17%) | 8.3 (28%; 30%) | 29.1 (100%; 106%) | 21.4 (74%; 78%) | 14.8 (51%; 54%) | 14.3 (49%; 52%) | 13.6 (47%; 49%) |
| BG1, nível 7 | 32.8 (49%) | 31.1 (46%) | 34.7 (52%) | 39.0 (58%) | 37.0 (55%; 58%) | 67.0 (100%; 106%) | 51.5 (77%; 81%) | 38.7 (58%; 61%) | 37.8 (56%; 60%) | 36.0 (54%; 57%) |
| Dragonspear, nível 10 | 40.1 (55%) | 34.9 (48%) | 39.8 (54%) | 43.1 (59%) | 42.1 (57%; 70%) | 73.5 (100%; 121%) | 58.6 (80%; 97%) | 57.3 (78%; 95%) | 40.2 (55%; 66%) | 39.5 (54%; 65%) |
| Icewind Dale 1, nível 12 | 47.8 (75%) | 45.4 (71%) | 28.3 (45%) | 26.2 (41%) | 41.8 (66%; 80%) | 63.6 (100%; 121%) | 48.9 (77%; 93%) | 35.8 (56%; 68%) | 36.5 (57%; 70%) | 34.2 (54%; 65%) |
| Icewind Dale 2, nível 16 | 59.5 (67%) | 53.3 (60%) | 46.6 (52%) | 49.8 (56%) | 59.9 (67%; 82%) | 89.1 (100%; 121%) | 65.9 (74%; 90%) | 55.8 (63%; 76%) | 77.6 (87%; 106%) | 49.4 (55%; 67%) |
| BG2, nível 20 | 47.6 (62%) | 45.6 (59%) | 44.7 (58%) | 50.9 (66%) | 56.3 (73%; 134%) | 76.9 (100%; 183%) | 74.1 (96%; 177%) | 49.1 (64%; 117%) | 68.2 (89%; 163%) | 46.1 (60%; 110%) |
| Trono de Bhaal, nível 30 | 59.3 (68%) | 59.5 (68%) | 51.9 (60%) | 58.2 (67%) | 62.1 (71%; 131%) | 87.0 (100%; 183%) | 69.3 (80%; 146%) | 58.4 (67%; 123%) | 69.5 (80%; 146%) | 51.8 (60%; 109%) |

O arco deixou de liderar sozinho com Força 18. Com Força 22 o dardo ainda manda em quase toda a saga: soma +10 em até 5 ataques. É o que o 2280 corrige.

## Antes (leva 8), com a pressa comum
Medido em partida (núcleo, 29/12): o número de ataques vira a parte inteira mais 1. O meio ataque se perde: 2 1/2 dá 3; 3 e 3 1/2 dão 4; 4 dá 5. `--regra pressa` faz essa conta.
Quem para em meio ataque perde: no Icewind Dale 2, com Força 18, a besta leve e a pesada caem de 78% e 84% do arco longo para 67% e 72%.

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 11.3 (93%) | 7.1 (58%) | 8.2 (67%) | 6.6 (54%) | 6.0 (49%; 52%) | 12.2 (100%; 106%) | 9.7 (80%; 84%) | 8.2 (68%; 71%) | 7.6 (63%; 66%) | 7.3 (59%; 63%) |
| BG1, nível 7 | 39.4 (76%) | 37.3 (72%) | 46.2 (89%) | 52.0 (100%) | 37.7 (72%; 76%) | 43.6 (84%; 88%) | 36.3 (70%; 74%) | 32.5 (62%; 66%) | 30.8 (59%; 63%) | 29.5 (57%; 60%) |
| Dragonspear, nível 10 | 48.1 (84%) | 41.9 (73%) | 53.0 (92%) | 57.4 (100%) | 42.4 (74%; 90%) | 50.9 (89%; 108%) | 45.1 (79%; 95%) | 43.4 (76%; 92%) | 35.0 (61%; 74%) | 34.4 (60%; 73%) |
| Icewind Dale 1, nível 12 | 54.7 (100%) | 51.9 (95%) | 37.8 (69%) | 39.3 (72%) | 41.4 (76%; 92%) | 43.1 (79%; 96%) | 36.0 (66%; 80%) | 31.4 (57%; 70%) | 31.0 (57%; 69%) | 29.1 (53%; 65%) |
| Icewind Dale 2, nível 16 | 79.3 (100%) | 71.1 (90%) | 53.2 (67%) | 56.9 (72%) | 49.4 (62%; 76%) | 60.8 (77%; 93%) | 44.0 (55%; 67%) | 42.6 (54%; 65%) | 55.6 (70%; 85%) | 35.7 (45%; 55%) |
| BG2, nível 20 | 61.7 (100%) | 60.8 (99%) | 51.1 (83%) | 58.2 (94%) | 46.3 (75%; 138%) | 49.0 (79%; 145%) | 55.4 (90%; 165%) | 36.4 (59%; 108%) | 50.2 (81%; 149%) | 33.4 (54%; 99%) |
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
| Dragonspear, nível 10 | 44.2 (100%) | 38.9 (88%) | 39.8 (90%) | 43.1 (98%) | 35.3 (80%; 97%) | 40.7 (92%; 112%) | 33.8 (77%; 93%) | 32.5 (74%; 89%) | 23.3 (53%; 64%) | 23.0 (52%; 63%) |
| Icewind Dale 1, nível 12 | 52.5 (100%) | 49.8 (95%) | 28.3 (54%) | 26.2 (50%) | 34.5 (66%; 80%) | 34.5 (66%; 80%) | 27.0 (51%; 62%) | 20.9 (40%; 48%) | 20.7 (39%; 48%) | 19.4 (37%; 45%) |
| Icewind Dale 2, nível 16 | 65.0 (100%) | 58.7 (90%) | 46.6 (72%) | 49.8 (77%) | 49.4 (76%; 92%) | 54.7 (84%; 102%) | 38.5 (59%; 72%) | 35.5 (55%; 66%) | 48.7 (75%; 91%) | 29.7 (46%; 56%) |
| BG2, nível 20 | 54.6 (100%) | 50.9 (93%) | 44.7 (82%) | 50.9 (93%) | 46.3 (85%; 156%) | 44.1 (81%; 148%) | 48.5 (89%; 163%) | 30.3 (56%; 102%) | 43.9 (80%; 147%) | 27.8 (51%; 93%) |
| Trono de Bhaal, nível 30 | 66.5 (100%) | 66.7 (100%) | 51.9 (78%) | 58.2 (87%) | 52.7 (79%; 145%) | 53.4 (80%; 147%) | 43.2 (65%; 119%) | 39.6 (59%; 109%) | 44.7 (67%; 123%) | 33.1 (50%; 91%) |

Força 22:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 10.7 (66%) | 7.2 (44%) | 6.2 (38%) | 5.0 (30%) | 7.2 (44%; 47%) | 16.3 (100%; 106%) | 13.6 (83%; 88%) | 14.8 (91%; 96%) | 14.3 (88%; 93%) | 13.6 (83%; 88%) |
| BG1, nível 7 | 40.1 (91%) | 38.0 (86%) | 34.7 (79%) | 39.0 (89%) | 35.0 (80%; 84%) | 43.3 (98%; 104%) | 44.0 (100%; 106%) | 38.7 (88%; 93%) | 37.8 (86%; 91%) | 36.0 (82%; 86%) |
| Dragonspear, nível 10 | 48.2 (84%) | 42.8 (75%) | 39.8 (69%) | 43.1 (75%) | 39.6 (69%; 84%) | 47.4 (83%; 101%) | 53.1 (93%; 113%) | 57.3 (100%; 121%) | 40.2 (70%; 85%) | 39.5 (69%; 84%) |
| Icewind Dale 1, nível 12 | 57.2 (100%) | 54.2 (95%) | 28.3 (49%) | 26.2 (46%) | 39.9 (70%; 85%) | 41.2 (72%; 88%) | 36.3 (63%; 77%) | 35.8 (63%; 76%) | 36.5 (64%; 78%) | 34.2 (60%; 73%) |
| Icewind Dale 2, nível 16 | 70.5 (91%) | 64.2 (83%) | 46.6 (60%) | 49.8 (64%) | 55.3 (71%; 87%) | 59.4 (77%; 93%) | 58.1 (75%; 91%) | 55.8 (72%; 87%) | 77.6 (100%; 121%) | 49.4 (64%; 77%) |
| BG2, nível 20 | 61.7 (90%) | 56.2 (82%) | 44.7 (66%) | 50.9 (75%) | 51.7 (76%; 139%) | 48.6 (71%; 130%) | 67.8 (99%; 182%) | 49.1 (72%; 132%) | 68.2 (100%; 183%) | 46.1 (68%; 124%) |
| Trono de Bhaal, nível 30 | 73.8 (100%) | 74.0 (100%) | 51.9 (70%) | 58.2 (79%) | 58.2 (79%; 144%) | 57.7 (78%; 143%) | 49.8 (67%; 123%) | 58.4 (79%; 145%) | 69.5 (94%; 172%) | 51.8 (70%; 128%) |

Força 18, com pressa:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 13.7 (100%) | 9.0 (65%) | 8.2 (60%) | 6.6 (48%) | 9.0 (65%; 69%) | 12.2 (89%; 94%) | 9.7 (71%; 75%) | 8.2 (60%; 64%) | 7.6 (56%; 59%) | 7.3 (53%; 56%) |
| BG1, nível 7 | 43.7 (84%) | 41.5 (80%) | 46.2 (89%) | 52.0 (100%) | 37.7 (72%; 76%) | 43.6 (84%; 88%) | 36.3 (70%; 74%) | 32.5 (62%; 66%) | 30.8 (59%; 63%) | 29.5 (57%; 60%) |
| Dragonspear, nível 10 | 53.0 (92%) | 46.6 (81%) | 53.0 (92%) | 57.4 (100%) | 42.4 (74%; 90%) | 50.9 (89%; 108%) | 45.1 (79%; 95%) | 43.4 (76%; 92%) | 35.0 (61%; 74%) | 34.4 (60%; 73%) |
| Icewind Dale 1, nível 12 | 60.0 (100%) | 56.9 (95%) | 37.8 (63%) | 39.3 (66%) | 41.4 (69%; 84%) | 43.1 (72%; 87%) | 36.0 (60%; 73%) | 31.4 (52%; 63%) | 31.0 (52%; 63%) | 29.1 (49%; 59%) |
| Icewind Dale 2, nível 16 | 86.6 (100%) | 78.3 (90%) | 53.2 (61%) | 56.9 (66%) | 65.9 (76%; 92%) | 60.8 (70%; 85%) | 44.0 (51%; 62%) | 42.6 (49%; 60%) | 55.6 (64%; 78%) | 35.7 (41%; 50%) |
| BG2, nível 20 | 68.8 (100%) | 67.9 (99%) | 51.1 (74%) | 58.2 (85%) | 61.8 (90%; 165%) | 49.0 (71%; 130%) | 55.4 (81%; 148%) | 36.4 (53%; 97%) | 50.2 (73%; 134%) | 33.4 (49%; 89%) |
| Trono de Bhaal, nível 30 | 83.2 (100%) | 83.4 (100%) | 59.3 (71%) | 66.5 (80%) | 70.3 (84%; 154%) | 59.3 (71%; 130%) | 49.3 (59%; 108%) | 47.6 (57%; 105%) | 51.1 (61%; 112%) | 39.8 (48%; 87%) |

Força 22, com pressa:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 16.1 (81%) | 10.9 (55%) | 8.2 (42%) | 6.6 (33%) | 10.9 (55%; 58%) | 18.7 (95%; 100%) | 16.3 (83%; 87%) | 19.8 (100%; 106%) | 19.1 (97%; 102%) | 18.2 (92%; 97%) |
| BG1, nível 7 | 48.1 (82%) | 45.6 (78%) | 46.2 (79%) | 52.0 (89%) | 42.0 (72%; 76%) | 54.1 (92%; 97%) | 58.7 (100%; 106%) | 58.1 (99%; 104%) | 56.7 (97%; 102%) | 54.0 (92%; 97%) |
| Dragonspear, nível 10 | 57.9 (76%) | 51.3 (67%) | 53.0 (69%) | 57.4 (75%) | 47.6 (62%; 76%) | 59.2 (78%; 94%) | 70.7 (93%; 113%) | 76.3 (100%; 121%) | 60.3 (79%; 96%) | 59.3 (78%; 94%) |
| Icewind Dale 1, nível 12 | 65.4 (100%) | 61.9 (95%) | 37.8 (58%) | 39.3 (60%) | 47.9 (73%; 89%) | 51.5 (79%; 96%) | 48.4 (74%; 90%) | 53.8 (82%; 100%) | 54.8 (84%; 102%) | 51.3 (78%; 95%) |
| Icewind Dale 2, nível 16 | 93.9 (100%) | 85.6 (91%) | 53.2 (57%) | 56.9 (61%) | 73.8 (79%; 95%) | 66.0 (70%; 85%) | 66.4 (71%; 86%) | 66.9 (71%; 86%) | 88.7 (94%; 115%) | 59.3 (63%; 77%) |
| BG2, nível 20 | 77.1 (99%) | 74.9 (96%) | 51.1 (66%) | 58.2 (75%) | 68.9 (88%; 162%) | 54.0 (69%; 127%) | 77.5 (99%; 182%) | 58.9 (76%; 138%) | 78.0 (100%; 183%) | 55.3 (71%; 130%) |
| Trono de Bhaal, nível 30 | 92.3 (100%) | 92.5 (100%) | 59.3 (64%) | 66.5 (72%) | 77.6 (84%; 154%) | 64.1 (69%; 127%) | 56.9 (62%; 113%) | 70.0 (76%; 139%) | 79.4 (86%; 157%) | 62.2 (67%; 123%) |

Arqueiro, Força 18 (a Mira do kit vale para toda arma de longe):

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 9.1 (85%) | 6.0 (56%) | 6.2 (58%) | 5.0 (46%) | 6.0 (56%; 59%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 43.7 (93%) | 41.8 (89%) | 42.4 (90%) | 47.1 (100%) | 38.0 (81%; 85%) | 44.9 (95%; 101%) | 34.9 (74%; 78%) | 27.2 (58%; 61%) | 26.1 (55%; 58%) | 24.9 (53%; 56%) |
| Dragonspear, nível 10 | 53.0 (97%) | 48.1 (88%) | 49.9 (91%) | 53.1 (97%) | 43.4 (79%; 96%) | 54.8 (100%; 121%) | 44.7 (81%; 99%) | 43.3 (79%; 96%) | 30.7 (56%; 68%) | 30.2 (55%; 67%) |
| Icewind Dale 1, nível 12 | 65.8 (100%) | 64.8 (99%) | 41.4 (63%) | 34.9 (53%) | 44.2 (67%; 82%) | 52.0 (79%; 96%) | 40.2 (61%; 74%) | 30.1 (46%; 56%) | 30.3 (46%; 56%) | 28.4 (43%; 52%) |
| Icewind Dale 2, nível 16 | 79.1 (100%) | 73.5 (93%) | 63.2 (80%) | 66.4 (84%) | 63.7 (80%; 98%) | 76.5 (97%; 117%) | 56.5 (71%; 87%) | 49.4 (62%; 76%) | 67.9 (86%; 104%) | 42.7 (54%; 66%) |
| BG2, nível 20 | 76.0 (100%) | 68.8 (91%) | 63.4 (83%) | 69.6 (92%) | 62.3 (82%; 150%) | 68.9 (91%; 166%) | 68.0 (89%; 164%) | 45.0 (59%; 109%) | 62.5 (82%; 151%) | 41.7 (55%; 101%) |
| Trono de Bhaal, nível 30 | 95.7 (100%) | 96.1 (100%) | 77.4 (81%) | 83.8 (87%) | 74.5 (78%; 142%) | 87.2 (91%; 167%) | 69.5 (72%; 133%) | 58.5 (61%; 112%) | 69.6 (72%; 133%) | 52.0 (54%; 99%) |

Aplicar só a tabela 35 do Player's Handbook não resolve: o arco desce, e o dardo e a faca viram os novos obrigatórios (simulado na versão 1, `--regra livro`).

## Proposta (1, 6 e 7 instalados no 2270; 2, 3 e 5 no 2280, instalado na leva 9; 4 fora: o motor não tem receita)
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

## Tesouro sorteado e as bestas nos dois Icewind Dale (29/12/2026, componente 2310)
**Erro deste estudo até aqui:** o medidor não seguia o tesouro sorteado (`rndtres.2da`). No Icewind Dale 1, 126 armas só saem dele; no 2, 149. Cada baú dá UMA arma da linha: é sorte, não garantia. `--regra sorte` soma essas armas; sem ela, a conta é a de quem não teve sorte.
A Besta da Velocidade +2 (`ulxbw3b`, `uhxbw3b`) e a de Repetição +3 (`ulxbw5a`, `uhxbw5a`) são do próprio Icewind Dale e só saem assim (linhas `SH_XBOW`, `DE3TRES` e `LD2TRES`).

Parte do arco longo que a besta alcança (com o 2280; `--mais` simula a venda; Icewind Dale 1 no nível 12, Icewind Dale 2 no nível 16):

| Jogo, Força 18 | besta leve | besta pesada | leve com pressa | pesada com pressa |
|---|---|---|---|---|
| Icewind Dale 1, hoje sem sorte | 54% | 50% | 63% | 66% |
| Icewind Dale 1, Velocidade +2 à venda | 64% | 73% | 74% | 85% |
| Icewind Dale 1, Repetição +3 à venda | 70% | 79% | 81% | 92% |
| Icewind Dale 2, hoje sem sorte | 72% | 77% | 61% | 66% |
| Icewind Dale 2, Repetição +3 à venda | 82% | 92% | 70% | 79% |

**Decidido:** uma de cada à venda. Velocidade +2 com o Conlan (Kuldahar); Repetição +3 com o Nym do Abismo de Dorn (de onde o sorteio as tira) e com o Heggr (Icewind Dale 2).
**Continua fora do limite de 25%:** a besta leve no Icewind Dale 1 (70%) e, com pressa, no 2 (70%); com Força 22, as duas bestas em parte da saga, porque a besta não soma Força. Machado, martelo e azagaia com Força 18 seguem abaixo; o segundo número deles, com escudo, é melhor.

## Arma de arremesso usada de perto (parise-linux, em partida, 29/12/2026)
Os 2 ataques do arremesso valem também no golpe de perto: 16 golpes contra 8 da adaga comum no mesmo tempo, e ali a Força entra inteira. **Decidido: tirar.** Feito no componente 2330: o gatilho `IsWeaponRanged` distingue a habilidade em uso da mesma arma (parise-linux, 13 de 13 em partida).
- **Como:** a arma ganha uma marca. O roteiro da campanha vê a marca e a habilidade em uso de cada pessoa da equipe e tira 1 ataque no golpe de perto; ao voltar ao arremesso, devolve. A troca leva de 0,5 a 1,5 s.
- **Quais:** 47 armas, por programa: 43 que fixam 2 ataques e 4 que somam 1. `ferramentas/arremesso_de_perto.py` confere todas.
- **Limite:** quem está fora da equipe (inimigo com arma de arremesso) fica com os 2 de perto; o roteiro não o alcança.
- **Falta em partida:** gravar e carregar no meio, duas armas na mão, Player2 a 6, sair da equipe com a arma na mão.

## Machado, martelo, lança e azagaia: a Força mais uma vez no arremesso (componente 2600, 30/12/2026; conta, SEM partida)
Medido na leva 15 (`_prova-luth6`): com Força 18, o arco, as bestas, a funda e o dardo já estão quase todos a até 20% do melhor do nível 7 em diante. No chão ficavam as armas de arremesso pesadas: machado 49% a 72%, martelo 48% a 79%, azagaia e lança 45% a 52%.
- **Regra:** Baldur's Gate 3, *Tavern Brawler*: ao arremessar, "your Strength Modifier is added to the damage and Attack Rolls an additional time" (https://bg3.wiki/wiki/Tavern_Brawler, lida em 30/12/2026).
- **Conversão, com limite nosso:** machado e martelo até +2, lança e azagaia até +4, nos graus do 2280 (16, 18, 18/01, 18/76). Sem limite, com Força 22 o martelo passaria o arco em quase toda a saga. O bônus no acerto não entrou: no fim da saga quase todo golpe já acerta.
- No livro é um talento, que se escolhe; aqui vale para quem arremessa, como a Força do arco.

| Momento | Arco longo, Força 18 | Machado, Força 18 | Martelo, Força 18 | Azagaia, Força 18 | Arco longo, Força 22 | Machado, Força 22 | Martelo, Força 22 | Azagaia, Força 22 |
|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 84% -> 84% | 58% -> 69% | 53% -> 65% | 51% -> 62% | 66% -> 64% | 90% -> 98% | 88% -> 95% | 83% -> 100% |
| BG1, nível 7 | 100% -> 100% | 57% -> 64% | 54% -> 62% | 51% -> 59% | 98% -> 98% | 89% -> 97% | 87% -> 95% | 83% -> 99% |
| Dragonspear, nível 10 | 100% -> 100% | 72% -> 84% | 52% -> 60% | 51% -> 59% | 86% -> 79% | 100% -> 100% | 70% -> 70% | 69% -> 75% |
| Icewind Dale 1, nível 12 | 98% -> 98% | 49% -> 56% | 48% -> 55% | 45% -> 52% | 100% -> 100% | 78% -> 85% | 79% -> 86% | 74% -> 88% |
| Icewind Dale 2, nível 16 | 100% -> 100% | 59% -> 69% | 73% -> 82% | 49% -> 56% | 93% -> 86% | 87% -> 88% | 100% -> 100% | 67% -> 73% |
| BG2, nível 20 | 100% -> 100% | 64% -> 74% | 79% -> 90% | 50% -> 58% | 91% -> 84% | 86% -> 87% | 100% -> 100% | 67% -> 74% |
| Trono de Bhaal, nível 30 | 100% -> 100% | 62% -> 70% | 69% -> 79% | 52% -> 59% | 100% -> 93% | 82% -> 82% | 98% -> 100% | 72% -> 79% |

**O que continua atrás, com Força 18:** a azagaia e a lança, a 52% a 62%. A vantagem própria delas, e do machado e do martelo, é outra: a mesma arma serve de perto com a Força toda e deixa a outra mão para o escudo. No BG2 e no Trono, contando o escudo, a azagaia passa de 100% do arco.

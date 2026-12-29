# Armas de longe: o que está desequilibrado e o que o livro manda (P342 e P340, 29/12/2026, versão 2)

Medida: `python3 ferramentas/armas_de_longe.py JOGO --lote 200 --cenarios 18: 22:` (~10 s; provas em `test_armas_de_longe.py`). Rodada na `_prova-virtude` (cópia da leva 6d). É conta, não partida.
A mesma ficha (guerreiro sem kit, Destreza 18, 5 pontos na perícia) com a melhor arma e munição que se compra à vontade em cada momento. Número = dano por rodada; entre parênteses, quanto é do melhor. Quem usa uma mão só tem um segundo número, com o escudo (supõe ser atacado em metade das rodadas: suposição nossa).
A armadura dos inimigos é a que eles vestem, com a Destreza deles.

## Hoje, com Força 18
| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 9.4 (88%) | 5.9 (55%) | 6.1 (57%) | 4.9 (46%) | 4.5 (42%; 44%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 39.3 (100%) | 37.2 (95%) | 34.6 (88%) | 38.9 (99%) | 25.0 (64%; 67%) | 34.8 (89%; 94%) | 27.2 (69%; 73%) | 21.6 (55%; 58%) | 20.5 (52%; 55%) | 19.6 (50%; 53%) |
| Dragonspear, nível 10 | 48.1 (100%) | 41.9 (87%) | 39.7 (83%) | 43.1 (90%) | 28.2 (59%; 71%) | 40.6 (85%; 103%) | 33.8 (70%; 85%) | 32.5 (68%; 82%) | 23.3 (48%; 59%) | 22.9 (48%; 58%) |
| Icewind Dale 1, nível 12 | 68.0 (100%) | 51.5 (76%) | 28.1 (41%) | 26.0 (38%) | 27.4 (40%; 49%) | 34.2 (50%; 61%) | 26.7 (39%; 48%) | 20.7 (30%; 37%) | 20.6 (30%; 37%) | 19.3 (28%; 34%) |
| Icewind Dale 2, nível 16 | 59.0 (92%) | 62.2 (97%) | 46.6 (73%) | 64.0 (100%) | 41.2 (64%; 78%) | 54.7 (86%; 104%) | 38.5 (60%; 73%) | 35.5 (55%; 67%) | 48.7 (76%; 92%) | 29.7 (46%; 56%) |
| BG2, nível 20 | 54.0 (83%) | 53.2 (81%) | 57.5 (88%) | 65.5 (100%) | 38.6 (59%; 108%) | 44.0 (67%; 123%) | 48.4 (74%; 136%) | 30.3 (46%; 85%) | 43.9 (67%; 123%) | 27.8 (42%; 78%) |
| Trono de Bhaal, nível 30 | 73.7 (99%) | 66.5 (90%) | 66.2 (89%) | 74.3 (100%) | 43.6 (59%; 108%) | 53.0 (71%; 131%) | 42.8 (58%; 106%) | 39.4 (53%; 97%) | 44.4 (60%; 110%) | 32.9 (44%; 81%) |

## Hoje, com Força 22 (cinto de gigante)
| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 9.4 (32%) | 5.9 (20%) | 6.1 (21%) | 4.9 (17%) | 8.2 (28%; 30%) | 29.0 (100%; 106%) | 21.4 (74%; 78%) | 14.8 (51%; 54%) | 14.3 (49%; 52%) | 13.6 (47%; 49%) |
| BG1, nível 7 | 39.3 (59%) | 37.2 (56%) | 34.6 (52%) | 38.9 (58%) | 36.9 (55%; 58%) | 66.9 (100%; 106%) | 51.5 (77%; 81%) | 38.7 (58%; 61%) | 37.8 (56%; 60%) | 36.0 (54%; 57%) |
| Dragonspear, nível 10 | 48.1 (65%) | 41.9 (57%) | 39.7 (54%) | 43.1 (59%) | 42.1 (57%; 70%) | 73.5 (100%; 121%) | 58.6 (80%; 97%) | 57.3 (78%; 95%) | 40.2 (55%; 66%) | 39.5 (54%; 65%) |
| Icewind Dale 1, nível 12 | 68.0 (100%) | 51.5 (76%) | 28.1 (41%) | 26.0 (38%) | 41.6 (61%; 74%) | 63.2 (93%; 113%) | 48.6 (71%; 87%) | 35.6 (52%; 64%) | 36.5 (54%; 65%) | 34.0 (50%; 61%) |
| Icewind Dale 2, nível 16 | 59.0 (66%) | 62.2 (70%) | 46.6 (52%) | 64.0 (72%) | 59.9 (67%; 82%) | 89.1 (100%; 121%) | 65.9 (74%; 90%) | 55.8 (63%; 76%) | 77.6 (87%; 106%) | 49.4 (55%; 67%) |
| BG2, nível 20 | 54.0 (70%) | 53.2 (69%) | 57.5 (75%) | 65.5 (85%) | 56.3 (73%; 134%) | 76.9 (100%; 183%) | 74.1 (96%; 177%) | 49.0 (64%; 117%) | 68.2 (89%; 163%) | 46.1 (60%; 110%) |
| Trono de Bhaal, nível 30 | 73.7 (85%) | 66.5 (77%) | 66.2 (77%) | 74.3 (86%) | 61.6 (71%; 131%) | 86.4 (100%; 183%) | 68.8 (80%; 146%) | 57.9 (67%; 123%) | 68.9 (80%; 146%) | 51.4 (60%; 109%) |

Com Força 18 o Rafael tem razão: o arco longo lidera do nível 7 do BG1 ao Icewind Dale 1. Com Força 22 a figura vira: o dardo lidera em quase toda a saga e o arco longo fica entre 59% e 85% dele do nível 7 em diante (só no Icewind Dale 1 continua na frente), porque o dardo soma +10 em até 5 ataques. Mexer só no arco criaria outra arma obrigatória.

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

## Simulado: a proposta (`--regra meio,teto,armadura,funda,miudas,composto`)
Força 18:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 9.1 (85%) | 6.0 (56%) | 6.3 (59%) | 5.2 (48%) | 6.0 (56%; 59%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 36.3 (93%) | 34.5 (89%) | 34.6 (89%) | 38.9 (100%) | 31.3 (80%; 85%) | 34.8 (90%; 94%) | 27.2 (70%; 74%) | 21.6 (56%; 59%) | 20.5 (53%; 56%) | 19.6 (50%; 53%) |
| Dragonspear, nível 10 | 44.1 (100%) | 38.8 (88%) | 39.7 (90%) | 43.1 (98%) | 35.3 (80%; 97%) | 40.6 (92%; 112%) | 33.8 (77%; 93%) | 32.5 (74%; 89%) | 23.3 (53%; 64%) | 22.9 (52%; 63%) |
| Icewind Dale 1, nível 12 | 52.3 (100%) | 49.4 (95%) | 28.1 (54%) | 26.0 (50%) | 34.3 (66%; 80%) | 34.2 (65%; 80%) | 26.7 (51%; 62%) | 20.7 (40%; 48%) | 20.6 (39%; 48%) | 19.3 (37%; 45%) |
| Icewind Dale 2, nível 16 | 56.0 (95%) | 58.7 (100%) | 46.6 (79%) | 49.8 (85%) | 49.4 (84%; 102%) | 54.7 (93%; 113%) | 38.5 (65%; 80%) | 35.5 (60%; 73%) | 48.7 (83%; 101%) | 29.7 (51%; 61%) |
| BG2, nível 20 | 54.6 (100%) | 50.9 (93%) | 44.7 (82%) | 50.9 (93%) | 46.3 (85%; 156%) | 44.0 (81%; 148%) | 48.4 (89%; 163%) | 30.3 (55%; 102%) | 43.9 (80%; 147%) | 27.8 (51%; 93%) |
| Trono de Bhaal, nível 30 | 66.0 (100%) | 66.3 (100%) | 51.5 (78%) | 57.8 (87%) | 52.3 (79%; 145%) | 53.0 (80%; 147%) | 42.8 (65%; 119%) | 39.4 (59%; 109%) | 44.4 (67%; 123%) | 32.9 (50%; 91%) |

Força 22:

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 10.7 (65%) | 7.2 (44%) | 6.3 (39%) | 5.2 (32%) | 7.2 (44%; 47%) | 16.3 (100%; 106%) | 13.6 (83%; 88%) | 14.8 (91%; 96%) | 14.3 (88%; 93%) | 13.6 (83%; 88%) |
| BG1, nível 7 | 39.9 (91%) | 37.9 (86%) | 34.6 (79%) | 38.9 (88%) | 34.9 (79%; 84%) | 43.2 (98%; 104%) | 44.0 (100%; 106%) | 38.7 (88%; 93%) | 37.8 (86%; 91%) | 36.0 (82%; 86%) |
| Dragonspear, nível 10 | 48.1 (84%) | 42.7 (75%) | 39.7 (69%) | 43.1 (75%) | 39.6 (69%; 84%) | 47.4 (83%; 101%) | 53.1 (93%; 113%) | 57.3 (100%; 121%) | 40.2 (70%; 85%) | 39.5 (69%; 84%) |
| Icewind Dale 1, nível 12 | 56.9 (100%) | 53.8 (95%) | 28.1 (49%) | 26.0 (46%) | 39.7 (70%; 85%) | 41.0 (72%; 87%) | 36.0 (63%; 77%) | 35.6 (63%; 76%) | 36.5 (64%; 78%) | 34.0 (60%; 72%) |
| Icewind Dale 2, nível 16 | 61.5 (79%) | 64.2 (83%) | 46.6 (60%) | 49.8 (64%) | 55.3 (71%; 87%) | 59.4 (77%; 93%) | 58.1 (75%; 91%) | 55.8 (72%; 87%) | 77.6 (100%; 121%) | 49.4 (64%; 77%) |
| BG2, nível 20 | 61.7 (90%) | 56.2 (82%) | 44.7 (66%) | 50.9 (75%) | 51.7 (76%; 139%) | 48.6 (71%; 131%) | 67.8 (99%; 182%) | 49.0 (72%; 132%) | 68.2 (100%; 183%) | 46.1 (68%; 124%) |
| Trono de Bhaal, nível 30 | 73.2 (100%) | 73.4 (100%) | 51.5 (70%) | 57.8 (79%) | 57.7 (79%; 144%) | 57.3 (78%; 143%) | 49.4 (67%; 123%) | 57.9 (79%; 145%) | 68.9 (94%; 172%) | 51.4 (70%; 128%) |

Arqueiro, Força 18 (a Mira do kit vale para toda arma de longe):

| Momento | arco longo | arco curto | besta leve | besta pesada | funda | dardo | faca | machado | martelo | azagaia/lanca |
|---|---|---|---|---|---|---|---|---|---|---|
| BG1, nível 1 | 9.1 (85%) | 6.0 (56%) | 6.3 (59%) | 5.2 (48%) | 6.0 (56%; 59%) | 10.7 (100%; 106%) | 8.1 (76%; 80%) | 6.2 (58%; 61%) | 5.7 (54%; 57%) | 5.4 (51%; 54%) |
| BG1, nível 7 | 43.6 (93%) | 41.7 (89%) | 42.3 (90%) | 47.0 (100%) | 37.9 (81%; 85%) | 44.8 (95%; 101%) | 34.8 (74%; 78%) | 27.2 (58%; 61%) | 26.0 (55%; 58%) | 24.9 (53%; 56%) |
| Dragonspear, nível 10 | 53.0 (97%) | 48.1 (88%) | 49.9 (91%) | 53.1 (97%) | 43.4 (79%; 96%) | 54.8 (100%; 121%) | 44.7 (81%; 99%) | 43.3 (79%; 96%) | 30.7 (56%; 68%) | 30.2 (55%; 67%) |
| Icewind Dale 1, nível 12 | 65.6 (100%) | 64.6 (99%) | 41.2 (63%) | 34.7 (53%) | 44.0 (67%; 81%) | 51.7 (79%; 96%) | 40.0 (61%; 74%) | 30.0 (46%; 55%) | 30.3 (46%; 56%) | 28.3 (43%; 52%) |
| Icewind Dale 2, nível 16 | 70.8 (93%) | 73.5 (96%) | 63.2 (83%) | 66.4 (87%) | 63.7 (83%; 101%) | 76.5 (100%; 121%) | 56.5 (74%; 90%) | 49.4 (65%; 78%) | 67.9 (89%; 108%) | 42.7 (56%; 68%) |
| BG2, nível 20 | 76.0 (100%) | 68.8 (91%) | 63.4 (83%) | 69.6 (92%) | 62.3 (82%; 150%) | 68.9 (91%; 166%) | 68.0 (89%; 164%) | 45.0 (59%; 109%) | 62.5 (82%; 151%) | 41.7 (55%; 101%) |
| Trono de Bhaal, nível 30 | 95.0 (100%) | 95.3 (100%) | 76.8 (81%) | 83.1 (87%) | 73.9 (78%; 142%) | 86.6 (91%; 167%) | 68.9 (72%; 133%) | 58.0 (61%; 112%) | 69.0 (72%; 133%) | 51.6 (54%; 99%) |

Aplicar só a tabela 35 do Player's Handbook não resolve: o arco desce, e o dardo e a faca viram os novos obrigatórios (simulado na versão 1, `--regra livro`).

## Proposta (nada escrito nem instalado: falta o motor aceitar e provar em partida)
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
- **Bestas no Icewind Dale 1** (cerca de metade) e, com Força 22, também no Icewind Dale 2 e no BG2: falta arma boa à venda.
- **Machado, martelo e azagaia com Força 18:** um ataque só. Com 22 chegam perto. São também arma de mão.
- **Vantagem própria de cada tipo** (5ª edição): a estudar.

## O que esta conta não vê
Velocidade, alcance, a munição que acaba e efeito que não é dano. A Força é fixa do nível 1 ao 30: a de 22 no nível 1 não existe em jogo e está ali só pela tabela.

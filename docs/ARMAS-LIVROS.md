# Armas e estilos: o livro, o jogo e a decisão (P308 a P314, 28/12/2026)

Medida: `ferramentas/balanco_armas.py JOGO --bases | --armas [PERICIA] | --resistencias` (~10 s). Conferência do que já tem conserto: `ferramentas/armas_do_livro.py JOGO`.

Fontes lidas em 28/12/2026 (AD&D 2ª edição):
- **PHB** = Player's Handbook, tabela 44: https://regalgoblins.com/2erules/PHB/DD01624.htm
- **CFH** = Complete Fighter's Handbook (PHBR1), estilos de luta: https://regalgoblins.com/2erules/CFH/DD05215.htm (duas mãos), https://modakka.github.io/BOOKS/DD05214.htm (arma única)
- **A&EG** = Arms and Equipment Guide, tabela 6: https://naggaroth.daerma.com/2e/corerule-page=DD00160.htm.php.html
- **C&T** = Player's Option: Combat & Tactics, tabela geral: https://regalgoblins.com/2erules/CT/DD02742.htm ; descrições: https://regalgoblins.com/2erules/CT/DD02743.htm

## Dado de base
| Arma | Livro: médio / grande, velocidade | Jogo hoje | Decisão |
|---|---|---|---|
| Lança em duas mãos | 1d8+1 / 2d6, vel 6 (CFH, A&EG); C&T diz 1d6+1 | 1d6, vel 6, duas mãos | **1d8+1**, componente 2070 |
| Lança em uma mão | 1d6 / 1d8 (PHB) | não existe | a estudar: lança com escudo |
| Azagaia | 1d6 / 1d6 em duas mãos, 1d4 em uma | 1d6 | fica |
| Bastarda em uma mão | 1d8 / 1d12, vel 6 (PHB) | 2d4, vel 8 em uma mão: mistura as duas linhas | **velocidade 6** em todas (2 a menos, mínimo 1), 2070; o 2d4 fica, porque a média (5) é maior que a do 1d8 (4,5). Em duas mãos, a linha de baixo |
| Bastarda em duas mãos | 2d4 / 2d8, vel 8 (PHB); +1 no acerto contra malha e placas (C&T) | não existe | **componente 2100**: a habilidade "Segurar com as duas mãos" troca a espada pela irmã de duas mãos (2d4, velocidade 8 menos o encanto) e devolve a original. Fica de fora a que tem poder contado por dia (Albruin, Purificadora +5, Legado de Amaunator, Espada de Ouropel): cada troca recarregaria o poder. O +1 contra malha e placas não entrou |
| Longa | 1d8 / 1d12, vel 5 | igual | fica |
| Clava | 1d6 / 1d3, vel 4 | igual | fica; o problema são os itens |
| Maça | 1d6+1 / 1d6, vel 7 | igual no BG; as do Icewind Dale 2 vinham **sem o +1** (Maça +4 com 1d6+4) | **base + encanto em todas**, no golpe e no texto, 2070 |
| Mangual | 1d6+1 / 2d4, vel 7 | o mesmo erro, em 15 dos 16 do Icewind Dale 2 e no Mangual da Caveira | **o mesmo**, 2070 |
| Martelo de uma mão | 1d4+1 / 1d4, vel 4 | o mesmo erro em 2 (Chama-Tempestades, Impacto Brutal) | **o mesmo**, 2070 |
| Alabarda | 1d10 / 2d6, vel 9, perfura ou corta | só a comum e poucas mágicas; **34 só perfuravam** e 1 só cortava | **perfura ou corta em todas**, 2070 |
| Machado de arremesso | 1d6, corte (PHB) | arremesso com dano "projétil" | **corte**, 2070 |
| Martelo de arremesso | 1d4, esmagamento (C&T, "hammer") | arremesso com dano "projétil" | **esmagamento**, 2070 |
| Adaga, lança e dardo arremessados | perfuração (PHB) | "projétil" | **perfuração**, 2070 (a mesma regra) |
| Martelo de duas mãos | maul: 2d4 / 1d10, vel 8, 10 lb, +1 no acerto contra malha e placas (C&T) | não existe | **componente 2080**: 2d4, velocidade 8, peso 10, comum e +1 a +4 nas lojas; falta a partida. O +1 contra malha e placas não entrou |

## Dano contra criaturas grandes (componente 2110)
O item guarda um dado só. A diferença entre a média do dado grande do livro e a do dado do jogo entra como bônus de dano por raça e classe do alvo (efeito 179; medido em partida em 28/12, o motor mostra em "Special Bonus").

| Arma | No jogo | Livro, contra grandes | Bônus |
|---|---|---|---|
| Montante | 1d10 | 3d6 | +5 |
| Bastarda em duas mãos | 2d4 | 2d8 | +4 |
| Longa | 1d8 | 1d12 | +2 |
| Bastarda em uma mão | 2d4 | 1d12 | +2 (1,5) |
| Alabarda | 1d10 | 2d6 | +2 (1,5) |
| Lança em duas mãos | 1d8+1 | 2d6 | +2 (1,5) |
| Katana | 1d10 | 1d12 | +1 |
| Curta | 1d6 | 1d8 | +1 |
| Malho | 2d4 | 1d10 | +1 (0,5) |
| Mangual | 1d6+1 | 2d4 | +1 (0,5) |

- Meio ponto arredonda para cima, porque o efeito só aceita número inteiro.
- **Desvio do livro, de propósito:** clava, maça, martelo de uma mão, estrela da manhã, adaga e dardo perdem contra grandes no livro (a clava cai de 1d6 para 1d3) e aqui ficam como estão, porque nenhuma arma original pode perder força (P309).
- **O preço:** contra grandes, a montante e a longa sobem mais que a clava e a maça. É o que o livro manda; a conta do P309 precisa ser refeita com isto.
- Quem é grande: `docs/TAMANHO-DOS-MONSTROS.md`. Classe que mistura tamanhos segue a maioria (gnoll e wyvern contam; observador e demônio, não). Vale para os inimigos também.
- Com duas armas, o bônus da mão direita entra também no golpe da esquerda: é do motor.

## Resistência dos inimigos (P310)
Média da resistência no jogo de hoje, em inimigos com experiência:

| Jogo | corte | esmagamento | perfuração | projétil |
|---|---|---|---|---|
| BG1 | 3,5% | 0,7% | 4,4% | 9,3% |
| Dragonspear | 4,0% | 1,3% | 4,3% | 8,3% |
| BG2 | 6,6% | 4,9% | 7,0% | 10,0% |
| Trono de Bhaal | 6,7% | 4,8% | 6,8% | 9,6% |
| Icewind Dale 1 | 9,9% | 3,2% | 9,9% | 11,6% |
| Icewind Dale 2 | 3,4% | 0,9% | 3,5% | 3,5% |

A perfuração perde quase o mesmo que o corte. Quem perde é o projétil, e quem ganha é o esmagamento. A lança era fraca pelo dado, não pela resistência.
**Conserto (30/12), componente 2390, sem partida ainda:** o livro não tem o tipo "projétil": flecha e virote são de perfuração, bala de funda é de esmagamento (PHB, tabela 44). A resistência a projétil de cada criatura desce até a de perfuração (nunca sobe), a bala de funda passa a esmagar, e a geleia ocre sofre metade do corte (Baldur's Gate 3). São 382 criaturas e 33 balas. Projétil depois: BG1 4,2%, Dragonspear 4,1%, BG2 6,9%, Trono 6,9%, Icewind Dale 1 9,6%, Icewind Dale 2 1,7%. Ficha de 100% das espécies: `RESISTENCIA-DOS-INIMIGOS.md`.
Por que não trocar o tipo da flecha: ela deixaria de contar contra a armadura e o escudo "contra projéteis", que têm fonte no livro. A bala perde isso, como já perdiam o machado e o martelo arremessados. O tipo 9 do motor (projétil de esmagamento) não serve: `CGameSprite::Hit` não aplica armadura nenhuma por tipo a ele.
Limites da medida: cada ficha conta uma vez, não quantas vezes aparece; a armadura (CA por tipo de dano) ainda não entrou.

## Armas mágicas que se alcançam (P309): quantas, e o maior encanto
| Perícia | BG1 | Dragonspear | BG2 | Trono |
|---|---|---|---|---|
| longa | 11, +2 | 16, +5 | 49, +6 | 46, +6 |
| bastarda | 5, +2 | 8, +2 | 22, +5 | 30, +5 |
| lança | 12, +3 | 15, +3 | 27, +5 | 27, +6 |
| alabarda | 7, +2 | 9, +2 | 31, +5 | 27, +6 |
| maça | 3, +2 | 6, +5 | 18, +5 | 18, +5 |
| clava | 6, +2 | 9, +2 | 21, +5 | 21, +5 |
| mangual e estrela | 11, +3 | 15, +3 | 48, +5 | 55, +5 |

Você tinha razão na maça, na clava e na bastarda. Limites: "alcança" quer dizer citado por área, criatura, conversa, roteiro ou loja do jogo, sem partida; um item em roteiro pode exigir escolha. O Black Pits 1 sai 0 porque as áreas dele também começam por "oh" (contadas no Black Pits 2).

## Estilos (P313): `stylbonu.2da` da versão no ar contra o CFH
| Estilo | Livro | Jogo | Decisão |
|---|---|---|---|
| Arma única | +1 na CA com 1 ponto, +2 com 2; é o limite | igual, e mais o acerto crítico com 19 | já acima do livro; para competir com escudo mágico, falta o que o livro permita. O estudo é a CA dos escudos |
| Escudo | 1 ataque extra só para golpe de escudo e aparar; nenhum bônus contra flecha | -2 e -4 contra projétil | o bônus é invenção do jogo; decidir com medida |
| Duas mãos | velocidade -3 com 1 ponto; +1 de dano só em arma de uma mão usada com as duas | +1 de dano, crítico com 19, velocidade -2 e -4 | **1 ponto: -3**, componente 2120; o -4 do 2º ponto fica |
| Duas armas | sem ponto -2/-4; 1 ponto 0/-2; só há 1 ponto | igual (univo-core, P276) | **2º ponto = ambidestria do livro** (custa uma perícia de arma, CFH, "Ambidexterity"): 0 e 0. O limite cai de 3 para 2, componente 2120. O texto da perícia ainda dizia -4/-8 e foi corrigido |

## Correções a esta página (28/12, 20h)
- "4 alabardas" estava errado: medi só as sem encanto. São 34 que só perfuravam, quase todas as mágicas. O jogo original erra nelas; a alabarda comum está certa.
- Arremesso com o tipo do livro muda também a defesa: a CA contra projétil (escudo, elmo, estilo de escudo) deixa de valer contra machado, martelo, adaga, dardo e azagaia, e passa a valer a do corte, esmagamento ou perfuração. É o que o livro manda; vale para os inimigos também.
- Arremesso com o tipo do livro provado em partida (28/12, 20h13): adaga, machado, martelo, azagaia e dardo tiram 0 de quem resiste só ao tipo do livro e ferem quem resiste só a projétil.
- Malho: a Força 13, os preços e o saber vêm da alabarda do jogo; são escolha nossa, não número do livro. O texto do livro (três a quatro pés, cabeça quadrada) está na página de descrições do C&T.

## Dado de base do Icewind Dale 2 (28/12, 21h)
- Medido por dois caminhos independentes, com o mesmo resultado: `armas_do_livro.py` (todas as 9.005 fichas de item) e `docs/ARMAS-DO-IWD2-BASE.md` (355 armas do Icewind Dale 2). São 26 armas e as 21 cópias à venda no sul, mais as 2 do Mangual da Caveira (Icewind Dale 1).
- Encanto usado na conta: o menor entre o do arquivo e o bônus no acerto. As armas de Golpe Certo têm 5 no arquivo só para ferir quem pede arma +5, e o texto delas diz isso.
- Encanto errado no arquivo, corrigido: Maça +5 (era 4) e Espada Longa da Velocidade +1 (era 0: não feria quem pede arma mágica). Cimitarra +4: 1d6 virou 1d8.
- Machado de arremesso do Icewind Dale 2: 1d6, o do livro. Fica. O 1d6+1 é o do Baldur's Gate, e também fica (nenhuma arma original perde força).
- Mangual Drow da Sendai: o texto do jogo original diz 1d6+4 e o golpe é 1d6+6. É erro de texto e está com os outros, em `docs/ITENS-TEXTO.md`.

## Estilos: a conta (28/12, 21h10; `ferramentas/estilos_conta.py`, SEM partida)
Mesma ficha (guerreiro, Força 18, mesma armadura), 2 pontos no estilo, 30% de inimigos grandes: dano dado / dano levado por rodada.

| Estilo | Nível 1 | Nível 10 | Nível 20 |
|---|---|---|---|
| Arma única (longa) | 6,8 / 2,5 | 27,5 / 5,7 | 39,6 / 7,7 |
| Escudo (longa) | 6,1 / 2,5 | 26,2 / 4,6 | 37,8 / 4,1 |
| Duas mãos (montante) | 9,0 / 3,0 | 33,6 / 7,0 | 47,3 / 9,9 |
| Duas mãos (lança, alabarda) | 8,3 / 3,0 | 31,7 / 7,0 | 44,9 / 9,9 |
| Duas armas (longa e curta) | 9,7 / 3,0 | 38,0 / 7,0 | 51,5 / 9,9 |

- **Duas mãos é dominado por duas armas** nos três níveis: leva o mesmo e bate menos. A montante só empata ou ganha quando todo inimigo é grande; a lança e a alabarda, nem assim.
- Escudo e arma única: no nível 1, sem escudo mágico, a arma única ganha; do nível 10 em diante o encanto do escudo abre a distância.
- O 2º ponto de duas mãos quase não vale (só velocidade).
- Suposições da conta: as mesmas 5 estrelas nas duas armas, escudo do melhor encanto comum da época (1, 3 e 5), CA sem escudo 4, 0 e -4, inimigo na mediana do BG1, BG2 e Trono; dano, golpes e parte de projétil do inimigo são estimativa minha, não medida.

### O que os livros dão (Combat & Tactics, capítulos 4, 6 e 7), ainda sem decisão
- Arma única, +1 e +2 na CA, limite: https://regalgoblins.com/2erules/CT/DD02647.htm (já está no jogo).
- Duas mãos, velocidade -3 com 1 ponto e +1 de dano só em arma de uma mão usada com as duas: https://regalgoblins.com/2erules/CT/DD02648.htm
- **Duas armas:** com 1 ponto, a segunda arma tem de ser um tamanho MENOR (faca e adaga sempre podem); só o 2º ponto libera duas do mesmo tamanho; ambidestro não sofre penalidade: https://regalgoblins.com/2erules/CT/DD02649.htm . O jogo deixa duas longas sem ponto nenhum.
- **Escudo:** com 1 ponto, uma pancada de escudo por rodada sem perder a CA; nada contra projétil: https://regalgoblins.com/2erules/CT/DD02646.htm
- **Crítico pelo tamanho da arma:** quanto maior a arma perto do alvo, pior o crítico; duas categorias acima chega a dano triplo: https://regalgoblins.com/2erules/CT/DD02712.htm
- **Derrubada:** a lista geral de armas tem uma coluna Knockdown: https://regalgoblins.com/2erules/CT/DD02741.htm . A regra dela deve estar no capítulo 2 (página antes da DD02540), ainda não lida.

## Duas mãos: uma vez e meia a Força (componente 2580, 30/12/2026; conta, SEM partida)
O 2120 não bastou: com 2 pontos, montante, alabarda e lança davam menos dano que duas armas nos níveis 10 e 20 (e alabarda e lança também no 1), levando o mesmo dano.
- **Regra:** D&D 3.5, SRD, "Wielding a Weapon Two-Handed": "you add 1½ times your Strength bonus" (https://www.d20srd.org/srd/combat/combatStatistics.htm, lida em 30/12/2026).
- **Conversão:** a metade a mais, arredondada para baixo, da coluna de dano das tabelas do jogo (`strmod`, `strmodex`): +1 com Força 18, +2 com 18/76, +3 com 18/00 e 19, +4 com 20, +5 com 22, +6 com 24, +7 com 25. O conferidor cobra ponto a ponto.
- **O que NÃO entrou:** a outra metade da mesma regra (a segunda arma soma meia Força). O motor não tem efeito de dano só da mão esquerda, e a conta já empata sem ela.
- **Fora:** garra de quem muda de forma, arma criada por feitiço e arma de bicho. Vale também para o inimigo que usa arma comum de duas mãos.

Dano por rodada com 2 pontos no estilo (Força 18, 19 e 22; o dano levado é igual entre os três):

| Nível | Montante antes | depois | Alabarda e lança antes | depois | Duas armas |
|---|---|---|---|---|---|
| 1 | 9,0 | 9,8 | 8,3 | 9,1 | 9,7 |
| 10 | 44,1 | 50,4 | 42,2 | 48,5 | 53,0 |
| 20 | 68,2 | 81,4 | 65,9 | 79,0 | 79,5 |

A conta agora trata como empate a diferença de até 10% (`EMPATE`), escolha nossa. Sem essa folga, duas mãos ainda apareceria 5% a 8% atrás no nível 10.

**Fica um caso, no nível 1:** com 2 pontos, a arma única empata com o escudo comum no dano levado e bate mais forte. Não se mexe: é só até o primeiro escudo melhor (com CA 2 o escudo volta a levar menos), e nos níveis 10 e 20 o escudo leva bem menos dano. O pedido é que o escudo não seja obrigatório, e fortalecê-lo iria contra isso.

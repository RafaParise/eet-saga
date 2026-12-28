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
| Maça | 1d6+1 / 1d6, vel 7 | igual | fica; o problema são os itens |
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

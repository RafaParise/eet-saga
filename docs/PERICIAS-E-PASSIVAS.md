# Perícias e passivas reformadas (P327 a P330, fala 022eb3c1)

Os três casos citados são o modelo. A coluna "motor" foi lida no executável 2.7 (símbolos; endereços abaixo), em 29/12/2026. Nada disto está no jogo até dizer "instalado".

## O que o motor faz hoje
| Perícia | Conta do motor | Onde | O que está errado diante do livro |
|---|---|---|---|
| Esconder-se nas Sombras e Mover-se em Silêncio | `(Silêncio + Esconder-se) / 2 × (100 − claridade) / 100` contra 1d100, ao esconder e de novo a cada 3 rodadas (`HIDE_FREQUENCY` = 3, em 0xacfc5c; cada rodada são 100 passos do jogo) | `Hide` 0x444d10, `CheckModal` 0x42d630 | São a mesma perícia com dois nomes |
| Achar Armadilhas | sem dado: acha se perícia ≥ dificuldade (100 = ninguém acha), à vista, no modo de busca | `CheckModal`, campos 0x5bc, 0x644, 0x960 | Igual para todas as classes; o xamã tem o botão e 0 de perícia: não acha nada |
| Bater Carteiras | falha se (perícia − perícia da vítima) ≤ 1d100; vítima com 255 é imune; cada lugar do corpo pede a perícia do `slotstl.2da`; arma na mão e item preso nunca saem; recusa inimigo hostil | `PickPockets` 0x445340 | Não existe em combate |

Quem tem cada uma, lido em `thiefscl.2da` da instalada:
- **Esconder-se e Silêncio:** ladrões e multiclasses, patrulheiros e clérigo-patrulheiro, monges.
- **Achar Armadilhas:** ladrões e multiclasses, monges. O **xamã** só tem Detectar Ilusões, pelo mesmo botão.
- **Bater Carteiras:** ladrões e multiclasses, bardos.

## O que os livros dizem
- **Mover-se em Silêncio**, Player's Handbook, "Skill Explanations" (https://regalgoblins.com/2erules/PHB/DD01505.htm): aumenta a chance de surpreender, de não ser descoberto e de chegar às costas do inimigo.
- **Esconder-se nas Sombras**, mesma página: só vale parado, sem ninguém olhando, e não funciona no escuro total.
- **Surpresa**, Player's Handbook, "Effects of Surprise" (https://regalgoblins.com/2erules/PHB/DD01758.htm): o surpreendido perde uma rodada e o bônus de armadura da Destreza.
- **Bater Carteiras**, mesma página do Player's Handbook: a vítima nota se o dado for igual ou maior que 100 − 3 × o nível dela; pode-se tentar quantas vezes quiser.
- **Roubar em combate**, Pathfinder, Advanced Player's Guide, p. 322 (https://aonprd.com/Rules.aspx?ID=444): tira um item do inimigo corpo a corpo, menos o que está na mão ou bem vestido; pede mão livre e abre a guarda para um ataque.
- **Armadilha mágica**, Player's Handbook, mesma página: o ladrão a remove com metade da chance.

## O que passa a fazer (proposta em construção)
| Caso | Regra nova |
|---|---|
| Esconder-se (P328) | sozinho decide o ato de se esconder e a conferência (a cada 3 rodadas) de quem ficou parado desde a anterior; a claridade continua contando |
| Silêncio (P328) | sozinho decide a conferência de quem andou escondido, sem contar a claridade; e o primeiro golpe de quem está escondido, se passar no Silêncio (1d100), surpreende: a vítima que não estava lutando perde a rodada e o bônus de Destreza na armadura. Quem vê o invisível não se surpreende. Usar a própria perícia como chance é conta nossa: o livro só diz que ela aumenta a chance de surpreender |
| Armadilhas (P329) | **ladrão** acha todas; **monge** só as mecânicas; **xamã** só as mágicas, avisado pelos espíritos, e a chance vem do nível |
| Punga em combate (P330) | uma tentativa por rodada, no primeiro golpe corpo a corpo que acerta; sem mão livre, −20; falha notada (dado ≥ 100 − 3 × nível da vítima) dá à vítima um golpe de graça |

# Perícias e passivas reformadas (P327 a P330, fala 022eb3c1)

Os três casos citados são o modelo. A coluna "motor" foi lida no executável 2.7 (símbolos; endereços abaixo), em 29/12/2026. Nada disto está no jogo até dizer "instalado".

## O que o motor faz hoje
| Perícia | Conta do motor | Onde | O que está errado diante do livro |
|---|---|---|---|
| Esconder-se nas Sombras e Mover-se em Silêncio | `(Silêncio + Esconder-se) / 2 × (100 − claridade) / 100` contra 1d100, ao esconder e de novo a cada 3 rodadas (`HIDE_FREQUENCY` = 3, em 0xacfc5c; cada rodada são 100 passos do jogo) | `Hide` 0x444d10, `CheckModal` 0x42d630 | São a mesma perícia com dois nomes |
| Achar Armadilhas | sem dado: acha se perícia ≥ dificuldade (100 = ninguém acha), à vista, no modo de busca | `CheckModal`, campos 0x5bc, 0x644, 0x960 | Igual para todas as classes; o xamã tem o botão e 0 de perícia: não acha nada |
| Bater Carteiras | falha se (perícia − perícia da vítima) ≤ 1d100; vítima com 255 é imune; cada lugar do corpo pede a perícia do `sltsteal.2da`; arma na mão e item preso nunca saem; recusa inimigo hostil | `PickPockets` 0x445340 | Não existe em combate |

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
- **Procurar armadilhas (Search)**, regras abertas da 3ª edição (https://www.dandwiki.com/wiki/SRD:Search_Skill): só o ladrão acha armadilha de dificuldade acima de 20, e toda mágica é 25 + o nível do feitiço. Daí o monge só com as mecânicas. A perícia dele continua valendo para toda dificuldade das mecânicas: não aplicamos o corte de 20.
- **Espíritos do xamã**, Spells & Magic, "Shaman" (https://regalgoblins.com/2erules/SM/DD03427.htm): os espíritos da natureza sabem do que aconteceu no lugar deles e contam ao xamã. O livro não cita armadilha: ligar isso à armadilha mágica é leitura nossa.

## O que passa a fazer (proposta em construção)
| Caso | Regra nova |
|---|---|
| Esconder-se (P328) | sozinho decide o ato de se esconder e a conferência (a cada 3 rodadas) de quem ficou parado desde a anterior; a claridade continua contando |
| Silêncio (P328) | sozinho decide a conferência de quem andou escondido, sem contar a claridade; e o primeiro golpe de quem está escondido, se passar no Silêncio (1d100), surpreende: a vítima que não estava lutando perde a rodada e o bônus de Destreza na armadura. Quem vê o invisível não se surpreende. Usar a própria perícia como chance é conta nossa: o livro só diz que ela aumenta a chance de surpreender |
| Armadilhas (P329) | **ladrão** acha todas; **monge** só as mecânicas; **xamã** só as mágicas, avisado pelos espíritos do lugar, com a perícia Detectar Ilusões que ele já tem no jogo original (20% + 4% por nível, no mesmo botão). Nenhum número novo. Mágica ou mecânica: `override/uvarmad.txt`; sem ficha, o monge acha como antes e o xamã não acha. O xamã desfaz a mágica com Dissipar Magia (P275) |
| Punga em combate (P330), escrita em 29/12, falta a partida | quem é da equipe e tem Bater Carteiras tenta sozinho, uma vez por rodada, no golpe corpo a corpo que acerta; **pede uma mão livre** (o livro diz "deve", então não há redutor). Chance: 1d100 contra a perícia menos a da vítima; 255 é imune. Cada lugar pede a perícia da `sltsteal.2da`. Não saem: o que está nas mãos, armadura, elmo, botas, anéis, item preso e item de história (`uvhistor.txt`, 928 itens tirados do jogo por `itens_historia.py`). Nem ouro: o motor o criaria do nada a cada rodada. Falha notada (dado ≥ 100 − 3 × nível da vítima) dá à vítima um ataque a mais por uma rodada. No livro, o furto que dá certo também pode ser notado; aqui só a falha tem consequência, escolha nossa. Mochila cheia: um aviso e para até abrir lugar |

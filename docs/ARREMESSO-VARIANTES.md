# Arremesso e munição: o que falta e a proposta (P299 e P300, 27/12/2026)

**Estado: proposta, ESPERA O SIM DO RAFAEL.** Entra na leva seguinte. Medido por `ferramentas/arremesso_variantes.py JOGO` (4 s; `--itens`, `--inimigos`, `--conferir`).

## O que existe hoje
- Sem fim em todos os jogos: adaga, machado, martelo, lança e dardo comuns; bala, flecha e virote comuns.
- **Acaba:** o +1 e o +2 de adaga, machado, martelo e lança, salvo exceção do original.
- **Não se vende em jogo nenhum:** machado, martelo ou lança de fogo, gelo ou ácido. A lança não tem NENHUM elemento nem passa de +2.
- **Depois do +2 só há únicos:** Arremessador Anão, Dente de Fogo, K'logarath; e a linha do Icewind Dale 2 (martelo +3 e +4, adaga +5), só lá.
- **Arco, besta e funda comuns** acabam na loja em quase todo jogo (17 faltas no `--conferir`, contando os três).

## De que encantamento o jogador precisa (inimigos hostis postos em área)
| Jogo | Arma comum fere | Pede +1 | Pede +2 | Pede +3 | Pede +4 |
|---|---|---|---|---|---|
| BG1 | 104 | 15 | 0 | 0 | 0 |
| Dragonspear | 157 | 30 | 4 | 0 | 0 |
| Black Pits 2 | 72 | 8 | 7 | 0 | 0 |
| BG2 | 236 | 41 | 38 | 11 | 3 (Demi-Lich, Kangaxx, Olho que Não Vê) |
| Trono de Bhaal | 80 | 10 | 10 | 5 | 0 |
| Icewind Dale 1 | 148 | 18 | 14 | 2 | 0 |
| Icewind Dale 2 | 187 | 23 | 12 | 6 | 0 |

São nomes diferentes de criatura, não quantidade. Fora da conta: quem só aparece por roteiro de luta (todo o Black Pits 1) e a proteção que o inimigo lança
na hora (a magia Proteção Contra Armas Mágicas barra qualquer encantamento, e assim deve continuar).
**Consequência: ninguém exige +5. A linha para no +4.**

## Proposta: os cinco tipos (adaga, machado, martelo, lança, dardo) com a MESMA linha
| Onde | À venda sem fim | Elementos |
|---|---|---|
| BG1, Black Pits 1 | comum, +1 | +1 de fogo, de gelo, de ácido |
| Dragonspear, Black Pits 2, Icewind Dale 1 | comum, +1, +2 | +1 e +2 de fogo, de gelo, de ácido, de eletricidade |
| BG2, Icewind Dale 2 | comum a +3 | +2 dos quatro elementos |
| Trono de Bhaal | comum a +4 | +3 dos quatro elementos |

- BG2: o +4 (para as três criaturas acima) fica em estoque que acaba, no Ribald e na loja mágica do Trono.
- Icewind Dale 1: o +3, que duas criaturas pedem, fica em estoque que acaba.
- Bala, flecha e virote seguem a mesma escada; já têm quase tudo, falta o estoque sem fim.
- Arco, besta e funda comuns: sem fim em toda loja que já vende arma.
- O arremessado some ao atingir, como hoje. O que volta à mão continua só nos únicos.

## Quanto dói, e de onde vem
| Regra | Fonte |
|---|---|
| +N soma N no acerto e no dano | os próprios itens: martelo +2 (1d4+3, acerto +2), azagaia +2 (1d6+2, acerto +2) |
| Elemento = 1d6 a mais por acerto | Dardos de Fogo, Gelo e Ácido +1 e Bala de Fogo +1 (BG1); Martelo de Arremesso do Trovão +2 (Icewind Dale 2) |
| Resistir à magia anula o 1d6 | é assim nos dardos e na bala do BG1; o Martelo do Trovão não deixa resistir. Proposta: seguir o BG1 |
| Genérico vai até +5 | Dardo +5 e Adaga +5 do Icewind Dale 2; aqui paramos no +4 pela conta de cima |

Lido nos arquivos dos jogos em 27/12. A página do livro de AD&D para arma arremessada com elemento NÃO foi conferida: a fonte aqui são os jogos.

## Para não ficar forte demais
- O elemental custa mais e fica um degrau abaixo do melhor encantamento daquele jogo.
- Preço: a calcular pela escada das flechas do próprio jogo, antes de montar.

## Como se prova
1. `--conferir` em 0, ampliado para a escada aprovada (hoje só cobra o comum: 17 faltas).
2. Programa cruza o que se vende em cada jogo com o que os inimigos exigem: 0 inimigo que algum tipo não fira.
3. Compra em partida em cada jogo, e cada tipo contra um inimigo imune à arma comum, com foto.
4. Desenho na mão e no ar na cor do elemento: a ferramenta do arremesso na cor (P298) já pinta pelo item.

## Para quem monta (combinado com o parise-linux, 27/12)
- O item novo nasce com o efeito 7 nos lugares 21 (lâmina ou cabeça) e 20 (cabo), e com um tiro que tenha nome no PROJECTL.IDS. Nunca 29 nem 34: não aparecem no ar.
- O `arremesso_na_cor.py` lê essas cores e cria o tiro igual, sem código novo. Martelo fora dos Z0HAMT ele acrescenta quando a lista estiver aprovada.

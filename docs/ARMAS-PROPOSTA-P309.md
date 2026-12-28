# P309: armas mágicas para as perícias fracas (proposta, 28/12/2026)

**Regra do piso.** Em cada jogo, a nota da perícia é a média de dano das 5 melhores armas mágicas que se alcançam. O piso é 80% da mediana das perícias. Arcos, bestas e fundas ficam fora, porque o dano está na munição.
Programa: `python3 ferramentas/balanco_armas.py JOGO --piso` (saída 0 = ninguém abaixo).

## Hoje
| Jogo | Piso | Abaixo dele |
|---|---|---|
| BG1 | 5,8 | maça 3,5; katana 4,3; clava 5,1; curta 5,7 |
| Dragonspear | 6,3 | katana 5,8; curta 5,9; clava 6,0 |
| Icewind Dale 1 | 6,7 | curta 6,3 |
| Icewind Dale 2 | 7,0 | katana 4,5; maça 6,9; curta 6,9 |
| BG2 | 8,8 | dardo 7,3; maça 7,7; adaga 8,3; katana 8,5; curta 8,6 |
| Trono de Bhaal | 9,2 | dardo 8,1; katana 8,7; adaga 8,8 |

## O que entra
Tudo já existe nos arquivos da saga (Baldur's Gate e Icewind Dale): nada inventado, nenhum item original muda. Lugar: lojas que já vendem arma, um de cada, pela mesma regra do arremesso (componente 2000).

| Jogo | Maça | Clava | Bastarda | Curta e katana |
|---|---|---|---|---|
| BG1 | Maça +2; Contusão +2; Mata-Goblins +1; Promessa de Selûne +1 | Atordoamento +1; Mata-Trolls +1; Chama Fria +2; Ácido +2 | do Gelo +1; Flamejante +1; do Matador de Mortos-vivos +1; +2 comum | Espada Curta +3; Glória Obscurecida +2 |
| Dragonspear | Maça +3; Contusão +2 | Clava +3; Chama Fria +2; Ácido +2 | Conflagração +2; Defensora +3 | Curta Estática +3; Curta das Sombras +3; Katana +3 |
| Icewind Dale 1 | | | | Curta Estática +3 |
| Icewind Dale 2 | Maça +5 | | | Curta Estática +3; Glória Obscurecida +2; Dever Solene +3; Fúria Celestial |

Simulado: Dragonspear e os dois Icewind Dale ficam sem ninguém abaixo. No BG1 (piso novo 6,0) sobram katana 5,8, maça 5,9 e curta 5,9, a 0,1 ou 0,2 do piso; o dano por rodada da Contusão não entra na conta.

## Ressalvas
- **Item de nome próprio** (Promessa de Selûne, Glória Obscurecida, Dever Solene, Fúria Celestial, Conflagração, Defensora) já aparece em outro jogo da saga: em vez de copiar, mudar o lugar dele. A Fúria Celestial é do BG2 e deve sair da lista se isso a tirar de lá.
- **BG2 e Trono de Bhaal: sem proposta ainda.** Dardo e adaga perdem pelo dado pequeno, mas atacam mais vezes, e a nota não conta ataques por rodada. A maça é o caso de verdade; a de Rompimento destrói mortos-vivos, o que a nota também não conta. Falta procurar maça oficial de D&D para o BG2, com fonte.
- O malho (componente 2080) entra na perícia do martelo e não ajuda a maça.
- "Alcança" = citado por área, criatura, conversa, roteiro ou loja, sem partida.

**Decisão do Rafael:** a lista serve? Se sim, vira componente.

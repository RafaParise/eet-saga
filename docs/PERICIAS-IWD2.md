# Perícias do Icewind Dale 2 na saga (P90)

Gerado por `ferramentas/gerar_pericias.py documento`. Custo, pontos e classes: tabelas `SKILLS`, `SKILCOST` e `SKILLPTS` do Icewind Dale 2 comprado.
Onde se escolhe: na ficha, botão **Talentos e perícias**, segunda aba.

## As contas
- Pontos por nível: ladrão 4, bárbaro 2, bardo 2, druida e xamã 2, monge 2, patrulheiro 2, clérigo 1, guerreiro 1, paladino 1, feiticeiro 1, mago 1; mais o ajuste de Inteligência (a cada 2 acima ou abaixo de 10), no mínimo 1. O primeiro nível vale por quatro. Humano: 2 no primeiro e 1 em cada um dos outros.
- Custo: 1 ponto na perícia da classe, 2 na de fora. Teto: nível + 3; na de fora, a metade.
- Mais de uma classe: vale a que dá mais pontos, e a perícia é da classe se uma delas a tiver. O nível é o maior, até 30.
- Efeito: 1 ponto = 5%, a conversão da casa.

## As 14 que entram
| Perícia | O que faz | Da classe (custo 1) | Quem pode |
|---|---|---|---|
| Abrir Trancas | +5% em Abrir Trancas por ponto. | ladrão | ladrão |
| Alquimia | +5 de Conhecimento por ponto. Abre respostas nas conversas do Icewind Dale 2. | bardo, feiticeiro, mago | todas |
| Bater Carteiras | +5% em Bater Carteiras por ponto. | bardo, ladrão | bardo, ladrão |
| Blefar | Abre respostas nas conversas do Icewind Dale 2. | bardo, ladrão, feiticeiro | todas |
| Conhecimento Arcano | +5 de Conhecimento por ponto. Abre respostas nas conversas do Icewind Dale 2. | bardo, clérigo, monge, feiticeiro, mago | todas |
| Desarmar Dispositivos | +5% em Achar Armadilhas por ponto, que também as desarma. | ladrão | ladrão, monge |
| Diplomacia | Abre respostas nas conversas do Icewind Dale 2. | bardo, clérigo, druida e xamã, monge, paladino, ladrão, feiticeiro | todas |
| Empatia com Animais | Encantar Animal uma vez por dia; mais um uso a cada cinco pontos. | druida e xamã, patrulheiro | druida e xamã, patrulheiro |
| Esconder-se | +5% em Esconder-se nas Sombras por ponto. | bardo, monge, patrulheiro, ladrão | ladrão, patrulheiro, monge |
| Identificar Magia | +5 de Conhecimento por ponto. | bardo, clérigo, druida e xamã, feiticeiro, mago | todas |
| Intimidar | Abre respostas nas conversas do Icewind Dale 2. | bárbaro, guerreiro, ladrão | todas |
| Mover-se em Silêncio | +5% em Mover-se em Silêncio por ponto. | bardo, monge, patrulheiro, ladrão | ladrão, patrulheiro, monge |
| Procurar | +5% em Achar Armadilhas por ponto. | patrulheiro, ladrão | ladrão, monge |
| Sobrevivência | Abre respostas nas conversas do Icewind Dale 2. | bárbaro, druida e xamã, patrulheiro | todas |

"Quem pode" é menor que no Icewind Dale 2 onde a saga não dá o botão à classe: o ponto não serviria para nada.
As respostas de conversa são as que a conversão tinha trocado por atributo ou classe (`ferramentas/conversas_pericia.py`): a perícia vale como alternativa, e quem passava continua passando.

## As 2 que ficam fora
- Concentração: a saga não tem o teste de concentração do Icewind Dale 2; toda magia atingida se perde, por regra do motor.
- Usar Instrumento Mágico: o motor só sabe liberar TODO item (efeito 302), arma e armadura inclusive.

# Decisões que mudam o alinhamento, com cor nas respostas (P182 e P183, 25/12/2026)

## O que o motor permite [lido na versão final]
- Ação 159 `ChangeAlignment(Object, Align)`: existe e já é usada pelo `bddebug`. Falta ver em jogo se ela vale para o personagem criado e o que faz com kit, itens e magias.
- A lista de respostas é desenhada pelo menu (`worldPlayerDialogChoices[i].text`), que é Lua: dá para colorir sem tocar no texto do jogo. O Lua recebe só o texto e o marcador, não o número da resposta: a tabela teria de ser por texto, e texto igual em lugares diferentes precisa de cuidado.

## O tamanho [contado]
- 4.740 diálogos, 95.820 respostas, 60.047 textos diferentes.
- Só 67 respostas mexem na reputação e 9 no alinhamento, e parte dessas é do `bddebug`, a ferramenta de teste. Todo o resto teria de ser classificado pelo que a resposta DIZ e pelo que ela FAZ (roubo, ameaça, ajuda sem paga, morte).

## Desenho proposto
1. Contador por eixo (bem e mal), com peso pequeno por escolha e faixa larga: uma grosseria não derruba um paladino. A ordem e o caos ficam de fora na primeira vez.
2. Só leva cor quem tem peso, ou a tela vira árvore de Natal: "adeus" não é azul. Azul = escolha moral neutra de verdade.
3. Classificação por lote, com a consequência no roteiro como primeira prova e a leitura do texto como segunda; amostra conferida à mão e taxa de erro escrita.
4. Nada do enredo muda: só se acrescenta (contador, cor e a mudança).

## Prova barata antes de tudo
Numa cópia, só um diálogo: três respostas coloridas, contador, `ChangeAlignment` no personagem criado, foto da ficha antes e depois, com um paladino e um item preso ao alinhamento.

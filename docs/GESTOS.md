# O que o personagem faz e carrega, visto no corpo (P125, P185, P186, P356; base de P348 a P357)

Lido no executável em 29/12/2026 (`ghidra-decompila PROJETO NOME SAIDA ENDERECO...`, com os endereços do `nm`; o executável traz os nomes das funções).

## O que o motor faz
- Personagem = quatro figuras, desenhadas nesta ordem: corpo, elmo, escudo, arma. De lado, a arma pode sair antes do corpo; de costas, arma, corpo, escudo, elmo.
- A arma fica na mão em paz e em luta. **Ao conjurar, o motor já esconde arma e escudo** (0x240c = 0): as mãos livres do P356 já existem.
- A pose de guarda (movimento 7) também aparece em paz: não serve de sinal de luta.
- **Usar item só toca movimento se a `ITEMANIM.2DA` mandar** (corrigido em 29/12, 21h: antes estava "nenhum"). Ao terminar o uso, o motor procura o item na coluna `SEQUENCE` e toca aquele movimento (`CMessageSetSequence`; 2 = lançar, 3 = conjurar, 6 = virar a cabeça). O valor é o CARACTERE de código N, não o número escrito (componente 1910, `consertos_sem_versao_4.tph`). Hoje só a Semente de Fogo tem linha. É um segundo caminho para o P185 e o P186, sem biblioteca, mas não está medido se o movimento atrasa a ação seguinte. Em `UseItem` (0x441490) e `UseItemPoint` (0x442d40), a poção (tipo 9) sai na hora; o resto espera 20 tiques parado. Animação só de tela não muda tempo nenhum.
- Todo corpo novo traz 8 movimentos de conjurar em 9 direções. Servem: **ler** = grupo 0, quadros 30 a 48 (mãos juntas no peito); **varinha** = grupo 1, quadros 0, 2, 9 (braço estendido); **beber** = grupo 1, quadro 0 (mão no queixo).

## O que foi feito (P125)
- `ferramentas/guardadas.py`: um arquivo pequeno por arma e por altura de corpo (`WQLS1GD`), feito do desenho dela na mão. Duas mãos, arco e besta nas costas; o resto na cintura; segunda arma do outro lado. Arma de ponta pesada fica com ela para cima. Os originais não mudam.
- `ferramentas/gestos/gestos.c`: biblioteca que só mexe no desenho (`Render` 0x401650 e `CalculateFxRect` 0x3e2d30). Em luta = golpe, tiro, dano ou ordem de atacar há menos de 45 tiques. Liga sozinha com `override/uvguard.txt`.
- `ferramentas/gestos.py conferir JOGO` (100% das armas dos corpos novos), `ferramentas/provar_gestos.py` (partida), `ferramentas/test_guardadas.py`.

## Corpos antigos do Baldur's Gate 1 (`WPL`, `WPM`, `WPS`)
- Classe `CGameAnimationTypeCharacterOld`: `Render` 0x401de0, `CalculateFxRect` 0x3e30d0, `ChangeDirection` 0x3bcd30, `SetSequence` 0x3de820. Lugares na memória: `V`, no `gestos.c`.
- 16 direções (as novas têm 9 e o resto é espelho): o lado direito tem desenho próprio, nos arquivos terminados em `E`. Direção ímpar só existe andando, no `W2`. Grupos do `G1`: 0 anda, 1 e 3 em guarda, 2 parado, 5 dano, 6 e 7 queda.
- De costas e do lado direito, o escudo fica atrás do corpo. O `GD` deles tem 32 ciclos.
- A conta de quadros sai do corpo, não da arma: o mangual e a funda antigos (`F2`, `FS`) têm outra. 1688 de 1692 arquivos de corpo batem com o elmo; os outros 4 são do Elminster.

## Distância das costas
Medida em cada conjunto (`Fonte.dorso`, a mediana dos corpos que o usam): vai de 0,05 da altura da cabeça (mulher humana) a 0,39 (anão antigo). O número único servia ao anão novo, e na elfa e no humano a espada flutuava longe das costas (visto em partida em 29/12).

## Escudo ao conjurar (P356, 29/12, visto em partida)
Em paz o escudo fica no braço; só enquanto se conjura ele vai para as costas (`WQLD1GD`, feito com a pessoa em pé: nos arquivos de golpe ele sai torto, ou o arquivo traz uma pessoa inteira, `WQLD1A1`). Quem distingue é o nome: a segunda arma termina em `O`.
Visto em partida no humano (0x6100) e no anão antigo (0x5602), em `~/Jogos/_fotos-provas/p125/feitico`: longa com escudo e cajado em quatro direções, e com o cajado golpeado, gravado e carregado, e morto no meio do feitiço; longa com adaga só no humano. `provar_gestos.py --feitico` (`--sem-biblioteca` faz a mesma partida como o motor original).
**Corpo antigo com duas armas não mostra nenhuma das duas, também sem a biblioteca:** é do motor original (`feitico-sem/`); a causa não foi investigada.

## Falta no P125
Muitos personagens na tela; o componente que instala; corpo antigo com duas armas (acima).

Visto em partida em 29/12 (corpo baixo, `WQS`; folhas em `~/Jogos/_fotos-provas/p125/` d a g): longa com escudo grande, longa com curta, machado com escudo pequeno, alabarda, cajado, arco, besta, adaga, lança. O escudo fica na mão em paz.
A lâmina do machado comum é branca e, no corpo baixo, parece um remendo da roupa: é ela. A ordem das quatro figuras é montada de uma vez em `poe()` (de trás para a frente): antes, a segunda arma saía sempre depois do corpo e cruzava o peito de lado.

## Desenho do P185 e do P186 (lido no executável em 29/12, 21h20; NADA escrito ainda)
- **Quadros do CA, vistos em folha.** Corpo novo (grupo 0): varinha = 4 (um braço esticado, o outro baixo; o 2 é a subida), beber = 8 (mão na altura da boca), ler = 30 (mãos juntas no peito). Corpo antigo (grupo 0): varinha = 4, beber = 10, ler = 0. Vistos no humano, humana, elfo, anão e um corpo nosso, mais quatro antigos; os outros não.
- **Quando.** `UseItem(sprite, alvo)` 0x441490 e `UseItemPoint(sprite)` 0x442d40 rodam a cada tique; depois da volta, `sprite+0x4ad0` é o item (nome em +0x10) e `sprite+0x3ec` (short) os tiques de espera, até 20 (a poção sai na primeira volta). `CheckIfUsedUp(sprite, short, short)` 0x440670 é chamada na hora do uso, com o item ainda vivo: gancho da poção. Depois dela o item pode ter sido apagado: não ler `0x4ad0` após a volta que terminou (`ACTION_DONE` 0xabf84c, `ACTION_ERROR` 0xabf846, `ACTION_INTERRUPTABLE` 0xabf84a). `sprite+0x3c28` é o ponteiro da animação (o `a` do `gestos.c`).
- **Corpo.** No desenho, apontar `parte[CORPO]` para `a + ca` (ou `cae`) e `parte[ELMO]` para `parte ELMO + (ca - corpo)`, com ciclo e quadro do gesto; só se o grupo for de quem está parado (andar, golpe, dano e conjurar vencem). O resto do `poe()` serve com `ca = 1`: a arma vai ao corpo.
- **Objeto.** Uma segunda chamada do `Render` só com ele: `parte[CORPO]` = figura do objeto, `COM_ARMA` e `COM_ELMO` em 0, `PALETA_PROPRIA` em 0; antes do corpo se fica atrás (de costas), depois se fica na frente. Assim não disputa as quatro vagas. A figura usa a paleta dela, então as cores são as do ícone. O lugar da mão entra somando o mesmo desvio aos parâmetros 5 e 6 (posição e centro), sem mudar arquivo: a provar, sobretudo no lado espelhado.
- **Moldura.** `CalculateFxRect` devolve o tamanho e o centro: durante o gesto, somar uma folga (16 pontos de cada lado) para o objeto não sair cortado.
- **Lugar da mão.** Pelo ponto mais avançado do corpo, não pela pele: luva e pescoço enganam a conta da pele (visto). Uma tabela por corpo, gesto e direção.
- **Ícones na `_prova-classes`:** 371 de poção (tipo 9), 417 de pergaminho (11), 62 de varinha (35); 12 itens sem ícone.

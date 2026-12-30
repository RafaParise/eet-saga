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

## Varinha, poção e pergaminho na mão (P185 e P186)
- **Pose.** O corpo toma um arquivo que ele já tem: varinha = tiro de arco (`SA`, o braço vai para onde a pessoa olha), poção = besta (`SX`, cabeça para trás e mão no alto), pergaminho = conjurar (`CA`, mãos juntas no peito). Trocou-se o plano anterior (tudo no `CA`): lá a varinha apontava para o lado. O último quadro de cada pose está em dois lugares, `SOBE` no `gestos.c` e `FICA` no `usadas.py`; um teste cobra que sejam iguais.
- **Objeto.** Um `UVUSnnnn.bam` por ícone, 16 direções, na paleta do ícone e sem a sombra dele, desenhado numa segunda chamada do `Render` com moldura própria. Varinha com 19 pontos, poção 12, pergaminho 15, na tela sem ampliar.
- **Lugar da mão.** Um ponto em três dimensões por corpo e gesto, medido nas direções em que o braço se destaca (`usadas.mao`); as 16 direções saem dele. Erro nos 678 corpos: mediana de cerca de 1 ponto, pior caso 3,6 (medido antes dos últimos ajustes de quadro da poção).
- **Quando.** Ganchos em `UseItem` (0x441490), `UseItemPoint` (0x442d40) e `CheckIfUsedUp` (0x440670, na hora do gasto, com o item ainda vivo). `sprite+0x497c` = 0 quer dizer rodada ocupada: a pose espera com o motor. Depois do uso ela dura 24 tiques na poção (que sai na hora) e 10 nos outros. A subida é de um quadro por tique. Andar, golpear, levar dano ou conjurar tiram a pose na hora.
- **Arma.** Vai ao corpo durante o uso, como ao conjurar. Por isso a fila do `GD` ganhou, no fim, os quadros do `SA` e do `SX`: a cabeça anda até 9 pontos nessas poses.
- **Consertados em 29/12 e vistos em partida (`p185/e`, corpo novo 0x6100 e antigo 0x5600):** a mancha nos corpos antigos era a sombra da pessoa (figura em `0x43d0`, desenhada sempre), trocada pelo `UVVAZIO.BAM` quando se desenha o objeto; a varinha solta era o objeto no lugar final com o braço ainda subindo, e agora ele só aparece no último quadro da pose.
- **P357, "o pergaminho não gasta" era erro da PROVA, não do mod:** em `prova_rapida.py` os milissegundos de cada fase são a espera DEPOIS do comando. A prova mandava `ClearActions` 600 ms depois do uso (1250 ms no P185), antes dos 20 tiques (1333 ms) que o motor exige. Diário por tique: `UseItem` responde 1 e a contagem sobe até ser cortada. Consertado, com teste.
- **Objeto contra ícone, medido nos 549 ícones (cores em comum, histograma de 64 faixas):** mediana 0,89, 10% abaixo de 0,82, pior 0,58 (`BDPOTN01`, frasco comprido que vira borrão escuro: a redução pega um ponto só e cai no contorno).
- **Quem não tem pose:** `CSHD` e `MDGU1` (sem figura pintada), `UDRZ1`, `UELM1` e `DEMB1` (faltam os arquivos `SA` e `SX`) e os monstros de corpo próprio, que o motor desenha por outra classe. Usam o item como no original.
- **Sem objeto na mão, só a pose:** os itens sem ícone no jogo e as quatro "varinhas" cujo ícone é uma roupa inteira (`SEM_OBJETO`).
- Ferramentas: `usadas.py montar | conferir | folha`, `provar_gestos.py --usar` (e `--cega`, que anota os tempos sem mudar desenho), `test_usadas.py`. Partida pronta: `~/.cache/eet-audit/gestos-usar.sh DESTINO CORPOS [--cega]`.

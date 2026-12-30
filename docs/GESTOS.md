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
- **Objeto contra ícone (29/12, `usadas.py comparar JOGO`, 549 ícones):** diferença de cor média, de 0 a 255: antes mediana 7,6 e pior 38 (`BDPOTN01`); agora mediana 2,0 e pior 18,7 (`SPPR414A`); limite 22. A redução pegava em cada ponto a cor que mais aparecia, e num ícone é o contorno preto; agora pega a do ícone mais perto da média. O número antigo, "cores em comum", foi abandonado: premiava o contorno.
- **Tempo de uso igual ao original:** 20 tiques no pergaminho e na varinha e 0 na poção, nas oito direções, com a biblioteca (`p185/f` e `p185/g`) e sem mudar desenho (`p185/e-cega`).
- **Quem não tem pose:** `CSHD` e `MDGU1` (sem figura pintada), `UDRZ1`, `UELM1` e `DEMB1` (faltam os arquivos `SA` e `SX`) e os monstros de corpo próprio, que o motor desenha por outra classe. Usam o item como no original.
- **Sem objeto na mão, só a pose:** os itens sem ícone no jogo e as quatro "varinhas" cujo ícone é uma roupa inteira (`SEM_OBJETO`).
- Ferramentas: `usadas.py montar | conferir | folha`, `provar_gestos.py --usar` (e `--cega`, que anota os tempos sem mudar desenho), `test_usadas.py`. Partida pronta: `~/.cache/eet-audit/gestos-usar.sh DESTINO CORPOS [--cega]`.

## Pergaminho flutuando (P357)
- Fala do Rafael: "deve ficar flutuando em baixo do feitiço". Primeira versão: na mão, de perfil, tapado pelo brilho (`p357/c`). Agora: aberto para quem olha a tela, maior (20 pontos, ciclo 16 do desenho), embaixo do brilho e, com a pessoa de costas, ao lado dela.
- O brilho do motor fica à mesma altura do chão em corpo alto e baixo (33 pontos; de costas, 50): o lugar é fixo por direção (`EMBAIXO`), sem depender da mão. Medido em `p357/c` (humano) e `p357/d` (anão).
- Ele some quando a ação da pessoa muda, e não só quando a pose acaba: em `p357/d`, no anão, a magia da memória começou colada na anterior e herdou o pergaminho.

## Arremesso (P298 e P347), lido no executável em 29/12
- `CItem::Equip` passa ao `EquipWeapon` os seis números do ataque (+0x2C): cima, revés, estocada, flecha, virote, bala. **Os três primeiros em zero = o corpo faz pose de arco, besta ou funda e a arma não aparece na mão.** Assim vinham 25 armas jogadas do jogo (17 com desenho: 14 adagas e 3 machados), todas com a marca de bala.
- O arremesso pede o movimento 8, que é sempre o golpe de cima (`A1`, ou `A2` de duas mãos): **os pesos do ataque de longe não valem nada no motor** (diário de `p347/diag`: 0 golpes `A3` ou `A5` com peso 100 neles). Os golpes 12 e 13 já estão carregados.
- Solução: componente **2375** (`golpes_no_arremesso.tph`) põe no ataque de longe os pesos do de perto do mesmo item e tira a marca de bala; a `gestos.so` sorteia por eles e troca as figuras logo depois de o motor começar o movimento 8. Para o motor continua a ser o 8: tempo, som e hora de soltar não mudam. Corpo sem o desenho do golpe sorteado fica no de cima.
- A azagaia NÃO sumia da mão: o que sumia era a da prova, com pesos zerados de propósito. Nenhuma azagaia do jogo vem assim.
- Dardo não tem desenho na mão no jogo original (item sem letras de boneco): só o corpo muda de golpe.
- Conferir: `golpes_no_arremesso.py JOGO`. Ver: `provar_golpes.py --jogar [--corpo N]`.

## Gestos de conjurar (P348 a P350), escritos em 29/12
- **O que o motor faz:** `SetSequence` 3 (conjurar) sorteia entre os grupos 0, 2, 4 e 6 do `CA`, e 2 (lançar) entre 1, 3, 5 e 7, sem olhar a magia nem a classe. Quadros por grupo: 56, 10, 29, 20, 94, 8, 20, 7 nos 512 corpos novos (cinco têm 47 no primeiro) e 34, 6, 11, 8, 7, 8, 8, 8 nos 168 antigos (`CMNK1` e `MSKL1` param no ciclo 62).
- **O que foi feito:** um gesto = lista de quadros do mesmo `CA`, trocada só no desenho, pela família de quem conjura e pela escola da magia (`gestos.c`, tabela `GESTO`). Nenhum desenho novo; tempo, som e regra são os do motor, que continua a contar por baixo.
- **Quem é quem:** magia de mago = mago. Magia de sacerdote = druida se quem lança é druida, patrulheiro, guerreiro/druida ou xamã, ou se só druida pode tê-la; senão sacerdote. Poder inato de clérigo, paladino, druida, patrulheiro e xamã usa o gesto da família. Magia de mago sem escola e poder das outras classes ficam com o sorteio do motor.
- **Vocabulário:** mago gira, cruza e aponta; sacerdote ergue os braços ou abençoa, parado; druida trabalha agachado, com a mão no chão, e o corpo sobe. No corpo antigo há menos poses: mão à frente e alta (mago), curvado ou de mão alta e parada (sacerdote), inclinado (druida).
- **Originais:** os oito continuam. O mago alterna, por sorteio, o gesto novo da escola com um par dos originais, um par por escola; o grupo 2 (braços ao alto) ficou com a transmutação do sacerdote.
- **Fonte:** os livros só dizem que o componente somático é um gesto medido e preciso, sem descrever qual por escola. A escolha das poses é nossa, só desenho.
- **De onde se lê:** magia em curso em `sprite+0x4ac8` (`CSpell`: +0 recurso, +8 nome), `GetCasterType` 0x2b9f50, `GetNotUsableBy` 0x2b9df0, `GetSchool` 0x2ba1f0; classe em `sprite+0x3b`.
- **Conferir:** `gestos_de_conjurar.py conferir JOGO` pergunta ao próprio C e cobre 100% das magias e dos corpos. Ver: `gestos_de_conjurar.py folha`, e em partida `provar_gestos.py --conjurar`.

Notação: `G:A-B` quadros A a B do grupo G; `/N` cada um dura N tiques; `G:A*N` parado; `‖` repete daí em diante (no código é `|`).

| gesto | conjurar, corpo novo | lançar | conjurar, corpo antigo | lançar |
|---|---|---|---|---|
| mago abjuracao | 3:0-7 3:7*6 ‖ 3:7-2 3:2-7 3:7*6 | 3:4-7 3:7*4 | 2:10-7 ‖ 2:7-10/2 2:10-7/2 | 7:0-4 |
| mago conjuracao | 0:0-7 0:7*8 ‖ 0:7-10 0:10-7 0:7*6 | 0:4-7 0:7*5 | 0:0-10 ‖ 0:10-0/2 0:0-10/2 | 1:0-5 |
| mago adivinhacao | 1:0*6 ‖ 1:0*14 3:0-2 3:2*6 3:2-0 | 1:0-2 1:2*4 | 1:0-1 1:1*8 ‖ 1:1*8 1:1-0/2 1:0-1/2 | 1:1 4:0-2 |
| mago encantamento | 6:0-8/2 ‖ 6:8-0/2 6:0-8/2 | 7:0-2 7:2*3 7:2-0 | 0:0-16/2 ‖ 0:16-0/2 0:0-16/2 | 6:0-7 |
| mago ilusao | 4:6-21 1:0*10 ‖ 4:21-6 4:6-21 1:0*20 | 4:11-23 | 4:0-6 ‖ 4:6-0 4:0-6 | 7:0-7 |
| mago evocacao | 0:14-28 ‖ 3:4-10 3:10*3 3:10-4 0:14-28 | 3:7-13 3:13*3 | 6:0-7 ‖ 6:7-3 6:3-7 | 3:4-7 |
| mago necromancia | 1:0-5/2 1:5*8 ‖ 1:5-3/3 1:3-5/3 1:5*8 | 1:4-6 1:6*3 | 4:0-6 4:6*6 ‖ 4:6-4/2 4:4-6/2 4:6*4 | 5:2-5 |
| mago transmutacao | 0:0-28 ‖ 0:28-0 0:0-28 | 5:2-7 | 0:17-33 ‖ 0:33-17 0:17-33 | 5:0-7 |
| sacerdote | 6:0*10 ‖ 6:0*20 | 3:19-16 3:16*5 | 1:0-2 ‖ 1:2*20 1:1 1:2 | 1:2-0 4:0-2 4:2*3 |
| sacerdote abjuracao | 2:0-12 2:12*10 ‖ 2:12-16 2:16*10 2:16-12 2:12*10 | 2:16-19 2:19*5 | 2:0-4 ‖ 2:4*20 2:3-4 | 2:4*6 2:5-6 |
| sacerdote conjuracao | 4:23-11 4:11*8 ‖ 4:11-14 4:14-11 4:11*8 | 4:11-23 4:23*3 | 1:0-2 1:2*6 1:1-0 4:0-2 ‖ 4:2*16 4:1-2 | 4:2-6 |
| sacerdote adivinhacao | 3:19*8 ‖ 3:19*6 3:19-16 3:16*10 3:16-19 | 3:19-16 3:16*6 | 1:0-2 1:2*12 ‖ 1:2*24 | 1:2-0/2 |
| sacerdote encantamento | 2:0-9 2:9*6 ‖ 2:9-5 2:5*4 2:5-9 2:9*6 | 2:9-12 2:12*5 | 2:0-4/2 ‖ 2:4-2/2 2:2-4/2 2:4*6 | 2:4-10 |
| sacerdote ilusao | 2:0-12 2:12-9 ‖ 2:9-12 2:12-9 | 2:12-0 | 2:0-4 ‖ 2:4*4 2:3-2 2:2-4 | 4:2-0 |
| sacerdote evocacao | 2:0-14 2:14*12 ‖ 2:14*12 2:14-10 2:10-14 | 3:6-8 3:8*4 | 2:0-4 2:4*8 ‖ 2:4*8 2:5-4 | 1:1-3 1:3*3 |
| sacerdote necromancia | 3:19-16 3:16*12 ‖ 3:16*14 3:16-18 3:18-16 | 3:16*3 3:16-19 3:19*3 | 1:0-2 ‖ 1:2*8 1:1-0 1:0*3 1:1-2 | 1:2-3 1:3*2 1:4 |
| sacerdote transmutacao | 2:0-28 ‖ 2:0-28 | 2:12-28 | 2:0-4 2:4*8 ‖ 2:4-0/2 2:0-4/2 2:4*10 | 4:2-6 |
| druida | 3:19-13 3:13*8 ‖ 3:13*16 3:13-10 3:10-13 | 3:10-7 | 1:0-3 ‖ 1:3*16 1:2-3 | 1:3-5 2:10 |
| druida abjuracao | 3:19-10 3:10*10 ‖ 3:10*12 3:10-12 3:12-10 | 3:10-7 3:7*4 | 1:0-3 1:3*6 ‖ 1:3*20 | 1:3-5 4:0-2 |
| druida conjuracao | 3:19-12 3:12*6 ‖ 3:12-7 3:7*6 3:7-12 3:12*6 | 3:12-5 | 1:0-3 ‖ 1:3*6 1:4-5 1:0-3 | 7:4-7 |
| druida adivinhacao | 3:19-13 3:13*14 ‖ 3:13*20 | 3:13-19 | 5:2-3 ‖ 5:3*24 5:4-3 | 5:4-7 |
| druida encantamento | 2:0-5 2:5*6 ‖ 2:5-3 2:3-5 2:5*6 | 2:5-9 2:9*3 | 2:0*6 ‖ 2:0*6 2:0-2/2 2:2-0/2 | 2:0-4 |
| druida ilusao | 2:0-6 ‖ 2:6-2/2 2:2-6/2 | 2:6-0 | 2:0-1 ‖ 2:1-0/3 2:0-1/3 | 6:3-7 |
| druida evocacao | 3:19-10 3:10-8 ‖ 3:8-11 3:11-8 | 3:7-10 3:10*5 | 1:0-3 ‖ 1:3*4 1:4-5 1:4 | 1:2-3 1:3*5 |
| druida necromancia | 3:19-13 3:13*6 ‖ 3:13-17 3:17-13 3:13*6 | 3:13-15 3:15*4 | 7:1-4 ‖ 7:4*8 7:5-4 | 7:4-7 |
| druida transmutacao | 3:19-13 3:13*6 3:13-19 4:23-11 4:11*4 ‖ 4:11-23 3:19-13 3:13*6 3:13-19 4:23-11 4:11*4 | 4:11-4 | 1:0-3 1:3*6 1:4-5 2:10-4 ‖ 2:4-10 1:0-3 1:3*14 1:4-5 2:10-4 | 2:4-0 |
| original abjuracao | 6:0-19 ‖ 6:0-19 | 7:0-6 | 6:0-7 ‖ 6:0-7 | 7:0-7 |
| original conjuracao | 4:0-93 ‖ 4:12-93 | 1:0-9 | 2:0-10 ‖ 2:0-10 | 1:0-5 |
| original adivinhacao | 6:0-19 ‖ 6:0-19 | 1:0-9 | 6:0-7 ‖ 6:0-7 | 1:0-5 |
| original encantamento | 6:0-19 ‖ 6:0-19 | 5:0-7 | 4:0-6 ‖ 4:0-6 | 5:0-7 |
| original ilusao | 0:0-46 ‖ 0:0-46 | 7:0-6 | 0:0-33 ‖ 0:0-33 | 7:0-7 |
| original evocacao | 0:0-46 ‖ 0:0-46 | 3:0-19 | 0:0-33 ‖ 0:0-33 | 3:0-7 |
| original necromancia | 4:0-93 ‖ 4:12-93 | 5:0-7 | 2:0-10 ‖ 2:0-10 | 5:0-7 |
| original transmutacao | 4:0-93 ‖ 4:12-93 | 3:0-19 | 4:0-6 ‖ 4:0-6 | 3:0-7 |

## Rastro do elemento (P346), motor lido em 29/12; o do ar escrito, o do golpe não
- **Quantos:** 183 armas e munições têm ataque de longe com dano de elemento, em 98 pares de projétil e elemento (`_prova-classes`).
- **Por que não clonar projétil:** a imunidade e o reflexo (efeitos 83 e 197) são por NÚMERO de projétil. 44 pares dividem o projétil com arma comum ou magia; 35 deles são citados por alguma proteção. Um dardo de fogo com número novo atravessaria a Proteção contra Projéteis.
- **Caminho:** o motor já solta um rastro de faíscas. Em `CProjectileBAM::AIUpdate` (0x28c850), se `projétil+0x10c` não for 0, cada passo cria um `CSparkleCluster` com a cor de `projétil+0xc0` (short). A `gestos.so` liga os dois lendo o dano que o projétil leva: lista de efeitos com a cabeça em `+0x78` (nó: próximo em +0, dado em +0x10). Isso pega também o elemento que o arco dá à flecha.
- **Efeito (a conferir pelo diário):** parece a mesma conta do EFF V2: opcode +0x10, p1 +0x1c, p2 +0x20 (tipo de dano na metade alta), dados +0x38 e lados +0x3c, origem +0x90 (2 = item).
- **Cores** (pelos nomes dos projéteis do jogo, `SPARKL*`): azul 2, dourado 4, verde 5, roxo 6, vermelho 7, gelo 9, pedra 10, magenta 11, laranja 12. Proposta: fogo 12, frio 9, raio 2, ácido 5, magia 6.
- **Golpe corpo a corpo (508 ataques de perto têm elemento), desenho pensado, não escrito:** o rastro é a própria arma. Durante o golpe, a `gestos.so` desenha outra vez só a figura da arma, nos dois quadros anteriores, tingida da cor do elemento e translúcida; é o caminho exato da lâmina. O `Render` aceita as duas coisas: tinta no 8º parâmetro (`SetTintColor`) e transparência no 13º. O jeito de desenhar uma figura só já existe na função `objeto`. O elemento se lê uma vez por arma, no item da mão (`NA_MAO`). Corpo antigo: tirar a sombra, como em `objeto`.
- O começo de `AIUpdate` se copia sem conserto em 17 bytes: `f3 0f 1e fa 55 48 89 e5 41 57 41 56 41 55 41 54 53`.

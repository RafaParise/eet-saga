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
- **O quadro do motor passa do fim do movimento durante um gesto** (39 num movimento de 26, medido em partida em 01/01/2027). O motor não mostra isso no corpo, mas na fila do `GD` o número seguinte já é o movimento vizinho: a arma guardada pulava 14 pontos por um tique. `ate_o_fim`, em `gestos.c`, prende o quadro ao último. A foto quase nunca pega um tique: julgar pelo diário.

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
- **Brilhos que descem até o pé (01/01/2027):** o pergaminho era tapado pelo anel amarelo do brilho 9 e pela nuvem do 13 (palavra 0x22 da magia), que chegam à altura do pé. Nesses dois ele desce 28 pontos (`DESCE`, lido da própria magia ao começar o movimento). O 10, o 11, o 12 e o 14 já o deixavam ver e não mudaram.
- **Ele some ao ser lido.** Fonte: *Dungeon Master's Guide* da 2ª edição, "Use of Scroll Spells": "the writing completely and permanently disappears from the scroll" (https://adnd2e.fandom.com/wiki/Scrolls_(DMG), transcrição; falta conferir a página no livro impresso).
- **Quem lê:** provado com mago, sacerdote (`sppr203c`) e ladrão (`uvliber`).
- **Seis não mostram pergaminho flutuando,** porque saem na hora, sem conjuração: `scrl07`, `scrl08`, `scrl09`, `scrl5w`, `scrl5y` e `scrl6s`. Neles só aparece a pose de ler.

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
- **Vocabulário (refeito em 30/12):** mago cruza, gira e aponta; sacerdote ergue ou abre os braços e leva as mãos à testa; druida se abaixa ou recua um braço rente ao corpo, e o corpo sobe. Mago solta apontando, sacerdote de braços abertos, druida agachado.
- **Por que foi refeito:** na `p348/g`, abjuração e evocação do sacerdote eram a mesma imagem, e três escolas do druida também. O `CA` repete só 28 poses nos seus 244 quadros, e a conferência comparava o número do quadro. Agora o gesto usa também as poses do `SA` (8) e do `SX` (9), que todo corpo e todo elmo têm e para as quais a arma guardada já tem desenho: 48 poses no corpo novo, 13 a 16 no antigo.
- **Como se escolheu:** cada gesto são duas poses que se alternam, ligadas pelas poses vizinhas; um programa provou um milhão de tabelas e ficou com a de maior distância no PIOR corpo da amostra de dez. Mínimo entre dois gestos quaisquer: 0,14 no corpo novo e 0,05 no antigo (0 = a mesma silhueta); antes, 0,00. No corpo antigo os gestos se distinguem menos, por falta de poses.
- **Originais:** os oito continuam. O mago alterna, uma vez cada, começando pelo novo, o gesto da escola com um par dos originais, um par por escola; o grupo 2 (braços ao alto) ficou com a transmutação do sacerdote.
- **Fonte:** os livros só dizem que o componente somático é um gesto medido e preciso, sem descrever qual por escola. A escolha das poses é nossa, só desenho.
- **De onde se lê:** magia em curso em `sprite+0x4ac8` (`CSpell`: +0 recurso, +8 nome), `GetCasterType` 0x2b9f50, `GetNotUsableBy` 0x2b9df0, `GetSchool` 0x2ba1f0; classe em `sprite+0x3b`.
- **Conferir:** `gestos_de_conjurar.py conferir JOGO` pergunta ao próprio C e cobre 100% das magias e dos corpos. Ver: `gestos_de_conjurar.py folha`, e em partida `provar_gestos.py --conjurar`.

Notação: `G:A-B` quadros A a B do grupo G do `CA` (8 = `SA`, 9 = `SX`, 10 = `G19`, 11 = `A5`); `/N` cada um dura N tiques; `G:A*N` parado; `‖` repete daí em diante (no código é `|`).

| gesto | conjurar, corpo novo | lançar | conjurar, corpo antigo | lançar |
|---|---|---|---|---|
| mago abjuracao | 0:14*5 0:13*14 ‖ 0:14-13/14 | 0:13 1:2 1:3*4 | 0:7*5 5:6*2 0:11*2 5:0*2 1:2*14 ‖ 5:0*2 0:11*2 5:6*2 0:7*14 5:6*2 0:11*2 5:0*2 1:2*14 | 1:2 1:3*4 |
| mago conjuracao | 1:1*5 0:9*6 ‖ 1:1*24 0:9*6 | 0:9 1:2 1:3*4 | 0:9*5 0:5*6 ‖ 0:9*24 0:5*6 | 0:5 1:1 5:3 1:3*4 |
| mago adivinhacao | 0:17*5 0:9*2 9:7*2 8:8*14 ‖ 9:7*2 0:9*2 0:17*14 0:9*2 9:7*2 8:8*14 | 8:8 8:4 1:3*4 | 0:11*5 0:3*6 ‖ 0:11*24 0:3*6 | 0:3 5:0 1:2 1:3*4 |
| mago encantamento | 1:3*5 8:4*14 ‖ 1:3*14 8:4*14 | 8:4 1:3*4 | 1:2*5 5:3*6 ‖ 1:2*24 5:3*6 | 5:3 1:3*4 |
| mago ilusao | 8:2*5 8:5*14 ‖ 8:2*14 8:5*14 | 8:5-4 1:3*4 | 0:11*5 5:0*2 5:3*14 ‖ 5:0*2 0:11*14 5:0*2 5:3*14 | 5:3 1:3*4 |
| mago evocacao | 0:8*5 9:7*2 8:7*2 8:5*6 ‖ 8:7*2 9:7*2 0:8*24 9:7*2 8:7*2 8:5*6 | 8:5-4 1:3*4 | 0:5*5 1:1*2 5:3*6 ‖ 1:1*2 0:5*24 1:1*2 5:3*6 | 5:3 1:3*4 |
| mago necromancia | 8:2*5 0:10*2 0:7*14 ‖ 0:10*2 8:2*14 0:10*2 0:7*14 | 0:7-8 1:2 1:3*4 | 1:1*5 5:1-0/2 1:2*6 ‖ 5:0-1/2 1:1*24 5:1-0/2 1:2*6 | 1:2 1:3*4 |
| mago transmutacao | 8:3*5 0:12*6 ‖ 8:3*24 0:12*6 | 0:12 1:2 1:3*4 | 0:3*5 5:0*2 1:2*14 ‖ 5:0*2 0:3*14 5:0*2 1:2*14 | 1:2 1:3*4 |
| sacerdote | 0:3*5 1:2*14 ‖ 0:3*14 1:2*14 | 1:2 0:8 0:5*4 | 9:0*5 0:11*2 5:6*2 0:7*14 ‖ 5:6*2 0:11*2 9:0*14 0:11*2 5:6*2 0:7*14 | 0:7 5:6 0:11 9:5*4 |
| sacerdote abjuracao | 0:5*5 0:4*2 9:7*14 ‖ 0:4*2 0:5*14 0:4*2 9:7*14 | 9:7 0:4 0:5*4 | 9:5*5 0:11*2 5:0*2 1:2*2 1:3*14 ‖ 1:2*2 5:0*2 0:11*2 9:5*14 0:11*2 5:0*2 1:2*2 1:3*14 | 1:3-2 5:0 0:11 9:5*4 |
| sacerdote conjuracao | 9:7*5 8:4*2 9:5*14 ‖ 8:4*2 9:7*14 8:4*2 9:5*14 | 9:5 0:11-10 0:5*4 | 1:1*5 0:3*14 ‖ 1:1*14 0:3*14 | 0:3-2 9:5*4 |
| sacerdote adivinhacao | 0:4*5 0:11*2 9:4*14 ‖ 0:11*2 0:4*14 0:11*2 9:4*14 | 9:4 0:11-10 0:5*4 | 9:0*5 9:5*14 ‖ 9:0*14 9:5*14 | 9:5 0:11 5:0 1:2 1:3*4 |
| sacerdote encantamento | 9:8*5 9:7*2 0:1*2 1:3*14 ‖ 0:1*2 9:7*2 9:8*14 9:7*2 0:1*2 1:3*14 | 1:3-2 0:8 0:5*4 | 1:1*5 9:0*14 ‖ 1:1*14 9:0*14 | 9:0 9:5*4 |
| sacerdote ilusao | 0:6*5 0:10-11/2 9:5*2 9:6*6 ‖ 9:5*2 0:11-10/2 0:6*24 0:10-11/2 9:5*2 9:6*6 | 9:6-5 0:11-10 0:5*4 | 9:0*5 0:3*14 ‖ 9:0*14 0:3*14 | 0:3-2 9:5*4 |
| sacerdote evocacao | 0:4*5 0:7*14 ‖ 0:4*14 0:7*14 | 0:7-6 0:5*4 | 9:5*5 0:0*14 ‖ 9:5*14 0:0*14 | 0:0 9:5*4 |
| sacerdote necromancia | 9:6*5 9:5*2 0:1*2 0:2*14 ‖ 0:1*2 9:5*2 9:6*14 9:5*2 0:1*2 0:2*14 | 0:2 0:5*4 | 0:7*5 0:5*2 0:3*14 ‖ 0:5*2 0:7*14 0:5*2 0:3*14 | 0:3-2 9:5*4 |
| sacerdote transmutacao | 2:0-28 ‖ 2:0-28 | 2:12-28 | 0:7*5 2:9*2 0:9*2 5:1*2 1:1*2 5:3*2 1:3*14 ‖ 5:3*2 1:1*2 5:1*2 0:9*2 2:9*2 0:7*14 2:9*2 0:9*2 5:1*2 1:1*2 5:3*2 1:3*14 | 1:3-2 5:0 0:11 9:5*4 |
| druida | 1:4*5 9:3*2 8:5*2 8:8*14 ‖ 8:5*2 9:3*2 1:4*14 9:3*2 8:5*2 8:8*14 | 8:8 1:5*4 | 8:2*5 8:1*14 ‖ 8:2-1/14 | 8:1 8:3*4 |
| druida abjuracao | 8:12*5 9:2*14 ‖ 8:12*14 9:2*14 | 9:2 1:5*4 | 8:2*5 8:1-0/2 1:2*2 5:0*2 0:11*2 9:0*14 ‖ 0:11*2 5:0*2 1:2*2 8:0-1/2 8:2*14 8:1-0/2 1:2*2 5:0*2 0:11*2 9:0*14 | 9:0 0:11 5:0 1:2 8:0-1 8:3*4 |
| druida conjuracao | 8:12*5 0:18*2 0:5*14 ‖ 0:18*2 8:12*14 0:18*2 0:5*14 | 0:5 1:0 1:8-7 1:5*4 | 8:3*5 8:1*14 ‖ 8:3*14 8:1*14 | 8:1 8:3*4 |
| druida adivinhacao | 8:0*5 8:10*2 8:9*14 ‖ 8:10*2 8:0*14 8:10*2 8:9*14 | 8:9 1:5*4 | 8:3*5 8:1-0/2 1:2*2 5:0*2 0:11*2 9:0*6 ‖ 0:11*2 5:0*2 1:2*2 8:0-1/2 8:3*24 8:1-0/2 1:2*2 5:0*2 0:11*2 9:0*6 | 9:0 0:11 5:0 1:2 8:0-1 8:3*4 |
| druida encantamento | 1:5*5 1:6*6 ‖ 1:5*24 1:6*6 | 1:6 1:5*4 | 8:3*5 8:2*14 ‖ 8:3-2/14 | 8:2 8:3*4 |
| druida ilusao | 8:0*5 0:0-1/2 0:2*6 ‖ 0:1-0/2 8:0*24 0:0-1/2 0:2*6 | 0:2 1:8-7 1:5*4 | 8:2*5 8:1-0/2 1:2*2 1:3*6 ‖ 1:2*2 8:0-1/2 8:2*24 8:1-0/2 1:2*2 1:3*6 | 1:3-2 8:0-1 8:3*4 |
| druida evocacao | 8:1*5 9:9*2 9:8*14 ‖ 9:9*2 8:1*14 9:9*2 9:8*14 | 9:8 1:5*4 | 8:0*5 8:1*6 ‖ 8:0*24 8:1*6 | 8:1 8:3*4 |
| druida necromancia | 1:4*5 9:3*2 0:2*2 0:3*14 ‖ 0:2*2 9:3*2 1:4*14 9:3*2 0:2*2 0:3*14 | 0:3 1:8-7 1:5*4 | 8:1*5 8:0*2 1:2*14 ‖ 8:0*2 8:1*14 8:0*2 1:2*14 | 1:2 8:0-1 8:3*4 |
| druida transmutacao | 1:4*5 9:11-12/2 8:1*14 ‖ 9:12-11/2 1:4*14 9:11-12/2 8:1*14 | 8:1 1:5*4 | 8:3*5 8:1-0/2 1:2*2 1:3*14 ‖ 1:2*2 8:0-1/2 8:3*14 8:1-0/2 1:2*2 1:3*14 | 1:3-2 8:0-1 8:3*4 |
| original abjuracao | 6:0-19 ‖ 6:0-19 | 7:0-6 | 6:0-7 ‖ 6:0-7 | 7:0-7 |
| original conjuracao | 4:0-93 ‖ 4:12-93 | 1:0-9 | 2:0-10 ‖ 2:0-10 | 1:0-5 |
| original adivinhacao | 6:0-19 ‖ 6:0-19 | 1:0-9 | 6:0-7 ‖ 6:0-7 | 1:0-5 |
| original encantamento | 6:0-19 ‖ 6:0-19 | 5:0-7 | 4:0-6 ‖ 4:0-6 | 5:0-7 |
| original ilusao | 0:0-46 ‖ 0:0-46 | 7:0-6 | 0:0-33 ‖ 0:0-33 | 7:0-7 |
| original evocacao | 0:0-46 ‖ 0:0-46 | 3:0-19 | 0:0-33 ‖ 0:0-33 | 3:0-7 |
| original necromancia | 4:0-93 ‖ 4:12-93 | 5:0-7 | 2:0-10 ‖ 2:0-10 | 5:0-7 |
| original transmutacao | 4:0-93 ‖ 4:12-93 | 3:0-19 | 4:0-6 ‖ 4:0-6 | 3:0-7 |

## Rastro do elemento (P346), refeito em 30/12
- **Quantos:** 574 armas de perto e 210 de longe com elemento ou veneno na `_prova-classes`, 0 sem cor (`rastro_do_elemento.py armas JOGO`). O veneno conta: é o efeito 25, não um tipo de dano.
- **Por que não clonar projétil:** a imunidade e o reflexo (efeitos 83 e 197) são por NÚMERO de projétil. 44 pares dividem o projétil com arma comum ou magia; 35 deles são citados por alguma proteção. Um dardo de fogo com número novo atravessaria a Proteção contra Projéteis.
- **Por que não as faíscas do motor:** ligar o `CSparkleCluster` do projétil funciona e o diário dá as seis cores (`p346/a`), mas cada faísca é UM ponto: na tela não se vê rastro.
- **Figuras:** `rastro_do_elemento.py` desenha 18 (`uvrsFGa`...), três por elemento: fogo, frio, raio, ácido, veneno, magia. Entram pelo componente 2380 (`gestos.py montar`). Sem elas no `override`, a biblioteca fica como antes.
- **Onde aparece:** uma figura parada a cada 12 pontos do caminho, pela função do motor `CVisualEffect::Load` (0x2c5130), sem dono (-1). No ar, no passo do projétil (`VOA`, `CProjectileBAM::AIUpdate`, 0x28c850); no golpe, no passo da pessoa (`PASSO`, `CGameSprite::AIUpdate`, 0x4b7440), saindo da ponta da arma.
- **Ponta da arma é aproximação:** o canto da figura da arma mais longe do peito.
- **De onde vem o elemento:** no ar, da lista de efeitos que o projétil leva (cabeça em `+0x78`; nó: próximo em +0, dado em +0x10), o que pega também o elemento que o arco dá à flecha; no golpe, do item da mão (`NA_MAO`). Só desenho: dano, tempo e proteção não mudam.
- O começo de `CProjectileBAM::AIUpdate` se copia sem conserto em 17 bytes: `f3 0f 1e fa 55 48 89 e5 41 57 41 56 41 55 41 54 53`.

## Ofícios (P352 a P355), escritos em 30/12
- **O que o motor faz:** nada no corpo. `PickPockets` 0x445340, `RemoveTraps` 0x4464a0, `PickLock` 0x4481d0, `UseContainer` (embutida na `ExecuteAction`; o gancho fica na `CGameContainer::OpenContainer` 0x19be90, que recebe `sprite+0x30`), `UseDoor` 0x41d9c0 e `Hide` 0x444d10 decidem num instante e a pessoa fica parada. Procurar armadilha e achar ilusão são um modo só (`sprite+0x3a11` = 2; 1 canção, 3 furtivo, 4 expulsar, 5 dança), que o `CheckModal` 0x42d630 resolve uma vez a cada 100 tiques, quando o relógio e o número da pessoa coincidem na centena.
- **O que foi feito:** um gesto por ofício (`gestos.c`, tabela `OFICIO`), só no desenho. Furtar, desarmar, abrir fechadura, abrir porta, mexer num baú e esconder-se começam quando a função do motor responde que acabou (com sucesso ou não): chance, tempo e som são os dele. Os modos começam na mesma batida do motor e só em quem está parado. Quem sabe procurar armadilha e achar ilusão alterna os dois, uma rodada cada. Andar, golpear, levar dano ou conjurar tiram o gesto na hora.
- **Furtar animal:** decide-se pela ficha do alvo (`GENERAL.IDS`, 2 = animal): o ladrão se abaixa. Refeito em 01/01/2027, porque na folha ele ficava em pé. Dois grupos novos na lista, só deste ofício: 10 = `G19`, ciclos 81 em diante (o começo da queda: nos quadros 2 e 3 ele está de joelhos com a mão à frente; do 4 em diante cai, e não se usa) e 11 = `A5` (a estocada do corpo antigo, que sem arma na mão é alguém curvado de braço estendido). Trinta e dois corpos novos (`Y09W` a `Y16B`) têm os onze grupos num `G1` só, e de lá sai a mesma pose.
- **Arma ao furtar animal:** no corpo novo ela acompanha o corpo nas costas ou na cintura, porque a fila do `GD` já tem esses quadros. No antigo o `A5` não está na fila, e a arma e o escudo somem durante o gesto (28 tiques, menos de dois segundos).
- **Sopro:** a magia que se chama "sopro" no jogo está em `uvsopro.txt`, gerado por programa (`gestos.py`, `sopros`): 33 em 30/12, entre elas as seis do discípulo de dragão. Enche o peito enquanto dura o tempo de conjurar e se inclina no lançamento. Só o corpo muda: o projétil é o do motor.
- **Fonte:** os livros não descrevem movimento nenhum destes. As poses são nossa escolha.
- **Provado em partida (30/12):** `provar_gestos.py --oficios`, três corpos (0x6300, 0x6302, 0x6210), com as cinco bibliotecas ligadas: os quinze gestos no diário e nas folhas de foto. Porta, baú e dança só pelo clique do mouse, porque nenhuma ação de roteiro os começa.
- **Gancho morto:** uma função pode existir no executável sem ninguém a chamar, quando o compilador a copia para dentro de quem a usa. Foi o caso da `UseContainer`. O `test_bibliotecas.py` reprova todo gancho de entrada sem chamada nem tabela.
- **Limite:** ao arrombar e ao entregar por ordem de roteiro, a pessoa não se vira para o alvo; o motor não a vira, e o gesto só mexe no desenho.
- **Corpo antigo:** não há pose de joelhos em arquivo nenhum. Medido em 01/01/2027 nos 166 com figura, de frente: a mais baixa de todas (`CA`, `SA`, `SX`, `A1` a `A9`) é sempre a do `A5`. Ao furtar animal ele dobra os joelhos e se curva (`A5`, uns 20% mais baixo de frente); visto de costas, quase não se vê a diferença de altura, só a inclinação. É limite do desenho original. Todos têm o `A5` e o `A5E`, e todo elmo também.
- **Conferir:** `gestos_de_conjurar.py conferir JOGO` (todo quadro existe em todo corpo jogável; distância mínima entre dois ofícios 0,08 no corpo novo e 0,05 no antigo). Ver: `folha --oficios`, e em partida `provar_gestos.py --oficios todos`.

- **Funções divididas:** `virtude.c` (furto), `desarme.c` (armadilha) e `pericias.c` (esconder-se) também trocam funções destas, e só entram se acharem os bytes do motor. A `gestos.c` troca as dela no primeiro tique do jogo e chama a que já estiver lá (`entra_tarde`); um teste reprova disputa nova.
- **Feitiço instantâneo:** com tempo de conjurar 0, a ordem de mover o corpo chega por mensagem, depois de a ação acabar. A biblioteca guarda o nome da magia ao entrar em `Spell` e `ForceSpell`.
- **Todas as ações:** `docs/ACOES-E-MOVIMENTOS.md`, por programa (`acoes_e_movimentos.py`).
- **Tamanho do ciclo (30/12):** `GetSequenceLength` 0x5babe0 devolve UM byte. O desenho da arma guardada tem de 256 a 562 quadros por ciclo, e por isso a arma saía com o quadro de outra pose sempre que o corpo usava o `SA` ou o `SX` (varinha, poção e gestos), e sumia nos corpos pequenos antigos com 256. A biblioteca lê o número inteiro na tabela de ciclos do arquivo (`comprimento`).

| ofício | corpo novo | corpo antigo |
|---|---|---|
| sopro | 0:3*2 0:4*2 9:11*2 9:12*22 9:11*2 | 8:1*4 1:2*1 1:3*23 1:2*2 |
| procura armadilha | 1:4*14 1:8*2 1:7*12 1:8*2 1:4*14 | 1:1*3 1:2*16 9:0*8 1:2*14 |
| acha ilusao | 8:4*4 8:8*14 8:9*8 8:8*10 8:4*4 | 9:0*6 9:5*14 9:0*8 9:5*14 |
| desarma | 8:0*2 8:2*5 8:3*4 8:2*5 8:3*4 8:2*5 8:3*4 8:2*5 8:0*2 | 5:3*4 0:3*4 5:3*5 0:3*4 5:3*5 0:3*4 |
| abre fechadura | 1:1*2 0:10*6 0:12*4 0:14*6 0:12*4 0:10*6 0:12*4 1:1*2 | 0:0*6 1:1*4 0:0*6 1:1*4 0:0*6 1:1*4 |
| furta | 1:1*2 1:4*3 1:3*9 1:4*3 0:8*5 1:1*2 | 1:1*3 1:2*3 0:3*9 1:1*5 |
| furta animal | 10:0*2 10:1*2 10:2*3 10:3*14 10:2*3 10:1*2 10:0*2 | 11:0*2 11:2*2 11:3*5 11:5*5 11:3*5 11:5*4 11:2*3 11:0*2 |
| mexe no bau | 9:11*2 9:12*4 0:12*8 9:12*4 0:12*7 | 1:2*2 1:3*5 0:0*5 1:3*5 0:0*5 |
| abre porta | 8:3*2 8:4*9 8:5*3 | 1:1*3 0:7*10 1:1*2 |
| esconde-se | 8:9*3 8:10*3 8:11*20 8:10*3 | 1:1*8 8:0*18 1:1*4 |
| arromba | 9:7*4 9:8*7 9:12*3 8:0*8 9:12*3 | 8:3*7 0:7*10 8:3*5 |
| entrega | 1:1*3 0:8*3 0:7*12 0:8*3 | 5:0*3 0:3*4 9:0*12 0:3*3 |
| canta | 0:8*12 0:7*4 0:5*18 0:4*8 0:3*8 0:1*4 0:8*12 0:7*4 0:5*18 0:4*8 0:1*4 | 0:0*14 0:3*10 0:7*20 0:3*10 0:0*16 0:7*20 0:3*10 |
| expulsa mortos-vivos | 0:4*4 9:7*3 9:8*24 9:7*3 1:3*26 1:2*4 | 0:7*24 0:3*4 9:5*24 9:0*8 |
| danca | 0:3*6 1:7*4 1:6*8 1:7*4 0:5*10 8:10*6 8:9*10 8:10*6 0:3*6 1:7*4 1:5*8 1:7*4 0:5*10 0:3*4 | 8:0*8 8:2*10 1:2*4 1:3*10 9:0*12 8:3*10 8:0*8 1:2*4 1:3*10 9:0*14 |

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

## Plano dos gestos de conjurar (P348 a P350), NADA escrito ainda
- **Hoje:** `SetSequence` 3 (conjurar) sorteia entre os grupos 0, 2, 4 e 6 do `CA`, e 2 (lançar) entre 1, 3, 5 e 7, sem olhar a magia nem a classe. Quadros por grupo, iguais nos corpos novos conferidos (humano, humana, anão, elfa): 56, 10, 29, 20, 94, 8, 20, 7. Folha: `~/Jogos/_fotos-provas/p348/movimentos-de-conjurar-CHMB1.png`.
- **Poses que já existem (grupo:quadro):** braços ao lado 2:0; abertos 2:7; erguidos 2:12 a 2:16; mãos no peito 6:0; girando no peito 6:2 a 6:17; empurrão em pé 3:7; agachado, empurrando 3:10 a 3:13; mão à frente 3:15. Mais o tiro (`SA`) e a besta (`SX`).
- **Caminho:** um gesto = lista de (grupo, quadro) por tique, trocada só na hora de desenhar, como já se faz com a varinha. Nenhum desenho novo, nenhum tempo mudado, os originais continuam no sorteio do mago.
- **Proposta:** mago = os originais, um por família de escola; sacerdote = braços erguidos e parados, e a bênção de mão à frente; druida = começa agachado, com as mãos no chão, e sobe até os braços abertos. A decidir com fonte: que gesto cada escola tem no Icewind Dale e nos livros.
- **De onde ler:** a magia em curso fica em `sprite+0x4ac8` (`CSpell *`, ao lado do item em uso, `0x4ad0`), lido no `CGameSprite::Spell` (0x438080); `CSpell::GetCasterType` diz mago ou sacerdote. Falta conferir em partida se ela já está lá quando o movimento 3 começa.
- **Falta saber antes de escrever:** como separar druida de sacerdote (classe da pessoa ou os sinais de exclusão do SPL) e o corpo antigo do BG1, que tem o `CA` em outra conta.

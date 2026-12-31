# Quantas criaturas o motor põe em cada ponto de surgimento (P240)

Lido no próprio executável em 26/12/2026 (`CGameSpawning::DoAIUpdate`, `::Spawn`, `::GetDifficulty`, `::GetMaximum`). Quem confere em jogo: `ferramentas/provar_encontros.py`.

## Quantas
- **verba = base × soma dos níveis da equipe ÷ 100** (parte inteira). Base = campo 0x76 do ponto. A soma é de TODOS os da equipe; quem tem duas classes entra com a média delas.
- **criaturas = verba ÷ poder da criatura** (parte inteira), nunca menos de 1, nunca mais que o máximo do ponto (0x84). Poder = campo 0x18 da ficha (.cre).
- Sorteia-se UMA criatura da lista e repete-se ela. Se a primeira sorteada não cabe na verba, sai uma só da primeira da lista.
- Bit 0x40 do modo (0x7a): cada criatura é sorteada de novo. Se a sorteada não cabe no que resta da verba, o ponto PARA ali, sem tentar outra mais barata.
- Bit 0x20: o sorteio usa os pesos de 0x98 (1 byte por criatura, 10 no total). Sem ele o sorteio é por igual, mesmo com o 0x40. Misturar com peso = 0x60. Pesos todos em 0: sai sempre a última da lista.
- No disparo normal a soma dos níveis passa por 1 byte e dá a volta em 256: seis de nível 43 (258) valem 2.
- Com o bit 0x08, a verba e o máximo mudam com a dificuldade do jogo. Os pontos da BG2800 e da BG2700 não o usam.
- **Os convidados não entram na soma**: ela percorre só os retratos da equipe.

Exemplo: seis de nível 1, base 200 = verba 12 = 3 gibberlings (poder 4) ou 1 lobo (poder 7). Com base 1, sai sempre UMA criatura até a soma dos níveis passar de 200 × o poder dela.

## Grupos do BG2 (RDKOBOLD, RDUNDEAD...)
Lido no executável. Visto em jogo em 26/12, 15h42 (BG2800, `provar_bandos.py`, grupos novos RDU* com Difficulty 1 e bit 0x80): 61 de 61 pontos (49 na BG2800, 12 na BG2700) com um bando só e no tamanho exato da conta, com seis de nível 1 e seis de nível 3. Tabela com 170 colunas (26/12, 16h02) carregou sem problema.
- **O nome TEM de começar com RD** (maiúscula ou não). O motor só consulta a tabela nesse caso; qualquer outro nome é procurado como ficha .cre, e se ela não existe não nasce ninguém. Vale nos pontos e no descanso.
- O nome é uma coluna do `spawngrp.2da`. O grupo nasce INTEIRO: uma criatura por linha, até o primeiro `*`. A linha Difficulty é o poder do grupo todo.
- O primeiro grupo sai sempre, mesmo sem verba. Depois repete enquanto a soma dos Difficulty couber na verba.
- O máximo conta criaturas, mas só é conferido entre um grupo e outro: máximo 2 com RDKOBOLD (6 linhas) dá 6.
- Bit 0x80 (só em grupo): corta no meio, já no primeiro grupo. A conta COMEÇA no Difficulty do grupo e soma o poder de cada membro; o que faz a conta chegar à verba ainda nasce, e ali para. Difficulty igual à soma dos membros conta tudo duas vezes: um grupo que custa mais que a verba vira UMA criatura. Para o corte seguir a verba, Difficulty = 1 (0 faz o motor tratar o nome como ficha).
- Grupo sorteado cujo Difficulty passa da verba, com o ponto ainda vazio, é trocado pelo PRIMEIRO da lista: em nível baixo o sorteio e os pesos somem.

## Quando
Todas estas ao mesmo tempo: ponto ligado; hora do dia permitida (0x88); o ponto **fora da vista** da equipe; alguém a menos de 800 passos (o eixo vertical vale 4/3), e aqui **convidado serve**.
A chance (0x8c de dia, 0x8e de noite) é sorteada uma vez a cada N segundos (0x78, que é 6 nos pontos da BG2800 e da BG2700), não uma vez por visita: quem anda devagar por perto encontra mais, quem passa reto pode não encontrar nada.
Depois de disparar, o intervalo cresce uma vez e meia. Com o bit 0x01, o ponto não volta.

## Visto em jogo (26/12, 14h55, área de conta, pontos de ficha)
Quatro partidas (seis de nível 1; os mesmos com dois convidados de nível 20; uma pessoa de nível 1; três de nível 5), 12 pontos cada: 45 de 48 deram o número exato da fórmula.
Os convidados não mudaram nenhum número da área de conta.
Os 3 fora dela deram MENOS (6 de 15, 5 de 20, 6 de 20), e os mesmos pontos deram o número certo em outras partidas. Causa provável, lida no executável e não isolada em jogo: a criatura cujo lugar cairia à vista da equipe é descartada, e o ponto para ali. A fórmula é o teto.
Sem explicação ainda: na 1ª entrada só os pontos 3, 7 e 8 dispararam, os mesmos nas quatro partidas; na 2ª, depois do salto do relógio, dispararam todos.

## Descanso (os encontros ao dormir)
Lido no executável em 26/12/2026 (`CGameArea::CheckRestEncounter`, chamado por `CInfGame::RestPartyPrivate`), visto em jogo no mesmo dia, 16h13 (`provar_descanso.py`, BG2900 e ID9700): 11 de 11 noites com encontro na conta, bando um por vez, lista 0x60 misturada e dentro do máximo, sem congelar. Logo depois de chegar à área o jogo pode recusar o sono ("Você não pode descansar agora"). O encontro pode sair no primeiro sorteio, sem a hora andar. Campos contados do começo do bloco que o 0xC0 da área aponta.

**Se vem alguém**
- **Só quando quem manda descansar é o jogador, pelo botão.** A ação de roteiro `RestParty()` pula o sorteio sempre: prova feita com ela não prova encontro nenhum.
- Um sorteio por HORA, 8 horas: a chance é 0xa8 (de dia) ou 0xaa (de noite), conforme a hora do jogo naquele momento. No primeiro que sai, o descanso é interrompido ali; nunca há dois encontros no mesmo sorteio.
- Chance total numa noite = 1 − (1 − chance)^8: 4% vira 28%, 8% vira 49%, 10% vira 57%, 16% vira 75%, 20% vira 83%.
- Chance acima de 100 é garantida, e o motor desconta 100 dela depois de usar.
- Não vem ninguém com 0xa6 (ligado), 0x98 (quantidade) ou 0xa4 (máximo) em 0.
- "Descansar até curar" passa de 8 em 8 horas, e só o primeiro bloco sorteia.

**Quantas**
- **verba = 0x9a × soma dos níveis da equipe. SEM dividir por 100** (é a diferença para os pontos de surgimento). Só a equipe, sem convidados; a soma cabe em 1 byte e dá a volta em 256.
- **criaturas = verba ÷ poder (0x18 da ficha)**, parte inteira, de 1 até o máximo (0xa4). Poder 0: sai sempre o máximo.
- Sorteia-se UMA da lista e repete-se ela. Se a sorteada não cabe na verba, sai uma só da primeira da lista.
- Modo (0xac): 0x02 = uma vez só na área; 0x08 = verba e máximo mudam com a dificuldade; 0x20 = pesos (0xae, 1 byte por criatura); 0x40 = sorteia de novo a cada criatura; 0x200 = a chance muda com a dificuldade.
- No modo Pesadelo o máximo ganha 1, menos com o bit 0x400.
- Nascem à vista, perto do primeiro da equipe.
- A frase do encontro é por POSIÇÃO: strref em 0x20 + 4×i, criatura em 0x48 + 8×i. Trocou a ordem da lista, a frase vai junto.

**Grupos RD: aceita, mas a conta não é a dos pontos**
- O primeiro grupo sorteado vale sempre; não há troca pelo primeiro da lista.
- O Difficulty do grupo entra na conta ANTES dos membros, e a conta é conferida depois de CADA um, com ou sem o bit 0x80. Difficulty igual ou maior que a verba: nasce UMA criatura só. Menor: nasce o grupo inteiro e começa outro, que pode parar na primeira.
- Exemplo: RDUNDEAD (100) com 0x9a = 2. Seis de nível 8 (verba 96): 1 criatura. Seis de nível 10 (verba 120): o grupo inteiro e mais 1.
- O máximo só é conferido entre um grupo e outro.
- Com o 0x80, soma também o poder de cada membro: o grupo é cortado mais cedo.

**Na saga hoje** (266 áreas com descanso ligado): BG2 52, ToB 26, SoD 30, BG1 66, IWD1 60, IWD2 32. O 0x9a costuma ser 2 em BG2, ToB e BG1, 21 ou 2 no IWD1, 1 no IWD2; no SoD, 2 ou 200 (com 200 quem manda é o máximo). Só o SoD usa o modo.

## Armadilha: combinação que CONGELA o jogo
Vale para ponto e para descanso. Com 0x40 e 0x20 juntos (0x60), se a primeira sorteada não cabe na verba o motor sorteia de novo ATÉ sair a primeira da lista. **Peso 0 na primeira = nunca sai = o jogo congela.** Pesos todos em 0 dão sempre a última: mesmo defeito.
Regra: com 0x60, a primeira da lista tem peso 1 ou mais, e é a mais barata. Conferir antes de instalar: `python3 ferramentas/sorteio_sem_fim.py JOGO --montado PASTA` (hoje: 910 sorteios, 0 que congelam).

## O que serve para o P240
- Mexer só no máximo não adianta com nível baixo: quem segura é a verba. Mexer só na base não adianta com nível alto: quem segura é o máximo.
- Base para ter N criaturas de poder P com soma de níveis S: `teto(100 × N × P ÷ S)`. Para 6 gibberlings contra seis de nível 1: 400.
- A equipe de uma pessoa já recebe menos sem fazer nada: a soma dela é menor.
- Contar os 2 convidados o motor não faz: ou a base sobe em proporção (8/6), ou um roteiro põe os que faltam.

## Quantos saem por ponto conforme a equipe (P240, em partida no notebook, leva 15, 30/12/2026)
Equipe de nível 1. Área BG4900 (estrada: kobolds, xvarts, gibberlings, bandidos) e OH3000 (lobos do Norte). Todos os pontos deram o número exato da conta. Dados: `~/.cache/nucleo-medidas/nb/p240.txt` e `p241.txt`.

| Pessoas | Bicho pequeno, por ponto | Lobo, por ponto | Por entrada na BG4900 (criaturas; experiência) | Por entrada na OH3000 |
|---|---|---|---|---|
| 1 | 1 ou 2 | 1 | 4 a 6; 24 a 51 | 3; 60 |
| 3 | 3 ou 4 | 3 | 4 a 9; 76 a 228 | 9; 198 a 234 |
| 6 | 6 a 8 | 4 | 6 a 20; 30 a 400 | 12; 294 a 548 |
| 6 e 2 convidados | o mesmo de 6 | o mesmo de 6 | o mesmo de 6 | o mesmo de 6 |

- Os 2 convidados não mudam a conta do motor (medido, acima). Por isso a base dos pontos já nasce multiplicada por 8/6 (`encontros_montar.py`, BASE 534): a equipe de 6 encontra o número pensado para 8.
- Experiência média por ponto nos pontos mudados: de 252 para 482 no nível 1, de 357 para 1018 no 3, de 584 para 1288 no 7 (componente 1660, conta de papel). Nos descansos e pontos pobres do 2570: de 2249 para 2102 por descanso.

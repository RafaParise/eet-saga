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
Lido no executável, ainda não visto em partida.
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

## O que serve para o P240
- Mexer só no máximo não adianta com nível baixo: quem segura é a verba. Mexer só na base não adianta com nível alto: quem segura é o máximo.
- Base para ter N criaturas de poder P com soma de níveis S: `teto(100 × N × P ÷ S)`. Para 6 gibberlings contra seis de nível 1: 400.
- A equipe de uma pessoa já recebe menos sem fazer nada: a soma dela é menor.
- Contar os 2 convidados o motor não faz: ou a base sobe em proporção (8/6), ou um roteiro põe os que faltam.

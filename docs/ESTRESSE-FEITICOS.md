# Todos os feitiços ao mesmo tempo (P180)

Prova: `ferramentas/provar_estresse_feiticos.py`. Só contar de novo, sem abrir o jogo: `provar_estresse_feiticos.py cobertura COPIA DESTINO` (saída 0 = nenhum feitiço faltou).
Rodado numa cópia da montagem (`_prova-p180`), **não na versão final**: lá falta repetir.

## O que ela faz

Dois exércitos de 45 conjuradores de nível 20, com a equipe no meio, lançam a lista inteira de feitiços do jogador (695: pergaminhos, preces e poderes de classe), um diferente por pessoa a cada 6,5 s.
Quem diz que o feitiço saiu, e que acertou alguém, é o próprio jogo: na cópia, cada feitiço ganha dois efeitos que marcam uma variável. Nada mais nele muda.

Depois da luta o lado inimigo morre, passam 9000 s de relógio, a equipe recebe ordem de andar, grava, recarrega e grava de novo. Em cada save a prova cobra:

- efeito com hora de vencer não pode continuar na ficha depois dela;
- quem entrou no Labirinto durante a luta tem de ter voltado;
- a equipe está inteira, sem estado ruim que não tinha, e anda;
- a ficha recarregada é a mesma que se gravou.

## Resultado (26/12/2026)

| Dificuldade | Saíram dos dois lados | Partidas inteiras | Quedas nelas |
|---|---|---|---|
| Normal | 695 de 695 | 8 | 0 |
| Pesadelo (Legado de Bhaal) | 695 de 695 | 7 | 0 |

A lista vai em partes porque o motor só aguenta 2000 efeitos visuais vivos ao mesmo tempo. Com 190 conjuradores juntos ele passa disso e cai; partida de verdade não chega perto.
Partida que passou do limite ou não foi até o fim não entra na conta.

## Os que saem e nunca acertam outra pessoa

Oito só agem em quem lança, e a marca da prova não os vê: Enfurecer (`SPCL321`), Gêmeo das Sombras (`SPCL936`), Privilégio dos Espíritos (`SPCL941`), Passo da Sombra (`SPSD02`),
Transmutar Lançador (`SPWI416`), Sete Olhos (`SPWI727`), Simulacro (`SPWI804`) e Metamorfose (`SPWI916`). Imobilizar Mortos-vivos (`SPWI324`) só pega morto-vivo, e a multidão é humana.

## O que parecia defeito do jogo e era da prova

- **Efeito vencido que ficava na ficha.** A gente posta na área só existia das 5h às 17h. Fora disso congelava, sem cumprir ordem nem vencer efeito. Com a gente presente 24 h, nada fica.
- **Efeito que se empilha numa pessoa só.** Ela estava no Labirinto: enquanto dura, o motor soma um efeito por rodada e nada vence. As cinco pessoas que estavam lá no fim da luta voltaram. O mesmo vale para o Aprisionamento, que é permanente por regra.
- **"A equipe não anda".** São pontos do mapa, não feitiço. Na versão de 27/12 (17h46), em 8 de 11 lutas a equipe inteira andou de primeira. Nas outras três ficou alguém parado: no canto da muralha em volta de (1040,516), na `pesadelo-3de4` e na `pesadelo-4de4`, e em (856,942), na `normal-2de4`. A prova então troca os parados de lugar com quem andou, no mesmo save, e joga de novo: os parados andaram nas três, e no canto travou quem foi posto lá. A causa exata no motor não foi procurada. Até 27/12 a prova aceitava 20 pontos de movimento como "andou", e deixou passar gente presa que só se mexia no canto; agora são 50, medidos depois de cada ordem. Antes disso, a ordem `MoveToPointNoInterrupt`, que não aceita ser cancelada, já tinha dado falso defeito; a prova usa a comum.
- **"A equipe não é a mesma depois de recarregar".** Só a vida tinha caído, com 16 inimigos ainda de pé batendo. Em 27/12 foi o golpe da Deva inimiga, que atordoou a UVT2 e a UVT3 nos 10 s depois da recarga. O que estava no save voltou com a mesma hora de vencer em todos os seis (12 de 12 cada), e o golpe tem outra: é assim que a prova os separa, e efeito dobrado pela recarga continua reprovando.
- **Mortalha de Fogo** conta batidas, não relógio, e passa de um para outro. É assim que ela funciona.

## Defeito de verdade, consertado

- **Paladino de Mystra** (componente 1490): o Sequenciador Menor da classe nunca disparava, e a janela dele fechava o jogo.

## Em aberto

- **Um congelamento sem causa:** pesadelo, parte 4 de 4, 26/12 às 18h52. O jogo parou sem cair. A mesma parte repetida foi até o fim. Toda partida roda agora com `vigiar_trava.py`, que guarda a pilha do processo se acontecer de novo.
- Repetir tudo na versão final.
- Texto contra efeito, feitiço por feitiço, não é desta prova: é do `texto_efeito.py`.

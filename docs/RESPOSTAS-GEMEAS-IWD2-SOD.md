# Respostas gemeas do Icewind Dale 2 e do Dragonspear: DEFEITOS (P82, leitura da telemetria)

Lista: `respostas_gemeas.py ~/Jogos/_prova-zero --lista --todas --so 1,2,3,4,5,6,bd` (340 respostas em 88 conversas). O que nao e defeito fica em `respostas-gemeas-motivos.json`.
**LEITURA PRONTA (02/01/2027):** as 88 conversas lidas. O que o programa ainda lista e so o que esta nas linhas abaixo. Leitura feita nos arquivos, nada provado em jogo.

| resposta | acrescentar | por que |
|---|---|---|
| `10firtha` 6.2, 7.2 e 8.1 | `AddJournalEntry(284673,QUEST)` | Poem `Hedron_Quest` = 3 como a 3.0, a 4.1 e a 5.1, e so estas anotam. Com 3 a fala 5 nao volta, e o diario nunca diz para voltar ao Hedron. (A lista acusava a 284672; a que cabe e a 284673: a resposta cita o navio.) |
| `11phaen` 0.0 | `AddJournalEntry(284477,QUEST)` | Poe `Know_Phaen` como a 0.1 e a 0.2, e so estas anotam o encontro; na volta (fala 1) ninguem anota. |
| `11valin` 1.0 e 1.1 | `AddXP2DA("IW2EX1E")`, `DisplayStringNoNameDlg(LastTalkedToBy,288360)` e `AddJournalEntry(284707,QUEST)` | A mesma cura da 0.0, 0.1, 2.2 e 2.3, sem a experiencia nem a anotacao, para quem antes perguntou "Do que voce esta falando?". As seis levam a fala 4, e so se passa por uma na mesma conversa. CONFERIDO (02/01): PODE DAR. A fala 1 so se alcanca pela 0.2; as tres saidas da 4 poem `Valin_Saved` = 1, e a 17 (peso 0) abre antes da 0 (peso 1). Curado, ele nunca volta a oferecer a cura. |
| `12olap` 1.0 | `AddJournalEntry(284639,QUEST)` | Diz a mesma coisa da 0.0, 23.0, 25.0 e 26.0 (o Shawford nos mandou), e so estas anotam. |
| `21gaernt` 4.0 e 4.1 | 4.0: `AddJournalEntry(284472,QUEST)`; 4.1: `AddJournalEntry(284473,QUEST)` | As mesmas perguntas da 0.0 e da 0.1, para quem antes disse estar sem tempo. |
| `40ilium` 33.1 | `AddJournalEntry(284487,QUEST)` | Da a mesma passagem da 33.0, sem anotar. (A lista acusava a 284483; a que cabe e a 284487.) |
| `51dragu` 5.0 e 5.1 | `AddJournalEntry(284955,QUEST)` | A mesma explicacao da besta da 4.0 e da 4.1, sem anotar. |
| `60katchm` 9.1 e 10.1 | `AddJournalEntry(285037,QUEST)` | A mesma pergunta sobre o templo da 6.2, sem anotar. |
| `63newced` 35.0, 35.1 e 35.2 | `AddJournalEntry(285175,QUEST)` | Quem saiu da primeira conversa pela 0.3 volta e pergunta o mesmo da 0.0, 0.1 e 0.2, sem anotar. |
| `63newkav` 1.1, 2.2, 3.1, 4.1 e 38.1 | `AddJournalEntry(285186,QUEST)` | A mesma pergunta da 0.1 (foi aprendiz do Zaem Astyr?), e so ela anota. |
| `63newxav` 18.0 | `AddJournalEntry(284576,QUEST)` | A mesma pergunta sobre a guerra da 1.0 e da 37.0, sem anotar. |
| `63newzam` 10.0 | `AddXP2DA("IW2EX14A")`, `DisplayStringNoNameDlg(LastTalkedToBy,295949)` e `AddJournalEntry(285167,QUEST)` | Poe `SH_No_Food_Steal` = 4 como a 11.0, sem a experiencia nem a anotacao, para quem falou com educacao. CONFERIDO (02/01): PASSA PELAS DUAS. Depois da 11.0, a conversa da morte do Zaem (34.2, 20 a 27, 29.0 ou 30.0) cai na 10 de novo. Por isso a 10.0 vira DUAS: com `!Global("SH_No_Food_Steal","GLOBAL",4)` ganha o premio e a anotacao; com `Global("SH_No_Food_Steal","GLOBAL",4)` fica como esta. |
| `63newzam` 14.3 | `AddJournalEntry(285169,QUEST_DONE)` | Entrega o anel como a 34.4, e so ela fecha a missao no diario. |
| `63vylu` 0.2 e 2.0 | `AddJournalEntry(285210,QUEST)` | Dao o recado do Roga Thulc como a 10.2; a 2.0 nao anota nada e a 0.2 anota a 285208, sem o passo seguinte. |
| `64gobap1` 5.1 e 11.2 | `AddJournalEntry(284595,QUEST)` | A mesma pergunta pelo Orrick da 0.3, sem anotar. |
| `bddaran` 32.0 | `AddJournalEntry(264404,QUEST)` | Promete entrar na escavacao como a 33.0, a 33.1 e a 33.2, que anotam; esta vai direto a fala 34. (A lista acusava a 34.1.) |
| `bddeep` 38.0 e 38.4 | 38.0: `AddJournalEntry(264413,QUEST)`; 38.4: `AddJournalEntry(264414,QUEST)` | As mesmas promessas da 29.0 e da 29.2 de achar o Lareira-fria, sem anotar. (A 38.4 nao estava na lista.) |
| `bdmadele` 5.2 | `AddJournalEntry(264983,QUEST)` | Chega a fala 12 como a 8.1 e a 11.1, sem anotar a prisioneira. |
| `10reig` 6.4 | `AddJournalEntry(284677,QUEST)` | O mesmo pedido de pocao da 11.0, para quem ja sabia do braco (falas 2 e 3). |
| `11veira` 0.5 | `SetGlobal("Know_Veira","GLOBAL",1)`, `SetGlobal("Veira_Turned","GLOBAL",1)` e `SetGlobal("Veira_Quest","GLOBAL",2)` | O paladino homem expulsa o fantasma e nada fica marcado; a 14.5, igual, para a mulher, poe as tres. |
| `12niles` 0.6 | `SetGlobal("Niles_Quest","GLOBAL",1)` | Promete a garrafa como a 7.4, a 8.4 e a 14.6; sem a marca ele abre na fala 14, como quem ouviu uma recusa. |
| `20newemm` 4.6 e 4.7 | 4.6: `AddJournalEntry(284752,QUEST_DONE)`; 4.7: `AddJournalEntry(284753,QUEST_DONE)` | Devolvem a espada como a 14.3 e a 14.4, e so estas anotam. |
| `30gobkru` 23.0 e 33.2 | `AddJournalEntry(284790,QUEST)` | Devolvem os bracos como a 9.0 e a 34.0, sem anotar. |
| `53imphra` 6.2 e 18.2 | `AddJournalEntry(284994,QUEST)` | A mesma pergunta sobre o aparelho da 1.2, 2.3, 3.1 e outras, sem anotar. |
| `53malavo` 38.1 | `EraseJournalEntry` da 284999, 285000 e 285001, e `AddJournalEntry(285002,QUEST_DONE)` | Conta a morte da Ginafae como a 44.1 e outras seis, e so aqui a missao fica aberta. |
| `63glabs1` 11.0 a 11.2, 15.0 a 15.2 e 17.0 a 17.2 | `AddJournalEntry(285150,QUEST)` | As perguntas da 0.0, 0.1 e 0.2. A 15 e a 17 sao a primeira conversa do aasimar e do tiefling, que nunca passam pela 0. |
| `63glabs1` 11.3, 15.3 e 17.3 | `AddXP2DA("IW2EX14E")`, `DisplayStringNoNameDlg(LastTalkedToBy,295450)` e `AddJournalEntry(285151,QUEST)` | A mesma acusacao da 0.3. A fala 8 poe `SH_Demon_Guard` = 2, e a pergunta nao volta. |
| `63vese` 13.0, 25.0 e 26.0 | `AddJournalEntry(285215,QUEST)` | Aceitam o quebra-cabeca como a 11.0 e a 14.0. (A 25.0 e a 26.0 nao estavam na lista.) |
| `63vese` 24.1 | `SetGlobal("SH_Know_Vese","GLOBAL",1)` | A mesma pergunta da 0.1 e da 1.0; sem a marca, duas respostas do Cedrin (51.1 e 52.1) nao aparecem. |
| `63vese` 46.0 | `AddXP2DA("IW2EX14E")`, `DisplayStringNoNameDlg(LastTalkedToBy,296177)` e `AddJournalEntry(285189,QUEST)` | Denuncia o Cedrin como a 2.1. A fala 15 poe `SH_Turned_In_Cedrin`, e so se passa por uma. |
| `63vese` 48.0 | `EraseJournalEntry` da 285215 a 285219 e `AddJournalEntry(285220,QUEST_DONE)` | Encerra o assunto como a 42.0, e so ela fecha a missao. |
| `64orrick` 2.2, 6.1, 52.2 e 58.2 | `AddJournalEntry(284540,QUEST)` | A mesma pergunta da 7.0 (esta em conluio com a Legiao?), sem anotar. |
| `64orrick` 16.1 e 18.1 | `AddJournalEntry(284542,QUEST)` | Contam do ritual como a 13.2. Sem a experiencia: a 13.0 e a 13.1 ja a deram. |
| `bdsafana` 67.0, 69.0 e 71.0 | `AddJournalEntry(259700,INFO)` | Ela entra na equipe como na 24, 25, 36, 38, 51, 52, 53 e 59, sem anotar. |
| `bdsafana` 127.0 | `AddJournalEntry(259634,INFO)` | Ela entra na equipe sem anotar. CONFERIDO (02/01): fazer como a 73, a 74 e a 75, sem depender de ser a primeira vez: a 127.0 fica, e entra DEPOIS dela uma 127.1 com `Global("bd_safana_join","global",0)`, que anota a 259634. |

**Sem anotacao no jogo:** `63roga` 39.0. Com o sacerdote Eradru morto, a missao da Vylu termina (`SH_Help_Vylu` = 5) e fica aberta no diario; nenhum texto do jogo conta isso. Decisao da EET.

## Resposta igual que leva a fala errada (02/01/2027, so lido)

Varredura das respostas de mesmo texto e mesmo efeito que vao a falas diferentes: 51 grupos do Icewind Dale 2 lidos, pelo texto das falas de chegada (no Dragonspear, so as respostas sem condicao: 4 grupos, nenhum defeito). Um defeito:

| resposta | trocar | por que |
|---|---|---|
| `63newzam` 37.0 e 37.1 | `GOTO 18` por `GOTO 16` | "Muito bem, farei isso" e "Farei o que puder" respondem ao pedido de comida. Na 14.0 e na 14.1 levam a 16 ("Sou grato pela sua ajuda"), que anota a missao (285168); na 37 levam a 18 ("Eu nao sou um animal"), resposta a um insulto que ninguem fez, e a missao nao vai ao diario. Ja vem assim no dialogo importado (`iwd2_eet/dlg/63NEWZAM.d`), nao e do nosso mod. |

**Decisao da EET, `63newzam` 11.0:** a experiencia pode se repetir. Quem sai pela 0.3 e volta entra pela 34.0, que nao poe `SH_Talked_Zaem`; ela continua aberta e leva de novo a 9, 11 e ao premio. A mesma condicao da 10.0 fecha.

**Nao sao defeito:** `41zack` 17 (cada resposta tem condicao propria) e `41nate` 14 (fala sem porta de entrada: ninguem chega nela).

# Despedidas do ToB (25dialog), 01/01/2027

No ToB o motor usa o `25dialog.2da` no lugar do `pdialog.2da`. Pergunta: alguém tirado da equipe fica preso nela, só com a resposta "fique"?
Ferramenta: `ferramentas/despedidas_do_tob.py COPIA` (só lê, 2 s; saída 1 se alguém prender). Lido nas levas 20 e 21, mesmo resultado.

| Situação | Quantos | Quem |
|---|---|---|
| Sai sempre, fora e no plano de bolso | 47 | todos os demais |
| Preso | 0 | |
| Linha morta: turma do tutorial | 5 | TTXAN, TTBRAN, TTIMOEN, TTJAHEIR, TTMINSC. Há ficha com esses nomes; o diálogo de despedida não existe nem no BG2 comprado |
| Linha morta: Clara | 1 | OHHFAK: `****` também no BG2 comprado |
| Linha morta: ficha de teste | 1 | IDIOT01, igual ao comprado |
| Não chega ao ToB | 1 | BDCAELAR: sai da equipe no SoD (`bdaun` 34, 37 e 38), e a passagem para o BG2 (`k#telbgt`) manda `LeaveParty()` nela de novo |

**AR4000 e AR6200 só com "fique":** igual ao BG2 comprado, pessoa por pessoa. Fica. As duas linhas que diferem do comprado são nomes: IMOEN (sem despedida reconhecida nem lá) e XAN (lá era o do tutorial, aqui TTXAN).

**O caso da Mazzy (prova dos recrutas, semente 166):** a prova ia ao ToB na campanha do BG2, onde a despedida é a `MAZZYP`, que do capítulo 19 em diante só tem "fique". `provar_estresse_recrutas.py --campanha-do-tob` joga na campanha certa.

**Visto em partida (01/01/2027, 10h08 a 10h16, cópia da leva 20, AR5500, campanha do ToB, semente 166):** saída 0. 41 ordens em 10 pessoas, 45 trocas com a equipe cheia, nenhuma ordem dada com a janela presa.
Quatro saídas pedidas e as quatro aconteceram: Quayle, Mazzy, Yeslick e a Mazzy de novo, depois de ter voltado. As outras trocas são de quem cedeu o lugar na janela de equipe cheia. Uma semente, uma área: não é prova das 47 pessoas, que seguem só por leitura.

## Achado à parte, FECHADO sem conserto: dispensa da Caelar e da Clara em Icewind Dale
Nos diálogos `bdcaelar` (93 a 101) e `ohhfak` (55 a 63), a conversa de dispensa em Icewind Dale pede `PARTY_IN_ICEWIND_DALE` igual a 1 e diferente de 1 ao mesmo tempo: nunca abre. Nos outros 101 diálogos está certa.
Causa provável, lida no `iwd_eet_end/lib/_new_npc_iwd.tph` (linhas 115 e 132): o mod põe a condição "fora de Icewind Dale" uma vez no arquivo de despedida e outra no de equipe; nesses dois o arquivo é o mesmo, e a segunda vez pega a conversa recém-criada.

**Não se conserta, porque nenhuma das duas pode estar na equipe lá** (lido nas levas 20 e 21; não visto em partida):
- As cenas de ida (`idshcut1` e `iwshcut1`) só são chamadas pelo Maladernoth (`fciwdelm`, estados 18 e 39), que só é criado em `bg1001` (Icewind Dale 1, ainda no BG1) e em `ar0406` (Icewind Dale 2, com capítulo maior que 17).
- **Caelar:** só entra na equipe no fim do SoD (`bdcaelar` 63) e sai ali mesmo. No BG1 ainda não existe; em Athkatla já saiu.
- **Clara:** só é criada com capítulo menor que 17, e o roteiro dela (`ohhfak.bcs`) a tira da equipe e a destrói quando o capítulo passa de 16. Quando a porta de Athkatla abre, ela já não existe.
Se um dia a porta de Athkatla abrir antes do capítulo 18, a Clara volta a contar.

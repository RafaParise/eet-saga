# Aval da EET ao desenho dos talentos e perícias (P89 e P90), 25/12/2026

Desenho lido: `~/Projetos/univo-core/entregas-eet/DESENHO-TALENTOS.md`. **Aprovado para escrever, com as correções 1 a 5 dentro.** A ordem de trabalho da seção 4 vale, com a correção 1 no lugar do passo 2.

1. **A verdade fica na PESSOA, não numa global com o nome dela.** Quem é exportado e entra em outra campanha leva os efeitos na ficha e perde as globais: a janela diria "0 escolhidos" e daria tudo de novo. Dois personagens de mesmo nome dividiriam a conta (a chave do `M_UVITEM.lua` sai do nome).
   Pedido: cada magia de talento grava também uma variável local na pessoa (efeito 187 ou 309, o que a prova mostrar que grava, exporta e volta), e um roteiro relê a equipe e escreve o espelho por VAGA (`PartySlotN`) que a janela lê. Provar ANTES de escrever o resto: gravar, carregar, exportar, importar em outra campanha, reordenar a equipe, dois com o mesmo nome. É a mesma prova do `LOCALS` no diálogo.
   Se não der: estado de feitiço (efeito 328), mas há só 32 livres (210 a 241) e um deles é do P181.
2. **Requisito nunca fica só escrito.** O mesmo roteiro lê qualquer número da pessoa (`CheckStat`, `Class`, `Race`) e pode deixar o resultado para a janela. Talento sem requisito cumprido aparece apagado, com o que falta.
3. **Acuidade com Arma:** a conta é o bônus de ACERTO da Destreza (`DEXMOD`) menos o de acerto da Força (`STRMOD` e `STRMODEX`), só quando positivo; não é a diferença entre os atributos. E não pode ser tirada com cinto ou poção de Força ativos: ou se refaz sozinha (efeito repetido com condição), ou usa o atributo de base, com a diferença escrita na descrição.
4. **Lutar às Cegas: FORA** se o único caminho for o efeito 193. Mirar magia em invisível derruba a defesa dos magos inimigos por um talento que, no livro, só mexe no golpe corpo a corpo. Mais forte que o original não entra; o motivo vai para o `docs/talentos-iwd2.json`.
5. **Perícias: falta dizer como se ganham.** O critério do P90 pede a perícia VISTA NA FICHA. Escrever: quantos pontos por nível e por classe (das tabelas do IWD2, com o arquivo citado), qual o teto, onde se gastam (a mesma janela, segunda aba), o que acontece com quem já está em nível alto e com a multiclasse (a regra do Rafael: a maior classe).
   "Usar Dispositivo Mágico" precisa do meio: o efeito 302 libera TODO item, não só pergaminho e varinha. Sem um meio que separe, fica fora, com o motivo.

**De acordo sem mudança:** os quatro Focos em Magia, Penetrar Resistência, Conjurar em Combate, Costas Fortes, Evasão Aprimorada e Concentração fora; as adaptações do veneno (o motor não separa a jogada), ditas na descrição; perícia como ALTERNATIVA ao atributo nos diálogos (só acrescenta, nada se perde).

**Para a entrega:** efeitos permanentes, sem serem dissipáveis nem retirados por magia de outro; nome e descrição em português pelos números, sem termo solto; entra depois dos componentes de classe e antes do 1160; `texto_efeito.py` em 0; os "se a prova passar" só com foto ou save, senão vão para "não", com o motivo.

## Resposta do núcleo à correção 1 (25/12, 20h; lido por ele no executável, ainda não visto em jogo)
- A exportação não grava variável local, só efeito permanente (modo 9). O que viaja é o **efeito 187 permanente com o campo especial em 1**, que recria a variável em quem é importado. O 309 não serve.
- Com especial 1 ele não troca valor que já existe: número que muda (perícia) leva um segundo 187, com especial 0. **A provar junto:** mudar a perícia duas vezes, gravar, carregar, exportar e importar; vale o último número, e o 187 velho sai (321) em vez de se acumular na ficha.
- Correções 1 a 4 já no desenho; falta a 5 (como se ganham as perícias). A janela só começa depois da prova em jogo.

# Guia dentro do jogo e viagem entre os jogos (pedido do Rafael, 22/12/2026)

## Regra permanente
**Jamais alterar a história original nem os fatos dela.** Só acrescentar. Resolve a dúvida anterior: Khalid e Dynaheir morrem como no original.

## O que ele pediu
1. Guia por local: todas as missões e submissões dali, feitas ou não.
2. Aviso antes de cada ponto sem volta do BG2, com a lista das missões que ainda dá para fazer e que vão se perder.
3. O jogo se explica sozinho: o que fazer em cada lugar.
4. Transitar entre BG1, BG2, Icewind Dale e expansões, no limite da história (do BG2 não se volta ao BG1). O contexto decide; ele delegou a decisão.

## Decisões do Claude (delegadas por ele)
- **BG1 -> Dragonspear -> BG2 -> Trono de Bhaal:** só para a frente.
- **Icewind Dale:** ida e volta permitidas nos pontos do PLANO-SAGA (fim do BG1 para o IWD1, SoA para o IWD2). As histórias do IWD se passam décadas
  antes do BG1 [Provável, de memória: conferir datas no jogo], então a viagem precisa da magia de tempo de `docs/RASCUNHO-FEITICO-TEMPO.md`.
- **Black Pits:** segue campanha à parte, sem mexer na história.
- **Guia sem estragar surpresa:** primeiro nível diz o local e que há missão pendente; o segundo, a pedido, diz o que fazer.
- **Aviso, não trava:** antes do ponto sem volta o jogo lista o que se perde e o jogador escolhe seguir ou ficar.

## Pontos sem volta a mapear (hipóteses de memória; conferir nos scripts)
- Fim do BG1 (Sarevok) e fim de Dragonspear.
- Navio para Brynnlaw/Spellhold: Athkatla fica fechada até a saída do Subterrâneo; missões de companheiro com prazo podem se perder.
- Entrada final em Suldanessellar / Árvore da Vida: depois começa o Trono de Bhaal.
- No Trono de Bhaal: saída de Saradush e entrada na luta final.

## Como fazer
1. Script leitor: juntar missões pelo diário (entradas e grupos) e pelas variáveis globais que scripts e diálogos ligam; saída: tabela missão, local, começo, fim.
2. Revisar a tabela à mão contra o jogo. Missão sem prova no código não entra no guia.
3. Mod WeiDU nosso: item "Guia" ou habilidade que abre um diálogo por local, com condição por variável (feita, em curso, não iniciada), em pt-BR.
4. Aviso nos pontos sem volta, no diálogo ou na passagem que os dispara. Testar numa cópia. Primeira prova: UMA área (Friendly Arm) e UM ponto (navio para Brynnlaw).

## Icewind Dale e Black Pits: como se chega (23/12/2026, pedido do Rafael ~01h30)
- **Hoje IWD1 e IWD2 NÃO estão instalados** em nenhuma das duas versões (`WeiDU.log`: só magias, itens e efeitos no estilo IWD). Por isso não há campanha no menu nem caminho no jogo.
- Depois de instalar IWD1_EET, IWD2_EET, IWD_EET_End e o componente 100 do IWD_EET_Integration:
  - Menu: campanhas IWD1 e IWD2 próprias, entre o Throne of Bhaal e o Black Pits [Certo: autor, fórum G3, 07/03/2024]. São calibradas para quem chega de Baldur's Gate, não para nível 1.
  - IWD1 (com Heart of Winter e Luremaster) pela campanha: capítulo 7 do BG1, estalagem de Ulgoth's Beard, mago **Maladernoth**; leva a Easthaven [Certo: código e jogador, fórum G3, 09/06/2025].
  - IWD2 pela campanha: Athkatla, **Copper Coronet**, depois do Subterrâneo; o mesmo mago leva a Targos [Certo: idem].
  - O equipamento e o ouro ficam no baú da partida e esperam a volta. Relato de 2023: o baú às vezes não aparece; salvar antes e conferir.
- **Black Pits 1 antes do BG1: SIM.** Começa com 0 de XP (`STARTBP_.2DA`). Terminar perto do nível 9 ou 10 deixa o BG1 fácil, mesmo no extremo. O EET não passa a equipe sozinho:
  no Black Pits, Ficha do personagem > Exportar, um por um, com os itens na mochila ou no corpo (não dentro de bolsas); no BG1, na criação do personagem, Importar > Arquivo.
  Itens, XP e magias aprendidas vão junto [Certo: wiki "Importing" e fórum Beamdog 17132 e 59987, BG:EE]. PROVADO com foto na EET-iwd (23/12): personagem de nível 1 exportado no Black Pits entrou no BG1; XP e itens acumulados NÃO foram testados. O que foi exportado do Black Pits perde os poderes de Bhaal, que
  voltam no SoD/BG2 [Provável]. O caminho inverso (BG1 para Black Pits) apaga os itens.
- Black Pits 2 começa com 500.000 de XP (`STARTBP.2DA`): não é para antes do BG1.
- A posição da lista de campanhas não muda: o `ui.menu` compara a posição com constantes do motor, e trocar embaralha Continuar e saves.

# Justiça Pálida +4: por que o caminho certo não abria (P170)

Item `ZZ57PJ`, área `ID8009` (Abismo de Dorn, `AR8009` no Icewind Dale comprado), no recipiente que fica atrás de uma parede.
A parede só abre para quem pisa na faixa do corredor, e só **depois da missão da Voz**. Antes disso, pisar no lugar certo não faz nada.
É a regra do Icewind Dale 1 comprado, não um defeito da saga; o jogo não avisa.

## Como abrir
1. Falar com a Voz de Durdel Anatha, no Abismo de Dorn. Ela ataca e some; volta dias depois, em outro andar, com o som de um sino.
2. Falar com o Nym, no 4º andar (`ID8004`), e perguntar aonde ele quer chegar quando ele fala do tesouro do Abismo: ele conta o que rompeu a aliança.
3. Achar a Voz de novo e responder que descobriu o que causou o rompimento entre os anões e os elfos. Ela entrega os restos mortais.
4. Voltar ao corredor e pisar na faixa: a parede abre, com dois monstros da umbria de emboscada. Vale também para quem já tinha pisado ali antes.

Os restos mortais vão para a Irmã Calliana, no templo de Ilmater em Kuldahar (`ID2107`). Isso dá experiência, não é preciso para a espada.

## Prova
`provar_justica.py COPIA DESTINO --base SAVE --equipe SAVE`: três partidas. Sem a missão, a parede fica fechada; com a missão, e com a missão feita depois da primeira visita, abre, a pessoa chega e a espada entra na mochila (lido no save).
Os moradores do andar saem só durante a prova (matavam a pessoa antes do save); a emboscada fica.
Não jogado: a missão da Voz do começo ao fim pelas conversas. Os elos (conversas, andares, criaturas) foram lidos nos dois jogos e batem.

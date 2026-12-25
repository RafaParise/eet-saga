# Arremesso em toda loja, itens únicos sem repetição e a equipe em ordem cronológica (pedido do Rafael, 22/12/2026)

## O que ele pediu
1. Toda loja, em todos os jogos (o Black Pits também), vende facas, machados, martelos e lanças de arremesso, sem acabar.
2. Machado de duas mãos no jogo todo.
3. Item único não se repete, nem em loja nem caindo de inimigo, salvo quando a história diz que são vários. Genérico (+2 sem história) pode repetir.
4. Único do Black Pits que não foi comprado lá deve ser vendido em lojas do BG1 e do BG2.
5. A equipe segue a ordem cronológica dos jogos com o mesmo equipamento, biografia, experiência, nível, poderes, mortes e inimigo mais forte.

## Medido (só leitura) em `~/Jogos/EET-ptBR/eet`, 22/12 01h, SCS ainda instalando: `ferramentas/lojas_itens.py PASTA`
- 155 lojas, 51 estalagens, 36 templos, 12 tavernas, 56 recipientes.
- Vendem hoje (só lojas): adaga de arremesso 30, machado 39, martelo 1, lança **0**.
- Black Pits 1 (`bp*`): só machado comum (`ax1h04`), com o Devlin. Black Pits 2 (`ohb*`): só o `ohbsdwm` vende adaga e machado.
- Genéricos que já existem: adaga dagg05, bddagg04 (+1); machado ax1h04, bdax1h04 (+1), ax1h05 (+2); martelo bdhamm03, bdhamm04 (+1); lança
  sper04 (Azagaia). Falta criar: adaga +2, martelo +2, lança +1 e +2.
- Machado de duas mãos: o motor aceita. Já há um, `giafir2` (Machado de Batalha de Mauletar +2). Falta criar a linha genérica (comum, +1, +2, +3).
- Únicos do Black Pits que não aparecem em nenhum outro lugar lido: Manoplas de Esmagamento (brac19), Luvas da Cura (brac20), Capa da Bravura (clck30), Capa de
  Proteção Melhorada +2 (clck31), A Dorminhoca +2 (blun16), Clava de Ossos +2 (blun23). O resto dos 70 (BP1) e 91 (BP2) já existe em outro ponto.
- "Único" é palpite do script: nome identificado diferente do comum. Dá 844 itens, 301 em mais de um lugar, e pega genérico com nome bonito
  (Capa de Proteção +1, Braçais de Defesa) e item técnico de criatura. Precisa de lista revisada. Não lê ainda o que scripts e diálogos entregam.
- Mais de um lugar não prova repetição: as versões por nível do mesmo personagem contam várias vezes.
- Baltazar: `balth.cre` não traz anel de fogo nesta instalação (traz um sorteio de tesouro, rndtre05). Os 5 anéis não foram confirmados.

## Como fazer (mod WeiDU nosso, com desfazer, provado numa cópia)
- **Lojas:** acrescentar a TODAS as de tipo "loja" os genéricos comuns, estoque infinito; +1 e +2 em estoque limitado e só nas que já vendem arma mágica.
  Suposição: taverna, estalagem e templo ficam fora (só entra a estalagem que já vende arma).
- **Repetidos:** tirar da LOJA antes de tirar de inimigo; item de missão nunca se mexe. Cada corte numa tabela, com motivo.
- **Black Pits -> BG:** é campanha à parte no EET, com partida própria: o jogo não sabe, no BG1, o que foi comprado lá. Dá para vender os 6 que faltam em lojas do
  BG1/BG2 sempre; "só os não comprados" exige levar a informação de uma partida à outra [a pesquisar].
- **Ordem de instalação:** depois dos mods de itens e do CDTweaks, antes do EET_end; conferir em relação ao SCS.

## Continuidade da equipe
- BG1 -> Dragonspear -> BG2 -> Trono de Bhaal é uma partida só no EET, o que deve preservar experiência, mortes e inimigo mais forte [Provável: provar com jogo novo].
- A verificar no código do EET: o que acontece com equipamento e companheiros nas passagens (a masmorra do Irenicus muda o grupo).
- Conflito com a história: Khalid e Dynaheir morrem no começo do BG2. Manter a equipe idêntica exigiria reescrever isso. DECISÃO DO RAFAEL.
- IWD1/IWD2 e Black Pits: ver `docs/PLANO-SAGA.md`; no Maladernoth a equipe viaja e os itens ficam no baú da partida, ao contrário do pedido "mesmo equipamento".

## Feito em 22/12/2026: `mods/univo_eet` (provado numa cópia, NÃO instalado)
- Componente 100: adaga, machado, martelo e lança (azagaia) comuns, sem fim, nas 150 lojas que vendem algo (todos os jogos e o Black Pits). +1 (4 lotes de 10) só onde
  já se vende arma +1; +2 (2 lotes de 10) só onde já se vende +2. Criados: adaga, machado e martelo +2, azagaia +1 e +2. Os +2 não voltam à mão.
- Componente 200: Machado de Duas Mãos comum, +1, +2 e +3, só em loja de arma. 1d12 (corte), velocidade 9, Força 14, proficiência Machado.
- Prova: `python3 ferramentas/provar_univo_eet.py` = 150 lojas, 9 itens, 0 erro; desinstalar devolve o override idêntico. Foi sobre a foto de ANTES do SCS.
- NÃO provado: ver no jogo o desenho do machado no corpo (usa o da alabarda) e o ícone; comprar e arremessar de verdade.
- Suposições a confirmar com o Rafael: livraria e loja de poção também vendem arremesso ("toda loja", ao pé da letra); dano 1d12.
- Falta deste pedido: ver a seção seguinte e os 6 únicos do Black Pits.

## Únicos repetidos, lendo também scripts e diálogos (22/12/2026, só leitura): `ferramentas/unicos_repetidos.py PASTA`
Medido em `~/Jogos/EET-ptBR/eet` com o SCS ainda instalando: repetir a medida no fim. 700 nomes "únicos"; 204 em 2 ou mais lugares da saga.

**O que PARECIA repetição e não é** (conferido no código; o leitor já desconta):
- `bd0120`, `bdintro`, `bdgear`: só para personagem criado direto no Dragonspear (`SOD_fromimport` = 0; o EET põe 1 na passagem).
- `bag19` a `bag30`: kit de quem começa direto no Trono de Bhaal.
- `bdsodimp`: tira da equipe 11 itens do Dragonspear e os recoloca em áreas do BG2. É o mesmo exemplar.
- `ohimport`: se a equipe trouxe do BG1 (ex.: Lâmina de Suryris), o jogo tira a cópia do BG2 (loja do Ribald, recipiente). O original já evita a repetição de alguns.

**O que continua na lista e fica como está** (leitura do Claude, a confirmar caso a caso): símbolos sagrados de classe e itens de companheiro (o mesmo exemplar
por dois scripts), Kangaxx (duas formas da mesma criatura), recompensa OU roubo do mesmo dono (Aran, Solaufein, Gorlum), equipamento drow e uniformes de grupo,
e genéricos com nome bonito (Braçais de Defesa, Cajado de Golpe, Traje do Arquimago, Anel do Druida).

**Repetição de verdade, com cópia em loja** (loja -> outra fonte). Candidatos ao corte:
| Item | Arquivo e loja | Também em |
|---|---|---|
| Amarradora de Sepulturas +2 | dagg04: ohngduke | Krystin, Tellan (BG1) |
| Amuleto de Diorito | amul17: ulgoth | ar2101, Minsc |
| Anel de Senso de Perigo | ring36: bdwaizah | ar0413 |
| Arauto +3 | sw2h07: uddrow23 | Eric Vanstraaten |
| Arco de Tansheron +3 | bow15: trmer02 | Catti-Brie |
| Armadura de Couro de Karajah | leat09: ribald | bg0514 |
| Armadura de Enkidu +3, Botas do Gárgula, K'logarath +4 | plat21, boot12, ax1h16: amsmug02 | Carras (mesmo lugar: ver se é o dono da loja) |
| Capa do Lich, Escudo de Kazrah +4 | ohbclck1: ohnimim; ohbshld1: ohnhuegr | oh8100 |
| Colar da Forma Estável | amul24: bdnazram | ar0705 |
| Coração do Golem +2 | dagg03: ohngduke | Arkanis, Hentold, Marek, Vaelasa |
| Espada Flamejante +1 | sw1h53: bernard, bernard2 e ribald | (duas lojas) |
| A Foice do Exército +1 | xbow06: bernard, bernard2 e taerum | (duas lojas) |
| Adaga de Veneno +2 | misc75: ohngduke e taerum | (duas lojas) |
| Funda da Pontaria Certeira +1 | slng11: stoblack | bg0104 |
| Lâmina de Suryris +2 | halb03: ribald | Zhalimar, Guarda de Shar |
| Matador de Corações +3 | bow10: ribald3 | ar1202 |
| O Vencedor | ring20: ribald | Denak |
| Pedra Ioun Rosa Empoeirada | helm19: bdnazram | plantada em AR1512 |
| Presente da Paz | helm04: ohnhuegr | ar0412, Droth, Khalid, Maferan |
| Presente de Talos | boot05: bdpolvi, kpchap01, temlath | Mulahey, Minsc, Tokcre |
Espada de Balduran (sw1h18 / wa2s1h) é CRÍTICA e são dois itens diferentes com o mesmo nome: não mexer.

**Como cortar (componente 300 do `univo_eet`, ESCRITO e provado numa cópia, não instalado):** o mesmo método do original. Enquanto a equipe NÃO tem o item, a loja continua vendendo; quando passa a
ter, um script tira a cópia (`PartyHasItem` -> `RemoveStoreItem`, uma vez por item). Ninguém perde item que não achou, nada muda em inimigo ou missão.
Limites: quem vendeu ou largou o item antes de o script ver pode achar outro; quem compra na loja ainda pode ver o inimigo largar o dele.
Área: o próprio jogo já usa `RemoveStoreItem` no script global (`baldur.bcs`, loja do Taerom), sem depender da área da loja. Falta ver em jogo.
Entraram 20 itens (`mods/univo_eet/lib/unicos.baf`) nos 3 scripts globais (`baldur`, `baldur25`, `bdbaldur`). Ficaram FORA os 3 do Carras (Armadura de Enkidu, Botas
do Gárgula, K'logarath): `amcarras`, em AR5504, é o dono da loja `amsmug02`; é o mesmo exemplar.

## Passagem do Dragonspear ao BG2 no EET (lido no código, 22/12/2026)
- Os itens da tabela `K#IMPORT.2DA` e das tabelas `IMPORT01` a `03` vão com o protagonista (bolsa `K#IMPORT`). O RESTO de toda a equipe não é destruído: vai para o
  recipiente INVISÍVEL `K#ImportContainer`, em `AR0602` (masmorra do Irenicus), e o ouro fica na variável `K#ImportGold`. Fonte: `EET/docs/Modder's Notes.html`.
- Logo, o "mesmo equipamento" do pedido 5 é possível por acréscimo: devolver esse recipiente à equipe. DECISÃO DO RAFAEL: quando devolver. Sugestão: depois de sair da
  masmorra, porque o original quer a equipe desarmada lá dentro, e o começo do BG2 perde a dificuldade se ela já sair armada.
- Com o equipamento devolvido, o corte de repetidos passa a valer ainda mais (o que veio do BG1 está à venda no BG2).
- Companheiros: migram os que estiveram na equipe, pelo sistema do próprio EET (`EET_NPC_TRANSITION`). Falta ler a lista de quem migra.

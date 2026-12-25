# Rascunho: "O Feitiço do Tempo" (mod narrativo, só diálogo e diário) — para o Rafael aprovar

> **ATENÇÃO (19/12, 6ª sessão do Claude): este rascunho CONFLITA com o mod que será instalado.** O IWD_EET_End já leva a equipe
> ao Norte por um mago dele, Maladernoth, em Ulgoth's Beard (BG1) e em Athkatla (SoA), e a equipe deixa TODOS os itens no baú da
> partida. Aqui o mago é "Maelor Vane", a partida é em outro lugar, o pescador comenta "armaduras" e a volta traz "itens". A tabela
> de gatilhos abaixo (BG0125/FCSODTRN) é de uma versão que o instalador não usa. Ver o "Achado CORRIGIDO 2" no `PLANO-SAGA.md`.
> Só reescrever depois da pergunta 3: (a) usar Maladernoth como está, (b) trocar as falas dele pelas nossas, mantendo mago e lugar.

19/12/2026. Rascunho do combo `aulas` (IA gratuita), revisado pelo Claude Code. Não muda item, magia, monstro nem XP.
Vale se a resposta à pergunta 3 do `PLANO-SAGA.md` for (a) ou (c): a mesma equipe viaja ao IWD (o código do Tipun já faz a viagem).

## O que o Claude corrigiu no rascunho da IA
- A entrada 2 era "na morte de Irenicus, em Suldanessellar". Não dá: o fim do SoA leva ao inferno e direto ao ToB, sem
  volta a Amn, e o IWD2_EET entra "no fim do SoA", ANTES disso [Certo: README do IWD_EET_Integration, citado no PLANO].
  Agora o gatilho é o ponto de entrada do próprio IWD2_EET, a confirmar no código (tarefa 2 do Duet).
- Belhifet "no topo de Easthaven": a luta final é sob Easthaven, no fim do capítulo 6 [Provável: de memória, CONFERIR].
- O mago misturava "tu" e "você" na mesma fala: agora usa só "você".
- [CONFERIR] fica onde há cânone não conferido (datas, lugares, nomes oficiais).

## Onde cada texto entra (conferido no código do Tipun em 19/12, 5ª sessão; ver o achado no `PLANO-SAGA.md`)
| Momento | Gatilho no código | Onde o texto entra |
|---|---|---|
| Entrada 1 | transição BG1→SoD reescrita pelo IWD_EET_End (`FCSODTRN`, cenas `BDSODTRN`/`BDSODTR1`) leva à área-ponte `ID0000` | cena/diálogo na `ID0000`, antes do `IDTO1006` [Provável: as cenas BDSODTR* não foram lidas] |
| Chegada | `IDTO1006` (área `ID1006`, mestra `ID1000`) | diário ao chegar |
| Retorno 1 | `IWDEET_IWD1_COMPLETE` e `IWDEET_HOW_COMPLETE` = 1, depois `IDTOEET` (cura, devolve itens, volta a `BG2700`) | diálogo antes do `IDTOEET` |
| Entrada 2 | área-ponte `IW0000` (ramo `IWDEET_SOA_COMPLETE`), no fim do SoA | cena na `IW0000` |
| Retorno 2 | `IWTOEET` (cópia do `IDTOEET`) | diálogo antes dele |

## 1. Resumo
Depois da queda de Sarevok, o mago Maelor Vane tenta uma vidência através dos anos para estudar a herança de Bhaal do
protagonista. O feitiço colapsa e lança a equipe cerca de 90 anos ao passado, em Easthaven, no Vale do Vento Gélido.
Derrotado Belhifet, a equipe volta ao quarto de Maelor, onde só se passaram quatro dias, e segue para a crise de Dragonspear.
Anos depois, em Amn, um eco do mesmo feitiço puxa a equipe de novo, desta vez ao porto de Targos, umas seis décadas antes
do presente. Resolvida a crise do Norte, ela volta a Amn no mesmo instante em que partiu, com memórias, níveis e itens.

## 2. Entrada 1 (Portão de Baldur, depois de Sarevok)
**Local:** aposentos de Maelor Vane, na cidade baixa.

**Maelor Vane:** O sangue do Senhor do Assassinato ainda arde em você, herói do Portão. Meu ritual não busca poder, só visão:
olhar através dos anos e entender a semente que Bhaal plantou na sua carne.

**PROTAGONISTA:**
- *1A:* Prossiga, Maelor. Se isso trouxer respostas sobre a minha maldição, eu aceito o risco.
- *1B:* Magia do tempo é arrogância pura. Diga o que pretende antes de começar seus cânticos.

**Maelor Vane:** Fique imóvel no centro do círculo. O fluxo dos anos é um rio calmo, se ninguém se debater... Pelos deuses,
a correnteza! O seu sangue está puxando o feitiço para trás!

**PROTAGONISTA:**
- *2A:* Rompa o círculo! O chão está se desfazendo!
- *2B:* O que você fez, Maelor? Para onde estamos sendo arrastados?

**Maelor Vane:** A âncora cedeu! Não consigo deter a dobra! Escutem: se caírem no passado, guardem silêncio. Ninguém pode
saber que vocês vêm de outra época, ou o fio do tempo se rompe de vez!

*(Um clarão branco engole o quarto.)*

## 3. Chegada a Easthaven
**Local:** margem do lago, sob nevasca [CONFERIR: nome do lago de Easthaven].

**Pescador:** Pela Senhora do Gelo [CONFERIR], de onde vocês saíram? Essas armaduras não são das Dez Cidades... nunca vi aço
trabalhado desse jeito.

**PROTAGONISTA:** Viemos do sul e a tempestade nos pegou. Tome estas moedas e me diga onde fica a estalagem.

**Pescador:** Moeda do Portão de Baldur? E esse rosto cunhado... esse duque nem nasceu, forasteiro. Guarde isso antes que
a milícia ache que é dinheiro falso.

## 4. Retorno 1 (depois de Belhifet)
**Local:** aposentos de Maelor Vane.

*(O ar estala com cheiro de raio e cinza. A equipe reaparece sobre as runas queimadas.)*

**Maelor Vane:** Pelos Nove Infernos! Vocês... caíram do teto!

**PROTAGONISTA:** Cruzamos a Espinha do Mundo e vencemos o demônio Belhifet sob Easthaven [CONFERIR]. Quase morremos congelados.

**Maelor Vane:** O Vale do Vento Gélido? Faz só quatro dias que vocês sumiram no clarão! A tinta dos meus relatórios mal secou!

**PROTAGONISTA:** Nossos corpos carregam meses de luta e cicatrizes de verdade, Maelor. Seu erro quase nos custou a vida.

**Maelor Vane:** O tempo se fechou em volta da sua centelha divina e trouxe vocês quase ao ponto de partida. Mas descansem
depressa: no palácio ducal só se fala de uma mulher chamada Caelar Argent e da cruzada dela ao norte.

## 5. Entrada 2 (fim de Shadows of Amn) e Retorno 2
### Entrada 2
**Local:** [CONFERIR: o ponto de entrada do IWD2_EET].

**Maelor Vane (imagem ilusória):** Ouça! O selo que pus na sua alma depois da primeira viagem está rachando!

**PROTAGONISTA:** Maelor? Você nos seguiu até Amn?

**Maelor Vane (imagem ilusória):** Não sou eu que puxo vocês, é o eco! O primeiro feitiço deixou um resto, e o seu sangue
divino o acordou de novo!

**PROTAGONISTA:** O ar cheira a mar gelado outra vez. Não consigo resistir à corrente!

**Maelor Vane (imagem ilusória):** As correntes apontam para o porto de Targos, umas seis décadas atrás! Lembrem a regra:
nem uma palavra sobre o futuro a quem vive no passado!

*(A equipe se desfaz em luz fria.)*

### Retorno 2
**Local:** o mesmo ponto de Amn de onde a equipe partiu.

*(A equipe reaparece com as armas sujas do Norte.)*

**Maelor Vane (em pessoa):** O clarão passou! Vocês mal piscaram e o portal os devolveu!

**PROTAGONISTA:** Salvamos Targos e desfizemos a Legião da Quimera, a dos gêmeos meio-demônios [CONFERIR].

**Maelor Vane:** E para Amn não passou um segundo. O sol nem mudou de lugar.

**PROTAGONISTA:** Guardamos o segredo e trouxemos o que ganhamos no gelo. Se a sua magia nos puxar de novo, Maelor, você paga.

**Maelor Vane:** Você não vai precisar temer isso, Filho de Bhaal. O eco gastou a última força.

## 6. Diário
- **Partida 1 — O feitiço de Maelor.** Aceitei o ritual do mago Maelor Vane para sondar a origem da minha centelha divina. O
  feitiço colapsou e nos arrancou do presente. Ele nos avisou: nunca revelar de onde viemos.
- **Chegada — Perdidos no passado.** O feitiço nos jogou nas margens geladas de Easthaven, quase um século antes do nosso
  tempo. Ninguém reconhece nossas moedas. Precisamos atravessar este inverno sem mudar o que está por vir.
- **Volta 1 — O retorno ao Portão.** Belhifet foi derrotado e a fenda nos devolveu ao quarto de Maelor. Para nós passaram
  meses; para ele, quatro dias. Trouxemos o aço e as lembranças, e a cruzada de Caelar Argent já bate à porta da cidade.
- **Partida 2 — O eco.** Um resto do feitiço de Maelor acordou no meu sangue. O redemoinho se abriu de novo e nos lançou
  décadas para trás, às muralhas de madeira de Targos. A regra continua: silêncio sobre a nossa época.
- **Volta 2 — Fim do ciclo.** A ameaça sobre Targos acabou e voltamos a Amn no mesmo instante da partida, com níveis,
  feridas e equipamento. Maelor garante que o laço do tempo se rompeu de vez.

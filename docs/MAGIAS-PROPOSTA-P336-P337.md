# Proposta com fonte: as magias que perdem (P336) e as 15 adivinhações (P337)

Sessão da telemetria, 29/12/2026. **Proposta: nada aqui está instalado nem visto em partida.** Medido por leitura na cópia `_prova-virtude` (leva 6d; medidor repetido na leva 7, 32768cf); os números das contas são média de dado, com o golpe acertando.
Critério: dar à magia fraca o que o livro dá a ela; não cortar a outra. Onde a conversão é nossa, está escrito "conversão nossa".

## Fontes

| Sigla | Fonte |
|---|---|
| PHB | Player's Handbook, 2ª edição, pela página da wiki `adnd2e.fandom.com/wiki/NOME` (a página do livro vai em cada linha) |
| WSC, PSC | Wizard's Spell Compendium e Priest's Spell Compendium, pela mesma wiki |
| MM | Monstrous Manual, 2ª edição (TSR 2140), verbetes "Elemental" e "Genie" |
| SRD 5 | System Reference Document 5.2.1, oficial: `media.dndbeyond.com/compendium-images/srd/5.2/SRD_CC_v5.2.1.pdf` |
| SRD 3.5 | `d20srd.org/srd/classes/druid.htm`, tabela "The Druid" |
| BG3 | `bg3.wiki`, página da magia (wiki de jogadores, não é a editora) |
| IWD2 | descrição do próprio jogo, arquivos `SPPR210Z` e `SPWI712Z` |

## Parte 1: as magias com sinal forte

O medidor acusava 8. Entram mais 3 arquivos com o mesmo defeito da Barreira Menor: a do mago e as duas da Barreira Elemental.

| Magia | Hoje | O que a fonte diz | Proposta |
|---|---|---|---|
| Dissipar Magia (`spwi326`) | igual a Remover Magia, mas pega também a equipe | PHB 191: tira magia de quem estiver na área | **Não mudar: o medidor errou.** Pegar a equipe é a utilidade dela: solta aliado enfeitiçado, confuso ou preso, e desfaz armadilha mágica. Remover Magia não faz nenhuma das duas. Motivo gravado no `.json` |
| Elemental do Ar (`spwi621`) | golpe 1d20 (média 10,5); o de 12 Dados anda a 7, a Terra a 10 | MM: 2 a 20 de dano, voo 36 contra 6 da Terra; redemoinho de 2d8 em todos no cone, mata quem tem menos de 3 Dados | Golpe 2d10; redemoinho; mais rápido que a Terra (abaixo) **Feito (parte 9).** |
| Elemental da Água (`spwi633`) | usa a arma do Ar (`b1-20m4`, 1d20) | MM: 5d6, menos 1 por dado fora d'água. SRD 5: resiste a fogo e ácido; Engolfar, 4d8+4 e prende | Golpe próprio; 50% contra fogo e ácido; Engolfar (abaixo) **Feito (parte 9).** |
| Invocar Djinn (`spwi718`) | 59 de vida, golpe 2d8, 6 magias e imune a veneno | MM: redemoinho uma vez por dia, 2d6 por rodada de contato; +4 nas salvaguardas contra gás e ar | Redemoinho e o +4. Vida e golpe ficam: já são os do livro ou melhores **Feito (parte 9).** |
| Armadura (`spwi102`) | só no próprio mago | PHB 170: alcance toque, 1 criatura, sem efeito em quem já veste armadura | Poder lançar em outro. **Feito (2290 parte 2, 29/12): 13 de 13 em partida.** O livro diz "sem efeito em quem já veste armadura"; o motor fica com a melhor das duas, então quem veste couro (CA 8) passa a 6 e malha ou placas não mudam. O texto do feitiço diz isso |
| Aliado da Natureza VII e VIII (`sppr740`, `sppr741`) | no mesmo 7º círculo do IX, que ganha dos dois em tudo | SRD 3.5: o druida ganha o 7º círculo no nível 13, o 8º no 15 e o 9º no 17 | Uma forma para cada, pela regra do SRD 3.5 (1, 1d3 ou 1d4+1 criaturas): VII 2 a 5 animais, VIII um elemental maior ou 2 a 3 comuns, IX um ancião. **Feito (parte 10, 77e676e).** |
| Barreira Menor (`sppr223`, `spwi232`) | 20% contra fogo e frio comuns; nada contra o fogo e o frio **mágicos** (efeitos 84 e 85) | IWD2: "4/- fire and cold resistance", sem separar mágico de comum | Somar 84 e 85, +20 cada. Dizer no texto que soma com Resistir ao Fogo/Frio |
| Barreira Elemental (`sppr749`, `spwi731`) | 75% nos quatro tipos comuns; nada contra fogo e frio mágicos | IWD2: 15/- a ácido, fogo, frio e eletricidade | Somar 84 e 85, +75 cada. É defeito, não equilíbrio |

### Elementais: a conta

Dano médio por rodada, com o golpe acertando e o alvo falhando quando não se diz outra coisa:

| Elemental | Hoje | Proposto |
|---|---|---|
| Terra (4d8) | 18 | 18, não muda |
| Fogo (3d8 e 1d6 de fogo) | 17 | 17, não muda |
| Ar, 1 inimigo | 10,5 | 10 |
| Ar, 2 inimigos | 10,5 | 14,5 |
| Ar, 3 inimigos | 10,5 | 19 |
| Ar, 5 inimigos | 10,5 | 28 |
| Água, alvo que passa metade das vezes | 10,5 | 14,9, e prende |

- **Ar:** metade das rodadas 2d10 (11), metade redemoinho de 2d8 (9) em cada inimigo. O dano é do MM. A cadência é a do SRD 5 (recarrega com 4 a 6 no dado, perto de rodada sim, rodada não), porque o MM não dá uma: **conversão nossa**. O MM leva um turno para formar o redemoinho; não cabe numa luta e fica de fora. "Mata quem tem menos de 3 Dados" fica, com a salvaguarda contra sopro que o MM dá ao Djinn.
- **Ar, velocidade:** o livro dá 36 contra 6. Feito: o dobro da Terra, **conversão nossa**; o motor anda em passos inteiros, e 1,5 vez dava no mesmo que ela (medido em partida).
- **Água, golpe:** 5d6 com menos 1 por dado (mínimo 1 em cada) dá média 13,3. O motor não faz mínimo por dado; 3d8 (13,5) é o mais perto, **conversão nossa**.
- **Água, Engolfar:** 4d8+4 (22), metade se passar, mesma cadência. Quem falha não anda e leva -4 no acerto e na armadura por 1 rodada. O livro diz "Restrained" (desvantagem); o -4 é **conversão nossa**.
- Resultado: Terra é a melhor contra um inimigo só, Ar contra grupo, Água para prender e contra fogo, Fogo contra quem não resiste a fogo. Nenhuma ganha em tudo.

### Djinn

O medidor não conta as magias de quem é invocado, e aqui elas pesam: o roteiro dele usa Proteção contra Armas Mágicas e Globo de Invulnerabilidade; o Efreet não tem defesa nenhuma. Então "perde em tudo para o Efreet" **não vale**. Continua fraco perto dos elementais do 6º círculo (59 de vida contra 96, 128 ou 192), e é isso que o redemoinho corrige.

### Aliados da Natureza

- Proposta: fica só `sppr740`, com três faixas. Até o nível 14 chama a lista de hoje do VII; 15 e 16, a do VIII; 17 ou mais, a do IX. `sppr741` e `sppr742` saem da lista de aprender; as criaturas e listas ficam.
- Preço: dois nomes a menos no livro do druida, e o pedido P93 trouxe todas as do Icewind Dale 2. Por isso não decido.
- Se a resposta for não: ficam as três, e o medidor continua acusando VII e VIII, com o motivo escrito.
- **Nível dos elementais, conferido:** `uvmear16` com 11 e `uvmear24` com 16 vêm assim do Icewind Dale 2 original (`00sear16` e `00sear24`). Não é defeito nosso; fica.

### Barreira Menor: por que não subir o número

4 pontos por golpe valem 100% de 1d6 de fogo, 23% de 5d6 e 11% de uma bola de fogo de 10d6. Os 20% de hoje são generosos no golpe grande e curtos no pequeno; não há porcentagem certa. O que a salva é somar: os dois efeitos são do tipo cumulativo, então Resistir (50) mais Barreira (20) dão 70%. Lido no arquivo; ver em partida.

### Limite conhecido do motor: anel e poção com a Barreira ainda curam (P340)

- Medido em partida (29/12/2026), 100 de dano de fogo: Barreira Elemental com o anel `ring27` ou com a poção `potn02` (50% cada) soma 125% e **cura 25**.
- Teto geral de 100 não dá com o efeito "fixar o valor". No save, a Proteção contra o Fogo do mago (`spwi319`) fixa 100 e a Barreira soma 75 por cima, lançada antes ou depois: o total bate nos 127 que o motor guarda e **cura 27**. O motor fixa primeiro e soma depois, seja qual for a ordem.
- Decisão (EET e telemetria, 29/12): anel e poção ficam como estão, que é como o jogo original faz. Entre magias, o 2290 parte 1c resolve: contra cada dano vale a maior.

## Parte 2: as 15 adivinhações

O P337 pede que cada uma mude uma luta **ou** mostre uma informação verdadeira que o jogo não mostrava. Cinco já mudam a luta (`spwi322`, `spwi515`, `spwi609`, `sppr505`, `spwi935`) e quatro já informam (`spwi110`, `sppr205`, `spwi424`, `sppr415`). As outras seis precisam de trabalho.

| Magia | Hoje | Proposta | Fonte |
|---|---|---|---|
| Detectar Invisibilidade (`spwi203`) | um instante só | Dura 5 rodadas por nível: a cada rodada revela de novo, e o mago pode mirar em quem tem Invisibilidade Melhorada (efeito 193) **Feito (2290, c712b8b, 29/12): provado em partida** | PHB 182: 5 rodadas por nível. BG3: enquanto dura, quem se aproxima invisível pode perder a invisibilidade |
| Conhecer Alinhamento (`spwi208`) | brilho de 3 cores por 30 s | Escreve na tela o alinhamento inteiro, com o nome da ficha do jogo. Salvaguarda como hoje **Feito (2290, parte 14, 30/12): escrito e testado com o WeiDU; falta a partida** | PHB 185: lê a aura; com uma rodada só, sabe apenas de lei e caos |
| Conhecer Alinhamento (`sppr209`) | brilho de um instante | O mesmo texto **Feito (2290, parte 14, 30/12): escrito e testado com o WeiDU; falta a partida** | PHB 261: "exactly read the aura" |
| Detectar o Mal (`spwi202`) | brilho de um instante | Dura 5 rodadas por nível e escreve a força do mal: fraco, moderado, forte ou esmagador **Feito (2290, c712b8b, 29/12): provado em partida** | PHB 182: duração e graus |
| Detectar o Mal (`sppr104`) | brilho de um instante | O mesmo, por 1 turno mais 5 rodadas por nível **Feito (2290, c712b8b, 29/12): provado em partida** | PHB 253: duração e graus |
| Clarividência (`spwi301`) | mostra o mapa | Além do mapa, por 1 rodada por nível o mago vê ao vivo um lugar **já explorado**, com as criaturas (efeito 239, tipo 0) **Feito (2290, parte 12, ab6be9c, 29/12): provado em partida; o mapa vem 1 s depois, para não fazer o serviço da Visão de Longa Distância** | PHB 190: vê o que está à vista de um lugar conhecido, 1 rodada por nível |
| Visão de Longa Distância (`spwi424`, `sppr415`) | vê lugar **não** explorado, com criaturas | Não mudar. Com a Clarividência acima, cada uma tem o seu uso | sem página na 2ª edição |
| Visão Verdadeira do sacerdote (`sppr505`) | derruba ilusão a cada rodada | Escrever também, uma vez, ao lançar, o alinhamento dos inimigos visíveis na área **Feito (2290, parte 14, 30/12): escrito e testado com o WeiDU; falta a partida** | PHB 231: a versão do mago "unlike the clerical version" não mostra alinhamento |
| Visão Verdadeira do mago (`spwi609`) | derruba ilusão a cada rodada | Não mudar | PHB 231 |
| Oráculo (`spwi515`), Detectar Ilusões (`spwi322`) | derrubam ilusão de uma vez | Não mudar | sem página com este nome e círculo |
| Olhos do Carrasco (`spwi935`) | +4 no acerto e no crítico | Não mudar | Icewind Dale 2 |
| Achar Armadilhas (`sppr205`) | revela, e dá cinco tentativas de desarmar | Não mudar | PHB 260 |
| Identificar (`spwi110`) | um objeto | Não mudar o efeito; é informação por natureza. O livro dá 1 objeto por nível: fica de reserva | PHB 175 |

- **Graus do mal:** o livro dá os nomes, não a tabela. Proposta por nível da criatura: 1 a 4 fraco, 5 a 9 moderado, 10 a 15 forte, 16 ou mais esmagador. **Conversão nossa.**
- **Não estragar surpresa da história (resolvido em 30/12/2026, com o sim do Rafael):** a lista de quem a história disfarça não é precisa. A Conhecer Alinhamento original já denuncia o mau pela cor do brilho (efeito 115): o texto só acrescenta a ordem e o caos. A Visão Verdadeira escreve só em quem já é inimigo declarado (EA 255) e está visível.

### Reserva: efeito de luta para as que só informam

O Rafael pediu "úteis em combate". Conhecer Alinhamento e Detectar o Mal não têm número de luta na página delas. O livro tem irmãs da mesma escola que têm:

| Magia do livro | Número |
|---|---|
| Foresight, sacerdote 1º (Powers & Pantheons; PSC 1) | contra UMA criatura, que tem salvaguarda: +4 na armadura e nas salvaguardas de área, 1 rodada por nível |
| Unfailing Premonition, sacerdote 3º (Spells and Magic 170) | +2 na armadura e nas salvaguardas; 25% de perder a ação da rodada |
| Foresight, mago 9º (PHB 247) | +2 na armadura, não é surpreendido |
| Detect Enemies, sacerdote 2º (PSC 1) | ladrão que se prepara para o golpe pelas costas fica com metade da perícia |

Emprestar o número de uma para a outra seria **conversão nossa**; o caminho limpo é entrar como magia nova. Decisão da EET.

## O que falta provar em partida, se for aceito

1. Redemoinho e Engolfar pela inteligência da criatura: usam sozinhos, na cadência, sem ferir a equipe.
2. Efeito 193 no mago contra Invisibilidade Melhorada; o pulso não derruba a invisibilidade da equipe.
3. Efeito 239 tipo 0. A documentação dele (IESDP) avisa que não funcionava no Dragonspear 2.5; **medir antes de prometer**. Medido em 29/12: funciona nesta versão, recusa lugar não explorado e acaba no prazo (`provar_ver_longe.py`).
4. Resistir mais Barreira dando 70%, e o fogo mágico passando a respeitar a Barreira.
5. Armadura lançada em aliado sem armadura e em aliado com armadura.
6. O texto do alinhamento, com alvo que passa e que falha na salvaguarda.

## Ainda não lidas

Nenhuma, desde 30/12/2026. As 48 com sinal estão na parte 11. As 389 "sem sinal, não lida" foram lidas na leva 16: `magias_que_valem.py` diz o papel de cada uma no círculo dela (o que só ela faz, ou no que passa de todas as que fazem o mesmo), e as que ficaram sem papel têm motivo escrito à mão.

## Parte 11: as 55 "a decidir", lidas contra o livro (29/12/2026)

Do inimigo nada muda. Provado em partida, 26 de 26 (`ferramentas/provar_do_livro.py`).

### 1. Conserto com fonte (proposta; do inimigo nao muda)
| Magia | Hoje | Livro | Proposta | Criaturas que usam |
|---|---|---|---|---|
| Incinerador de Agannazar `spwi217` | 3d6 uma vez, alcance 15 | 3d6 na 1a rodada e 3d6 na seguinte; 20 jardas; quem esta no caminho: 2d8, metade se salvar | segunda rodada de 3d6 no alvo; alcance maior (numero: conversao nossa) | 166 |
| Toque Macabro `spwi117` | 1d8 e -2 no acerto, dura 1 turno; nada em morto-vivo | PHB 172: 3 rodadas + 1 por nivel; morto-vivo que falha foge 1d4 rodadas + 1 por nivel | duracao do livro e a fuga do morto-vivo; dano fica (ja e maior que o do livro) | 21 |
| Muralha de Fogo do sacerdote `sppr528` | 2d6 + nivel ate 20 | PHB 286: 4d4 + nivel, sem teto; a do mago (PHB 208) e que e 2d6 | 4d4 + nivel | 0 |
| Lamina de Fogo `sppr206` | 1d4 + 1d2+4 | PHB 260: +2 contra morto-vivo e vulneravel a fogo; fere morto-vivo que so arma magica fere | os dois | 179 |
| Jato de Espinhos `sppr426` | 2d10, metade se salvar | Faiths & Avatars: 4 espinhos por nivel, 1 de dano cada, sem salvaguarda, repartidos | dano que cresce com o nivel (reparticao: conversao nossa) | 20 |
| Causar Ferimentos Medios `sppr328` | 14, metade se salvar | Spells and Magic 164: 1d10+1, 2o circulo, SEM salvaguarda | tirar a salvaguarda | 20 |

### 2. O medidor errou: fere por pulso, por segundo ou por carga
`spwi435` `sppr422` `spwi422` `spwi429` `sppr739` `sppr319` `sppr517` `sppr717` `spwi911` `sppr325` (numeros da partida: ver partida.txt); `spwi325` (um meteoro por nivel, 8,5 cada, 5 por rodada), `spwi529` (8 esferas de 2d6 em area), `sppr606` (4 sementes de 2d8 em area), `sppr332` (por golpe).

### 3. Vale pelo que faz alem do dano: ficam
`spwi118` (mata ou petrifica) `spwi323` (atordoa 3 rodadas) `spwi430` `spwi806` (surdez, atordoa, tempo 1; dano ja acima do livro) `spwi818` (prende) `spwi714` `spwi711` (sorteio de condicoes) `sppr425` `sppr720` `sppr748` (derrubam) `sppr609` (so morto-vivo, sem salvaguarda, confunde) `sppr511` (mata) `sppr617` (tempo 2, poupa o mesmo alinhamento; o 10d6 do livro pede seis sacerdotes).

### 4. Igual ao livro, e a rival cobra algo em troca: ficam
`spwi304` `spwi308` (10d6 e o teto do livro; a Caveira so estoura quando alguem chega perto) `spwi327` `spwi503` `spwi712` (na hora; a Tempestade Acida espalha o dano por rodadas) `spwi812` `spwi615` (so inimigo) `sppr304` (armadilha que fica) `sppr313` `sppr314` (por alinhamento; Espinhos so fere quem anda dentro) `spwi248` (tempo 1, sem salvaguarda) `spwi726` (tempo 1).

### 5. Sem fonte achada: seguem abertas, sem decisao
`spwi119` (4 de dano fixo; 171 criaturas usam), `spwi628` (3d8 no 6o circulo), `sppr523` (sem pagina; a irma de um alvo nao tem salvaguarda).

### Erros achados no medidor (consertar em ferramentas/magias_que_valem.py com a leva fechada)
CONSERTADOS em 29/12, 22h30. O medidor soma pulso da area, efeito por segundo (272), carga (333), arma criada e misseis juntos; `--regua` compara com a partida: 9 de 9.
Prova fora da calibragem: na parte 11 a conta preve 135 e 150 para as duas Muralhas; a partida deu 134 a 141 e 158.
Fraca em dano agora e quem perde no total e tambem nao ganha na 1a rodada (golpe na hora nao se mede por nuvem de um minuto). Decisao de cada magia em `docs/magias-que-valem-motivos.json`, na coluna do `docs/MAGIAS-QUE-VALEM.md`.
Abertas, sem fonte: `spwi119`, `spwi628` e `sppr523`.
DEPOIS DA LEVA 11: refazer o documento (`magias_que_valem.py COPIA --md docs/MAGIAS-QUE-VALEM.md`); os Aliados e as seis da parte 11 mudam de linha.

### Numeros da partida de 29/12, 21h40 (nivel 20, um alvo parado que falha em tudo; `partida.txt`, saida 0, controles certos)
| Magia | Dano do comeco ao fim | Conclusao |
|---|---|---|
| Muralha de Fogo `spwi435` e `sppr528` | 30 e 30; 26 e 26 (aos 9 s e no fim) | **DEFEITO: bate uma vez**; o texto diz 5 rodadas. Conserto na parte 11 do 2290 (projetil proprio) |
| `sppr422` | 6 aos 9 s, 12 no fim | fere por pulso: fica |
| `spwi422` 81, `spwi429` 128, `sppr739` 180, `spwi911` 92 | | ferem por segundo ou por pulso: ficam |
| `sppr517` 19, `sppr717` 36, `sppr319` 20 | | baixo, mas prendem, afligem ou espantam: ficam |
| `sppr325` | 12, 11, 0, 6 e 0 (cinco lancamentos, 22h20) | fere: media 5,8 contra 7,1 da conta; o 0 da primeira vez foi o sorteio de 50%: fica |

### Mudancas de decisao ao escrever a parte 11 (29/12, 22h)
- Incinerador: o alcance NAO muda. E um numero so da magia, e as 166 criaturas que a usam ganhariam alcance junto.
- Toque Macabro: o turno de hoje e o piso; pelo livro ela encurtaria ate o 6o nivel.
- Muralha do sacerdote: 4d4 + nivel, mas o teto de +20 FICA: com cinco golpes em vez de um, sem teto daria 250 no nivel 40.
- Jato de Espinhos: 1d3 por nivel em cada inimigo do cone, ate 20d3, Salvamento para metade.
- Do inimigo nada muda: quem nao e inimigo leva a magia de antes; o Toque pergunta quem lancou.

### O que a partida mudou no conserto
- Projétil de muralha bate a cada instante em quem está dentro (1824 de dano em 4 s): uma trava de 6 s no próprio feitiço deixa um golpe por rodada, cinco ao todo (110 a 160 a do mago no nível 20; 120 a 180 a do sacerdote).
- Lâmina de Fogo: o +2 entrou. Ferir o morto-vivo que só arma mágica fere ficou de FORA: 341 deles são imunes a arma sem a marca de mágica, e pôr a marca feriria também 327 vivos que o livro poupa.

## Parte 12: a única que as 389 revelaram (30/12/2026)

**Proteção contra os Elementos (`spwi702`, mago 7º) perde em tudo para a Barreira Elemental (`spwi731`, mesmo círculo).** As duas: toque, tempo 7, 75% a fogo, frio e eletricidade, comuns e mágicos, 1 rodada por nível. A Barreira dá ainda 75% a ácido e vai até 180 s no nível 30; a outra para em 120 s. O medidor não acusava porque no nível 13 a Proteção dura 84 s e a Barreira 78: agora ganhar menos de 10% de duração não conta como papel.

- **Proposta:** a duração da `spwi702` passa a 1 turno por nível, até 20 turnos. Nada mais muda, e a Barreira fica como está.
- **Fonte:** proteger de energia dura 10 minutos por nível no SRD 3.5 (`d20srd.org/srd/spells/resistEnergy.htm` e `protectionFromEnergy.htm`), que é 1 turno por nível na 2ª edição. Lá cada uma vale para um tipo de energia; levar o prazo para a que cobre três é **conversão nossa**.
- **Coerência com o jogo:** as quatro irmãs de um elemento só (`spwi319`, `spwi320`, `spwi512`, `spwi517`) já duram 1 turno por nível, 1200 s no nível 20.
- **O papel de cada uma depois:** a Proteção se lança antes da viagem; a Barreira, na luta, e cobre o ácido.
- **O preço:** 75% a três elementos por 20 minutos facilita masmorra de fogo e de dragão para quem gasta a vaga do 7º. O pergaminho e o inimigo que a lança precisam ser decididos junto.
- **A EET disse sim (30/12/2026, recados 0476 e 0505).** No componente 2290: o prazo, e a regra das outras magias de fogo e frio.
- **Juntas nunca passam de 75%.** Com a Barreira Elemental, que protege igual, vale a que já estava ativa, dano por dano: a nova não derruba a antiga, e a parte barrada não começa quando a antiga acaba. O ácido da Barreira continua. O texto das duas diz isso. O que custa: quem lança a Proteção em cima de uma Barreira que está no fim perde a magia.
- **Com as outras, ela segue a Barreira:** encerra e barra Resistir ao Fogo/Frio (50), soma com a Barreira Menor (75 + 20 = 95), e as Proteções contra Fogo ou Frio (100 no comum) tiram só a parte que passam.
- **Ficou de fora, como já era com a Barreira:** anel, poção de resistência e a Proteção contra Eletricidade (100) somam por cima, e o que passa de 100 cura.
- **Poção `z0potn72`:** lança esta magia no nível 15, então dura 15 turnos; o texto dela falava da Barreira Elemental Menor e agora diz a magia certa, os 75% e o prazo.

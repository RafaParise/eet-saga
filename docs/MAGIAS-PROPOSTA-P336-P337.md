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
| Elemental do Ar (`spwi621`) | golpe 1d20 (média 10,5); o de 12 Dados anda a 7, a Terra a 10 | MM: 2 a 20 de dano, voo 36 contra 6 da Terra; redemoinho de 2d8 em todos no cone, mata quem tem menos de 3 Dados | Golpe 2d10; redemoinho; mais rápido que a Terra (abaixo) |
| Elemental da Água (`spwi633`) | usa a arma do Ar (`b1-20m4`, 1d20) | MM: 5d6, menos 1 por dado fora d'água. SRD 5: resiste a fogo e ácido; Engolfar, 4d8+4 e prende | Golpe próprio; 50% contra fogo e ácido; Engolfar (abaixo) |
| Invocar Djinn (`spwi718`) | 59 de vida, golpe 2d8, 6 magias e imune a veneno | MM: redemoinho uma vez por dia, 2d6 por rodada de contato; +4 nas salvaguardas contra gás e ar | Redemoinho e o +4. Vida e golpe ficam: já são os do livro ou melhores |
| Armadura (`spwi102`) | só no próprio mago | PHB 170: alcance toque, 1 criatura, sem efeito em quem já veste armadura | Poder lançar em outro. **Feito (2290 parte 2, 29/12): 13 de 13 em partida.** O livro diz "sem efeito em quem já veste armadura"; o motor fica com a melhor das duas, então quem veste couro (CA 8) passa a 6 e malha ou placas não mudam. O texto do feitiço diz isso |
| Aliado da Natureza VII e VIII (`sppr740`, `sppr741`) | no mesmo 7º círculo do IX, que ganha dos dois em tudo | SRD 3.5: o druida ganha o 7º círculo no nível 13, o 8º no 15 e o 9º no 17 | Uma magia só, que cresce com o nível (abaixo). **Decisão da EET ou do Rafael** |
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
- **Ar, velocidade:** o livro dá 36 contra 6. Proposta: 1,5 vez a da Terra, **conversão nossa**, para não atravessar a tela.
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
| Conhecer Alinhamento (`spwi208`) | brilho de 3 cores por 30 s | Escreve na tela o alinhamento inteiro (leal, neutro ou caótico; bom, neutro ou mau). Salvaguarda como hoje | PHB 185: lê a aura; com uma rodada só, sabe apenas de lei e caos |
| Conhecer Alinhamento (`sppr209`) | brilho de um instante | O mesmo texto | PHB 261: "exactly read the aura" |
| Detectar o Mal (`spwi202`) | brilho de um instante | Dura 5 rodadas por nível e escreve a força do mal: fraco, moderado, forte ou esmagador **Feito (2290, c712b8b, 29/12): provado em partida** | PHB 182: duração e graus |
| Detectar o Mal (`sppr104`) | brilho de um instante | O mesmo, por 1 turno mais 5 rodadas por nível **Feito (2290, c712b8b, 29/12): provado em partida** | PHB 253: duração e graus |
| Clarividência (`spwi301`) | mostra o mapa | Além do mapa, por 1 rodada por nível o mago vê ao vivo um lugar **já explorado**, com as criaturas (efeito 239, tipo 0) | PHB 190: vê o que está à vista de um lugar conhecido, 1 rodada por nível |
| Visão de Longa Distância (`spwi424`, `sppr415`) | vê lugar **não** explorado, com criaturas | Não mudar. Com a Clarividência acima, cada uma tem o seu uso | sem página na 2ª edição |
| Visão Verdadeira do sacerdote (`sppr505`) | derruba ilusão a cada rodada | Mostrar também o alinhamento dos inimigos na área | PHB 231: a versão do mago "unlike the clerical version" não mostra alinhamento |
| Visão Verdadeira do mago (`spwi609`) | derruba ilusão a cada rodada | Não mudar | PHB 231 |
| Oráculo (`spwi515`), Detectar Ilusões (`spwi322`) | derrubam ilusão de uma vez | Não mudar | sem página com este nome e círculo |
| Olhos do Carrasco (`spwi935`) | +4 no acerto e no crítico | Não mudar | Icewind Dale 2 |
| Achar Armadilhas (`sppr205`) | revela, e dá cinco tentativas de desarmar | Não mudar | PHB 260 |
| Identificar (`spwi110`) | um objeto | Não mudar o efeito; é informação por natureza. O livro dá 1 objeto por nível: fica de reserva | PHB 175 |

- **Graus do mal:** o livro dá os nomes, não a tabela. Proposta por nível da criatura: 1 a 4 fraco, 5 a 9 moderado, 10 a 15 forte, 16 ou mais esmagador. **Conversão nossa.**
- **Não estragar surpresa da história:** o texto só sai para criatura já visível, e nunca diz nome, classe ou lado. Falta listar quem a história finge ser bom (é alinhamento "errado" de propósito) e deixar essas de fora.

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
3. Efeito 239 tipo 0. A documentação dele (IESDP) avisa que não funcionava no Dragonspear 2.5; **medir antes de prometer**.
4. Resistir mais Barreira dando 70%, e o fogo mágico passando a respeitar a Barreira.
5. Armadura lançada em aliado sem armadura e em aliado com armadura.
6. O texto do alinhamento, com alvo que passa e que falha na salvaguarda.

## Ainda não lidas

As outras magias com sinal (48 na contagem do medidor), por círculo, e todas as "sem sinal, não lida": falta de sinal não é prova de que a magia é boa.

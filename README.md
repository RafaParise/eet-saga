# EET Saga: Baldur's Gate e Icewind Dale num jogo só

Baldur's Gate 1, Siege of Dragonspear, Baldur's Gate 2, Black Pits 1 e 2, Icewind Dale 1 e 2 numa única instalação, com a mesma equipe do começo ao fim, em português do Brasil e nativo no Linux.

Este repositório reúne os **mods**, as **ferramentas** e as **provas automáticas** escritos para isso, sobre a base do [EET](https://github.com/Gibberlings3/EET) (Enhanced Edition Trilogy) e do instalador [WeiDU](https://github.com/WeiDUorg/weidu).

> **Situação:** em desenvolvimento, com 105 de 225 pedidos concluídos. O estado de cada um está em [PEDIDOS.md](PEDIDOS.md), e o que mudou a cada dia, em [MUDANCAS.md](MUDANCAS.md).

## O que esta versão tem que o original não tem

O melhor desses jogos está nos detalhes. Em poucas linhas:

- **Uma equipe, sete campanhas.** Itens, níveis, ouro e abates seguem do Black Pits ao Trono de Bhaal, com ida e volta ao Vale do Vento Gelado no meio.
- **O jogo avisa antes de fechar uma porta.** Um guia mostra as missões de cada lugar, e cada ponto sem volta diz o que se perde.
- **Nenhum companheiro some para sempre.** Quem brigava ou ia embora espera na estalagem.
- **O que os autores deixaram pronto e esquecido volta.** Armas, livros, feitiços e cenas que existiam nos arquivos e ninguém alcançava.
- **O texto diz a verdade.** Feitiços e itens descrevem o que de fato fazem.
- **Os detalhes de fã.** A flecha aparece na corda do arco, a clava do ettin tem tamanho de ettin, e o ícone é igual ao que está na mão do personagem.
- **Nada da história muda.** O que é novo se acrescenta; o que diverge tem o motivo escrito.

A seguir, assunto por assunto, tudo o que muda em relação aos jogos comprados: o que é novo, o que foi consertado e o que voltou do original.

**A regra que vale para tudo: jamais mudar a história** P31 ✅. O que é acrescentado não substitui; o que diverge do original tem o motivo escrito.

**Como ler as tabelas.** O número em *Componente* é o do instalador ([COMPONENTES.md](COMPONENTES.md)). O pedido traz o estado do dia, atualizado sozinho a partir de [PEDIDOS.md](PEDIDOS.md):

✅ concluído · 🧪 provado em cópia · 🔨 em andamento · 📋 na fila · 💬 aguarda decisão · 💡 guardado para a versão 2 · ➖ encerrado

- [Uma saga só](#uma-saga-só) · [A história avisa antes de fechar portas](#a-história-avisa-antes-de-fechar-portas) · [Companheiros](#companheiros)
- [Raças e sub-raças](#raças-e-sub-raças) · [Classes, kits e progressão](#classes-kits-e-progressão) · [Magia](#magia)
- [Itens e lojas](#itens-e-lojas) · [Defeitos do jogo original corrigidos](#defeitos-do-jogo-original-corrigidos) · [Gatilhos e travas](#gatilhos-e-travas) · [Defeitos de mods corrigidos](#defeitos-de-mods-corrigidos)
- [Aparência e cores](#aparência-e-cores) · [Movimento e combate](#movimento-e-combate) · [Interface](#interface) · [Som, vídeo, retratos e idioma](#som-vídeo-retratos-e-idioma)
- [Desafio](#desafio) · [Conteúdo cortado que voltou](#conteúdo-cortado-que-voltou) · [Revisões completas](#revisões-completas) · [Versão 2](#versão-2-ideias-guardadas)

## Uma saga só

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Sete campanhas numa instalação** | Jogos separados | Black Pits 1 e 2, Baldur's Gate 1, Dragonspear, Baldur's Gate 2 com o Trono de Bhaal, Icewind Dale 1 e 2, em ordem cronológica e escolhíveis no menu | EET e extensões | P1 ✅ P2 ✅ |
| **A mesma equipe do começo ao fim** | Cada jogo recomeça a equipe ou pede exportação | Níveis, experiência, itens, bolsas com o conteúdo, ouro, abates e inimigo mais forte seguem no mesmo save | 880 | P50 ✅ P6 ✅ P56 ✅ |
| **Black Pits como prólogo** | Campanha isolada | Vem antes do BG1, no nível 1, e a equipe continua dele | 880 | P5 ✅ |
| **Ida e volta ao Vale do Vento Gelado** | Não existe | No meio da saga, por um feitiço acidental do próprio personagem; Maladernoth, o lugar e o baú continuam | 810 | P3 ✅ P4 ✅ |
| **Nada se perde nas passagens** | De Dragonspear para o BG2, o ouro e quase todos os itens somem | O que não é parte da história volta, inclusive livros e itens sem uso aparente | 880 | P51 ✅ |
| **Arca da Coleção** | Não há onde guardar uma saga inteira | Uma arca à venda em todos os jogos; todas abrem o mesmo conteúdo | 910 | P52 ✅ |
| **Mapa-múndi com todos os jogos** | Um mapa por jogo | Um mapa só, com o Icewind Dale 2 | Worldmap | P8 ✅ |
| **Universo único** | Magias, poções e munições existem só no jogo delas | O que é comum num jogo está à venda nos outros, inclusive as armas do Icewind Dale 2 e as balas atordoantes | 790 940 960 | P54 ✅ |
| **As mesmas regras e correções em todos** | Cada jogo com as suas | Correções e melhorias valem nas sete campanhas | vários | P53 ✅ P86 🔨 |
| **Sem teto de experiência** | Limite fixo por classe | Níveis até onde a tabela vai | ajuste | P13 ✅ |
| **Poderes de alto nível na saga inteira** | Só no Trono de Bhaal | Também no BG1 e nos dois Icewind Dale | ajuste | P12 ✅ |
| **Qualquer companheiro até o fim** | Kivan, Coran, Ajantis e Branwen, entre outros, não seguem ao BG2 como recrutáveis | Quem entrou na equipe pode ir até o último ato | continuidade | P57 ✅ P91 📋 |

## A história avisa antes de fechar portas

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Guia no diário** | O diário mostra só o que já foi descoberto | Missões de cada lugar: em curso, feitas e por descobrir, e o que falta em cada parte da saga | 820 | P29 ✅ P184 🧪 |
| **Aviso antes de cada ponto sem volta** | O navio para Brynnlaw, Suldanessellar e o fim do Trono de Bhaal fecham missões sem dizer | O jogo lista o que se perde e deixa escolher ficar | 840 | P30 ✅ |
| **Aviso no fim dos Icewind Dale** | A equipe é levada embora sem pergunta | Aviso antes do fim do IWD1, do Heart of Winter e do IWD2 | 890 | P30 ✅ |

## Companheiros

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Ninguém vai embora para sempre** | Brigas, prazos e tratos desfeitos tiram o companheiro do jogo | A fala não muda; muda o destino. Quem se despedia espera na estalagem e pode voltar. São 110 falas de 42 pessoas | 620 | P35 🔨 |
| **Ponto de encontro no Braço Amigo** | Companheiros espalhados e fáceis de perder | Quem não tem missão presa ao lugar espera na estalagem, em grupos por afinidade, Kivan, Coran, Faldorn e Eldoth inclusive | 400 1000 | P25 ✅ |
| **A missão do lugar vem primeiro** | Quem não é levado some | Fica enquanto a missão durar e depois vai para a estalagem | 1010 | P151 ✅ |
| **Neera como convidada** | Com a equipe cheia, a missão dela obriga a dispensar alguém | Ela acompanha a missão como sétima pessoa | 780 | P33 ✅ |
| **Equipamento à altura** | Muitos chegam com armas comuns ou que nem sabem usar | Arma +2 de perto e de longe, com a perícia certa; ninguém com arma ou armadura proibida à classe | 500 650 850 | P26 ✅ P60 ✅ |
| **Gente com vida própria** | Conjuradores sem magias, pessoas sem um frasco no bolso | Magias que combinam com a personalidade; quem não faz magia leva poção, antídoto e uns trocados | 650 690 | P59 ✅ |
| **Cada um com o seu visual** | Muitos com o mesmo capacete e o mesmo escudo | Escudos e capacetes de formas variadas | 660 | P58 ✅ |
| **Fichas completas** | Há gente sem sexo ou sem tendência definidos | Campos preenchidos conforme a história e as fontes oficiais | 920 | P46 ✅ P64 ✅ |
| **Um familiar por pessoa** | Só o protagonista tem | Cada um que lança Encontrar Familiar tem o seu, e o pergaminho está à venda | 770 1230 | P34 ✅ P172 🧪 |
| **Mais conversa** | Companheiros calados no Vale e em trechos do BG2 | Mais falas entre eles, com mods da comunidade | Banter Pack e outros | P11 ✅ |
| **Personagem criado não quebra** | Sair da equipe e voltar podia estragar a ficha | Sai e volta igual | continuidade | P32 ✅ |
| **A equipe da casa pronta** | Só os personagens prontos de fábrica | Seis personagens de nível 1, com cores, perícias e biografia, na tela de escolha | equipe | P38 ✅ P71 ✅ P97 🔨 |

## Raças e sub-raças

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Sub-raças para todas as raças** | No motor do BG não existem | As do Icewind Dale 2 e mais 11, com habilidades, resistências e poderes, escolhidas na criação e já aplicadas aos companheiros | 600 740 | P36 ✅ P84 🔨 |
| **Poderes dos drow** | Luzes Dançantes, Escuridão e Fogo das Fadas não apareciam na escolha | Aparecem | 610 | P36 ✅ |
| **Bônus raciais que funcionam** | Os bônus contra goblins, gigantes e aberrações não valiam nas sub-raças | Valem | 750 | P36 ✅ P191 🔨 |
| **Toda raça, qualquer classe** | Combinações proibidas | Liberadas, também o gnomo em todas as escolas de magia | 680 | P70 ✅ |
| **Novas raças jogáveis** | Orc, goblin, hobgoblin, kobold, gnoll, ogro e parecidas são só inimigos | Escolhíveis, com ajustes, limites e poderes do *Complete Book of Humanoids* (AD&D 2ª edição) | 2 | P111 ✅ P112 🔨 P143 🔨 |
| **Corpos próprios** | O gnomo usa o corpo do anão; as raças novas têm modelos pobres | Em trabalho: gnomo distinto, modelos refeitos, versões femininas e lobisomens | em trabalho | P119 🔨 P134 🔨 P144 🔨 |

## Classes, kits e progressão

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Classe dupla que não joga fora o passado** | As estrelas de perícia da classe antiga ficam adormecidas | Valem sempre | 630 | P67 ✅ |
| **Classe dupla explicada** | A escolha é definitiva e o jogo quase não explica | Um manual antes e um resumo do que muda antes de confirmar | 640 | P68 ✅ P69 ✅ |
| **As duas classes voltam a crescer** | A classe antiga para para sempre | Depois do empate, as duas evoluem, com os poderes de nível de cada uma | 760 | P65 ✅ |
| **Classes fracas reforçadas** | Monge frágil no começo, ladrão puro e discípulo do dragão para trás no fim | Reforço medido até o nível 50 | 670 | P66 ✅ |
| **Feiticeiros com a conta certa** | Alguns com magias por dia a mais ou a menos | A tabela da classe, Baeloth inclusive | 700 1150 | P142 🧪 |
| **Todos os kits** | Cada jogo com os seus | Os do BG, do IWD1 e do IWD2 juntos; sacerdotes, paladinos e monges do IWD2 com os poderes e as tendências de lá | 970 980 | P95 ✅ P92 ✅ P96 🔨 |
| **Bardos com mais repertório** | Espadachim, Bufão e Escaldo só com a própria canção | Também as seis canções do Icewind Dale, com volta à própria quando quiserem | 1100 | P94 ✅ |
| **Paladino e druida completos** | Na junção dos jogos, o paladino perdeu usos da Proteção contra o Mal, cinco magias do druida ficaram só com o clérigo e duas formas ganharam aceleração indevida | Como no jogo de origem | 1040 1170 990 | P37 ✅ P94 ✅ |
| **Talentos do Icewind Dale 2** | Não existem fora dele | Em trabalho para toda a saga, com cada mecanismo provado em jogo antes | em trabalho | P89 🔨 |
| **Perícias do Icewind Dale 2** | Na conversão, os testes de perícia dos diálogos viraram testes de atributo | Em trabalho: a perícia volta como alternativa em 61 diálogos | em trabalho | P90 📋 |
| **Regras lado a lado** | | Texto que explica as diferenças de regra do IWD2 | [documento](docs/COMO-FUNCIONA-O-IWD2.md) | P88 ✅ |

## Magia

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **As 48 magias que faltavam** | Só no Icewind Dale 2 | Na saga, com os números de lá, criaturas e pergaminhos | 975 | P93 🧪 P17 ✅ |
| **Feitiços que ninguém alcançava** | Prontos nos arquivos, sem forma de aprender: Transformação Drow, Porta Dimensional e outros | Escolhidos na criação e na subida de nível, com pergaminho à venda | 977 | P155 ✅ P156 ✅ |
| **A descrição diz a verdade** | Textos que prometem um número e entregam outro | Cada feitiço e sub-raça descreve o que faz | 985 | P154 🧪 P138 🔨 |
| **Concha Divina** | O texto promete resistência que ela não dava | 10 de resistência a eletricidade, fogo, frio e ácido | 1175 | P154 🧪 |
| **Alcance à vista** | A área das magias é uma opção escondida | Aparece ao mirar | opções | P158 ✅ |
| **Magia desvairada sem estrago permanente** | Um surto podia trocar as cores do personagem quase para sempre | Passa em um dia, e as cores escolhidas voltam. As 54 magias de surto foram forçadas em jogo | 1140 | P146 ✅ |
| **Transformações que voltam certas** | | Cada forma foi provada em jogo: ao voltar, corpo, itens e cores são os de antes | 3 | P145 🧪 |
| **Feitiços úteis na dificuldade máxima** | Em Legado de Bhaal todo inimigo ganha 12 níveis, e Dormir deixa de funcionar contra qualquer um | Em trabalho: pegar as mesmas criaturas da dificuldade normal, e nenhuma a mais | em trabalho | P181 🔨 |
| **Terremoto** | A magia de 7º nível parecia não fazer nada | Conferida e provada em jogo | revisão | P162 ✅ |
| **Magias repetidas** | | Lista das que são iguais entre os jogos, para escolher a melhor versão | [documento](docs/MAGIAS-IGUAIS.md) | P152 🔨 P153 📋 |

## Itens e lojas

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Itens prontos que ninguém entregava** | Armas, escudos, armaduras e livros feitos pelos autores e esquecidos nos arquivos: Drusus, Redshield, Corte da Víbora, Vingança de Sartessa... | À venda em lojas que combinam com eles | 870 800 | P22 ✅ P48 ✅ |
| **Itens que os autores não terminaram** | Orgulho de Durlag incompleto; Medalhão Fantasma com descrição "(provisório)"; Anel das Tempestades só com nome e desenho; quatro Poções de Poder, a Pedra Fria, o diário da Vicross e a Carta do Traidor | Terminados, com história, efeito e preço | 870 900 1180 | P62 ✅ P109 📋 |
| **A carta de Garradun** | A versão aberta existe e nenhum caminho levava a ela | Abre ao usar | 800 | P22 ✅ |
| **A descrição diz o número certo** | Textos que não batem com o efeito | Cada item diz o que faz | 1020 | P61 ✅ |
| **Lâmina de Aihonen** | Só é +5 no Lago Dinneshere | +5 sempre, e o texto diz isso | 1090 | P161 ✅ |
| **Armas de arremesso em toda parte** | Raras, sobretudo no começo | Facas, machados, martelos e lanças em todas as lojas e nas estalagens que vendem armas | 100 710 | P27 ✅ |
| **Machados de duas mãos** | Só no Icewind Dale | Na saga inteira | 200 | P17 ✅ |
| **Únicos de verdade** | A loja vende de novo o item único que a equipe já tem | Sai das lojas, em todos os jogos | 300 830 | P28 ✅ |
| **O que ficou para trás no Black Pits** | Perdido | À venda no BG1 e no BG2 | 720 | P28 ✅ |
| **Arsenal no começo do Black Pits** | Começo com quase nada | Um de cada no chão, com arma para toda perícia, nos dois Black Pits | 730 1240 | P7 ✅ P173 🧪 |
| **Dos Nomes Proibidos** | "Tanar'ri" e "baatezu" aparecem sem explicação, herança do corte de "demônio" e "diabo" nos livros de 1989 | Um livro à venda em cinco jogos conta essa história | 930 | P63 ✅ |
| **Item que gruda** | O Escudo Grande da Deirdre não sai mais do inventário | Nada mais fica preso, invisível ou inexistente na mochila | 1260 | P196 🔨 |
| **Bolsas cheias** | Uma bolsa com centenas de itens demora a abrir e trava ao rolar | Em medição, para abrir na hora | em trabalho | P197 🔨 |
| **Limpeza final** | Restos e repetições que só confundem | Aproveitar o que faz sentido e tirar do caminho o que está quebrado | na fila | P195 🧪 |

## Defeitos do jogo original corrigidos

| Defeito | Como ficou | Componente | Pedido |
|---|---|---|---|
| Áreas mudas, porque a música citada não existe | Ganharam a música que faltava | 860 | P61 ✅ |
| Um caixote de Dragonspear sempre vazio | Tem conteúdo | 860 | P61 ✅ |
| O lich Korkorran não carregava o capuz que ele mesmo fez | Carrega | 870 | P61 ✅ |
| Falas que tratam homem por mulher e mulher por homem na tradução oficial | Corrigidas | 1190 | P19 🔨 P108 ✅ |
| Pessoas, itens e lugares com nome trocado, vazio ou em código | Nome certo, com cada caso anotado | 920 | P108 ✅ |
| Arma ou escudo que some da mão em certos corpos | Aparece | 1050 | P105 ✅ |
| O Chapéu de Mago some da cabeça de algumas raças | Aparece em todas, nos dois sexos | 1080 | P126 🔨 |
| Flecha que não aparece no arco ao mirar | Aparece na corda e some no disparo | 1070 | P117 ✅ |
| Uma cena que travou sem deixar fechar | Procurada; sem novo relato | acompanhamento | P44 ➖ |
| Defeitos conhecidos na internet, jogo a jogo | Em levantamento: relatos de 26 repositórios da comunidade já colhidos e medidos aqui; fóruns começados | [documento](docs/BUGS-CONHECIDOS.md) | P174 🔨 |

## Gatilhos e travas

O que faz uma saga longa parar no meio. Cada caso é lido no roteiro do jogo e depois provado em partida.

| Situação | O que acontece | Como está | Pedido |
|---|---|---|---|
| **Justiça Pálida, no Abismo de Dorn** | Pisar no lugar certo não abre a parede. A passagem só funciona depois da missão da Voz, e o jogo não avisa | Causa encontrada e [explicada passo a passo](docs/JUSTICA-PALIDA.md); é regra do original, não defeito | P170 ✅ |
| **Trolls e revenants que não morrem** | Relato no Icewind Dale 1 convertido: caem e nunca morrem | Causa provável localizada num anel sem o efeito certo; em prova | P169 🔨 |
| **Torre de Vigia sem monstros** | No primeiro andar nada nasce, por uma combinação de mods | Bloco do roteiro localizado; conserto por fazer | P169 🔨 P176 🔨 |
| **Chefes que somem ou não atacam** | Purvis, Vaarglan, a saída da casa do Malavon, o Templo de Tempus | Purvis e Malavon certos em jogo; os outros em prova | P169 🔨 |
| **Save do começo da campanha** | O jogo gravava antes da abertura; carregar esse save começava tudo errado | A gravação espera a abertura acabar | P171 🧪, componente 1210 |
| **Passagens entre os jogos** | Uma falha aqui custa a saga inteira | Provadas com a mesma equipe; revisão geral em curso | P82 📋 |

## Defeitos de mods corrigidos

| Defeito | Como ficou | Componente | Pedido |
|---|---|---|---|
| Quatro lobos dos encontros de estrada do BG1 sumiram por um nome estragado | Voltaram | 950 | P61 ✅ |
| Criaturas do Icewind Dale 1 rebalanceadas pela conversão | Números do jogo original: 663 criaturas e 38 armas | ferramenta | P149 ✅ |
| Kits do Icewind Dale 2 sem os poderes de origem | Com os poderes, as tendências e a classe pura | 970 | P139 🔨 |
| Mods que mexem na história | Conferidos arquivo a arquivo contra o original | [documento](docs/HISTORIA-INTACTA.md) | P87 🔨 |
| Defeitos conhecidos de cada mod e das combinações entre eles | Em levantamento, com projetos parecidos e atualizações | [documento](docs/BUGS-CONHECIDOS.md) | P175 🔨 P176 🔨 P177 🔨 P178 🔨 |

## Aparência e cores

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Escolher o corpo** | A classe e a raça decidem | Bonecos do BG1 e do BG2 convivem, à escolha na criação, com nome; mantos simples, com capa ou capuz | 0 | P98 🔨 P101 🔨 P103 ✅ P113 ✅ |
| **Cores completas e ao vivo** | Duas cores de roupa, pele e cabelo | Couro, metal, armadura e cada parte da roupa, em quadrados, com o boneco mudando na hora | 0 | P102 ✅ P114 ✅ |
| **Rupert, o tintureiro** | Não existe no original; no mod, tinta era poção de beber | A mesma janela de cores, com prévia e preço, também no meio do jogo | 1 | P128 🧪 P131 🧪 P132 🧪 P110 🔨 |
| **Pintar a arma, o escudo e o elmo** | Impossível | Cada parte com a sua cor; começa na original e dá para voltar a ela | 1160 | P127 🔨 |
| **Bolsas pintáveis** | Impossível | Na fila: couro pinta couro, metal pinta metal | na fila | P198 📋 |
| **A cor do item vale quando vestido** | A cor da pessoa cobre a do item | O item mostra a dele | 1030 | P129 🧪 |
| **Ícone, figura e boneco iguais** | O ícone é de um jogo e o boneco de outro: em sete desenhos eram objetos diferentes | Elmos e bordão iguais nos três lugares; ícone com a cor que o texto diz | 1110 1130 | P129 🧪 P121 🔨 |
| **Itens de gigante com tamanho de gigante** | A Clava de Ettin parece uma clava comum | Maiores no corpo e no inventário | 1200 | P122 🔨 |
| **Todo corpo mostra todo item** | Corpos sem desenho para certos itens | Variantes por raça | 1050 1080 | P126 🔨 |
| **O melhor de cada versão** | | Bonecos de papel e ícones da primeira versão, gráficos atuais | Nostalgia Pack e outros | P20 ✅ P104 📋 |

## Movimento e combate

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Três golpes para toda arma de mão** | Cada arma usa só parte dos golpes que o motor sabe fazer | De cima, de revés e de ponta, sem mudar dano, acerto nem velocidade | 995 1060 | P118 ✅ |
| **Flecha na corda** | O arco é só a vara | A flecha aparece ao puxar | 1070 | P105 ✅ P117 ✅ |
| **Arma que acompanha a mão** | | 4,6 milhões de quadros conferidos, nenhum desalinhado sem motivo | [documento](docs/ANIMACOES.md) | P117 ✅ |

## Interface

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **A interface do Icewind Dale 2 na saga inteira** | Só no jogo de 2002 | Refeita no motor atual, com as posições originais, e a clássica guardada para quem preferir | 0 | P83 🔨 P14 ✅ P85 ✅ P106 🧪 |
| **Cursores do Icewind Dale 2** | | Os 48 originais | 1120 | P106 🧪 |
| **Carregamento sem cor estranha** | Telas de carregar com tons que destoam | Tudo na pedra da interface | 0 | P100 🧪 |
| **Todas as opções à vista** | Opções escondidas em arquivo de configuração | Uma página no menu, com o que cada uma faz | 0 | P157 ✅ P159 ✅ |
| **Editor de personagem sem estrago** | O EEKeeper pode corromper atributos, magias e estados | Edição conferida, dentro da saga | ferramenta | P47 ✅ P107 ✅ |

## Som, vídeo, retratos e idioma

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Vozes de todos os jogos** | Cada jogo com as suas | Pacotes do BG1, BG2, IWD1 e IWD2 na criação | vozes | P9 💬 P10 ✅ |
| **Palavras de feitiço clássicas** | Trocadas nas versões novas | As 105 de volta | vozes | P16 ✅ P81 ✅ |
| **Vídeos e logos clássicos** | Trocados | De volta | Classic Movies | P15 ✅ |
| **Um rosto para cada um** | Gente que fala sem retrato, e retratos repetidos | Retrato para todos, pacote com mais de 400 e nenhum repetido na criação | Portraits e ferramentas | P40 ✅ P41 ✅ P39 ✅ P99 🔨 |
| **Tudo em português do Brasil** | Tradução oficial incompleta, mods em inglês | Interjeições, mods e textos novos; revisão frase a frase em curso | tradução | P19 🔨 |
| **Nativo no Linux** | Os mods supõem Windows | Instalação, jogo e provas no Linux | ferramentas | P43 ✅ |

## Desafio

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **A pior dificuldade, sem travar** | | Legado de Bhaal com a inteligência artificial do Sword Coast Stratagems | SCS | P23 ✅ |

## Conteúdo cortado que voltou

Trabalho da comunidade, reunido, ordenado e provado junto P63 ✅ P22 ✅. A lista por jogo está em [docs/CONTEUDO-CORTADO.md](docs/CONTEUDO-CORTADO.md).

- **Baldur's Gate 1:** o segundo nível da Ilha do Gelo, Scar e a filha de Sashenstar, Quoningar, Shilo Chen e os ogros magos, e o fim estendido, com a masmorra de Korlasz.
- **Baldur's Gate 2:** o sequestro do Boo, Suna Seni e Valygar, Kalah, Gato e Rato, Artemis Entreri, as criações de Xzar, os Servos do Inferno, o remorso de Sarevok e a Lanterna de Rhynn.

## Revisões completas

Não basta consertar o que alguém notou. Estas revisões passam por **todos** os casos, com programa e resultado guardado.

| Revisão | O que cobre | Pedido |
|---|---|---|
| Classes, kits, duplas e múltiplas | Todas as combinações, nível a nível | P139 🔨 P140 ✅ P141 ✅ |
| Personagens | Companheiros, prontos e coadjuvantes, depois das mudanças | P142 🧪 |
| Magia sobre resistência | 12 tipos de dano e 20 estados, com proteção natural, de item e de magia: 248 casos em jogo, todos certos | P163 📋 |
| Magias acumuladas | 134 magias juntas, 96 conferências, nenhuma diferença | P164 ✅ |
| Feitiços e contrafeitiços | Cada remoção contra cada proteção. Já medido: Dissipar contra alguém cinco níveis acima nunca funciona, embora o texto prometa 1% | P179 📋 |
| Todos os feitiços ao mesmo tempo | Comportamento certo sob carga | P180 📋 |
| Estresse da interface | Milhares de cliques sorteados, com semente gravada para repetir | P165 🔨 |
| Estresse de itens, equipe e componentes | Poções e itens aos milhares; recrutar e dispensar de todas as formas | P166 📋 P167 ✅ P168 📋 |
| Auditoria final | Uma só, com tudo, antes de cada versão | P148 🔨 P55 ✅ |
| O melhor que a comunidade tem | Mods e atualizações, um a um, com cada componente explicado | P21 ✅ P76 ✅ P77 ✅ P18 ✅ |

## Versão 2: ideias guardadas

Não foram descartadas. Ficaram para depois da versão final, para que ela termine P150 📋.

- **Mods de personagens:** todos os que couberem, traduzidos e com marca de origem P49 💡 P78 💡 P79 💡 P80 💡
- **Arte refeita:** ícones, figuras e modelos de todos os itens e personagens, cada arma com o próprio boneco P115 💡 P116 💡 P120 💡 P123 💡 P130 💡 P133 💡 P147 💡
- **O que se carrega, à vista:** bolsas, aljavas, armas nas costas e na cintura, capas, anéis e o Boo no ombro do Minsc P124 💡 P125 💡 P188 💡 P189 💡 P190 💡
- **Gestos:** varinha na mão, beber a poção, ler o pergaminho, frascos que voam iguais ao ícone P185 💡 P186 💡 P187 💡
- **Raça e classe no corpo:** asas, chifres, olhos, escamas e auras P193 💡 P194 💡
- **Luz e escuridão** valendo para cada raça P192 💡
- **Escolhas que mudam o alinhamento**, com marca nas respostas P182 💡 P183 💡
- **A mesma saga no celular** P42 ➖

## Bastidores

Pedidos que cuidam do trabalho, e não do jogo: provas em cópia idêntica P72 ✅, testes sem ninguém por perto P75 ✅, toda queda investigada P24 ✅, nenhum pedido esquecido P135 ✅, organização, espaço e custo P45 ✅ P73 ✅ P74 ✅ P136 ✅ P137 ✅ P160 🔨.

## Chegaram agora

Ainda sem lugar nas seções acima.

- P199 🔨 Classes fracas equilibradas só com o que os livros dão, sem inventar vantagem: revisar TODAS as classes e kits (discípulo de dragão, monge e ladrões são exemplos)
- P200 💡 Discípulo de dragão pelas regras da última edição: ao completar a metamorfose ganha as vantagens de meio-dragão (voo, dano e sopro conforme a espécie do dragão, imunidades), para não ser sempre pior que o feiticeiro
- P201 💡 Monge equilibrado seguindo os livros à risca
- P202 💡 Ladrões equilibrados seguindo os livros à risca
- P203 💡 Mais classes e kits para escolher: todas as que existem nos últimos livros de D&D, como as do Baldur's Gate 3, em todas as classes, sem deixar nenhuma de fora; nada que não exista em livro ou nos jogos originais
- P204 💡 Mais tipos de feiticeiro, como o do caos (magia selvagem) que ele viu num mod: só entram os que existem em livro ou nos jogos originais
- P205 🔨 Feitiços das classes novas e antigas corrigidos pela regra, como já feito nos outros; exemplo dele: o Escudo do Caos do mago selvagem
- P206 📋 Nunca remover classe original: 100% das classes e kits do Baldur's Gate 1 e 2 e do Icewind Dale 1 e 2 continuam escolhíveis, e as novas só se somam
- P207 💡 Modelos novos para as classes e subclasses novas (e as antigas) que têm característica distinta no corpo; o discípulo de dragão com armadura de escamas e asas é só o exemplo
- P208 💡 Discípulo de dragão VOANDO na metamorfose completa: o boneco se vê no ar, batendo as asas; o mesmo para toda classe ou forma que voa no livro
- P209 💡 O elemento da classe aparece nas animações: sopro, garras e golpes com o desenho do fogo, gelo, ácido, raio ou gás conforme a espécie do dragão; o mesmo para todas as classes que causam dano de elemento
- P210 💡 Um modelo só para o mesmo personagem: o Sarevok tem um corpo como chefe e outro, humano comum, depois; passa a ter um único modelo personalizado, baseado no original e melhorado no remaster, com as características originais. Vale para todo personagem com o mesmo caso
- P211 💡 Os itens do Sarevok (e de todo personagem marcante) como itens de fato: regras do jogo original, história, modelo e ícone próprios
- P212 💡 Mostrar nas conversas TODA opção de fala que depende de carisma, classe, raça, kit ou outro requisito do personagem, mesmo quando ele não cumpre: aparece bloqueada, com o requisito dito de forma bem breve e intuitiva. Une ao P182 (escolhas mudam o alinhamento) e ao P183 (cores). Exemplo dele: a conversa com a dragoa Icasaracht no Icewind Dale 1
- P213 💡 Corpo de cada personagem recrutável igual à foto dele: mesmo modelo de armadura, vestimenta, capacete e arma, no jogo e no inventário; vale para todos
- P214 💡 Todo item que aparece na foto de um personagem existe de verdade, com ícone e modelo próprios iguais à foto: o que já existe é redesenhado, o que não existe é criado
- P215 💡 Machado do Kagain +2: criar o item com o modelo e o ícone do machado da foto dele, e ele já vem com o machado
- P216 💡 Espada do Dorn: ícone, modelo na mão e boneco do Dorn iguais à foto dele (a espada já existe, mas nada bate com a foto)
- P217 💡 Dois pacotes de palavras de feitiço ao mesmo tempo: o original (as palavras que ele pediu de volta no P16) fica em todos os recrutáveis e em todo personagem criado pelo jogador, desde o começo do jogo; inimigos e os outros personagens usam o outro pacote
- P218 💡 Todas as variações dos dois pacotes de palavras de feitiço incluídas: cada escola de magia, homem e mulher, e cada voz que o pacote tiver
- P219 💡 As palavras de feitiço aparecem na legenda quando o personagem conjura, nos dois pacotes de palavras (o original dele e o do jogo)
- P220 💬 Palavras de feitiço sem texto publicado (as ocultas) identificadas pelo SOM, com as melhores ferramentas de áudio gratuitas, e legendadas
- P221 💡 Legendas em português revisado para todas as falas dos pacotes de voz de todos os jogos adicionados (BG1, BG2, IWD1 e IWD2)
- P222 💡 Corpo ÚNICO de cada um dos 6 da equipe dele (a do jogo modificado que serviu de base): o boneco do mapa e o boneco de papel do inventário exatamente iguais às fotografias que ele mesmo criou
- P223 🧪 Poderes e habilidades de filho de Bhaal do protagonista permanecem até o fim da saga, em todos os jogos (também no Icewind Dale 1 e 2)
- P224 🧪 Recuperar os poderes de filho de Bhaal que o Irenicus leva no Spellhold, se a história, os livros e as regras derem uma forma
- P225 💬 Planescape: Torment, do mesmo mundo: só depois do EET pronto com todos os pedidos dele contemplados; aí decidimos JUNTOS como integrar o jogo à saga e as adaptações
- Componente 1250: Dormir, Palavras de Poder, Dissipar e os outros feitiços com limite voltam a funcionar em Legado de Bhaal
- Componente 1270: Itens mal feitos consertados: armas que não contavam a perícia, textos que prometiam outra coisa
- Componente 1280: Classes reforçadas só com o que os livros dão: monge, ladrão de classe única e discípulo do dragão
- Componente 1290: Feitiços e itens com efeito que nunca agia, consertados: Lança de Alicórnio, Invulnerabilidade, nuvem do golem de ferro e golpe da sombra
- Componente 1300: A janela de cada bolsa mostra o nome da bolsa
- Componente 1310: Trolls e revenants do Icewind Dale caem no golpe que os mataria, como os do Baldur's Gate II
- Componente 1320: Entrar no Black Pits II não tira mais os poderes de filho de Bhaal do protagonista
- Componente 1330: A cena que leva ao Cerco de Dragonspear não prende mais a tela quando Sarevok morreu
- Componente 1340: Os poderes de filho de Bhaal levados no Spellhold voltam com a alma, quando Irenicus cai no Inferno
- Componente 1350: Raças pelos livros: a escola do gnomo mago, o dardo do halfling e a resistência dos elfos a sono e encanto
- Componente 1360: Talentos do Icewind Dale 2, com janela de escolha na ficha
- Componente 1370: Kits do Icewind Dale II só com o que o jogo original ou os livros dão
- Componente 1380: O druida soma as formas e as resistências do Baldur's Gate às do Icewind Dale
- Componente 1390: A Aura de Proteção do paladino, como no livro
- Componente 1400: Poderes de classe como nos jogos originais: Destruir o Mal, a volta dos Elementais do druida e o sopro da Salamandra
- Componente 1410: Baús da masmorra de Irenicus com o que era deles: os dois arcos curtos e o pergaminho, ao lado do que outro mod pôs
- Componente 1420: O diário fecha a missão junto com a conversa: a Ilha Misteriosa e a caçada de Bodhi no Sanatório
- Componente 1430: A missão da Liga dos Mercadores fecha como no original com os doppelgangers do Stratagems

# Por dentro do projeto

## O que há aqui

| Pasta ou página | Conteúdo |
|---|---|
| [`mods/univo_eet`](mods/univo_eet) | O mod principal: raças, kits, feitiços, itens, viagem entre os jogos, avisos e correções |
| [`mods/iwd2_ui`](mods/iwd2_ui) | A interface do Icewind Dale 2 refeita no motor das Enhanced Editions |
| [`mods/univo_aparencia`](mods/univo_aparencia) | Escolha da cor de cada parte do personagem e do equipamento |
| [`ferramentas`](ferramentas) | Leitura dos formatos do Infinity Engine, geração de conteúdo, auditoria e provas em jogo |
| [`provas`](provas) | Provas por família: resistências, contrafeitiços, talentos, estresse de interface, cores e animações |
| [`docs`](docs) | O que foi medido, as decisões e os motivos |
| [PEDIDOS.md](PEDIDOS.md) | Os 225 pedidos, com critério de aceite e estado |
| [COMPONENTES.md](COMPONENTES.md) | Os 98 componentes, um a um |

Em números: 391 programas em Python e 1087 testes automáticos.

## Como o trabalho é conferido

1. **Critério antes do código.** Cada pedido diz, por escrito, como se vê que ficou pronto.
2. **Prova dentro do jogo.** Um programa abre a partida, executa as ações, grava e lê o resultado no save. Foto e leitura de arquivo complementam, não substituem.
3. **Controle em toda prova.** Ao lado do caso que tem de acontecer, há o caso que não pode acontecer.
4. **Regra do motor lida, não presumida.** Quando o texto do jogo e o comportamento divergem, a causa é procurada no executável e anotada.
5. **Exceção com motivo.** O que fica diferente do original aparece nos arquivos `docs/*-motivos.json`, com a explicação.

## O que não está aqui

- **Nenhum arquivo dos jogos.** É preciso ter as cópias originais. As ferramentas leem a sua instalação e geram dela o que for necessário.
- **A tradução dos textos oficiais e dos mods de outros autores**, que pertence aos respectivos donos.
- **Os mods de terceiros** usados na instalação. A lista, com as versões, está em [docs/MODS-VERSAO-FINAL.md](docs/MODS-VERSAO-FINAL.md); cada um se baixa na página do autor.

## Requisitos

- Baldur's Gate, Baldur's Gate II e Icewind Dale: Enhanced Edition, e Icewind Dale 2 para o conteúdo dele.
- Linux de 64 bits, Python 3.13 ou mais novo e WeiDU.
- Para as provas em jogo, o `gamescope`.

Os mods foram feitos para a combinação descrita em `docs/` e não foram testados fora dela. **Instalar mods reescreve a pasta do jogo: trabalhe sempre numa cópia.**

## Atualização

O repositório é gerado a partir do projeto de trabalho: cada mudança registrada lá passa por uma verificação de dados pessoais, chaves e arquivos de jogo e é publicada aqui automaticamente.

## Créditos e licença

O projeto depende do trabalho da comunidade do Infinity Engine, em especial os autores do EET, do WeiDU, do Near Infinity, do Sword Coast Stratagems e dos mods citados em `docs/`.

O código deste repositório está sob a [GPL-3.0](LICENSE). Baldur's Gate, Icewind Dale e Dungeons & Dragons são marcas de seus proprietários. Este é um projeto de fã, sem vínculo com a Beamdog, a Wizards of the Coast ou as demais detentoras.

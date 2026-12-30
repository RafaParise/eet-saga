# EET Saga: Baldur's Gate e Icewind Dale num jogo só

Baldur's Gate 1, Siege of Dragonspear, Baldur's Gate 2, Black Pits 1 e 2, Icewind Dale 1 e 2 numa única instalação, com a mesma equipe do começo ao fim, em português do Brasil e nativo no Linux.

Este repositório reúne os **mods**, as **ferramentas** e as **provas automáticas** escritos para isso, sobre a base do [EET](https://github.com/Gibberlings3/EET) (Enhanced Edition Trilogy) e do instalador [WeiDU](https://github.com/WeiDUorg/weidu).

> **Situação:** em desenvolvimento, com 140 de 357 pedidos concluídos. O estado de cada um está em [PEDIDOS.md](PEDIDOS.md), e o que mudou a cada dia, em [MUDANCAS.md](MUDANCAS.md).

## O que esta versão tem que o original não tem

O melhor desses jogos está nos detalhes. Em poucas linhas:

- **Uma equipe, sete campanhas.** Itens, níveis, ouro e abates seguem do Black Pits ao Trono de Bhaal, com ida e volta ao Vale do Vento Gelado no meio.
- **O jogo avisa antes de fechar uma porta.** Um guia mostra as missões de cada lugar, e cada ponto sem volta diz o que se perde.
- **Nenhum companheiro some para sempre.** Quem brigava ou ia embora espera na estalagem.
- **O que os autores deixaram pronto e esquecido volta.** Armas, livros, feitiços e cenas que existiam nos arquivos e ninguém alcançava.
- **O texto diz a verdade.** Feitiços e itens descrevem o que de fato fazem; os contrafeitiços são os últimos, ainda em revisão.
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
| **A mesma equipe do começo ao fim** | Cada jogo recomeça a equipe ou pede exportação | Níveis, experiência, itens, bolsas com o conteúdo, ouro, abates e inimigo mais forte seguem no mesmo save | 880 | P50 🔨 P6 ✅ P56 ✅ |
| **Black Pits como prólogo** | Campanha isolada | Vem antes do BG1, no nível 1, e a equipe continua dele | 880 | P5 ✅ |
| **Ida e volta ao Vale do Vento Gelado** | Não existe | No meio da saga, por um feitiço acidental do próprio personagem; Maladernoth, o lugar e o baú continuam | 810 | P3 ✅ P4 ✅ |
| **Nada se perde nas passagens** | De Dragonspear para o BG2, o ouro e quase todos os itens somem | O que não é parte da história volta, inclusive livros e itens sem uso aparente | 880 | P51 🔨 |
| **Arca da Coleção** | Não há onde guardar uma saga inteira | Uma arca à venda em cada jogo da saga, menos no Black Pits 2; todas abrem o mesmo conteúdo | 910 | P52 ✅ |
| **Mapa-múndi com todos os jogos** | Um mapa por jogo | Um mapa só, com o Icewind Dale 2 | Worldmap | P8 ✅ |
| **Universo único** | Magias, poções e munições existem só no jogo delas | O que é comum num jogo está à venda nos outros, inclusive as armas do Icewind Dale 2 e as balas atordoantes | 790 940 960 | P54 ✅ |
| **As mesmas regras e correções em todos** | Cada jogo com as suas | Correções e melhorias valem nas sete campanhas | vários | P53 ✅ P86 🔨 |
| **Sem teto de experiência** | Limite fixo por classe | Níveis até onde a tabela vai | ajuste | P13 ✅ |
| **Poderes de alto nível na saga inteira** | Só no Trono de Bhaal | Também no BG1 e nos dois Icewind Dale | ajuste | P12 ✅ |
| **Qualquer companheiro até o fim** | Kivan, Coran, Ajantis e Branwen, entre outros, não seguem ao BG2 como recrutáveis | Quem entrou na equipe pode ir até o último ato | continuidade | P57 ✅ P91 📋 |
| **Filho de Bhaal até o fim** | Os poderes do protagonista ficam pelo caminho, e o Black Pits II os tirava | Permanecem na saga inteira; os que Irenicus leva no Spellhold voltam com a alma | 1320 1340 | P223 🧪 P224 ✅ |

## A história avisa antes de fechar portas

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Guia no diário** | O diário mostra só o que já foi descoberto | Missões de cada lugar: em curso, feitas e por descobrir, e o que falta em cada parte da saga | 820 | P29 ✅ P184 ✅ |
| **Aviso antes de cada ponto sem volta** | O navio para Brynnlaw, Suldanessellar e o fim do Trono de Bhaal fecham missões sem dizer | O jogo lista o que se perde e deixa escolher ficar | 840 | P30 ✅ |
| **Aviso no fim dos Icewind Dale** | A equipe é levada embora sem pergunta | Aviso antes do fim do IWD1, do Heart of Winter e do IWD2 | 890 | P30 ✅ |

## Companheiros

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Ninguém vai embora para sempre** | Brigas, prazos e tratos desfeitos tiram o companheiro do jogo | A fala não muda; muda o destino. Quem se despedia espera na estalagem e pode voltar. São 110 falas de 42 pessoas | 620 | P35 ✅ |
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
| **A equipe da casa pronta** | Só os personagens prontos de fábrica | Seis personagens de nível 1, com cores, perícias e biografia, na tela de escolha | equipe | P38 ✅ P71 ✅ P97 ✅ |

## Raças e sub-raças

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Sub-raças para todas as raças** | No motor do BG não existem | As do Icewind Dale 2 e mais 11, com habilidades, resistências e poderes, escolhidas na criação e já aplicadas aos companheiros | 600 740 | P36 ✅ P84 🔨 |
| **Poderes dos drow** | Luzes Dançantes, Escuridão e Fogo das Fadas não apareciam na escolha | Aparecem | 610 | P36 ✅ |
| **Bônus raciais que funcionam** | Os bônus contra goblins, gigantes e aberrações não valiam nas sub-raças | Valem | 750 | P36 ✅ P191 🔨 |
| **Toda raça, qualquer classe** | Combinações proibidas | Liberadas, também o gnomo em todas as escolas de magia | 680 | P70 ✅ |
| **Novas raças jogáveis** | Orc, goblin, hobgoblin, kobold, gnoll, ogro e parecidas são só inimigos | Escolhíveis, com ajustes, limites e poderes do *Complete Book of Humanoids* (AD&D 2ª edição) | 2 | P111 ✅ P112 ✅ P143 ✅ |
| **Corpos próprios** | O gnomo usa o corpo do anão; as raças novas têm modelos pobres | Em trabalho: gnomo distinto, modelos refeitos, versões femininas e lobisomens | em trabalho | P119 ✅ P134 ✅ P144 ✅ |
| **Raças pelos livros** | Traços do livro que o jogo não aplicava | A escola do gnomo mago, o dardo do halfling e a resistência dos elfos a sono e encanto | 1350 | P191 🔨 |

## Classes, kits e progressão

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Classe dupla que não joga fora o passado** | As estrelas de perícia da classe antiga ficam adormecidas | Valem sempre | 630 | P67 ✅ |
| **Classe dupla explicada** | A escolha é definitiva e o jogo quase não explica | Um manual antes e um resumo do que muda antes de confirmar | 640 | P68 ✅ P69 ✅ |
| **As duas classes voltam a crescer** | A classe antiga para para sempre | Depois do empate, as duas evoluem, com os poderes de nível de cada uma | 760 | P65 ✅ |
| **Classes fracas reforçadas** | Monge frágil no começo, ladrão puro e discípulo do dragão para trás no fim | Reforço para as três; hoje só com o que os livros dão (1280) | 670 | P66 ✅ |
| **Feiticeiros com a conta certa** | Alguns com magias por dia a mais ou a menos | A tabela da classe, Baeloth inclusive | 700 1150 | P142 ✅ |
| **Todos os kits** | Cada jogo com os seus | Os do BG, do IWD1 e do IWD2 juntos; sacerdotes, paladinos e monges do IWD2 com os poderes e as tendências de lá | 970 980 | P95 ✅ P92 ✅ P96 🔨 |
| **Bardos com mais repertório** | Espadachim, Bufão e Escaldo só com a própria canção | Também as seis canções do Icewind Dale, com volta à própria quando quiserem | 1100 | P94 ✅ |
| **Paladino e druida completos** | Na junção dos jogos, o paladino perdeu usos da Proteção contra o Mal, cinco magias do druida ficaram só com o clérigo e duas formas ganharam aceleração indevida | Como no jogo de origem | 1040 1170 990 | P37 ✅ P94 ✅ |
| **Talentos do Icewind Dale 2** | Não existem fora dele | 45 talentos em toda a saga, escolhidos numa janela na ficha; seguem na exportação, no save e na volta da morte | 1360 | P89 🔨 |
| **Perícias do Icewind Dale 2** | Na conversão, os testes de perícia dos diálogos viraram testes de atributo | 14 perícias na ficha, e a perícia volta como alternativa em 61 conversas: quem passava continua passando | 1360 | P90 📋 |
| **Regras lado a lado** | | Texto que explica as diferenças de regra do IWD2 | [documento](docs/COMO-FUNCIONA-O-IWD2.md) | P88 ✅ |
| **Só o que os livros dão** | | Monge, ladrão de classe única e discípulo do dragão reforçados com o que está nos livros, sem vantagem inventada | 1280 | P199 🔨 |
| **Kits do Icewind Dale 2 com fonte** | | Cada poder vem do jogo original ou de livro; o que não tinha fonte saiu | 1370 | P199 🔨 |
| **Poderes de classe como eram** | Trocados por mods | Destruir o Mal, a volta dos Elementais do druida e o sopro da Salamandra; a Aura de Proteção do paladino como no livro | 1400 1390 | P205 ✅ |
| **O druida soma os dois jogos** | Cada jogo com as suas formas | As formas e as resistências do Baldur's Gate com as do Icewind Dale | 1380 | P205 ✅ |
| **Nenhuma classe original de fora** | | As dos quatro jogos continuam escolhíveis, e as novas só se somam | conferência | P206 📋 |

## Magia

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **As 48 magias que faltavam** | Só no Icewind Dale 2 | Na saga, com os números de lá, criaturas e pergaminhos | 975 | P93 ✅ P17 ✅ |
| **Feitiços que ninguém alcançava** | Prontos nos arquivos, sem forma de aprender: Transformação Drow, Porta Dimensional e outros | Escolhidos na criação e na subida de nível, com pergaminho à venda | 977 | P155 ✅ P156 ✅ |
| **A descrição diz a verdade** | Textos que prometem um número e entregam outro | Cada feitiço e sub-raça descreve o que faz; faltam os contrafeitiços, em revisão (P179 🧪) | 985 | P154 🧪 P138 🔨 |
| **Concha Divina** | O texto promete resistência que ela não dava | 10 de resistência a eletricidade, fogo, frio e ácido | 1175 | P154 🧪 |
| **Alcance à vista** | A área das magias é uma opção escondida | Aparece ao mirar | opções | P158 ✅ |
| **Magia desvairada sem estrago permanente** | Um surto podia trocar as cores do personagem quase para sempre | Passa em um dia, e as cores escolhidas voltam. As 54 magias de surto foram forçadas em jogo | 1140 | P146 ✅ |
| **Transformações que voltam certas** | | Cada forma foi provada em jogo: ao voltar, corpo, itens e cores são os de antes | 3 | P145 ✅ |
| **Feitiços úteis na dificuldade máxima** | Em Legado de Bhaal todo inimigo ganha 12 níveis, e Dormir deixa de funcionar contra qualquer um | Pegam as mesmas criaturas da dificuldade normal, e nenhuma a mais | 1250 | P181 🔨 |
| **Terremoto** | A magia de 7º nível parecia não fazer nada | Conferida e provada em jogo | revisão | P162 ✅ |
| **Magias repetidas** | | Lista das que são iguais entre os jogos, para escolher a melhor versão | [documento](docs/MAGIAS-IGUAIS.md) | P152 🔨 P153 📋 |

## Itens e lojas

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Itens prontos que ninguém entregava** | Armas, escudos, armaduras e livros feitos pelos autores e esquecidos nos arquivos: Drusus, Redshield, Corte da Víbora, Vingança de Sartessa... | À venda em lojas que combinam com eles | 870 800 | P22 ✅ P48 ✅ |
| **Itens que os autores não terminaram** | Orgulho de Durlag incompleto; Medalhão Fantasma com descrição "(provisório)"; Anel das Tempestades só com nome e desenho; quatro Poções de Poder, a Pedra Fria, o diário da Vicross e a Carta do Traidor | Terminados, com história, efeito e preço | 870 900 1180 | P62 ✅ P109 ✅ |
| **A carta de Garradun** | A versão aberta existe e nenhum caminho levava a ela | Abre ao usar | 800 | P22 ✅ |
| **A descrição diz o número certo** | Textos que não batem com o efeito | Cada item diz o que faz | 1020 | P61 ✅ |
| **Lâmina de Aihonen** | Só é +5 no Lago Dinneshere | +5 sempre, e o texto diz isso | 1090 | P161 ✅ |
| **Armas de arremesso em toda parte** | Raras, sobretudo no começo | Facas, machados, martelos e lanças em todas as lojas e nas estalagens que vendem armas | 100 710 | P27 ✅ |
| **Machados de duas mãos** | Só no Icewind Dale | Na saga inteira | 200 | P17 ✅ |
| **Únicos de verdade** | A loja vende de novo o item único que a equipe já tem | Sai das lojas, em todos os jogos | 300 830 | P28 ✅ |
| **O que ficou para trás no Black Pits** | Perdido | À venda no BG1 e no BG2 | 720 | P28 ✅ |
| **Arsenal no começo do Black Pits** | Começo com quase nada | Um de cada no chão, com arma para toda perícia, nos dois Black Pits | 730 1240 | P7 ✅ P173 ✅ |
| **Dos Nomes Proibidos** | "Tanar'ri" e "baatezu" aparecem sem explicação, herança do corte de "demônio" e "diabo" nos livros de 1989 | Um livro à venda em cinco jogos conta essa história | 930 | P63 ✅ |
| **Item que gruda** | O Escudo Grande da Deirdre não sai mais do inventário | Nada mais fica preso, invisível ou inexistente na mochila | 1260 | P196 🔨 |
| **Bolsas cheias** | Uma bolsa com centenas de itens demora a abrir e trava ao rolar | Em medição, para abrir na hora | em trabalho | P197 🔨 |
| **Limpeza final** | Restos e repetições que só confundem | Aproveitar o que faz sentido e tirar do caminho o que está quebrado | na fila | P195 🧪 |
| **Armas e textos mal feitos** | Armas que não contavam a perícia, textos que prometiam outra coisa | Consertados | 1270 | P61 ✅ |
| **Efeitos que nunca agiam** | Lança de Alicórnio, Invulnerabilidade, a nuvem do golem de ferro e o golpe da sombra | Agem | 1290 | P138 🔨 |
| **A bolsa diz o próprio nome** | A janela de toda bolsa é igual | Mostra o nome dela | 1300 | P197 🔨 |

## Defeitos do jogo original corrigidos

| Defeito | Como ficou | Componente | Pedido |
|---|---|---|---|
| Áreas mudas, porque a música citada não existe | Ganharam a música que faltava | 860 | P61 ✅ |
| Um caixote de Dragonspear sempre vazio | Tem conteúdo | 860 | P61 ✅ |
| O lich Korkorran não carregava o capuz que ele mesmo fez | Carrega | 870 | P61 ✅ |
| Falas que tratam homem por mulher e mulher por homem na tradução oficial | Corrigidas | 1190 | P19 🔨 P108 ✅ |
| Pessoas, itens e lugares com nome trocado, vazio ou em código | Nome certo, com cada caso anotado | | P108 ✅ |
| Arma ou escudo que some da mão em certos corpos | Aparece | 1050 | P105 ✅ |
| O Chapéu de Mago some da cabeça de algumas raças | Aparece em todas, nos dois sexos | 1080 | P126 ✅ |
| Flecha que não aparece no arco ao mirar | Aparece na corda e some no disparo | 1070 | P117 ✅ |
| Uma cena que travou sem deixar fechar | Procurada; sem novo relato | acompanhamento | P44 ➖ |
| Defeitos conhecidos na internet, jogo a jogo | Em levantamento: relatos de 26 repositórios da comunidade já colhidos e medidos aqui; fóruns começados | [documento](docs/BUGS-CONHECIDOS.md) | P174 🔨 |
| A Ilha Misteriosa e a caçada de Bodhi no Sanatório ficam abertas no diário depois da conversa que as encerra | O diário fecha junto | 1420 | P87 🔨 |

## Gatilhos e travas

O que faz uma saga longa parar no meio. Cada caso é lido no roteiro do jogo e depois provado em partida.

| Situação | O que acontece | Como está | Pedido |
|---|---|---|---|
| **Justiça Pálida, no Abismo de Dorn** | Pisar no lugar certo não abre a parede. A passagem só funciona depois da missão da Voz, e o jogo não avisa | Causa encontrada e [explicada passo a passo](docs/JUSTICA-PALIDA.md); é regra do original, não defeito | P170 ✅ |
| **Trolls e revenants que não morrem** | Relato no Icewind Dale 1 convertido: caem e nunca morrem | Consertado: caem no golpe que os mataria | P169 ✅, componente 1310 |
| **Torre de Vigia sem monstros** | No primeiro andar nada nasce, por uma combinação de mods | Bloco do roteiro localizado; conserto por fazer | P169 ✅ P176 🔨 |
| **Chefes que somem ou não atacam** | Purvis, Vaarglan, a saída da casa do Malavon, o Templo de Tempus | Purvis e Malavon certos em jogo; os outros em prova | P169 ✅ |
| **Save do começo da campanha** | O jogo gravava antes da abertura; carregar esse save começava tudo errado | A gravação espera a abertura acabar | P171 ✅, componente 1210 |
| **Passagens entre os jogos** | Uma falha aqui custa a saga inteira | Provadas com a mesma equipe; revisão geral em curso | P82 📋 |
| **A cena que leva ao Cerco de Dragonspear** | Podia prender a tela depois da morte de Sarevok | Consertada | P169 ✅, componente 1330 |
| **Liga dos Mercadores** | Com os doppelgangers do Stratagems, a missão podia ficar aberta para sempre | Fecha como no original | P87 🔨, componente 1430 |

## Defeitos de mods corrigidos

| Defeito | Como ficou | Componente | Pedido |
|---|---|---|---|
| Quatro lobos dos encontros de estrada do BG1 sumiram por um nome estragado | Voltaram | 950 | P61 ✅ |
| Criaturas do Icewind Dale 1 rebalanceadas pela conversão | Números do jogo original: 663 criaturas e 38 armas | ferramenta | P149 ✅ |
| Kits do Icewind Dale 2 sem os poderes de origem | Com os poderes, as tendências e a classe pura | 970 | P139 🔨 |
| Mods que mexem na história | Conferidos arquivo a arquivo contra o original | [documento](docs/HISTORIA-INTACTA.md) | P87 🔨 |
| Defeitos conhecidos de cada mod e das combinações entre eles | Em levantamento, com projetos parecidos e atualizações | [documento](docs/BUGS-CONHECIDOS.md) | P175 🔨 P176 🔨 P177 🔨 P178 🔨 |
| Dois arcos curtos e um pergaminho tirados dos baús da masmorra de Irenicus | De volta, ao lado do que o outro mod pôs | 1410 | P87 🔨 |

## Aparência e cores

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Escolher o corpo** | A classe e a raça decidem | Bonecos do BG1 e do BG2 convivem, à escolha na criação, com nome; mantos simples, com capa ou capuz | 0 | P98 ✅ P101 ✅ P103 ✅ P113 ✅ |
| **Cores completas e ao vivo** | Duas cores de roupa, pele e cabelo | Couro, metal, armadura e cada parte da roupa, em quadrados, com o boneco mudando na hora | 0 | P102 ✅ P114 ✅ |
| **Rupert, o tintureiro** | Não existe no original; no mod, tinta era poção de beber | A mesma janela de cores, com prévia e preço, também no meio do jogo | 1 | P128 ✅ P131 🧪 P132 🧪 P110 ✅ |
| **Pintar a arma, o escudo e o elmo** | Impossível | Cada parte com a sua cor; começa na original (1160) e dá para voltar a ela. Em andamento | | P127 🔨 |
| **Bolsas pintáveis** | Impossível | Na fila: couro pinta couro, metal pinta metal | na fila | P198 📋 |
| **A cor do item vale quando vestido** | A cor da pessoa cobre a do item | O item mostra a dele | 1030 | P129 🧪 |
| **Ícone, figura e boneco iguais** | O ícone é de um jogo e o boneco de outro: em sete desenhos eram objetos diferentes | Elmos e bordão iguais nos três lugares; ícone com a cor que o texto diz | 1110 1130 | P129 🧪 P121 🔨 |
| **Itens de gigante com tamanho de gigante** | A Clava de Ettin parece uma clava comum | Maiores no corpo e no inventário | 1200 | P122 🔨 |
| **Todo corpo mostra todo item** | Corpos sem desenho para certos itens | Variantes por raça | 1050 1080 | P126 ✅ |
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
| Personagens | Companheiros, prontos e coadjuvantes, depois das mudanças | P142 ✅ |
| Magia sobre resistência | 12 tipos de dano e 20 estados, com proteção natural, de item e de magia: 248 casos em jogo, todos certos | P163 ✅ |
| Magias acumuladas | 134 magias juntas, 101 conferências, nenhuma diferença | P164 ✅ |
| Feitiços e contrafeitiços | Cada remoção contra cada proteção. Já medido: Dissipar contra alguém cinco níveis acima nunca funciona, embora o texto prometa 1% | P179 🧪 |
| Todos os feitiços ao mesmo tempo | Comportamento certo sob carga | P180 📋 |
| Estresse da interface | Milhares de cliques sorteados, com semente gravada para repetir | P165 ✅ |
| Estresse de itens, equipe e componentes | Poções e itens aos milhares; recrutar e dispensar de todas as formas | P166 ✅ P167 ✅ P168 📋 |
| Auditoria final | Uma só, com tudo, antes de cada versão | P148 🔨 P55 ✅ |
| O melhor que a comunidade tem | Mods e atualizações, um a um, com cada componente explicado | P21 ✅ P76 ✅ P77 ✅ P18 ✅ |

## Versão 2: ideias guardadas

Não foram descartadas. Ficaram para depois da versão final, para que ela termine P150 📋.

- **Mods de personagens:** todos os que couberem, traduzidos e com marca de origem P49 💡 P78 💡 P79 💡 P80 💡
- **Arte refeita:** ícones, figuras e modelos de todos os itens e personagens, cada arma com o próprio boneco P115 💡 P116 💡 P120 💡 P123 💡 P130 💡 P133 💡 P147 💡
- **O que se carrega, à vista:** bolsas, aljavas, armas nas costas e na cintura, capas, anéis e o Boo no ombro do Minsc P124 💡 P125 🔨 P188 💡 P189 💡 P190 💡
- **Gestos:** varinha na mão, beber a poção, ler o pergaminho, frascos que voam iguais ao ícone P185 🔨 P186 🔨 P187 💡
- **Raça e classe no corpo:** asas, chifres, olhos, escamas e auras P193 💡 P194 💡
- **Luz e escuridão** valendo para cada raça P192 💡
- **Escolhas que mudam o alinhamento**, com marca nas respostas P182 📋 P183 📋
- **A mesma saga no celular:** retirada da lista P42 ➖
- **Mais classes e feiticeiros dos livros**, o discípulo do dragão completo, monge e ladrões revistos P200 🔨 P201 💡 P202 💡 P203 💡 P204 💡
- **Corpos à altura:** modelos para as classes novas, voo, o elemento visível no golpe, um corpo só por personagem e a equipe igual às fotografias P207 💡 P208 💡 P209 💡 P210 💡 P213 💡 P222 💡
- **Itens das fotografias**, com o que Sarevok, Kagain e Dorn carregam P211 💡 P214 💡 P215 💡 P216 💡
- **Palavras de feitiço:** dois pacotes, todas as vozes, com legenda; e legenda nas falas P217 💡 P218 💡 P219 💡 P220 💬 P221 💡
- **Toda opção de fala à vista**, com o requisito quando ele falta P212 💡
- **Planescape: Torment**, só depois desta saga pronta P225 💬

## Bastidores

Pedidos que cuidam do trabalho, e não do jogo: provas em cópia idêntica P72 ✅, testes sem ninguém por perto P75 ✅, toda queda investigada P24 ✅, nenhum pedido esquecido P135 ✅, organização, espaço e custo P45 ✅ P73 ✅ P74 ✅ P136 ✅ P137 ✅ P160 🔨.

## Componentes dos livros e das revisões de falhas

O que cada um faz, pelo número com que se instala. Cada componente traz no próprio arquivo o motivo e o nome da prova que o confere.

| Componente | O que faz |
|---|---|
| 1440 | O Sequestro do Boo não perde mais o Minsc |
| 1450 | Quem se despede para sempre espera por você na estalagem |
| 1460 | Derrota em Dragonspear não prende mais a tela |
| 1470 | Consertos do EE Fixpack que a junção dos jogos perdeu |
| 1480 | Conversas do Icewind Dale com as respostas que faltavam |
| 1490 | O Sequenciador Menor do Paladino de Mystra não fecha mais o jogo. Só para quem já o tinha num save: personagem novo não o recebe, porque ele não está nos livros |
| 1510 | Anomen não some quando vence o prazo de Saerk |
| 1530 | Oito defeitos que os autores já consertaram e ainda não publicaram |
| 1540 | Quem você recusa no primeiro encontro espera por você |
| 1550 | Irenicus no Inferno: o golpe final sempre chama o fim de Shadows of Amn |
| 1560 | Machados de duas mãos, o esqueleto do Devorador de Almas e Ajantis |
| 1570 | Guello agradece pelo resgate: a missão do Abismo de Dorn |
| 1580 | Icewind Dale II: o inimigo em alerta procura quem consegue perceber |
| 1590 | Três defeitos conhecidos dos mods: os monstros do primeiro andar da Torre de Vigia |
| 1600 | Os templos do Icewind Dale I e II voltam a vender o que vendiam |
| 1610 | Legado de Bhaal: o inimigo de salvaguarda muito boa volta a resistir |
| 1620 | O jogo não fica mais preso em duas cenas quando quem devia falar já morreu |
| 1630 | Diário: uma missão que ganha tarefa nova volta para as missões em curso |
| 1640 | Em Athkatla, item que solta magia sozinho não chama mais os Magos Encapuzados |
| 1650 | Retratos do sétimo e do oitavo da equipe |
| 1660 | Encontros sorteados em bandos coerentes, em número à altura da equipe |
| 1680 | Abertura de Siege of Dragonspear: a equipe não dorme mais no chão |
| 1690 | Inimigo aprisionado por magia também conta como caído |
| 1700 | O familiar atravessa de um jogo ao outro e acompanha o dono |
| 1710 | O que ficou no baú da viagem de Siege of Dragonspear chega a Shadows of Amn |
| 1720 | Emboscadas de viagem de Baldur's Gate sorteadas |
| 1730 | Tabelas do Livro do Jogador: classe de armadura, furtividade e magia |
| 1740 | O machado de duas mãos comum passa a ser um só |
| 1750 | O que a equipe ganha em Icewind Dale volta com ela |
| 1760 | Um diário de cada jogo da saga para colecionar |
| 1770 | As anotações de Icewind Dale ficam no diário depois da vitória |
| 1780 | Os convidados também chegam sem nada a Icewind Dale |
| 1790 | A interface volta sempre depois das cenas de chegada e de volta de Icewind Dale |
| 1800 | Quem acha armadilhas por magia, item ou dom também tenta desarmar |
| 1810 | O diário de cada Icewind Dale abre e fecha com as páginas sobre o mago das viagens |
| 1820 | A interface não some mais nas conversas depois da volta de Icewind Dale 1 |
| 1830 | No começo do Cerco de Dragonspear, o que os convidados levavam também fica guardado |
| 1840 | O tempo de execução de 26 magias é o do livro |
| 1850 | A escola de cada magia e as escolas proibidas do mago especialista são as do livro |
| 1860 | Nove magias de proteção e utilidade duram o que o livro diz |
| 1870 | Druida de 7º nível ou mais não cai no encanto de dríade, hamadríade e ninfa |
| 1880 | Lutar com duas armas e arremessar com Força seguem o livro |
| 1890 | A regeneração de quem tem Constituição 20 ou mais segue o livro |
| 1900 | Proteção Contra Mortos dura 1 turno por nível, como no livro |
| 1910 | Bichos que atiram ganham a animação de tiro |
| 1920 | Inundar a mina da Floresta do Manto com o Davaeorn vivo não trava mais a saga |
| 1930 | Poquelin e os gêmeos Isair e Madae não travam mais a saga se uma magia os tirar |
| 1940 | Apertar Escape na viagem a Icewind Dale não congela mais o jogo na tela preta |
| 1950 | O convidado morto volta a aceitar clique no retrato |
| 1960 | A Neera convidada volta a conversar e continua convidada depois de morrer |
| 1970 | O que ficou no Vale do Vento Gelado aparece à venda no resto da saga. Entra na próxima versão |
| 1980 | Os oito martelos de arremesso do Icewind Dale 2 voam como martelos |

## Chegaram agora

Ainda sem lugar nas seções acima.

- P226 💡 Versão 2: levar a inteligência de luta do Stratagems aos dois Icewind Dale (inimigos usarem magias, poções, alvos e pedidos de ajuda como no Baldur's Gate)
- P227 🔨 Equipe com 8 (6 mais 2 convidados) nas missões que só fazem sentido assim, em toda a saga; exemplo a seguir à risca: resgate da Dynaheir, com o Minsc de 7º e ela de 8ª, sem mandar ninguém embora
- P228 🔨 O 7º e o 8º aparecem como personagem normal: retrato na tela e acesso ao inventário, ficha e magias
- P229 ✅ Os convidados e os que saem da equipe também lançam Encontrar Familiar e ficam com o familiar deles depois de sair
- P230 💡 Familiar segue o dono sempre, com botão para ligar e desligar ao clicar no familiar, como nos roteiros da equipe
- P231 🔨 Controlar os 2 convidados como qualquer um da equipe, inclusive na luta em dificuldade extrema: clicar, mandar andar, atacar, usar item e lançar magia
- P232 ✅ Diário, notas escritas pelo jogador e tudo que é anotado ao longo do jogo vão junto por toda a saga
- P233 ✅ Um diário de cada jogo para colecionar: item com ícone de livro de couro e o emblema do jogo (Black Pits, BG1, SoD, BG2, ToB, IWD1, IWD2), que abre para ler o que se viveu ali; os originais desses livros também se guardam
- P234 ✅ Algumas casas para a equipe pela saga, inclusive a de Siege of Dragonspear que ele viu em um mod
- P235 ✅ Começo de Siege of Dragonspear: a equipe não dorme no chão enquanto o protagonista está na cama; a cena tem de fazer sentido
- P236 ✅ Quem sai da equipe com o familiar mantém também a vida extra e os outros benefícios que o familiar dá ao dono
- P237 💡 Todos os tipos de familiar que existem em D&D, somados aos originais sem substituir nenhum
- P238 💡 Tela ao lançar Encontrar Familiar para escolher QUALQUER familiar, sem trava de alinhamento: foto das conversas, modelo em jogo, habilidades, magias que terá no futuro, nome e, se possível, cores
- P239 📋 Inimigos sorteados e variados em todos os lugares da saga: uma rolagem de dados decide quem aparece (xvarts, kobolds, ladrões, gibberlings e outros, com magos e clérigos no meio), em vez de sempre os mesmos tipos; exemplo dele: a estrada para o Braço Amigo e para Beregost
- P240 📋 Sempre uma quantidade maior de inimigos, à altura da equipe: nunca um ou dois gibberlings contra 6 a 8 personagens
- P241 💡 Corpo na criação de personagem: masculino, feminino, de dupla natureza ou sem sexo, adaptado aos livros e jogos oficiais
- P242 💡 Identidade, tratamento e origem na criação (masculino, feminino, neutro; de nascença, espírito distinto do nascimento, transmutado, mutável), adaptados aos livros e jogos oficiais
- P243 💡 Afinidade na criação (homens, mulheres, ambos, sem interesse), separada do corpo e da identidade, fechando os romances que não combinam
- P244 💡 Reconhecimento pontual em conversa do corpo, da identidade e da origem, coerente com Forgotten Realms, sem reescrever a campanha
- P245 💡 Suprimentos para acampar: descansar fora de pousada ou casa consome suprimento
- P246 💡 Cansaço e fadiga realistas, pela Constituição de cada personagem: não dá para viajar dias seguidos a pé sem descansar
- P247 💡 Viagem muito longa exige suprimento suficiente antes de partir, sem nunca impedir de terminar o jogo
- P248 💡 A viagem relata quantas vezes a equipe descansou, e os descansos aumentam o tempo de viagem
- P249 💡 Em cada descanso da viagem rolam os dados: aparecem inimigos ou não
- P250 💡 Se um personagem precisa descansar, todos descansam junto
- P251 💡 Exportar o personagem leva o familiar junto, já evocado, de um jogo para o outro
- P252 💡 Na criação do personagem, quem escolhe Encontrar Familiar pode começar o jogo com ele já evocado ou não: a pergunta vem logo depois de escolher a magia
- P253 💡 Personagem já criado antes ou exportado que tenha Encontrar Familiar no repertório vê a mesma pergunta depois de pôr o nome
- P254 💡 Todo recrutável que lança Encontrar Familiar ou a tem por habilidade especial já começa o jogo com o familiar evocado ao lado, onde as regras, os livros e a história permitirem
- P255 💡 O familiar dos recrutáveis age sozinho: segue o dono, ataca inimigos e o resto, por roteiro automático
- P256 💡 Recrutável que só alcança a magia lendo pergaminho não começa com familiar: só ganha um se o Rafael fizer isso jogando
- P257 💡 O familiar de cada recrutável é escolhido pela história, personalidade e características dele, entre todos os familiares (originais e acrescentados)
- P258 ✅ Revisar, antes de implementar, a ideia de recrutáveis que evocam criatura específica (Tiax, Faldorn, Hexxat e outros) a terem como companheira, com as regras, livros, jogos e a história de D&D e Forgotten Realms
- P259 💡 Criatura evocada específica vira companheira do recrutável, personalizada como os familiares, só no que o Rafael aprovar da revisão
- P260 💡 Analisar TODOS os companheiros da saga que evocam criatura específica que só eles podem, e aplicar a decisão A a cada um (os exemplos Tiax, Faldorn e Hexxat são regra geral)
- P261 💡 Companheiro animal ou criatura pode ser guardado no inventário; animal grande e morto-vivo num compartimento mágico ou artefato que caiba na história do jogo
- P262 💡 Companheiro animal e familiar podem ser ressuscitados por poder ou pergaminho, e tudo volta como se nunca tivessem morrido
- P263 💡 Patrulheiro pode escolher ter ou não um animal como companheiro
- P264 💡 Todo recrutável em que caiba já começa com familiar ou animal companheiro, escolhido pela personalidade, história e contexto dele
- P265 💡 Toda criatura morta deixa cadáver que fica no lugar até a equipe descansar ou viajar, inclusive recrutáveis e personagens criados
- P266 💡 O cadáver de companheiro, familiar ou animal pode ser coletado e carregado no inventário, ocupando espaço e peso, como os corpos das missões; ao ressuscitar, o ícone some e ele surge do feitiço, como o familiar
- P267 💡 Ícone de cadáver próprio para cada recrutável e para cada personagem da equipe que o Rafael trouxe
- P268 💡 Para personagem criado depois, ícone de cadáver genérico por raça, sexo e tipo de personagem
- P269 💡 Familiares e companheiros não ocupam o limite de criaturas evocadas
- P270 ✅ Limite de criaturas evocadas: manter se as regras dos livros e dos jogos o tiverem; senão, remover
- P271 💡 Aviso antes de descansar ou viajar quando fica um corpo para trás, com a opção de recolher; vale também para familiares e companheiros animais
- P272 💡 Companheiros e familiares carregam itens no próprio inventário, com o peso que as regras permitem, e podem levar bolsas
- P273 💡 Companheiros e familiares equipam e usam itens conforme o corpo (dedos para anel, por exemplo), a inteligência e as regras dos livros e jogos
- P274 ✅ Apresentar o plano de implementação de tudo o que ele pediu sobre companheiros e a lista do que ele ainda não decidiu
- P275 🧪 Quem lança Encontrar Armadilhas (magia ou pergaminho), ou acha armadilha por dom próprio, também desarma, se couber nas regras, nos livros de D&D e em Forgotten Realms; o ladrão deixa de ser obrigatório para seguir a saga
- P276 🔨 Tudo no jogo segue os livros de regras: ler o livro e ver aquilo acontecer no jogo, unificado em toda a saga; vale para tudo o que existe e para o que for acrescentado depois (a apoteose do discípulo de dragão e o voo são só exemplos)
- P277 💡 Boo como companheiro animal: anda ao lado do Minsc no mapa e, quando vai para o inventário, aparece no ombro dele
- P278 💡 Familiar guardado aparece no dono, como o texto dele diz (o pseudodragão com a cabeça para fora da bolsa é o exemplo): vale para todos os familiares em que couber
- P279 💡 Bolsa carregada por companheiro animal ou familiar aparece no corpo dele, como no personagem; arma e item equipados aparecem no corpo, e o que está só no inventário não aparece
- P280 💡 Modelos novos feitos para as duas formas de gráfico do jogo (a lisa e a de pixel, que ele mais usa), sem contorno preto desenhado
- P281 🔨 Icewind Dale 1 comeca sem nada; tudo o que se ganha nele (itens, livros, ouro, derrotas, inimigo mais forte, diario, notas) entra junto no Icewind Dale 2, da equipe e dos convidados
- P282 🔨 Voltar dos dois Icewind Dale para o lugar onde a saga parou com tudo o que se ganhou nos dois, sem perder nada fora do que a história tira, e poder usar e colecionar até o fim do Trono de Bhaal
- P283 📋 Convidado que morre: não ressuscita sozinho na ida ao Vale; da para levar o corpo (no inventário) até ter feitiço, pergaminho ou templo, e ressuscita sem problema em qualquer jogo
- P284 🔨 Andar a vontade por todo jogo ja concluido, ir e voltar entre todos (BG1, Dragonspear, BG2, Trono, Icewind Dale 1 com Heart of Winter e Trials of the Luremaster, Icewind Dale 2), para fazer missão que ficou para trás, também com a saga inteira fechada
- P285 🔨 Saber sempre, e antes, o que se perde de forma irreversivel por história, enredo ou contexto (missões que se excluem, pontos sem volta)
- P286 🔨 Viagens aos dois Icewind Dale com história profunda e imersiva: destino que atravessa passado e futuro, as visoes do xamã Hjollder e da Visionaria da Escuridão Fria; ele le as falas do mago e decide
- P287 🔨 Mago novo, num mod nosso, no lugar do Maladernoth: adivinho especialista muito velho e fora da curva, dentro das regras; motivo das duas viagens ligado ao portal, a Belhifet e ao sacrifício de Jerrod no 1, e ao equivalente no 2; so com base oficial
- P288 🔨 Luth Hornraven em combate: o de 1281 e o velho, entre os chefes mais dificeis da saga, so com o que o livro da ao transmutador; nada se rouba nem cai, so uma carta (três versões); matar o de 1281 tem consequencia sem volta
- P289 🧪 Itens dos Icewind Dale 1 e 2 que a equipe não pegou aparecem a venda no resto da saga, em lojas certas e no jogo certo para a força de cada um; arma única de escolha (a forjada) não aparece nas outras formas; descrição ganha so uma frase com a data e o motivo de ter saido do Norte, sem mudar a história original
- P290 🔨 Páginas do mago no diario de cada Icewind Dale: a PRIMEIRA diz se aceitamos ou não a viagem (na 1 e na 2) e, no Vale, se falamos com ele ou não (no 2 ele pede para não falar, e entende)
- P291 🔨 O diario de cada Icewind Dale FECHA com uma página sobre o mago: quem foi, o que fez, como terminou, sem ponta solta
- P292 🔨 Consequencia BEM PESADA por matar Luth Hornraven em qualquer época: dentro do Icewind Dale 1, dentro do 2, e fora deles, antes ou depois de completar o 1 ou o 2, porque sem ele os mercenários nunca chegam ao passado para lutar e vencer
- P293 🔨 A volta de cada Icewind Dale acontece quando a equipe pede: no 1, vai ao Luth mais novo e pede que ele guarde as coisas até ela voltar; vencer não expulsa ninguém do Vale; com explicação pela história, regras e livros
- P294 🔨 A vitória do Icewind Dale 1 leva a equipe a casa do xamã Hjollder, em Kuldahar: a mesma fala gravada e a conversa original do fim do jogo, com um texto a mais em que ele leva de volta ao Heart of Winter (Lonelywood); dali ela anda a vontade e, quando quiser ir embora, fala com o Luth na taverna para guardar os itens
- P295 📋 A funda gira na mão com a bala à vista, na cor da bala que vai ser atirada
- P296 📋 A flecha no arco e o virote na besta aparecem, antes do tiro, na cor da munição que vai ser atirada
- P297 📋 A corda do arco e a da besta aparecem e se movem com o tiro
- P298 🔨 Corrigir as animações de arremesso do martelo e da lança (e das outras armas de arremesso): a arma sai da mão, voa certa e volta a aparecer
- P299 ✅ Armas de arremesso, fundas, arcos, bestas e as munições, com as variantes, sempre à venda nas lojas correspondentes de todos os jogos da saga
- P300 ✅ Toda arma de arremesso (martelo, faca, machado, lança, que hoje só tem a comum, e dardo) tem variantes, como +2 de fogo ou de gelo, para servir até o fim da saga contra todo tipo de inimigo, sem obrigar a trocar de arma
- P301 📋 Mod de preconceito de raça e sub-raça em toda a saga: quem fala com um drow, um duergar ou um meio-orc reage à raça, tanto se for o protagonista quanto se for alguém da equipe que está falando (exemplos dele: o protagonista bardo drow, a Astrid duergar, a Bodil meia-orc, malvista por orcs e pela maioria dos humanos). É para o final do projeto
- P302 🧪 Toda pessoa que vem falar com a equipe vai sempre até o protagonista, em vez de parar em qualquer um que encontrar; procurar primeiro se já existe mod que faça isso
- P303 📋 Auditoria completa de fechamento usando a guerra de Siege of Dragonspear contra o exército da Caelar: dezenas de pessoas atacando ao mesmo tempo com magias, contingências, varinhas e poções, para testar desempenho, funcionamento e a luta, com a elfa Avariel entre os que lutam e as classes já corrigidas
- P304 📋 Equilibrar todas as classes e raças sem fugir das regras: nenhuma classe melhor que as outras nem obrigatória
- P305 📋 O preconceito de raça nunca tira do personagem registro de diário, conversa, missão ou informação: só acrescenta o comentário maldoso, com base na história e no contexto do mundo
- P306 📋 Ninguém repete a mesma frase: a cada conversa a pessoa diz o que ainda não disse, até uma frase final que mostra que não tem mais nada a contar nem registro a dar; hoje as falas saem por sorteio e é preciso insistir
- P307 📋 Quem só tem registros de diário e informações que o personagem já obteve com outra pessoa vai direto para a frase genérica de que não quer conversar
- P308 🔨 Dados de base de todas as armas conforme os livros, revisando lança, bastarda, clava, maça, alabarda, lança de arremesso e as demais (as citadas são exemplo): dado, dado contra grandes, velocidade, tipo de dano, mãos e regra especial (bastarda em duas mãos, lança contra carga)
- P309 🔨 Itens mágicos equilibrados por tipo de arma: 5 pontos em qualquer perícia (clava, lança, bastarda, maça, alabarda são exemplos) tem de valer a pena na saga inteira, não só a espada longa
- P310 🔨 Resistência a dano perfurante (e a cortante e contundente) dos monstros revisada pelos livros, porque lança e outras perfurantes só levam desvantagem
- P311 🧪 Martelo de arremesso com dano de esmagamento; machado de arremesso com o tipo de dano do livro (corte, ou perfurante se a regra der)
- P312 🔨 Martelo de duas mãos no jogo
- P313 🔨 Estilos de luta equilibrados pelos livros: arma única que compense não usar escudo, duas armas que preste antes do nível 3, duas mãos revisado (lança e alabarda), e escudo deixando de ser obrigatório
- P314 📋 Montar a equipe do jeito que quiser: com qualquer classe e qualquer arma dá para vencer a saga
- P315 📋 Todo poder usado por inimigo, chefe ou NPC (exemplo dele: os do Baeloth no Black Pits 1) revisado e desenvolvido como feitiço de verdade, mesmo que o jogador nunca o alcance por feiticeiro ou pergaminho: regra, livro, rodadas, duração e efeito bem estabelecidos
- P316 🔨 Nenhuma habilidade, poder nato, poder de sacerdote, poder especial ou de chefe sem um feitiço completo e bem explicado: reescrever o que está sem nome, sem texto ou mal feito
- P317 📋 Todo feitiço, poder nato e habilidade especial pode ser dado a um personagem pelo EEKeeper e funciona nele como feitiço perfeito
- P318 📋 Poder criar um membro de equipe diferente, que não existe no jogo (exemplo dele: uma fada), com todas as habilidades próprias dele prontas para atribuir
- P319 🧪 Revisar todos os kits de magos (principalmente os especialistas e o adivinhador), sacerdotes e druidas, o mestre das feras e todas as classes mal desenvolvidas, partindo dos relatos da internet sobre problemas, defeitos e regras não seguidas
- P320 🔨 Nenhuma classe ou kit melhor que os outros nem obrigatório: qualquer escolha diverte a saga inteira
- P321 📋 Nenhum item, arma ou estilo de luta melhor que todos os outros
- P322 🔨 Unificar e reescrever todas as classes, kits e habilidades numa regra só, pelos livros, usando também as edições novas (exemplo dele: discípulo de dragão com apoteose, voo e poderes), para ninguém ficar preso a uma classe, arma ou estilo jogando sozinho ou na dificuldade máxima
- P323 🔨 Baldur's Gate 3 também é fonte das classes, junto de BG1, BG2, Icewind Dale 1 e 2, dos livros e das edições atuais: cada classe e kit refeito com o que a versão mais bem resolvida dele oferece
- P324 📋 Monge, ladrão no fim da saga, mestre das feras e adivinhador fortes o bastante para jogar solo até o fim, com regra de livro
- P325 🔨 Regras das classes que um mestre de mesa reconheça: um livro de regras único da saga, sem poder inventado e sem duas regras que se contradigam
- P326 ✅ Analisar se a cópia p78/certa (ensaio dos mods de personagens) serve ou pode ser apagada
- P327 🔨 Junto das classes, reformular TODAS as habilidades passivas e perícias (skills) do jogo pelos manuais, livros e regras: os três casos que ele citou se fazem ao pé da letra e valem de modelo para tudo que é parecido
- P328 🧪 Mover-se em Silêncio com efeito próprio, mais do que apenas complementar o Esconder-se nas Sombras
- P329 🧪 Procurar armadilhas diferente em cada classe que tem a habilidade: o do ladrão, o do xamã e o do monge não são iguais
- P330 🧪 Punga em combate: tentar roubar item do inimigo automaticamente enquanto ataca corpo a corpo
- P331 🔨 Ser mau ou ter péssima reputação precisa ter vantagens de verdade (mais dinheiro, mais coisas, mais poder), sem sair sempre perdendo e sem depender de matar e pilhar todo mundo; tudo de fonte oficial, nada inventado
- P332 🔨 Ser mau ou ter péssima reputação não pode estragar o jogo: missões, história e companheiros continuam possíveis
- P333 🔨 Atitudes, e não só conversas, mudam o alinhamento para bom, neutro ou mau (matar inocente, roubar, ajudar, trair)
- P334 🔨 Patrulheiro (e Perseguidor, Arqueiro, Mestre das Feras) com metade da chance de se esconder e de silêncio fora da natureza, como no livro, e com compensação para não ficar pior que as outras classes
- P335 🔨 Sacerdote de Ilmater sem armadura e sem expulsar mortos-vivos, com uma habilidade inata própria de Ilmater que não seja absorver para si o dano dos companheiros (ele joga a saga sem levar dano)
- P336 🔨 Todas as magias valem a pena: a maioria hoje é inútil; compensar a magia ruim ou criar efeitos novos dentro das regras e dos livros, para nenhuma ser obrigatória nem perder em tudo para outra do mesmo círculo
- P337 🔨 Magias de adivinhação úteis em combate, e as adivinhações revelando mais informações e outros aspectos do que estamos reformulando, quando couber no universo do jogo
- P338 📋 Poções, varinhas, pergaminhos, itens de uso, efeitos e magias de itens e amuletos equilibrados e bem feitos, como as classes, as armas e as magias
- P339 📋 Todos os itens que existem no jogo bem formulados e à venda, inclusive os que foram mal feitos ou que nunca apareceram em loja
- P340 🔨 Item quebrado de tão forte (exemplo dele: arco de deus) reformulado para ficar equilibrado, como tudo no jogo
- P341 📋 Lei nova do projeto (29/12/2026): jogo equilibrado de forma geral; nenhum item, arma, classe, raça, magia ou estilo melhor que os outros nem obrigatório para a equipe de 6 mais poderosa; pode misturar regras novas (5ª edição, Baldur's Gate 3), sempre de fonte oficial
- P342 🔨 Especialista em besta e especialista em funda tão bons quanto o especialista em arco: hoje o arco é obrigatório numa equipe forte (exemplo dele; vale para toda arma de longe, arremesso inclusive)
- P343 🔨 Lançamento de feitiço refeito com base no Icewind Dale: cada magia mantém a animação da escola dela (exemplo dele: os orbes roxos da Bola de Fogo), misturada com o elemento, a cor ou uma referência do poder que vai sair (na Bola de Fogo, os mesmos orbes misturados em fogo), como quem abre um portal para a dimensão de onde a magia vem
- P344 🔨 Animações das próprias magias (projétil, explosão, área, aura e efeito em quem recebe) refeitas e melhoradas com base nas do Icewind Dale, em todos os feitiços
- P345 🔨 Arma arremessada voa na velocidade que condiz: faca, martelo e machado hoje são lentos no ar (exemplos dele; vale para toda arma e objeto que se joga, dardo e azagaia inclusive)
- P346 📋 Arma com dano de elemento ou magia mostra o rastro dele: fogo, gelo, raio, ácido, magia e os demais, no caminho do arremesso e no caminho do golpe corpo a corpo
- P347 🔨 Mais formas de arremessar e de golpear, somadas às originais e sorteadas, para nunca ver sempre o mesmo movimento
- P348 📋 Novos movimentos de mãos ao lançar feitiço, diferentes para cada tipo de magia (escola ou efeito), mantendo os originais
- P349 📋 Movimentos próprios para as magias de sacerdote, diferentes dos do mago
- P350 📋 Movimentos próprios para as magias de druida, diferentes dos do mago e dos do sacerdote
- P351 📋 Revisar todas as animações originais dos personagens e somar mais movimentos a elas
- P352 📋 Nenhuma ação do jogo sem animação própria
- P353 📋 Discípulo de dragão com movimento do corpo ao soprar (fogo e os outros elementos)
- P354 📋 Movimento próprio para detectar armadilhas e ilusões e para desarmar armadilhas (e abrir fechaduras)
- P355 📋 Movimento próprio para roubar, de pessoas e de animais
- P356 🔨 Ao lançar feitiço, o personagem guarda a arma no corpo (costas ou cintura), conjura de mãos livres e a pega de volta
- P357 🔨 Feitiço lançado de pergaminho mostra o pergaminho flutuando embaixo do brilho, para se ver que a magia é de pergaminho; o desenho segue o ícone e as regras dos livros
- Componente 1990: Nos dois Icewind Dale, o inimigo em alerta vai atrás de quem está vivo e por perto, não do corpo de quem morreu
- Componente 2000: Armas de arremesso, balas, flechas e setas de +1 a +4 e dos quatro elementos, sempre à venda nas lojas de armas de toda a saga
- Componente 2010: Antes de cada passagem sem volta da saga, um aviso na tela e no diário enquanto ainda dá para ficar
- Componente 2020: Três itens pedem a Força que a descrição deles diz
- Componente 2030: No Trono de Bhaal, o Espírito do Destino também traz os companheiros do Baldur's Gate 1 e de Dragonspear
- Componente 2035: Na captura do fim de Dragonspear, o que ficou no chão vai com a equipe em vez de sumir
- Componente 2060: Quem vem conversar com a equipe vai até o protagonista, e não até o primeiro que encontrar
- Componente 2070: Armas com os números do livro: lança de duas mãos, arremesso que corta, esmaga ou perfura, alabarda que perfura ou corta e bastarda mais rápida
- Componente 2080: Martelo de duas mãos: o malho dos livros, comum e de +1 a +4, com boneco e ícone próprios, à venda em cada jogo
- Componente 2100: Espada bastarda também com as duas mãos: uma habilidade da arma troca a empunhadura
- Componente 2110: Dano contra criaturas grandes, como na tabela do livro: longa, bastarda, montante, katana, curta, lança, alabarda, malho e mangual
- Componente 2120: Estilos de luta do livro: duas mãos mais rápida com 1 ponto, ambidestro com 2 pontos em duas armas, e o texto das perícias certo
- Componente 2130: O sacerdote de Mask tem a perícia de achar e desarmar armadilhas do livro: 15% por nível, no máximo 95%
- Componente 2140: Jogo novo no Trono de Bhaal: a Mudança para Matador chega sempre, e não some ao carregar o primeiro save
- Componente 2150: Perícias do livro: Mover-se em Silêncio e Esconder-se nas Sombras têm cada uma o seu efeito
- Componente 2160: A Evasão vale também contra Golpe Sagrado e Doença Profana, e a descrição de quatro druidas e do Dançarino das Sombras conta tudo o que eles ganham
- Componente 2170: No Icewind Dale a morte do protagonista encerra a partida, como no resto da saga, e a gravação automática por intervalo funciona
- Componente 2180: Trono de Bhaal: quem é mau ou mal-afamado também recebe o que Yoshimo deixou no templo de Ilmater
- Componente 2190: Classes e kits pelos livros: os poderes que cada um devia ter e não tinha, com a fonte de cada número em docs/FICHAS-CLASSES.md
- Componente 2200: Conta de virtude: o que o herói diz e faz soma pontos, com aviso na tela (a troca de alinhamento vem desligada)
- Componente 2210: Icewind Dale: matar morador inocente volta a pesar na reputação, como no jogo original
- Componente 2220: BG2: sete missões pagam ao lado mau perto do que pagam ao bom (valores do aTweaks, de aVENGER e Wisp, licença CC BY-NC-SA 3.0)
- Componente 2230: Todo poder lançado por criatura tem nome, ícone e descrição completa de feitiço
- Componente 2240: Cores nas conversas: a resposta boa em verde, a má em vermelho e a que não muda nada em azul (dá para desligar nas opções)
- Componente 2250: Feitiço sem nome barrado numa aura ou armadilha não derruba mais o jogo
- Componente 2260: Poderes que não faziam nada: a aura da salamandra e a cura dos monges do Icewind Dale 2, e a flecha de fogo do Olho da Águia
- Componente 2270: Arcos, bestas, fundas e dardos com cadência equilibrada pelos livros (nenhum obrigatório)
- Componente 2280: Força nas armas de longe com limite: dardo até +3, adaga arremessada, funda e arco até +4
- Componente 2290: Magias que valem o que o livro diz: Barreira Elemental contra fogo e frio mágicos (vale a maior proteção), Armadura em outro, Detectar Invisibilidade e Detectar o Mal com duração
- Componente 2300: Classe de Armadura dos itens igual à do texto, incluindo a deflexão do Icewind Dale 2
- Componente 2310: Bestas da Velocidade e de Repetição à venda nos dois Icewind Dale
- Componente 2320: Ao conjurar, o elemento da magia (fogo, frio, raio, sagrado e outros) aparece por cima do brilho da escola
- Componente 2330: Arma de arremesso usada de perto golpeia como outra arma de mão: o ataque a mais só vale no arremesso
- Componente 2340: Quem recebe a magia, e o projétil dela, com o desenho do Icewind Dale
- Componente 2350: Itens de teste, sem livro que os descreva, ficam fora do jogo
- Componente 2360: O Escudo de Fogo do Balor marca quem o tem
- Componente 2370: Adaga, dardo, azagaia, machado e martelo arremessados voam mais depressa
- Componente 2380: Armas guardadas no corpo em paz, mãos livres ao conjurar, e varinha, poção e pergaminho na mão de quem usa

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
| [PEDIDOS.md](PEDIDOS.md) | Os 357 pedidos, com critério de aceite e estado |
| [COMPONENTES.md](COMPONENTES.md) | Os 188 componentes, um a um |

Em números: 744 programas em Python e 2780 testes automáticos.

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

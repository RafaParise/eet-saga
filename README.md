# EET Saga: Baldur's Gate e Icewind Dale num jogo só

Baldur's Gate 1, Siege of Dragonspear, Baldur's Gate 2, Black Pits 1 e 2, Icewind Dale 1 e 2 numa única instalação, com a mesma equipe do começo ao fim, em português do Brasil e nativo no Linux.

Este repositório reúne os **mods**, as **ferramentas** e as **provas automáticas** escritos para isso, sobre a base do [EET](https://github.com/Gibberlings3/EET) (Enhanced Edition Trilogy) e do instalador [WeiDU](https://github.com/WeiDUorg/weidu).

> **Situação:** em desenvolvimento. O estado de cada pedido está em [PEDIDOS.md](PEDIDOS.md), e o que mudou a cada dia, em [MUDANCAS.md](MUDANCAS.md).

## Em que pé está

**43,2% concluído: 147 de 340 pedidos**

`████████░░░░░░░░░░░░`

| Situação | Pedidos | Parte |
|---|---|---|
| ✅ Concluído | 147 | 43,2% |
| 🧪 Provado em cópia | 44 | 12,9% |
| 🔨 Em andamento | 137 | 40,2% |
| 📋 Na fila | 6 | 1,7% |
| 💬 Aguarda decisão | 6 | 1,7% |

A conta é de pedidos, não de horas: um grande pesa o mesmo que um pequeno. Pedido novo entra na hora, e a porcentagem pode cair num dia de muito trabalho. Ficam fora 85 ideias guardadas para a versão 2 e 5 pedidos encerrados.

<details><summary><b>Por assunto</b></summary>

Um pedido que toca dois assuntos conta nos dois.

| Assunto | Concluídos | Parte |
|---|---|---|
| Uma saga só | 19 de 33 | 57,5% |
| A história avisa antes de fechar portas | 3 de 4 | 75,0% |
| Companheiros | 17 de 32 | 53,1% |
| Raças e sub-raças | 8 de 16 | 50,0% |
| Classes, kits e progressão | 12 de 40 | 30,0% |
| Magia | 10 de 30 | 33,3% |
| Itens e lojas | 14 de 34 | 41,1% |
| Defeitos do jogo original corrigidos | 5 de 8 | 62,5% |
| Gatilhos e travas | 3 de 6 | 50,0% |
| Defeitos de mods corrigidos | 2 de 8 | 25,0% |
| Aparência e cores | 10 de 25 | 40,0% |
| Movimento e combate | 3 de 23 | 13,0% |
| Interface | 6 de 11 | 54,5% |
| Som, vídeo, retratos e idioma | 8 de 11 | 72,7% |
| Desafio | 1 de 7 | 14,2% |
| Conteúdo cortado que voltou | 2 de 2 | 100,0% |
| Revisões completas | 13 de 19 | 68,4% |
| Bastidores | 11 de 12 | 91,6% |

</details>

<details><summary><b>Dia a dia</b></summary>

| Dia | Concluídos | Pedidos na conta | Parte |
|---|---|---|---|
| 02/01 | 147 | 340 | 43,2% |
| 01/01 | 148 | 335 | 44,1% |
| 31/12 | 147 | 317 | 46,3% |
| 30/12 | 143 | 301 | 47,5% |
| 29/12 | 140 | 278 | 50,3% |
| 28/12 | 140 | 242 | 57,8% |
| 27/12 | 121 | 215 | 56,2% |

</details>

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
| **Andar por todo jogo já concluído** | Terminado um jogo, não se volta a ele | Ir e voltar entre todos para fazer a missão que ficou para trás, também com a saga inteira fechada | em trabalho | P284 🔨 |
| **Icewind Dale começa sem nada e não perde nada** | | Começa-se de mãos vazias; o que se ganha no 1 entra no 2, e o que se ganha nos dois volta com a equipe e os convidados até o fim do Trono de Bhaal | 1740 1750 1780 | P281 🔨 P282 🔨 |
| **Um motivo para as viagens ao Vale** | | História ligada ao portal, com base só no que é oficial: um adivinho muito velho, as visões do xamã Hjollder e páginas no diário que abrem e fecham cada viagem | 1810 | P286 🔨 P287 🔨 P290 🔨 P291 🔨 |
| **A volta do Vale quando a equipe quiser** | Vencer expulsa a equipe do lugar | Ela pede para voltar; depois da vitória no 1, Heart of Winter continua aberto | em trabalho | P293 🔨 P294 🔨 |
| **Diários para colecionar** | | Um livro por jogo da saga, e as anotações do jogador seguem até o fim | 1760 1770 | P232 ✅ P233 ✅ |
| **Casas para a equipe** | | Algumas pela saga, também em Dragonspear | conteúdo | P234 ✅ |
| **O começo de Dragonspear faz sentido** | A equipe dorme no chão enquanto o protagonista está na cama | A equipe entra de pé pela porta quando a Imoen sai | 1680 | P235 ✅ |

## A história avisa antes de fechar portas

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Guia no diário** | O diário mostra só o que já foi descoberto | Missões de cada lugar: em curso, feitas e por descobrir, e o que falta em cada parte da saga | 820 | P29 ✅ P184 ✅ |
| **Aviso antes de cada ponto sem volta** | O navio para Brynnlaw, Suldanessellar e o fim do Trono de Bhaal fecham missões sem dizer | O jogo lista o que se perde e deixa escolher ficar | 840 | P30 ✅ |
| **Aviso no fim dos Icewind Dale** | A equipe é levada embora sem pergunta | Aviso antes do fim do IWD1, do Heart of Winter e do IWD2 | 890 | P30 ✅ |
| **Tudo o que se perde sem volta** | | Aviso na tela e no diário antes de cada ponto sem volta e de cada missão que exclui outra | 2010 | P285 🔨 |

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
| **Personagem criado não quebra** | Sair da equipe e voltar podia estragar a ficha | Sai e volta igual | continuidade | P32 🧪 |
| **A equipe da casa pronta** | Só os personagens prontos de fábrica | Seis personagens de nível 1, com cores, perícias e biografia, na tela de escolha | equipe | P38 ✅ P71 ✅ P97 ✅ |
| **Dois convidados além dos seis** | A equipe para em seis | Em trabalho: um sétimo e um oitavo nas missões em que faz sentido, com retrato, inventário, ficha e controle completos, sem mandar ninguém embora | em trabalho | P227 🔨 P228 🔨 P231 🔨 |
| **O familiar fica com o dono** | | Convidados e quem sai da equipe também lançam Encontrar Familiar, e mantêm o familiar e os benefícios dele | 1700 | P229 ✅ P236 ✅ |
| **O convidado que morre** | | Pode ser levado e ressuscitado em qualquer jogo, por feitiço, pergaminho ou templo | em trabalho | P283 🧪 |
| **Quem chega fala com o protagonista** | Quem vem conversar para no primeiro que encontra | Vai até o protagonista | 2060 | P302 🧪 |
| **O título de cada um na ficha** |  | Os seis da equipe pronta e os companheiros com o título próprio | 2720 | P385 🔨 P388 🔨 |
| **Um toque próprio** |  | Para dez companheiros: Aerie, Alora, Coran, Garrick, Glint, Khalid, Montaron, Shar-Teel, Skie e Xzar | 2730 | P385 🔨 P388 🔨 |
| **A equipe pronta tem história** |  | Biografia entregue ao começar a partida; um poder, uma passiva e um feitiço só de cada um, tirados dela; itens próprios | 2690 2740 2660 | P384 🧪 P370 🧪 P378 🧪 P379 🔨 P382 🔨 |
| **Oswald oferece carona de volta** | Vencido o Icewind Dale 2, ele só conversa | Uma fala nova leva a equipe entre Targos, o acampamento e Kuldahar; quem prefere ficar ouve a conversa de sempre | 2910 | P411 🔨 |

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
| **Um membro de equipe que não existe no jogo** | | Uma fada, por exemplo, com os poderes dela prontos para atribuir | na fila | P318 🔨 |
| **O mundo reage à raça** | Um drow ou um meio-orc é tratado como qualquer um | Comentários conforme a raça de quem fala, sem nunca tirar missão, registro ou informação | na fila | P301 🧪 P305 🧪 |
| **Raças pelos livros** |  | Nenhuma pior em tudo que outra; o Humano com 110% da experiência; os companheiros com os traços da sub-raça deles | 2460 | P304 🔨 |
| **Tamanho tem preço** |  | Ogro, meio-ogro, ogro mago, gnoll e bugbear com -1 no ataque e na armadura | 2540 | P341 🔨 |
| **Preconceito de raça** |  | Quem estranha drow, duergar, meio-orc, goblin, ogro ou tiefling solta um comentário depois da conversa | 2470 | P301 🧪 P305 🧪 |
| **Um pacote só para cada traço** | | Resistências, imunidades e traços repetidos viram um só, e cada traço de raça fica separado | 2870 | P390 🔨 |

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
| **Perícias do Icewind Dale 2** | Na conversão, os testes de perícia dos diálogos viraram testes de atributo | 14 perícias na ficha, e a perícia volta como alternativa em 61 conversas: quem passava continua passando | 1360 | P90 🔨 |
| **Regras lado a lado** | | Texto que explica as diferenças de regra do IWD2 | [documento](docs/COMO-FUNCIONA-O-IWD2.md) | P88 ✅ |
| **Só o que os livros dão** | | Monge, ladrão de classe única e discípulo do dragão reforçados com o que está nos livros, sem vantagem inventada | 1280 | P199 🔨 |
| **Kits do Icewind Dale 2 com fonte** | | Cada poder vem do jogo original ou de livro; o que não tinha fonte saiu | 1370 | P199 🔨 |
| **Poderes de classe como eram** | Trocados por mods | Destruir o Mal, a volta dos Elementais do druida e o sopro da Salamandra; a Aura de Proteção do paladino como no livro | 1400 1390 | P205 ✅ |
| **O druida soma os dois jogos** | Cada jogo com as suas formas | As formas e as resistências do Baldur's Gate com as do Icewind Dale | 1380 | P205 ✅ |
| **Nenhuma classe original de fora** | | As dos quatro jogos continuam escolhíveis, e as novas só se somam | conferência | P206 🔨 |
| **Tudo segue os livros** | Regras diferentes em cada jogo | Um livro de regras único para a saga, sem poder inventado e sem duas regras que se contradigam | em trabalho | P276 🔨 P325 🔨 |
| **Classes e kits numa regra só** | | Cada poder que o livro dá e o jogo não dava, com a fonte de cada número em [FICHAS-CLASSES](docs/FICHAS-CLASSES.md); Baldur's Gate 3 e as edições novas também servem de fonte | 2190 2160 2260 | P319 🧪 P322 🔨 P323 🧪 P200 🔨 |
| **Nenhuma escolha obrigatória** | Algumas classes, armas e magias valem muito mais que as outras | Qualquer classe, raça e equipe chega ao fim da saga | em trabalho | P304 🔨 P314 🔨 P320 🔨 P341 🔨 |
| **Forte o bastante para jogar só** | | Monge, ladrão, mestre das feras e adivinhador até o fim da saga, com regra de livro | em trabalho | P324 🔨 |
| **Perícias que fazem diferença** | Mover-se em Silêncio só completava o Esconder-se | Cada uma com efeito próprio, armadilhas procuradas de um jeito em cada classe e Punga durante o combate | 2150 2130 | P327 🔨 P328 🧪 P329 🧪 P330 🔨 |
| **O ladrão deixa de ser obrigatório** | Quem acha a armadilha por magia não a desarma | Também tenta desarmar | 1800 | P275 🧪 |
| **Patrulheiro na natureza** | | Metade da furtividade fora dela, como no livro, com compensação para não ficar atrás das outras classes | 2190 | P334 🔨 |
| **Sacerdote de Ilmater** | | Sem armadura e sem expulsar mortos-vivos, com um poder próprio de Ilmater | 2190 | P335 🔨 |
| **Ser mau também compensa** | Só dá prejuízo | Vantagens de verdade, sem estragar missões, história nem companheiros | 2180 2210 2220 | P331 🔨 P332 🔨 |
| **O que se faz muda quem se é** | O alinhamento só muda em raras conversas | Atitudes e falas somam pontos, com aviso na tela; as respostas podem aparecer em cores | 2200 2240 | P333 🔨 P182 🔨 P183 🧪 |
| **Descrições iguais na saga inteira** | Baldur's Gate 1 e Dragonspear mostram as regras antigas | A mesma descrição de classe e de raça em todos os jogos | 2860 | |

## Magia

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **As 48 magias que faltavam** | Só no Icewind Dale 2 | Na saga, com os números de lá, criaturas e pergaminhos | 975 | P93 ✅ P17 ✅ |
| **Feitiços que ninguém alcançava** | Prontos nos arquivos, sem forma de aprender: Transformação Drow, Porta Dimensional e outros | Escolhidos na criação e na subida de nível, com pergaminho à venda | 977 | P155 ✅ P156 ✅ |
| **A descrição diz a verdade** | Textos que prometem um número e entregam outro | Cada feitiço e sub-raça descreve o que faz; faltam os contrafeitiços, em revisão (P179 🧪) | 985 | P154 🧪 P138 🔨 |
| **Concha Divina** | O texto promete resistência que ela não dava | 10 de resistência a eletricidade, fogo, frio e ácido | 1175 | P154 🧪 |
| **Alcance à vista** | A área das magias é uma opção escondida | Aparece ao mirar | opções | P158 ✅ |
| **Magia desvairada sem estrago permanente** | Um surto podia trocar as cores do personagem quase para sempre | Passa em um dia, e as cores escolhidas voltam. As 54 magias de surto foram forçadas em jogo | 1140 | P146 ✅ |
| **Transformações e ressurreição que voltam certas** | | Ao voltar de cada forma, corpo, itens e cores são os de antes (provado em jogo); o corpo escolhido volta também depois de ressuscitar | 3 | P145 ✅ |
| **Feitiços úteis na dificuldade máxima** | Em Legado de Bhaal todo inimigo ganha 12 níveis, e Dormir deixa de funcionar contra qualquer um | Pegam as mesmas criaturas da dificuldade normal, e nenhuma a mais | 1250 | P181 🔨 |
| **Terremoto** | A magia de 7º nível parecia não fazer nada | Conferida e provada em jogo | revisão | P162 ✅ |
| **Magias repetidas** | | Lista das que são iguais entre os jogos, para escolher a melhor versão | [documento](docs/MAGIAS-IGUAIS.md) | P152 🔨 P153 🔨 |
| **Toda magia vale a pena** | Boa parte não compensa o espaço que ocupa | As fracas compensadas dentro das regras dos livros, sem criar uma obrigatória | 2290 | P336 🔨 |
| **Adivinhação útil em combate** | | Revela mais e ajuda na luta | em trabalho | P337 🔨 |
| **Nenhum poder sem feitiço completo** | Poderes de chefes e criaturas sem nome nem texto | Cada um com nome, ícone, regra e descrição, e utilizável por um personagem | 2230 | P315 🔨 P316 🔨 P317 🧪 |
| **A escola e o elemento à vista** | | Ao conjurar, o elemento da magia aparece misturado ao brilho da escola, no estilo do Icewind Dale; projéteis, explosões e auras refeitos | 2320 2340 | P343 🔨 P344 🔨 |
| **Criaturas evocadas** | | Limite conferido nos livros; estudo dos companheiros que evocam uma criatura só deles | revisão | P270 ✅ P258 ✅ |
| **Um feitiço só de cada** | Cópias iguais convivem | As cópias saem, e quem as usava passa a usar o que ficou; efeito que nunca agia sai ou é consertado | 2750 2780 | P389 🔨 P392 🔨 P391 🔨 |
| **Lançar mais rápido tem teto** |  | O que apressa o lançamento soma só até o limite do livro | 2400 | P340 🔨 |
| **Três feitiços refeitos pelos livros** |  | Tremor de Terra, Matador Fantasmal e Neblina Mental, também com o brilho do elemento ao conjurar | 2745 2748 | P392 🔨 P343 🔨 |
| **Poderes de criatura na mão do personagem** |  | Aparecem no botão, com ícone; duração em rodadas inteiras, e o que tem nome de magia faz o que ela faz | 2450 2500 | P317 🧪 P315 🔨 |
| **Duração do Icewind Dale 2** | | Vigor Troll, Perdição e Invocação de Monstro III com o prazo do jogo original | 2820 | |
| **Força do Icewind Dale** | | Fúria Animal com a loucura, Névoa da Morte com o ácido que cresce e Abi-Dalzim por nível | 2830 | P398 🧪 P399 🧪 P400 🧪 |
| **Levantar os Mortos no Norte** | Dentro do Icewind Dale a magia não levantava ninguém da equipe | Levantar os Mortos e Ressurreição voltam a funcionar ali | 2900 | |
| **Um familiar para cada** | Um por equipe | Vários podem chamar o familiar ao mesmo tempo, e cada um fica com o seu | 2810 | |
| **Escultura de feitiço e descrições** | | A escultura lista só a magia que muda; Queimadura Solar, Fogo das Fadas e Cadeia de Raios fazem o que o texto diz | 2865 | |

## Itens e lojas

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Itens prontos que ninguém entregava** | Armas, escudos, armaduras e livros feitos pelos autores e esquecidos nos arquivos: Drusus, Redshield, Corte da Víbora, Vingança de Sartessa... | À venda em lojas que combinam com eles | 870 800 | P22 ✅ P48 ✅ |
| **Itens que os autores não terminaram** | Orgulho de Durlag incompleto; Medalhão Fantasma com descrição "(provisório)"; Anel das Tempestades só com nome e desenho; quatro Poções de Poder, a Pedra Fria, o diário da Vicross e a Carta do Traidor | Terminados, com história, efeito e preço | 870 900 1180 | P62 ✅ P109 ✅ |
| **A carta de Garradun** | A versão aberta existe e nenhum caminho levava a ela | Abre ao usar | 800 | P22 ✅ |
| **A descrição diz o número certo** | Textos que não batem com o efeito | Cada item diz o que faz | 1020 | P61 ✅ |
| **Lâmina de Aihonen** | O texto diz que só é +5 no Lago Dinneshere, mas o arquivo já dá +5 em todo lugar | O texto diz o que ela faz: +5 sempre | 1090 | P161 ✅ |
| **Armas de arremesso em toda parte** | Raras, sobretudo no começo | Facas, machados, martelos e lanças em todas as lojas e nas estalagens que vendem armas | 100 710 | P27 ✅ |
| **Machados de duas mãos** | Só no Icewind Dale | Na saga inteira | IWDification 60, 1560 | P17 ✅ |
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
| **Arremesso e munição para a saga inteira** | Martelo, faca, machado e lança de arremesso quase só na versão comum | Variantes de +1 a +4 e dos quatro elementos, sempre à venda em todos os jogos | 2000 | P299 ✅ P300 ✅ |
| **O que ficou no Vale reaparece** | Item não recolhido em Icewind Dale se perde | À venda mais adiante, na loja e no jogo certos para a força dele | 1970 | P289 🔨 |
| **Armas com os números do livro** | | Dano, dano contra criaturas grandes, velocidade, tipo e mãos; espada bastarda também com as duas mãos | 2070 2100 2110 | P308 🔨 P311 🧪 |
| **Martelo de duas mãos** | Não existe | O malho dos livros, comum e de +1 a +4, com boneco e ícone próprios | 2080 | P312 🔨 |
| **Nenhuma arma obrigatória** | A espada longa e o arco levam os melhores itens | Itens mágicos equilibrados por tipo de arma; besta e funda à altura do arco | 2270 2280 2310 | P309 🔨 P321 🔨 P342 🔨 |
| **Itens de uso e itens esquecidos** | | Poções, varinhas, pergaminhos e amuletos revistos, e todo item bem feito à venda | 2300 2020 | P338 🔨 P339 🔨 |
| **Item forte demais** | Alguns decidem o jogo sozinhos | Reformulado para caber no equilíbrio, e o que era só de teste fora do jogo | 2350 | P340 🔨 |
| **Nem inútil, nem obrigatório** |  | Itens que ninguém escolheria melhoram; os fortes demais voltam ao número da regra | 2420 2610 2670 | P321 🔨 P340 🔨 P341 🔨 |
| **Tudo o que é bom está à venda** | Itens que nenhuma loja vendia | Vendidos no jogo em que a força deles cabe; Pergaminho de Liberdade nos templos e lojas que vendem o de Pedra para Carne | 2430 2510 | P339 🔨 P320 🔨 P341 🔨 |
| **Má reputação dá desconto** | Só a boa dá | 5% por ponto abaixo de 8, até 35% | 2550 | P331 🔨 |
| **Um item só de cada** | Cópias iguais convivem | As cópias saem, e efeito que não fazia nada é tirado ou consertado | 2770 | P394 🔨 |
| **Armas Algoz e mata-gigantes** |  | O bônus vale para o dono, e só contra o inimigo que a descrição diz | 2630 | P19 🔨 |
| **Machados de duas mãos** | | Arma nova: 1d12 de dano, duas mãos e alcance de alabarda | 200 | |
| **Comprou no Norte, saiu das outras lojas** | | O item do Norte comprado some das outras lojas; a queda do paladino e do patrulheiro segue o livro, e o diário da saga abre também na interface clássica | 2920 | P401 🔨 |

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
| **Torre de Vigia sem monstros** | No primeiro andar nada nasce, por uma combinação de mods | Consertado pelo componente 1590: os monstros voltam a nascer | P169 ✅ P176 🔨 |
| **Chefes que somem ou não atacam** | Purvis, Vaarglan, a saída da casa do Malavon, o Templo de Tempus | Purvis e Malavon certos em jogo; os outros em prova | P169 ✅ |
| **Save do começo da campanha** | O jogo gravava antes da abertura; carregar esse save começava tudo errado | A gravação espera a abertura acabar | P171 ✅, componente 1210 |
| **Passagens entre os jogos** | Uma falha aqui custa a saga inteira | Provadas com a mesma equipe; revisão geral em curso | P82 🔨 |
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
| Resistência de monstro lida ao contrário pelo jogo | O valor certo, e dois feitiços passam a dizer o que fazem | 2800 | |
| Missões repetidas no diário do Trono de Bhaal | A anotação volta à missão do jogo, que pode ser concluída | 2840 | |
| Carregar outro jogo entregava aparências e talentos do jogo de antes | O que ficou por entregar é esquecido | 2850 | |
| Poderes sem figura, título de classe do Montaron cortado, Vigilância da Astrid contra o sono errado | Tudo no lugar | 2890 | |

## Aparência e cores

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Escolher o corpo** | A classe e a raça decidem | Bonecos do BG1 e do BG2 convivem, à escolha na criação, com nome; mantos simples, com capa ou capuz | 0 | P98 ✅ P101 ✅ P103 ✅ P113 ✅ |
| **Cores completas e ao vivo** | Duas cores de roupa, pele e cabelo | Couro, metal, armadura e cada parte da roupa, em quadrados, com o boneco mudando na hora | 0 | P102 ✅ P114 ✅ |
| **Rupert, o tintureiro** | Não existe no original; no mod, tinta era poção de beber | A mesma janela de cores, com prévia e preço, também no meio do jogo | 1 | P128 ✅ P131 🧪 P132 🧪 P110 ✅ |
| **Pintar a arma, o escudo e o elmo** | Impossível | Cada parte com a sua cor; começa na original (1160) e dá para voltar a ela. Em andamento | | P127 🔨 |
| **Bolsas pintáveis** | Impossível | Na fila: couro pinta couro, metal pinta metal | na fila | P198 🔨 |
| **A cor do item vale quando vestido** | A cor da pessoa cobre a do item | O item mostra a dele | 1030 | P129 🧪 |
| **Ícone, figura e boneco iguais** | O ícone é de um jogo e o boneco de outro: em sete desenhos eram objetos diferentes | Elmos e bordão iguais nos três lugares; ícone com a cor que o texto diz | 1110 1130 | P129 🧪 P121 🔨 |
| **Itens de gigante com tamanho de gigante** | A Clava de Ettin parece uma clava comum | Maiores no corpo e no inventário | 1200 | P122 🔨 |
| **Todo corpo mostra todo item** | Corpos sem desenho para certos itens | Variantes por raça | 1050 1080 | P126 ✅ |
| **O melhor de cada versão** | | Bonecos de papel e ícones da primeira versão, gráficos atuais | Nostalgia Pack e outros | P20 ✅ P104 🔨 |
| **Munição à vista** | | Bala na funda, flecha no arco e virote na besta na cor do que vai ser atirado, com a corda em movimento | na fila | P295 🧪 P296 🧪 P297 🧪 |
| **Mesma criatura, mesmo desenho** | Cada jogo tem o seu | O do Baldur's Gate em todos, no passo de sempre | 2650 2680 2760 | P377 🔨 P393 🔨 |
| **Golens com cor e passo próprios** |  | No passo do livro em todos os jogos; carne, pedra, areia, cérebro e neve com cor de corpo própria | 2640 | P376 🔨 |
| **Olhos acesos** |  | Nos seis da equipe pronta, no corpo em jogo e no boneco da mochila | 2700 | P369 🧪 |

## Movimento e combate

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **Três golpes para toda arma de mão** | Cada arma usa só parte dos golpes que o motor sabe fazer | De cima, de revés e de ponta, sem mudar dano, acerto nem velocidade. Doze armas sem desenho de estocada ficam com dois | 995 1060 | P118 ✅ |
| **Flecha na corda** | O arco é só a vara | A flecha aparece ao puxar | 1070 | P105 ✅ P117 ✅ |
| **Arma que acompanha a mão** | | 4,6 milhões de quadros conferidos, nenhum desalinhado sem motivo | [documento](docs/ANIMACOES.md) | P117 ✅ |
| **Estilos de luta que compensam** | O escudo é quase obrigatório | Arma única, duas armas e duas mãos com os números do livro | 2120 | P313 🔨 |
| **Resistência dos monstros** | Quem usa arma perfurante sai perdendo | Resistência a corte, perfuração e contusão revista pelos livros | em trabalho | P310 🔨 |
| **O arremesso sai da mão e volta** | Martelo e lança com a animação errada, e tudo lento no ar | A arma sai da mão, voa na velocidade dela e reaparece; de perto, golpeia como arma de mão | 1980 2330 2370 | P298 🔨 P345 🔨 |
| **Rastro de elemento** | | Fogo, gelo, raio, ácido e magia no caminho do arremesso e do golpe | na fila | P346 🔨 |
| **Mais movimentos** | Sempre os mesmos | Novas formas de arremessar e golpear, somadas às originais e sorteadas, e todas as animações revistas | em trabalho | P347 🔨 P351 🔨 |
| **Gestos próprios para cada magia** | O mesmo gesto para todas | Por tipo de magia, e diferentes para mago, sacerdote e druida | na fila | P348 🔨 P349 🔨 P350 🔨 |
| **Cada ação com o seu gesto** | Várias ações sem movimento nenhum | Soprar, procurar e desarmar armadilhas, abrir fechaduras e furtar | na fila | P352 🔨 P353 🔨 P354 🔨 P355 🧪 |
| **Mãos livres ao conjurar** | A arma continua na mão | Vai para as costas ou a cintura e volta depois; em paz, fica guardada no corpo | 2380 | P356 🔨 P125 🔨 |
| **O objeto usado aparece** | Varinha, poção e pergaminho não são mostrados | Na mão de quem usa; o pergaminho flutua embaixo do brilho | 2380 | P185 🔨 P186 🔨 P357 🧪 |
| **Força nas armas pesadas** |  | Golpe com arma de duas mãos soma uma vez e meia a Força; machado, martelo, lança e azagaia arremessados somam a Força mais uma vez, com limite | 2580 2600 | P313 🔨 P342 🔨 |
| **Arremesso variado** |  | A arma não some da mão e é jogada de cima, de revés ou de ponta | 2375 | P298 🔨 P347 🔨 |
| **Projétil com o tipo de dano certo** |  | Flecha e virote contam como perfuração, bala de funda como esmagamento | 2390 | P310 🔨 |

## Interface

| O que muda | No original | Nesta versão | Componente | Pedido |
|---|---|---|---|---|
| **A interface do Icewind Dale 2 na saga inteira** | Só no jogo de 2002 | Refeita no motor atual, com as posições originais, e a clássica guardada para quem preferir | 0 | P83 🔨 P14 ✅ P85 ✅ P106 🧪 |
| **Cursores do Icewind Dale 2** | | Os 48 originais | 1120 | P106 🧪 |
| **Carregamento sem cor estranha** | Telas de carregar com tons que destoam | Tudo na pedra da interface | 0 | P100 🧪 |
| **Todas as opções à vista** | Opções escondidas em arquivo de configuração | Uma página no menu, com o que cada uma faz | 0 | P157 ✅ P159 ✅ |
| **Editor de personagem sem estrago** | O EEKeeper pode corromper atributos, magias e estados | Edição conferida, dentro da saga | ferramenta | P47 ✅ P107 ✅ |
| **Ninguém repete a mesma frase** | As falas saem por sorteio, e é preciso insistir | Cada conversa traz o que ainda não foi dito; quem não tem mais nada a contar avisa logo | na fila | P306 🔨 P307 🔨 |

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
| **Inimigos variados** | Os mesmos grupos nos mesmos lugares | Sorteados em toda a saga e em número à altura da equipe | na fila | P239 🔨 P240 🧪 |
| **Luth Hornraven** | | Entre os chefes mais difíceis da saga, só com o que o livro dá ao transmutador, e com consequência pesada para quem o matar | em trabalho | P288 🔨 P292 🔨 |
| **Encontros do lugar** |  | No descanso e nas masmorras, sorteados entre os moradores dali, com magos e clérigos, em número à altura da equipe; nenhum bando aparece sempre no mesmo ponto | 2570 2620 | P239 🔨 |
| **Inimigo que sabe o próprio estado** |  | Os estados que ele consulta voltam a existir: poção de cura, desvio de feitiço, canções, magia morta e a memória de quem é imune | 2790 | P391 🔨 |
| **Legado de Bhaal certo para todos** |  | A salvaguarda certa também na Caelar inimiga e no Sarevok do palácio ducal | 2710 | P375 📋 |
| **Evocados que não param de lutar** | O hobgoblin e o kobold que o mago chama param quando as flechas acabam | Seguem na luta | 2880 | |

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
| Todos os feitiços ao mesmo tempo | Comportamento certo sob carga | P180 🧪 |
| Estresse da interface | Milhares de cliques sorteados, com semente gravada para repetir | P165 ✅ |
| Estresse de itens, equipe e componentes | Poções e itens aos milhares; recrutar e dispensar de todas as formas | P166 ✅ P167 ✅ P168 🔨 |
| Auditoria final | Uma só, com tudo, antes de cada versão | P148 🔨 P55 ✅ |
| O melhor que a comunidade tem | Mods e atualizações, um a um, com cada componente explicado | P21 ✅ P76 ✅ P77 ✅ P18 ✅ |
| A guerra de Dragonspear | Dezenas de pessoas em combate ao mesmo tempo, com magias, contingências, varinhas e poções | P303 🧪 |

## Versão 2: ideias guardadas

Não foram descartadas. Ficaram para depois da versão final, para que ela termine P150 ➖.

- **Mods de personagens:** todos os que couberem, traduzidos e com marca de origem P49 💡 P78 💡 P79 💡 P80 💡
- **Arte refeita:** ícones, figuras e modelos de todos os itens e personagens, cada arma com o próprio boneco P115 💡 P116 💡 P120 💡 P123 💡 P130 💡 P133 💡 P147 💡
- **O que se carrega, à vista:** bolsas, aljavas, capas, anéis e o Boo no ombro do Minsc P124 💡 P188 💡 P189 💡 P190 💡
- **Frascos que voam** iguais ao ícone P187 💡
- **Raça e classe no corpo:** asas, chifres, olhos, escamas e auras P193 💡 P194 💡
- **Luz e escuridão** valendo para cada raça P192 💡
- **A mesma saga no celular:** retirada da lista P42 ➖
- **Mais classes e feiticeiros dos livros**, o discípulo do dragão completo, monge e ladrões revistos P201 💡 P202 💡 P203 💡 P204 💡
- **Corpos à altura:** modelos para as classes novas, voo, o elemento visível no golpe, um corpo só por personagem e a equipe igual às fotografias P207 💡 P208 💡 P209 💡 P210 💡 P213 💡 P222 💡
- **Itens das fotografias**, com o que Sarevok, Kagain e Dorn carregam P211 💡 P214 💡 P215 💡 P216 💡
- **Palavras de feitiço:** dois pacotes, todas as vozes, com legenda; e legenda nas falas P217 💡 P218 💡 P219 💡 P220 💬 P221 💡
- **Toda opção de fala à vista**, com o requisito quando ele falta P212 💡
- **Familiares e companheiros animais:** todos os tipos dos livros à escolha, que seguem o dono, lutam, carregam itens e aparecem no corpo dele P230 💡 P237 💡 P238 💡 P251 💡 P252 💡 P253 💡 P254 💡 P255 💡 P256 💡 P257 💡 P259 💡 P260 💡 P261 💡 P262 💡 P263 💡 P264 💡 P269 💡 P272 💡 P273 💡 P277 💡 P278 💡 P279 💡 P280 💡
- **Quem o personagem é:** corpo, identidade, tratamento e afinidade na criação, reconhecidos em conversa P241 💡 P242 💡 P243 💡 P244 💡
- **Viagem com peso:** suprimentos, cansaço e encontros sorteados nos descansos, sem nunca impedir de terminar o jogo P245 💡 P246 💡 P247 💡 P248 💡 P249 💡 P250 💡
- **Os mortos ficam:** corpos que permanecem no lugar e podem ser carregados, com aviso antes de partir sem eles P265 💡 P266 💡 P267 💡 P268 💡 P271 💡
- **Inimigos com tática** também nos dois Icewind Dale P226 💡
- **Planescape: Torment**, só depois desta saga pronta P225 💬

## Bastidores

Pedidos que cuidam do trabalho, e não do jogo: provas em cópia idêntica P72 ✅, testes sem ninguém por perto P75 ✅, toda queda investigada P24 ✅, nenhum pedido esquecido P135 ✅, análise do plano e das cópias de ensaio P274 ✅ P326 ✅, organização, espaço e custo P45 ✅ P73 ✅ P74 ✅ P136 ✅ P137 ✅ P160 🔨.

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
| 1690 | Inimigo aprisionado por magia também conta como caído |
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
| 1990 | Nos dois Icewind Dale, o inimigo em alerta vai atrás de quem está vivo e por perto, não do corpo de quem morreu |
| 2030 | No Trono de Bhaal, o Espírito do Destino também traz os companheiros do Baldur's Gate 1 e de Dragonspear |
| 2035 | Na captura do fim de Dragonspear, o que ficou no chão vai com a equipe em vez de sumir |
| 2140 | Jogo novo no Trono de Bhaal: a Mudança para Matador chega sempre, e não some ao carregar o primeiro save |
| 2170 | No Icewind Dale a morte do protagonista encerra a partida, como no resto da saga, e a gravação automática por intervalo funciona |
| 2250 | Feitiço sem nome barrado numa aura ou armadilha não derruba mais o jogo |
| 2360 | O Escudo de Fogo do Balor marca quem o tem |
| 4 | Retratos das raças novas |
| 2410 | Armadilhas de raio voltam a ferir, e o herói deixa de ser o Matador quando volta à forma humana |
| 2440 | Itens dos drow também viram pó com o sétimo e o oitavo da equipe |
| 2480 | O último gesto de conjurar do monge e dos elmos antigos aponta para o lado certo |
| 2490 | Itens de usar: o preço da Essência Espiritual vale a cura que ela dá |
| 2520 | Quem sorteia o que vai dizer conta primeiro o que vai para o diário |
| 2530 | Cada pessoa diz cada fala sorteada uma vez, e termina numa frase final; loja e missão continuam abertas |
| 2560 | Kensai sem armadura nem escudo, e as proibições de classe que nove itens do Baldur's Gate 1 perderam na fusão |
| 2590 | Histórias dos itens do Icewind Dale 2 em português revisado |

## Chegaram agora

Ainda sem lugar nas seções acima.

- P358 ✅ Liberar espaço no disco do PC, começando pelas cópias de prova velhas da EET
- P359 📋 Todas as sessões, o notebook e o Claude Duet trabalham só no EET até terminar, sem pedir /clear
- P360 🔨 Biografias da equipe do Rafael reescritas como um profissional de literatura e de português, sem perder nenhuma informação ou fato da biografia atual
- P361 🔨 Fatos das biografias corrigidos pelo oficial de D&D e Forgotten Realms (raça, classe, idade, deuses, lugares, datas)
- P362 🔨 Nomes, sobrenomes e nomenclaturas das biografias melhorados com nomes que existem ou cabem nos Reinos Esquecidos, onde o de hoje puder melhorar
- P363 ✅ Biografias com referências do mundo que se encaixem na história de cada um e enredo ajustado onde melhora (liberdade total dada por ele)
- P364 🔨 Biografias: todo mundo que compõe as histórias tem nome (pais, mestres, amigos, inimigos), com referências e sub-raças do mundo
- P365 ✅ Biografias: um motivo que faça sentido para os seis se encontrarem nos Fossos Negros (a ligação da Astrid com Baeloth ele aprovou: fica)
- P366 ✅ Biografias: quem captura cada um dos seis é o Baeloth em pessoa; o djinni só onde o lugar é muito difícil de acessar, como a Fortaleza da Vela; as seis revistas e coerentes com a história e o contexto
- P367 ✅ Biografias: desenvolver o que torna cada um especial (como mostram os atributos) e o contato direto com o deus patrono; corrigir o que estiver errado, ruim ou sem sentido no texto dele
- P368 ✅ Biografias: nova revisão; a história contempla e desenvolve as características de cada um (os olhos brilhantes, a aparência do retrato, os dons), e só isso por enquanto
- P371 ✅ Biografias: o melhor motivo e enredo para a saída de casa ou a tragédia que levou cada um para fora
- P372 🧪 Roupas e características dos seis no corpo em jogo e no boneco do inventário idênticas às do retrato de cada um
- P373 🔨 Retratos dos seis nas versões pequena, média e grande perfeitamente enquadradas e alinhadas, a partir da imagem da biografia: inventário, ficha, barra da equipe e combate
- P374 🔨 Raças novas (ogro, orc, kobold e as demais) revistas e reescritas no mesmo padrão das classes: livro, história de Forgotten Realms e Baldur's Gate 3 de referência, como o Discípulo de Dragão
- P380 🔨 Capacete personalizado para cada um dos seis
- P381 🔨 Chão do Black Pits 1 só para a equipe dele: armas de qualidade das perícias de cada um com um pacote de munição cheio, escudos de qualidade, botas e braceletes comuns, o capacete de cada um e os poucos itens da biografia; SEM armaduras (muda o P7, que punha um de cada capacete)
- P383 🧪 Biografias, só isto sobre a versão editada por ele: Valkyrja com clava (o cajado era erro); Rafael e Elowen fumam cannabis ou a similar dos Reinos; Valkyrja usa cogumelos alucinógenos; as modificações dele ficam
- P386 🔨 Sarevok chefe e Sarevok jogável são a mesma pessoa na ficha: a mesma classe (Deathbringer) nos dois, mudando só atributos, nível e aparência
- P387 🔨 Recrutáveis com classe, kit ou especialização própria onde a história, os livros e as regras sustentarem (exemplos dele: Jaheira harpista, a meu critério; Montaron guerreiro e assassino, ou só assassino), inclusive especialização dentro da multiclasse, para não haver guerreiro genérico
- P395 🧪 Habilidades especiais de cada monstro explicadas, para quem quiser fazer dele um personagem jogável saber quais magias e poderes colocar
- P396 🧪 Ver e controlar, num lugar só, os terminais de todas as frentes (PC, notebook e celular), e acompanhar o que cada uma faz
- P397 🔨 Mais frentes em paralelo onde houver ganho real (até 5 ou 6 ao mesmo tempo), com o notebook e o celular trabalhando também
- P402 💡 VERSÃO 2: o paladino ou patrulheiro caído pode se aliar a um deus neutro ou mau que aceite paladinos ou patrulheiros, ou a um demônio, com mais classes dentro das regras, dos livros e dos manuais dos jogos
- P403 💡 VERSÃO 2: o caído pode seguir sem patrono e sem poderes, caído mesmo, como os livros dizem
- P404 💡 VERSÃO 2: mais classes de paladino negro, e o paladino caído que vira Guarda Negro com os poderes do caído
- P405 💡 VERSÃO 2: patrulheiros malignos
- P406 💡 VERSÃO 2: magos malignos, de magia negra
- P407 💡 VERSÃO 2: bruxo (warlock) e outras classes malignas
- P408 💡 VERSÃO 2: as classes malignas abertas a todos os tipos de raça e de personagem em que couber
- P409 🔨 Corte da versão 1 (opção A): lista fechada em 01/01/2027; visual provado fica, visual inacabado vai para a versão 2, regra sem fim entra como está e o resto vem em atualização; nada do que foi feito se perde
- P410 🔨 Cena do Luth com a Bodil no jogo, com o texto como o Rafael deixou (uma resposta da Bodil por vez, sem as réplicas 6, 8 e 10 do Luth) | resposta 3 de 01/01/2027, memoria/RESPOSTAS-2027-01-01.md
- P412 🔨 Trocar os três nomes inventados das biografias (tribo Crânio de Gelo, Mosteiro da Fonte Quieta, Vorzhakar) por nomes que existem nos livros ou jogos e cabem no lugar e na história | resposta 5 de 01/01/2027
- P413 ➖ Elowen repele mortos-vivos, se regra, livro, manual ou jogo der isso ao druida espiritual | resposta 7 de 01/01/2027
- P414 💬 Canção do Rafael: no lugar da Canção de Ilivarra, uma de bardo, focada na batalha e ligada à patronesse dele, guerreira e musical drow | resposta 9 de 01/01/2027
- P415 🔨 Olhos acesos mais brilhantes e evidentes, como os da Caelar, nos seis e em qualquer personagem que tenha | resposta 11, foto A, de 01/01/2027
- P416 💡 VERSÃO 2: modelo único para cada um dos seis, parecido com o retrato (Valkyrja com o nariz e as sardas dela; Bodil com presas e dreads de fios vermelhos; Elowen com o galho na cabeça; roupas do retrato), em opções por classe (guerreiro, mago, clérigo, ladrão, bardo para o Rafael e assim por diante) para ele escolher | resposta 11 de 01/01/2027
- P417 ➖ Comando terminais com o visual do painel de telemetria do celular (barrinhas, elementos do Univo) e os dados dele gravados no banco da telemetria | resposta 12 de 01/01/2027
- P418 🔨 Astrid e os mortos-vivos: ela poderia controla-los? (leal e neutra, de um deus neutro, nascida da mãe morta) O que dizem as regras, livros, manuais e jogos
- P419 🧪 Retratos amassados, esticados, mal cortados ou mal dimensionados: corrigir em TODAS as telas, os seis da equipe dele e todo recrutável (fala dele ao univo-core em 01/01/2027, 18h25: 'tem retratos da minha equipe que estão amassados, esticados ou mal cortados ou dimensionados, corrija')
- P420 🔨 O jogo nunca contraria as regras, o contexto nem a história: deve servir de base para mestres, mesas de tabuleiro e livros
- P421 ✅ Todo documento que o Rafael precisa ver vai para a pasta Documentos dele
- P422 📋 Notebook, celular e Claude Duet trabalhando no EET, com o projeto aberto na tela do notebook e no Termux do celular para ver e mandar, sem ele ter de pedir de novo
- P423 🔨 A versão 2 e expansao da 1: as duas funcionais, provadas e compativeis
- P424 📋 Regra de ouro: notebook e celular sempre com trabalho, em janelas que ele ve, onde escreve e delega, e eles conferem com o Claude do PC o que fazer e como fazer
- P425 📋 Telemetria revisa com a pc-linux as frentes do notebook e do A12 e o disco do PC, junto das otimizacoes extremas dos aparelhos; a frente que mantem os aparelhos sempre trabalhando fica
- P426 🔨 Vozes dos protagonistas do Desperados: Wanted Dead or Alive (o dele, da Steam) como pacotes de voz a mais na criação do EET, com o nome 'AON: John Cooper' e assim por diante, JÁ na primeira versão
- P427 🔨 Legendas em português traduzidas para todas as falas desses pacotes do Desperados
- P428 💬 Depois de implementado, testado e de o Rafael testar: excluir o Desperados da Steam para liberar espaço
- P429 🧪 Personagens prontos da tela de importar (os seis dele) com o modelo e a aparência novos, de olhos brilhando, e com a biografia já configurada: nunca mais copiar e colar a biografia, nem na criação nem depois que a partida começa, em nenhum dos jogos (Icewind Dale inclusive)
- P430 💬 Documento com todas as perguntas que faltam para o Rafael, com as fotos dentro
- Componente 2930: Armas à venda para maça, clava, espada bastarda, espada curta e katana, nos jogos em que elas ficavam para trás
- Componente 2940: Quem entra na equipe já no nível recebe os poderes do próprio kit: o monge, o Passo abundante; o da Lua Negra, o Manto de sombra; o conjurador, a Transposição
- Componente 2950: O Trono de Ferro volta a ter os seis acólitos de Sarevok do jogo original, e não oito
- Componente 2960: Conversas: todo caminho que leva à mesma notícia anota o diário e marca a missão
- Componente 2970: Equipe: quem sai e volta não ganha de novo os usos dos poderes da classe
- Componente 2980: Olhos acesos: brilho mais forte nos seis, na Caelar e no Sarevok
- Componente 2985: Conversas de Baldur's Gate: todo caminho que leva à mesma notícia anota o diário
- Componente 3000: Icewind Dale 2: a bebida de Histachii fica pronta, e a missão do palácio yuan-ti segue
- Componente 3010: Quem morreu num jogo não responde por outro de mesmo nome: a saída para a Mão Decepada abre, e o Dorn e a Nalia não param no meio do caminho sem falar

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
| [PEDIDOS.md](PEDIDOS.md) | Os 430 pedidos, com critério de aceite e estado |
| [COMPONENTES.md](COMPONENTES.md) | Os 256 componentes, um a um |

Em números: 1464 programas em Python e 4706 testes automáticos.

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

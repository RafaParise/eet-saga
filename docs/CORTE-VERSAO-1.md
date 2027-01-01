# Corte da versão 1 (P409)

Gerado por `ferramentas/corte_versao1.py --gravar`. Não editar: a separação mora em `docs/corte-versao-1.json`.

Escolha do Rafael em 01/01/2027 (opção A): a lista fecha, o que está feito entra, o que não tem fim entra como está e o resto vira atualização. Nada se apaga. Pedido novo vai para a versão 2; na 1 só entra conserto de defeito.

| Grupo | Pedidos |
|---|---|
| Feito e instalado: entra na versão 1 | 130 |
| Feito num ramo: entra na versão 1 com a junção final | 7 |
| Regra sem fim: entra como está, o resto vira atualização | 25 |
| O mago Luth e as viagens: entram se passarem nas provas | 12 |
| Espera só o Rafael | 2 |
| Inteiro para depois da versão 1 | 1 |
| Organização do trabalho, não é coisa do jogo | 7 |

## O que fica para depois

- **P19:** palavra estranha que ele achar jogando.
- **P83, P100, P106:** tela que na foto final ainda não tiver desenho próprio do Icewind Dale 2.
- **P96:** canção ou habilidade que ele julgar fora do ponto em jogo.
- **P99:** os 149 rostos repetidos entre personagens (já decidido por ele em 25/12).
- **P121:** 14 ícones cuja forma não é a do texto (P130).
- **P138:** os números de item e de criatura do Icewind Dale que as fontes não resolvem.
- **P139, P199, P322, P325:** a página impressa dos livros cuja cópia digital não traz o número, e o uso em partida de cada poder raro.
- **P168:** as combinações que só aparecem jogando a saga.
- **P174, P175, P176, P177:** relato que aparecer na internet depois desta data, e os casos que só se reproduzem jogando (os 7 do P177).
- **P182:** o motivo escrito de cada resposta que hoje não pesa nada.
- **P220:** as legendas dos 36 sons que ele não ouvir antes do fechamento.
- **P225:** Planescape: Torment, Neverwinter Nights 2 e Dark Alliance II (ordem dele: só depois do EET).
- **P276:** regra do livro que ainda não tem componente.
- **P304, P320, P324, P341:** ajuste fino de força por classe, com as partidas dele como medida.
- **P306, P307:** mudar uma das 53 frases finais, se ele pedir.
- **P309:** armas do Baldur's Gate 2 e do Trono de Bhaal, para as quais ainda não há proposta.
- **P314:** cada chefe vencido em partida com cada arma fraca.
- **P321:** os ajustes de docs/ARMAS-PROPOSTA-P309.md que esperam o sim dele.
- **P332:** a saga inteira jogada com herói mau e reputação 1.
- **P333, P401:** as classes só de caído (Quebrador de Juramento, Guarda Negro): P408.
- **P336, P337:** melhorar magia que não perde em tudo, mas que ninguém escolhe.
- **P344:** 24 desenhos de área que ficam como são, com motivo escrito.
- **P355:** o ladrão de joelhos diante do animal nos corpos antigos, que não têm essa pose (hoje ele se curva).
- **P357:** o pergaminho no brilho 15, se a foto repetida mostrar que não se vê.
- **P420:** regra do livro que ainda não tem componente (a mesma lista do P276).

## Feito e instalado: entra na versão 1

- **P50** Continuidade total da equipe entre todos os jogos (Black Pits, BG1, SoD, IWD1, IWD2, BG2, ToB) no MESMO save, sem exportar personagem: status, XP,... | onde: 1750, 880, 1700
- **P51** Nenhum item se perde entre jogos se nao for parte da historia, inclusive os inuteis e livros, e os itens do Icewind Dale 1 e 2 voltam com a equipe | onde: 1750, 2035, continuidade
- **P82** Garantir que as missões e as passagens entre os jogos (com Black Pits > BG1) funcionem sem travar nem dar bug, do original e dos mods: ele grava... | onde: 1620, 1690, 1920, 1930, 2010 | versão 1: as passagens e as campanhas do testar_tudo.sh em 0, toda referência de missão sem falta, e a lista do que não se testou entregue a ele
- **P83** HUD completo do Icewind Dale 2 em toda a saga (BG1, SoD, BG2, ToB, IWD1, IWD2) | onde: iwd2_ui
- **P84** Sub-raças do IWD2 num mod próprio, integrado ao jogo, no lugar do mod Subrace (que parece um remendo) | onde: subracas, 600, 740
- **P86** As mesmas regras em todos os jogos da saga
- **P87** Mod de personagem não muda história nem acontecimentos; só pode mudar o que corrige bug, fim de capítulo ou ponta solta | onde: 1410, 1420, 1430
- **P89** Talentos do IWD2 em toda a saga, para todos (equipe criada e recrutáveis) | onde: 1360
- **P90** Perícias do IWD2 em toda a saga | onde: 2150
- **P91** Recrutáveis e equipe criada na saga toda, sem exceção | onde: 2030
- **P99** Retrato sem repetição: quem aparece no jogo (Jaheira, Khalid e os outros) não pode ser opção de rosto nem personagem pronto na criação, e cada...
- **P100** Tela de carregar sem o roxo e nenhuma tela de outra cor: tudo na mesma cor de pedra da interface do IWD2 | onde: iwd2_ui
- **P104** Os melhores e mais modernos pacotes de modelos de personagens e NPC, instalados | onde: modelos
- **P106** O máximo de aparência do IWD2, até as animações do inventário e dos menus | onde: iwd2_ui
- **P121** Ícone e boneco de cada item fiéis à história, às características e ao contexto dele (há itens cuja descrição diz uma coisa e o ícone e o boneco... | onde: 1110
- **P122** Itens gigantes, que dão penalidade a quem usa, com tamanho de gigante no boneco e no ícone, conforme a história e as características originais | onde: 1200
- **P125** Itens equipados evidentes no corpo: cajado, espada e machado de duas mãos nas costas; maça, espada longa e estrela da manhã na cintura | onde: 2380
- **P127** Todo item pode ser pintado de qualquer cor, inclusive os que têm cor e característica próprias: começa sempre na cor original do item e muda no Rupert | onde: 1160, item
- **P129** Boneco do mapa, boneco do inventário e ícone do mesmo item literalmente iguais em forma e cor, também depois de pintado | onde: 1110, 1130
- **P131** Rupert, pintar na hora: menu igual ao da criação, com as cores vistas em cada modelo de roupa possível (roupa comum, couro, corrente, placas; formas... | onde: aparencia
- **P132** Rupert, comprar a tinta para pintar depois: ver antes exatamente como a cor fica no jogo e levar a tinta certa; ao usar, a mesma janela com a prévia,... | onde: aparencia
- **P148** Auditoria final única, já pedida antes, incluindo magias, classes, duplas, progressão, personagens, transformações, magia desvairada e itens
- **P153** Feitiços literalmente iguais, só escritos de outra forma: manter apenas um, na melhor versão | onde: 2750
- **P172** Pergaminho de Encontrar Familiar (Encontrar Demônio Serviçal, scrl6d) à venda em todos os lugares | onde: 1230
- **P178** Ver novidades e atualizações de cada mod instalado | onde: 1910
- **P179** Revisar todos os feitiços e contrafeitiços, uns contra os outros: cada remoção (Dissipar, Brecha, Remover Magia, Ruptura e as demais) contra cada... | onde: 1290
- **P180** Todos os feitiços ao mesmo tempo, com os comportamentos errados: o efeito de cada um tem de ser o que o texto e a regra dizem
- **P181** Feitiços que ficam inúteis na dificuldade máxima (ex.: Dormir) adaptados para funcionar, se couber dentro das regras | onde: 1250
- **P183** Marcador nas conversas: resposta de alinhamento bom em verde, neutro em azul e mau em vermelho, para indicar o que pode mudar ou manter o alinhamento | onde: 2240
- **P185** Varinha na mão ao usar, com o mesmo desenho do ícone, e animação própria de usar a varinha | onde: 2380
- **P186** Animação de beber poção e de ler pergaminho, com o frasco e o pergaminho iguais ao ícone, no tempo original de lançamento | onde: 2380
- **P191** Revisar as habilidades passivas, vantagens e fraquezas de TODAS as raças e sub-raças (o duergar e a cegueira são só exemplo), pelo contexto, pela... | onde: 1350, 2460
- **P195** Auditoria final: remover itens quebrados, repetidos, mal feitos e modelos inúteis que só confundem; o que for aproveitável e fizer sentido se... | onde: 2350, 2770, 870
- **P196** Item que, posto no inventário, não pode mais ser removido por estar mal feito | onde: 1260
- **P197** Saco de armazenamento com muitos itens abre na hora e não trava dentro da janela ao ver os itens; vale para todas as bolsas, inclusive o cinturão de... | onde: 1300
- **P198** Todas as bolsas (saco, cinturão de munição, aljava, estojos e as demais) pintáveis pela lógica do Rupert: a tinta de couro pinta só a parte de couro,... | onde: bolsa
- **P200** Discípulo de dragão pelas regras da última edição: ao completar a metamorfose ganha as vantagens de meio-dragão (voo, dano e sopro conforme a espécie... | onde: 1280, 2190
- **P206** Nunca remover classe original: 100% das classes e kits do Baldur's Gate 1 e 2 e do Icewind Dale 1 e 2 continuam escolhíveis, e as novas só se somam | onde: 2190
- **P223** Poderes e habilidades de filho de Bhaal do protagonista permanecem até o fim da saga, em todos os jogos (também no Icewind Dale 1 e 2) | onde: 1320, 1340, 2140
- **P227** Equipe com 8 (6 mais 2 convidados) nas missões que só fazem sentido assim, em toda a saga; exemplo a seguir à risca: resgate da Dynaheir, com o Minsc... | onde: 1650, 780
- **P228** O 7º e o 8º aparecem como personagem normal: retrato na tela e acesso ao inventário, ficha e magias | onde: 1650
- **P231** Controlar os 2 convidados como qualquer um da equipe, inclusive na luta em dificuldade extrema: clicar, mandar andar, atacar, usar item e lançar magia | onde: 1650, 780
- **P239** Inimigos sorteados e variados em todos os lugares da saga: uma rolagem de dados decide quem aparece (xvarts, kobolds, ladrões, gibberlings e outros,... | onde: 1660, 1720, 2570, 2620
- **P240** Sempre uma quantidade maior de inimigos, à altura da equipe: nunca um ou dois gibberlings contra 6 a 8 personagens | onde: 1660, 1720, 2570, 2620
- **P275** Quem lança Encontrar Armadilhas (magia ou pergaminho), ou acha armadilha por dom próprio, também desarma, se couber nas regras, nos livros de D&D e... | onde: 1800, 2130
- **P281** Icewind Dale 1 comeca sem nada; tudo o que se ganha nele (itens, livros, ouro, derrotas, inimigo mais forte, diario, notas) entra junto no Icewind... | onde: 1770, 1780
- **P283** Convidado que morre: nao ressuscita sozinho na ida ao Vale; da para levar o corpo (no inventario) ate ter feitico, pergaminho ou templo, e ressuscita... | onde: 1950, 2035
- **P285** Saber sempre, e antes, o que se perde de forma irreversivel por historia, enredo ou contexto (missoes que se excluem, pontos sem volta) | onde: 840, 890, 2010
- **P295** A funda gira na mão com a bala à vista, na cor da bala que vai ser atirada | onde: municao
- **P296** A flecha no arco e o virote na besta aparecem, antes do tiro, na cor da munição que vai ser atirada | onde: municao
- **P297** A corda do arco e a da besta aparecem e se movem com o tiro | onde: municao
- **P298** Corrigir as animações de arremesso do martelo e da lança (e das outras armas de arremesso): a arma sai da mão, voa certa e volta a aparecer | onde: 1980, 2375
- **P301** Mod de preconceito de raça e sub-raça em toda a saga: quem fala com um drow, um duergar ou um meio-orc reage à raça, tanto se for o protagonista... | onde: 2470
- **P302** Toda pessoa que vem falar com a equipe vai sempre até o protagonista, em vez de parar em qualquer um que encontrar; procurar primeiro se já existe... | onde: 2060
- **P303** Auditoria completa de fechamento usando a guerra de Siege of Dragonspear contra o exército da Caelar: dezenas de pessoas atacando ao mesmo tempo com...
- **P305** O preconceito de raça nunca tira do personagem registro de diário, conversa, missão ou informação: só acrescenta o comentário maldoso, com base na... | onde: 2470
- **P306** Ninguém repete a mesma frase: a cada conversa a pessoa diz o que ainda não disse, até uma frase final que mostra que não tem mais nada a contar nem... | onde: 2520, 2530
- **P307** Quem só tem registros de diário e informações que o personagem já obteve com outra pessoa vai direto para a frase genérica de que não quer conversar | onde: 2520, 2530
- **P308** Dados de base de todas as armas conforme os livros, revisando lança, bastarda, clava, maça, alabarda, lança de arremesso e as demais (as citadas são... | onde: 2070, 2110
- **P310** Resistência a dano perfurante (e a cortante e contundente) dos monstros revisada pelos livros, porque lança e outras perfurantes só levam desvantagem | onde: 2390, 2800
- **P311** Martelo de arremesso com dano de esmagamento; machado de arremesso com o tipo de dano do livro (corte, ou perfurante se a regra der) | onde: 2070
- **P312** Martelo de duas mãos no jogo | onde: 2080
- **P313** Estilos de luta equilibrados pelos livros: arma única que compense não usar escudo, duas armas que preste antes do nível 3, duas mãos revisado (lança... | onde: 2120, 2580
- **P315** Todo poder usado por inimigo, chefe ou NPC (exemplo dele: os do Baeloth no Black Pits 1) revisado e desenvolvido como feitiço de verdade, mesmo que o... | onde: 2230, 2500
- **P316** Nenhuma habilidade, poder nato, poder de sacerdote, poder especial ou de chefe sem um feitiço completo e bem explicado: reescrever o que está sem... | onde: 2230
- **P317** Todo feitiço, poder nato e habilidade especial pode ser dado a um personagem pelo EEKeeper e funciona nele como feitiço perfeito | onde: 2450
- **P318** Poder criar um membro de equipe diferente, que não existe no jogo (exemplo dele: uma fada), com todas as habilidades próprias dele prontas para... | onde: aparencia
- **P319** Revisar todos os kits de magos (principalmente os especialistas e o adivinhador), sacerdotes e druidas, o mestre das feras e todas as classes mal... | onde: 2190
- **P323** Baldur's Gate 3 também é fonte das classes, junto de BG1, BG2, Icewind Dale 1 e 2, dos livros e das edições atuais: cada classe e kit refeito com o... | onde: 2190
- **P327** Junto das classes, reformular TODAS as habilidades passivas e perícias (skills) do jogo pelos manuais, livros e regras: os três casos que ele citou... | onde: 2150
- **P328** Mover-se em Silêncio com efeito próprio, mais do que apenas complementar o Esconder-se nas Sombras | onde: 2150
- **P329** Procurar armadilhas diferente em cada classe que tem a habilidade: o do ladrão, o do xamã e o do monge não são iguais | onde: 1800
- **P330** Punga em combate: tentar roubar item do inimigo automaticamente enquanto ataca corpo a corpo | onde: 2150
- **P331** Ser mau ou ter péssima reputação precisa ter vantagens de verdade (mais dinheiro, mais coisas, mais poder), sem sair sempre perdendo e sem depender... | onde: 2220, 2550
- **P334** Patrulheiro (e Perseguidor, Arqueiro, Mestre das Feras) com metade da chance de se esconder e de silêncio fora da natureza, como no livro, e com... | onde: 2190
- **P335** Sacerdote de Ilmater sem armadura e sem expulsar mortos-vivos, com uma habilidade inata própria de Ilmater que não seja absorver para si o dano dos... | onde: 2190
- **P338** Poções, varinhas, pergaminhos, itens de uso, efeitos e magias de itens e amuletos equilibrados e bem feitos, como as classes, as armas e as magias | onde: 2490
- **P339** Todos os itens que existem no jogo bem formulados e à venda, inclusive os que foram mal feitos ou que nunca apareceram em loja | onde: 2430
- **P340** Item quebrado de tão forte (exemplo dele: arco de deus) reformulado para ficar equilibrado, como tudo no jogo | onde: 2420
- **P342** Especialista em besta e especialista em funda tão bons quanto o especialista em arco: hoje o arco é obrigatório numa equipe forte (exemplo dele; vale... | onde: 2270, 2600
- **P343** Lançamento de feitiço refeito com base no Icewind Dale: cada magia mantém a animação da escola dela (exemplo dele: os orbes roxos da Bola de Fogo),... | onde: 2320, 2748
- **P344** Animações das próprias magias (projétil, explosão, área, aura e efeito em quem recebe) refeitas e melhoradas com base nas do Icewind Dale, em todos... | onde: 2340
- **P345** Arma arremessada voa na velocidade que condiz: faca, martelo e machado hoje são lentos no ar (exemplos dele; vale para toda arma e objeto que se... | onde: 2370
- **P346** Arma com dano de elemento ou magia mostra o rastro dele: fogo, gelo, raio, ácido, magia e os demais, no caminho do arremesso e no caminho do golpe... | onde: 2375, 2380
- **P347** Mais formas de arremessar e de golpear, somadas às originais e sorteadas, para nunca ver sempre o mesmo movimento | onde: 2375, 2380
- **P348** Novos movimentos de mãos ao lançar feitiço, diferentes para cada tipo de magia (escola ou efeito), mantendo os originais | onde: gestos
- **P349** Movimentos próprios para as magias de sacerdote, diferentes dos do mago | onde: gestos
- **P350** Movimentos próprios para as magias de druida, diferentes dos do mago e dos do sacerdote | onde: gestos
- **P351** Revisar todas as animações originais dos personagens e somar mais movimentos a elas | onde: 2480
- **P352** Nenhuma ação do jogo sem animação própria | onde: gestos
- **P353** Discípulo de dragão com movimento do corpo ao soprar (fogo e os outros elementos) | onde: gestos
- **P354** Movimento próprio para detectar armadilhas e ilusões e para desarmar armadilhas (e abrir fechaduras) | onde: gestos
- **P356** Ao lançar feitiço, o personagem guarda a arma no corpo (costas ou cintura), conjura de mãos livres e a pega de volta | onde: 2380
- **P360** Biografias da equipe do Rafael reescritas como um profissional de literatura e de português, sem perder nenhuma informação ou fato da biografia atual | onde: 2690
- **P361** Fatos das biografias corrigidos pelo oficial de D&D e Forgotten Realms (raça, classe, idade, deuses, lugares, datas) | onde: 2690
- **P362** Nomes, sobrenomes e nomenclaturas das biografias melhorados com nomes que existem ou cabem nos Reinos Esquecidos, onde o de hoje puder melhorar | onde: 2690
- **P364** Biografias: todo mundo que compõe as histórias tem nome (pais, mestres, amigos, inimigos), com referências e sub-raças do mundo | onde: 2690
- **P369** Olhos brilhantes dos seis nos modelos únicos deles: no avatar em jogo e no boneco do inventário | onde: 2700
- **P370** Habilidades especiais ou passivas só dos personagens dele, tiradas da história de cada um (exemplo dele: a Valkyrja escuta o zumbido da rocha) | onde: 2740
- **P372** Roupas e características dos seis no corpo em jogo e no boneco do inventário idênticas às do retrato de cada um | onde: 2660, 2700
- **P373** Retratos dos seis nas versões pequena, média e grande perfeitamente enquadradas e alinhadas, a partir da imagem da biografia: inventário, ficha,...
- **P374** Raças novas (ogro, orc, kobold e as demais) revistas e reescritas no mesmo padrão das classes: livro, história de Forgotten Realms e Baldur's Gate 3... | onde: 2460, 2540
- **P375** As provas de luta valem na dificuldade em que ele joga: Legado de Bhaal (e Heart of Winter no Icewind Dale); toda classe forte o bastante para não... | onde: 2710
- **P376** Golens no passo do livro, em todos os jogos (fala de 30/12/2026, 22h37, dita na sessão do univo-core: 'golens no passo do livro por favor, em todos... | onde: 2640
- **P377** A mesma criatura com a mesma aparência em todos os jogos, com a do Baldur's Gate como base (mesma fala de 30/12/2026, 22h37; os golens são o exemplo) | onde: 2650, 2680
- **P378** Feitiço único de cada um dos seis, só dele, que reflita a biografia (além da habilidade especial e da passiva do P370) | onde: 2740
- **P379** Os itens citados nas biografias dos seis existem no jogo como itens únicos, mágicos ou não conforme o texto (exemplos dele: a carta da mãe do Rafael,... | onde: 2660
- **P380** Capacete personalizado para cada um dos seis | onde: 2660
- **P381** Chão do Black Pits 1 só para a equipe dele: armas de qualidade das perícias de cada um com um pacote de munição cheio, escudos de qualidade, botas e... | onde: 2660
- **P382** Itens próprios e personalizados para cada um dos seis: comuns, com efeitos simples, os melhores entre os itens comuns do jogo, que contem a história... | onde: 2660
- **P383** Biografias, só isto sobre a versão editada por ele: Valkyrja com clava (o cajado era erro); Rafael e Elowen fumam cannabis ou a similar dos Reinos;... | onde: 2690
- **P384** Bug antigo do jogo: no meio da saga as biografias somem ou todas viram a da sexta personagem (a Bodil); acontece no Baldur's Gate e no Icewind Dale | onde: biografia
- **P385** Classe variante própria para cada um dos seis, só da equipe dele, como o Deathbringer do Sarevok: título tirado do deus, da fé, da classe, da... | onde: 2720
- **P386** Sarevok chefe e Sarevok jogável são a mesma pessoa na ficha: a mesma classe (Deathbringer) nos dois, mudando só atributos, nível e aparência | onde: 2720
- **P387** Recrutáveis com classe, kit ou especialização própria onde a história, os livros e as regras sustentarem (exemplos dele: Jaheira harpista, a meu... | onde: 2720, 2730
- **P388** Mod público que torna o Sarevok Deathbringer (e os parecidos, de classe dos companheiros): achar, revisar contra as regras e os livros e aproveitar o... | onde: 2720
- **P389** Feitiços e poderes repetidos: um só de cada, sem cópia igual ou quase igual (originais, de monstro e trazidos por mods); a versão própria de um... | onde: 2750
- **P391** Efeitos e flags que dizem uma coisa e fazem outra, ou que não funcionam: corrigir em todo o banco de dados, inclusive o que nem os jogos originais... | onde: 2780, 2790
- **P392** Feitiços com nome e sem função (exemplo dele: o terremoto do nível 1) reaproveitados e reescritos com qualidade; o que não servir sai | onde: 2745
- **P393** Modelos de bonecos repetidos, quebrados ou pela metade: ver quem usa, juntar os repetidos, terminar os incompletos e descartar o que não dá | onde: 2760
- **P394** Item por item, código por código: itens repetidos, sem função ou mal escritos revistos e enxugados; o que fica é útil e bem escrito (amplia o P195... | onde: 2770
- **P395** Habilidades especiais de cada monstro explicadas, para quem quiser fazer dele um personagem jogável saber quais magias e poderes colocar
- **P398** Fúria Animal: a loucura volta como no Icewind Dale original (sorteio por rodada, ataca todos por 1 rodada) | onde: 2830
- **P399** Névoa da Morte (idwi019, armadilha): ácido de 4, 8 e 16 por rodada seguida e -2 de Força e Destreza, como no Icewind Dale original | onde: 2830
- **P400** Murchamento de Abi-Dalzim (idwi805): dano por nível, 1d8 por nível com metade se salvar, como no Icewind Dale original | onde: 2830
- **P412** Trocar os três nomes inventados das biografias (tribo Crânio de Gelo, Mosteiro da Fonte Quieta, Vorzhakar) por nomes que existem nos livros ou jogos... | onde: 2690 | versão 1: os nomes com fonte trocados no 2690; o que não tiver fonte fica como está e é dito a ele
- **P414** Canção do Rafael: no lugar da Canção de Ilivarra, uma de bardo, focada na batalha e ligada à patronesse dele, guerreira e musical drow | onde: 2740 | versão 1: a canção nova se ficar pronta e provada antes do fechamento; senão a atual sai da folha dele só na atualização
- **P415** Olhos acesos mais brilhantes e evidentes, como os da Caelar, nos seis e em qualquer personagem que tenha | onde: 2700
- **P418** Astrid e os mortos-vivos: ela poderia controla-los? (leal e neutra, de um deus neutro, nascida da mae morta) O que dizem as regras, livros, manuais e... | onde: 1360
- **P419** Retratos amassados, esticados, mal cortados ou mal dimensionados: corrigir em TODAS as telas, os seis da equipe dele e todo recrutavel (fala dele ao...

## Feito num ramo: entra na versão 1 com a junção final

- **P154** Revisar TODOS os feitiços: descrição errada, ou feitiço que não faz o que a descrição diz | onde: 1175, 2880 | ramo: trab-tel-visao
- **P289** Itens dos Icewind Dale 1 e 2 que a equipe nao pegou aparecem a venda no resto da saga, em lojas certas e no jogo certo para a forca de cada um; arma... | onde: 1970 | ramo: pacotes
- **P333** Atitudes, e não só conversas, mudam o alinhamento para bom, neutro ou mau (matar inocente, roubar, ajudar, trair) | onde: 2200 | ramo: caidos
- **P355** Movimento próprio para roubar, de pessoas e de animais | onde: gestos | ramo: pc-gestos
- **P357** Feitiço lançado de pergaminho mostra o pergaminho flutuando embaixo do brilho, para se ver que a magia é de pergaminho; o desenho segue o ícone e as... | onde: gestos, 2380 | ramo: pc-gestos
- **P390** Pacotes de resistência, imunidade e traço (exemplos dele: as várias resistências ao frio e o de 50% de resistência à magia do mod de sub-raças)... | onde: 2870 | ramo: pacotes
- **P401** Compensar, dentro das regras, o paladino ou o patrulheiro que cai por fazer coisa errada; dizer se há habilidades que só os caídos têm | onde: 2200 | ramo: caidos

## Regra sem fim: entra como está, o resto vira atualização

- **P19** Tudo em português do Brasil, inclusive interjeições e mods | onde: 2590, 1020, 1190 | versão 1: corrigir_textos, grafia_tlk, nomes e itens em 0 na versão final
- **P96** Kits, canções e habilidades com os dados originais de cada jogo, sem reequilibrar, conferíveis na wiki (Fandom): ele joga solo, na dificuldade... | onde: 2190 | versão 1: fichas_classes.py em 0: cada número com a fonte e o motivo
- **P138** Revisar TODOS os feitiços, novos e originais: efeito, dano, duração, alcance, resistência, nível de conjurador e texto | onde: 985, 2290, 2745, 2820, 2830 | versão 1: texto contra efeito em 0, feitiços lançados sem queda e sem efeito preso
- **P139** Revisar cada classe e cada kit minuciosamente, em todos os aspectos, novos e originais, começando por onde há mais problema | onde: 1280, 2190 | versão 1: 60 fichas de 60 com fonte e 0 defeito, subida do 1 ao 30 provada
- **P168** Estressar todos os componentes: tentar quebrar o jogo de todas as formas | versão 1: cada componente da versão final com uma prova que passou por ele ou o motivo escrito
- **P174** Levantar todos os bugs conhecidos dos jogos originais (BG1, SoD, BG2, ToB, Black Pits, IWD1, IWD2 e o motor), na internet e nos fóruns, e pôr na... | onde: 1530, 1560, 1590 | versão 1: todo defeito conhecido até 01/01/2027 com conserto ou motivo escrito, bugs_conhecidos.py em 0
- **P175** Levantar todos os bugs conhecidos de CADA mod instalado, na internet, nos fóruns e nos repositórios, e pôr na auditoria | onde: 1530, 1560, 1590 | versão 1: todo defeito conhecido até 01/01/2027 com conserto ou motivo escrito, bugs_conhecidos.py em 0
- **P176** Levantar bugs de combinações de mods (ordem de instalação, incompatibilidades, quedas com código e passos de solução) e pôr na auditoria | onde: 1530, 1560, 1590 | versão 1: todo defeito conhecido até 01/01/2027 com conserto ou motivo escrito, bugs_conhecidos.py em 0
- **P177** Revisar projetos iguais ou parecidos com o dele (EET com Icewind Dale também): o que fazem, relatos de defeito e soluções | onde: 1530, 1560, 1590 | versão 1: todo defeito conhecido até 01/01/2027 com conserto ou motivo escrito, bugs_conhecidos.py em 0
- **P182** As decisões do jogador influenciam o alinhamento dele, se for possível | onde: 2200 | versão 1: a conta de virtude ligada, os 339 atos e a troca de alinhamento provados
- **P199** Classes fracas equilibradas só com o que os livros dão, sem inventar vantagem: revisar TODAS as classes e kits (discípulo de dragão, monge e ladrões... | onde: 1280, 2190 | versão 1: 60 fichas de 60 com fonte e 0 defeito, subida do 1 ao 30 provada
- **P276** Tudo no jogo segue os livros de regras: ler o livro e ver aquilo acontecer no jogo, unificado em toda a saga; vale para tudo o que existe e para o... | onde: 1840, 1850, 1860, 1870, 1880, 1890, 1900 | versão 1: as regras já trocadas funcionando e o livro de regras com o motivo de cada diferença
- **P304** Equilibrar todas as classes e raças sem fugir das regras: nenhuma classe melhor que as outras nem obrigatória | onde: 2190, 2460 | versão 1: nenhuma raça, classe ou kit obrigatório ou morto na conta (juiz_racas, juiz_classes, equipe_de_seis) e a série da equipe vencida no Legado de Bhaal
- **P309** Itens mágicos equilibrados por tipo de arma: 5 pontos em qualquer perícia (clava, lança, bastarda, maça, alabarda são exemplos) tem de valer a pena... | onde: 2420, 2670 | versão 1: itens_dominados e equipe_de_itens em 0 ou com motivo; as armas aprovadas em 01/01/2027 à venda
- **P314** Montar a equipe do jeito que quiser: com qualquer classe e qualquer arma dá para vencer a saga | onde: 2070 | versão 1: arma_que_fere.py em 0: toda dupla de classe e perícia fere todo inimigo obrigatório
- **P320** Nenhuma classe ou kit melhor que os outros nem obrigatório: qualquer escolha diverte a saga inteira | onde: 2190, 2460 | versão 1: nenhuma raça, classe ou kit obrigatório ou morto na conta (juiz_racas, juiz_classes, equipe_de_seis) e a série da equipe vencida no Legado de Bhaal
- **P321** Nenhum item, arma ou estilo de luta melhor que todos os outros | onde: 2420, 2670 | versão 1: itens_dominados e equipe_de_itens em 0 ou com motivo
- **P322** Unificar e reescrever todas as classes, kits e habilidades numa regra só, pelos livros, usando também as edições novas (exemplo dele: discípulo de... | onde: 1280, 2190 | versão 1: 60 fichas de 60 com fonte e 0 defeito, subida do 1 ao 30 provada
- **P324** Monge, ladrão no fim da saga, mestre das feras e adivinhador fortes o bastante para jogar solo até o fim, com regra de livro | onde: 2190, 2460 | versão 1: nenhuma raça, classe ou kit obrigatório ou morto na conta (juiz_racas, juiz_classes, equipe_de_seis) e a série da equipe vencida no Legado de Bhaal
- **P325** Regras das classes que um mestre de mesa reconheça: um livro de regras único da saga, sem poder inventado e sem duas regras que se contradigam | onde: 1280, 2190 | versão 1: 60 fichas de 60 com fonte e 0 defeito, subida do 1 ao 30 provada
- **P332** Ser mau ou ter péssima reputação não pode estragar o jogo: missões, história e companheiros continuam possíveis | onde: 2180, 2220, 2550 | versão 1: 0 missão, conversa ou passagem fechada ao mau sem motivo escrito
- **P336** Todas as magias valem a pena: a maioria hoje é inútil; compensar a magia ruim ou criar efeitos novos dentro das regras e dos livros, para nenhuma ser... | onde: 2290 | versão 1: magias_que_valem.py em 0: nenhuma magia perde em tudo para outra do mesmo círculo
- **P337** Magias de adivinhação úteis em combate, e as adivinhações revelando mais informações e outros aspectos do que estamos reformulando, quando couber no... | onde: 2290 | versão 1: magias_que_valem.py em 0: nenhuma magia perde em tudo para outra do mesmo círculo
- **P341** Lei nova do projeto (29/12/2026): jogo equilibrado de forma geral; nenhum item, arma, classe, raça, magia ou estilo melhor que os outros nem... | onde: 2190, 2460 | versão 1: nenhuma raça, classe ou kit obrigatório ou morto na conta (juiz_racas, juiz_classes, equipe_de_seis) e a série da equipe vencida no Legado de Bhaal
- **P420** O jogo nunca contraria as regras, o contexto nem a historia: deve servir de base para mestres, mesas de tabuleiro e livros | versão 1: regras_mesa.py em 0 e cada regra nossa escrita como nossa no LIVRO-DE-REGRAS.md

## O mago Luth e as viagens: entram se passarem nas provas

- **P282** Voltar dos dois Icewind Dale para o lugar onde a saga parou com tudo o que se ganhou nos dois, sem perder nada fora do que a historia tira, e poder... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P284** Andar a vontade por todo jogo ja concluido, ir e voltar entre todos (BG1, Dragonspear, BG2, Trono, Icewind Dale 1 com Heart of Winter e Trials of the... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P286** Viagens aos dois Icewind Dale com historia profunda e imersiva: destino que atravessa passado e futuro, as visoes do xama Hjollder e da Visionaria da... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P287** Mago novo, num mod nosso, no lugar do Maladernoth: adivinho especialista muito velho e fora da curva, dentro das regras; motivo das duas viagens... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P288** Luth Hornraven em combate: o de 1281 e o velho, entre os chefes mais dificeis da saga, so com o que o livro da ao transmutador; nada se rouba nem... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P290** Paginas do mago no diario de cada Icewind Dale: a PRIMEIRA diz se aceitamos ou nao a viagem (na 1 e na 2) e, no Vale, se falamos com ele ou nao (no 2... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P291** O diario de cada Icewind Dale FECHA com uma pagina sobre o mago: quem foi, o que fez, como terminou, sem ponta solta | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P292** Consequencia BEM PESADA por matar Luth Hornraven em qualquer epoca: dentro do Icewind Dale 1, dentro do 2, e fora deles, antes ou depois de completar... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P293** A volta de cada Icewind Dale acontece quando a equipe pede: no 1, vai ao Luth mais novo e pede que ele guarde as coisas ate ela voltar; vencer nao... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P294** A vitoria do Icewind Dale 1 leva a equipe a casa do xama Hjollder, em Kuldahar: a mesma fala gravada e a conversa original do fim do jogo, com um... | onde: 1750, 1810 | versão 1: a série do Luth em 0 na versão final; travando, o mod dele fica fora da 1 e as viagens seguem como hoje
- **P410** Cena do Luth com a Bodil no jogo, com o texto como o Rafael deixou (uma resposta da Bodil por vez, sem as réplicas 6, 8 e 10 do Luth)
- **P411** Fala nova do Oswald para sair do Icewind Dale 2 vencido (Targos, acampamento e Kuldahar): o Rafael quer LER antes de instalar

## Espera só o Rafael

- **P9** Pacotes de voz completos do BG1, BG2 e IWD1 na criação
- **P220** Palavras de feitiço sem texto publicado (as ocultas) identificadas pelo SOM, com as melhores ferramentas de áudio gratuitas, e legendadas

## Inteiro para depois da versão 1

- **P225** Planescape: Torment, do mesmo mundo: só depois do EET pronto com todos os pedidos dele contemplados; aí decidimos JUNTOS como integrar o jogo à saga...

## Organização do trabalho, não é coisa do jogo

- **P152** Citar para ele as magias iguais do Icewind Dale 2
- **P160** Dividir o trabalho do EET entre as sessões abertas no PC, sem uma atrapalhar a outra, para acelerar
- **P359** Todas as sessões, o notebook e o Claude Duet trabalham só no EET até terminar, sem pedir /clear
- **P396** Ver e controlar, num lugar só, os terminais de todas as frentes (PC, notebook e celular), e acompanhar o que cada uma faz
- **P397** Mais frentes em paralelo onde houver ganho real (até 5 ou 6 ao mesmo tempo), com o notebook e o celular trabalhando também
- **P409** Corte da versão 1 (opção A): lista fechada em 01/01/2027; visual provado fica, visual inacabado vai para a versão 2, regra sem fim entra como está e...
- **P417** Comando terminais com o visual do painel de telemetria do celular (barrinhas, elementos do Univo) e os dados dele gravados no banco da telemetria

## Guardado

76 ramos com o commit anotado no dia do corte, no PC e no SSD a cada commit (`eet.bundle`). Com trabalho que a versão 1 não leva:

- `Univo/ordem12-palacio`: 1 commit(s)
- `Univo/ordem13-roteiro-loja`: 1 commit(s)
- `Univo/ordem6-convidado-legado`: 1 commit(s)
- `Univo/ordem7-regras-medir`: 1 commit(s)
- `Univo/ordem7b-duas-armas`: 1 commit(s)
- `modelos`: 1 commit(s)
- `retratos-telas`: 1 commit(s)
- `trab-tel-gestos`: 2 commit(s)
- `trab-tel-visao`: 1 commit(s)

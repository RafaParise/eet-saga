# Itens visíveis no personagem (P121 a P126, 24/12/2026)
Um gerador só para tudo: armas (`BONECOS-DAS-ARMAS.md`), corpos (`CORPOS-DAS-RACAS.md`), elmos, escudos, armaduras, bolsas e arma guardada.

## Regra geral (P130): os casos citados são EXEMPLOS
Vale para 100% dos itens visíveis de todos os jogos, por lista gerada por programa. Caneca de Batalha, alabarda gigante e clava de ettin são só as primeiras provas.
Cada item: ler o texto original e os dados, dizer como ele é (forma, material, cor, tamanho), redesenhar o ícone próprio e fazer dele os bonecos do inventário e do mapa.
Desenho personalizado que já condiz com o texto continua reconhecível e é melhorado (P115); o genérico, o repetido e o que contradiz o texto são redesenhados (P130).

## Medido na cópia (só itens que se largam)
- Elmos: 78 pares de ícone e boneco em 19 códigos; 21 ícones sem boneco nenhum (chapéus, pedras ioun: ver um a um).
- Caneca de Batalha (BDHELM05, SoD): texto de caneca de gigante com buracos para olhos e boca; boneco H0, o mesmo do elmo comum. Primeiro caso a refazer.
- Escudos: 112 pares em 12 códigos. Escudo Grande (pavês) existe em dois desenhos, C2 e D4; o texto é o mesmo. Os dois ficam, os dois entram no remaster.
- Cabeça-Dura (Z1SHLDKD, cabeça de peixe) e Gorro do Gigante Triste (Z1SHLDSG, joelheira de gigante): boneco D1, genérico.
- Armaduras e mantos: 188 ícones em 6 códigos (2A, 3A, 4A, 2W, 3W, 4W). Pelo código, só há roupa comum e três níveis.
- Bolsas: 167 recipientes, nenhum com restrição de classe ou raça nos dados. Qualquer um já pode carregar; falta aparecer.

## O que o motor permite
- PROVADO: letras novas em arma; armas, escudo e elmo com altura nossa. Um elmo com letras novas segue o mesmo caminho, mas falta a foto.
- Armadura é o CORPO inteiro desenhado por nível: armadura com desenho próprio = um corpo por armadura, para cada raça, sexo e classe (3 a 5 MB cada corpo de hoje). Não cabe um por item em todos: decidir com a conta de espaço na mão.
- HIPÓTESES, cada uma com prova própria antes de desenhar:
  1. Arma guardada: nos ciclos de paz e de andar do boneco da arma, desenhar a arma nas costas ou na cintura; nos de luta, na mão. Só vale para a arma escolhida e o motor desenha a arma por cima do corpo: medir quando ela devia ficar atrás.
  2. A segunda arma e as outras armas rápidas: o motor só desenha a da mão. Procurar camada livre.
  3. Bolsa: item de mochila não tem boneco. Caminhos a medir: camada do elmo, efeito visual preso à pessoa, ou variante do corpo.
  4. Mais níveis de armadura além do 4 (o BG1 tinha arquivos até o 7).

## Ordem
Caneca de Batalha (elmo com letras novas) e arma guardada de UMA espada longa, na cópia; depois as cinco armas; depois bolsa; armadura por último, com a conta de espaço.

## Tinta e Rupert (P127 a P129)
Medido na cópia:
- Rupert vende 702 tinturas de beber, com preço 20 no arquivo de cada uma. Cada uma pinta UMA parte para sempre (efeito 7). O preço cobrado na loja pode ter ágio: ler o `.sto` antes de fixar a conta.
- 1586 itens que se largam trazem cor própria ao vestir (efeito 7 do item). Espada, armadura, escudo, besta e adaga são os mais comuns.
- A janela de aparência já troca as sete cores em jogo sem poção (magias `UVK`): serve ao Rupert, faltam o preço, a cobrança e a conversa que a abre.

Regras: a cor original é o ponto de partida e sempre dá para voltar a ela; os dados do item não mudam; ícone, boneco do inventário e boneco do mapa saem da MESMA arte e das mesmas partes de cor.

A medir antes de desenhar:
1. Quem ganha quando a tinta da pessoa e a cor do item pintam a mesma parte, e se a ordem dura ao vestir, tirar e carregar.
2. O efeito 7 vive na PESSOA, não no item: a tinta deve seguir o item ao mudar de dono? Provar se dá sem um arquivo por cor.
3. O ícone é figura fixa no arquivo do item: pintado, só muda se a nossa tela desenhar o ícone por partes. Ver se a grade da mochila aceita isso.

Rupert, as duas opções (P128, P131, P132; vale o esclarecimento dele de 24/12):
- Pintar na hora: a janela da criação, com todas as roupas possíveis do modelo da pessoa, preço ao vivo, Pronto cobra e pinta.
- Comprar para depois: a mesma janela com a prévia; leva a tinta daquela parte e cor. Usar a tinta abre a janela com a prévia; não se bebe e não há som de poção.
- As tintas CONTINUAM à venda. As que já estão em mochilas e saves seguem valendo.
- A MEDIR: como usar um item abrir a nossa janela sem gastar a tinta ao cancelar.

## Raças novas: ogro, orc, goblin e as demais (P133, P134, com P111 e P112)
Medido no `animate.ids` e nos INI da cópia:
- Ogro (MOGR), meio-ogro (MOGH), ogro mago (MOGM), orc (MOR1 a MOR7), goblin (MGO1 a MGO5), kobold, gnoll, hobgoblin e bugbear são corpos de MONSTRO (tipos 2000, 7000, 8000, 9000, E000).
- Nenhum tem altura de armas no INI (`height_code`): equipamento vestido não aparece neles. Orc e goblin nem têm tinta ligada.
- Só o tipo 6000 (personagem) mostra arma, escudo e elmo. Usar o corpo de monstro direto daria um ogro que veste placas e continua igual.

Caminho: corpo NOVO do tipo 6000 para cada raça, com o conjunto de armas na escala dela. Corpo e armas em escala nossa já foram aceitos pelo motor (P119).
- O corpo de monstro original serve de referência de cara, pele e proporção, e continua no jogo e à escolha.
- Item para cada raça = a mesma arte do item na escala da raça, ajustada onde o corpo pede (elmo em cabeça de ogro, cabo em mão de goblin). Sai do gerador, por altura.
- A MEDIR: tamanho máximo de quadro que o motor aceita num corpo de ogro; círculo e espaço da criatura grande; ícone por raça (o ícone mora no ITEM e é um só: mostrar outro conforme quem carrega depende da nossa tela, como no P129).
- Tamanho, classes e limites de cada raça só com fonte (`docs/RACAS-JOGAVEIS.md`, a fazer no P112).

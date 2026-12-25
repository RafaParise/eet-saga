# Interface do Icewind Dale 2 na saga (P83)

Ferramentas (em `ferramentas/`): `telas_iwd2.py` lê o IWD2 comprado e desenha as telas dele em `~/Jogos/_iwd2-telas` (referência, com `INDICE.json`);
`iwd2_menus.py` escreve os menus do mod com as posições do IWD2; `iwd2_ui.py montar|instalar|tirar|conferir JOGO` faz a arte e instala o mod `mods/iwd2_ui`.
A arte é comprada: fica só em `~/Jogos` e dentro do jogo, nunca no git, no Duet ou em IA externa.

## Medidas e regras do motor (provadas em foto, 24/12/2026)
- O espaço de menus tem 768 de altura (1366x768 na tela do Rafael, 1:1). A tela de 800x600 do IWD2 entra a 1,28 = 1024x768.
- Faixa de baixo 1366x214 (ações 77, mensagens 137); as telas ficam acima dela, com 1024x554.
- O motor abre `RIGHT_SIDEBAR` antes de `LEFT_SIDEBAR`: o fundo da faixa fica no da direita, senão cobre os retratos.
- Rótulo grande invisível num menu de cima engole o clique dos menus de baixo (a dica ainda aparece, o clique não age). Para dar tamanho ao menu: dois pontos de 1x1 nos cantos.
- `list` recusa `enabled` antes de `column`.
- Menu sem nenhum item para o jogo na abertura ("Invalid token in menu"). Aceita MOS V1 e BAM V1 gravados por nós.
- Todo menu começa em `menu` e acaba no primeiro `}` da coluna 0 (135 de 135): o mod troca o menu inteiro pelo nome.
- Na foto (1280x720), ponto do menu x 0,9375 = ponto da tela.
- Os números dos controles do inventário do IWD2 são os dos `slot_inv_N` da LeUI (11 a 14, 21 a 25, 30 a 45, 68 a 75).

- As figuras de lugar vazio e o encaixe (STON*.BAM) têm nome fixo no motor: trocadas na raiz, valem em todas as telas. `UI2SLOT` = o encaixe a 46x46.
- O boneco (`paperdoll`) não amplia: sai a 128x160 do canto da área. O peso (`encumbrance`) desenha a mochila CONTBACK no meio: no inventário, `UI2PESO` a cobre.
- `text "X"` procura X na lista de textos da interface; texto solto é `text lua "'X'"`.
- Os menus trocados levavam travas nossas (uvPericias, uvDuplaVolta...): copiar as chamadas do menu de hoje; o teste confere.
- Na criação, a ordem é aparência, cores, voz. "Pronto" fica à direita, como no IWD2 (na LeUI era à esquerda).
- Fotos: `ferramentas/foto_iwd2ui.sh JOGO PASTA telas` (cerca de 75 s, folha única em `folha.png`).

- Nome de arte: até 8 letras; com 9 o botão sai sem arte e sem aviso (o teste confere).
- Barra de rolagem: quadro 4 = puxador, 5 = trilho (no IWD2 é o contrário); o trilho precisa da altura da lista, senão o motor pinta pedaços de outras artes.
- Função Lua nossa que troca uma da LeUI vai no bloco logo antes do menu dela: o bloco seguinte a define de novo.
- Lista que rola com moldura: a moldura vai em cada linha (`UI2LINHA`) e sai do fundo.
- `map { areamap }` não pinta nada: o motor desenha o mapa da área na tela inteira. Por isso a faixa sai e só o painel da direita do IWD2 fica por cima.
- Botão de ligar e desligar: dois ciclos do BAM e `sequence lua`; com `frame lua` ele não acendeu.

## A pedra em todas as telas (P100, 24/12/2026)
`pele_iwd2.py` lê as artes da LeUI (MOS e BAM V2, páginas PVRZ) do jogo SEM o mod e as devolve com o mesmo nome, forma e tamanho, na cor da pedra do IWD2.
Botões e barras de rolagem são a arte do IWD2 esticada. O que é dourado de propósito (lista `QUENTE`: pergaminho, prato, menu inicial) fica como era; o cobre das molduras escurece.
Tela nova com arte azul: pôr o nome na lista `MOS` ou `BAM`. GUWBTP20 e GUWBTP30 ficam fora: são translúcidas e o nosso BAM só tem transparência total.
Fotos sem criar personagem: `SAVE=PASTA bash foto_iwd2ui.sh ...` (cerca de 50 s); duas rodadas ao mesmo tempo, em pastas diferentes, funcionam.
Console: a lista de mensagens ficava por cima do campo; agora ele abre 214 acima e o `foto_jogo.py` descobre sozinho pela UI2BAIXO.MOS.

## A loja (24/12/2026)
`STORE_CHOOSER` abre primeiro e fica POR BAIXO da página: ele desenha só as placas da esquerda e o Pronto; cada página desenha o meio e a coluna da direita.
Linhas vazias com moldura: `ui2Loja(tabela, n)` completa a contagem e cada rótulo confere se o objeto existe. Texto comprido é `list` de uma linha: o `text` quebra a frase por baixo da barra.
Provas: `bash ferramentas/prova_loja_iwd2.sh JOGO PASTA vende|identifica|templo|doa|quarto|bebe|bolsa|rouba` (3 ou 4 juntas, cada uma na sua pasta).
Bolsa aberta pelo console fecha num inventário sem personagem: é do atalho; aberta pelo inventário volta certo.

## As opções (24/12/2026)
O jogo tem mais opções que o IWD2: o fundo (`UI2OPCAO`) é só pedra e a caixa da explicação, e cada linha é uma peça que rola (`opcao_barra`, `opcao_lista`, `opcao_uma`).
Clique no texto explica; clique no botão redondo liga ou desliga. As funções `ui2LeOpcoes` e `ui2GravaOpcoes` servem todas as páginas (número negativo = opção do EEex, `ui2Dif`).
Saíram da lista de gráficos quatro opções da LeUI (100 a 103) de botões que a faixa do IWD2 não tem. Os dados da placa de vídeo entram na explicação de Gráficos.
BAM com quadro de 556 de largura não é pintado, e sem aviso: peça larga vai em dois quadros de até 512.
Nome Lua repetido entre menus apaga o primeiro (`ui2Painel` era número na ficha): há teste.
Provas: `bash ferramentas/prova_opcoes_iwd2.sh JOGO PASTA telas|grava|fimjogo|fimgraf|inicio|lingua`.

## A criação de personagem (24/12/2026)
Gerador à parte: `ferramentas/iwd2_criacao.py` (22 menus). A página GUICG/0 (`UI2CG`) é a criação, a classe dupla, a dificuldade e a lista dos prontos;
as outras são janelas em (252, 61) por cima dela. Fora da criação (subir de nível) a janela desenha a página por baixo, sozinha (`ui2SemPagina`).
Voltou a janela do gênero com as duas pinturas, que a LeUI pulava; "Voltar" no retrato leva a ela.
Magias em grade de seis (`ui2NaGrade`): clique escolhe ou memoriza, botão direito tira. Perícias e habilidades de ladrão na mesma coluna.
A equipe dele abre a lista dos prontos (`ui2EquipePrimeiro`, P97).
Sintaxe: `on 'left'` com aspas; nome de variável que começa com `list` também só com aspas (o motor lê como palavra dele).
Provas: `bash ferramentas/prova_criacao_iwd2.sh JOGO PASTA MODO` (até 3 juntas). Só menus mudaram: `iwd2_ui.py instalar JOGO --aplicar --rapido` (22 s).

## A janela de aparência (24/12/2026)
`cores()` em `iwd2_menus.py` (menu CHARACTER_COLOR, arte `UI2APAR`); lógica em `mods/univo_aparencia/m_uvapar.lua`; dados e artes por `gerar_aparencias.py`. **Os dois mods andam juntos.**
Abre no passo Aparência da criação e, no meio do jogo, pelos quadrados de cor do inventário (P110). Lista de modelos, sete partes, grade das 256 cores, boneco em quatro armaduras (mago: formas do manto).
Boneco ao vivo: um BAM por cor (`UVFcc`), com as sete máscaras de cada figura; o menu empilha sete rótulos por boneco, cada um no BAM da cor dele. Quadro = 7 x (figura - 1) + parte.
Entrega: `uvAparTick()` no LEFT_SIDEBAR espera a pessoa estar no jogo (o nome vem na 1ª linha do balão do retrato) e manda `Polymorph` e as magias `UVK<parte><cor>` pelo console.
O nome na criação é `charNameEdit` (`chargen.name` vem vazio). A última escolha fica no `Baldur.lua` ("Univo Aparencia"), porque o motor não conta o modelo nem as tintas ao Lua.
Armadura acima do `armor_max_code` volta ao nível 1 (não fica no máximo): por isso os mantos fixos têm os níveis 2, 3 e 4.
Equipe com vários (Criar Equipe, menu IMPORTPARTY, ainda com a moldura antiga): cada Aceitar põe a pessoa na fila e a aparência chega à pessoa certa (modo `grupo`).
Provas: `prova_criacao_iwd2.sh JOGO PASTA grupo|cores|manto6|manto7|manto8|corpoN` (N = linha da raça); ficha gravada: `provar_aparencia.py JOGO PASTA --ler`.

## A janela do Rupert (24/12/2026, P128, P131, P132)
Componente 1 do `univo_aparencia` (`gerar_tintas.py montar|instalar|tirar|conferir JOGO`); lógica em `m_uvrupe.lua`; é a mesma janela CHARACTER_COLOR com `uvModo`.
- A fala nova entra em todo estado de diálogo que já oferecia a loja (achados por programa) e abre a loja `UVRUPERT`, que só serve para pôr a janela por cima, no PRIMEIRO DESENHO (no `onOpen` a loja ainda não tem nome).
- Pintar agora ou levar a tinta: 20 de ouro por parte, o preço dele. Clicar de novo na cor desmarca. Nada é cobrado na janela: cobrança, tinta e cor vão juntas para a fila e valem quando a tela do jogo volta.
- As 702 tintas continuam à venda com o mesmo código, mas sem habilidade de beber; "Usar a tinta" fica na descrição do frasco. Itens novos `UVT<parte><cor>` para as cores 117 a 255 e para a pele (que ele não vendia); ícones pintados pelo que muda entre os 117 frascos dele.
- A ficha no Lua (`characters[id].colors`) dá a POSIÇÃO numa lista do motor, não a cor: `ordens()` refaz a lista (qsort com a diferença truncada). -1 = cor fora da lista: a janela mostra a cor padrão. Só existe a ficha de quem está selecionado: clicar no retrato antes.
- Prova: `provar_rupert.py COPIA` (~70 s, três partidas juntas): ouro, mochila e cores no save. Medir qualquer coisa em jogo: `prova_rapida.py`.

## Tela do IWD2 x menu do jogo
| IWD2 (CHU/janela, fundo) | Menu do `ui.menu` | Estado |
|---|---|---|
| GUIW08/0 e 1, GUIW10 (GCOMM, GACTN) | LEFT_SIDEBAR, RIGHT_SIDEBAR, WORLD_ACTIONBAR, WORLD_MESSAGES, WORLD_LEVEL_UP_BUTTONS | feito na cópia |
| GUIINV/2 (GUIINV08), 5, 6, 3 | INVENTORY, ITEM_DESCRIPTION, ITEM_ABILITIES, CHARACTER_COLOR | feito na cópia, com foto; ITEM_ABILITIES nunca aberta (precisa de item com habilidade) |
| GUIREC/2 (GUIREC08), 4 a 57 | CHARACTER (as 4 abas do IWD2), CHARACTER_INFORMATION | feito na cópia, com foto |
| GUIREC/12, 17, 18, 11, 13, 20 | CHARACTER_CUSTOMIZE, _BIO, _BIOGRAPHY, _KIT, _SCRIPT, _EXPORT, _SOUND, _SELECT, _PORTRAIT | próxima |
| GUISPL/2 (GUISPL08), 3 | MAGE, PRIEST, SPELL_DESCRIPTION; MAGE_CHOOSE_CONTINGENCY e MAGE_CONTINGENCY | feitas na cópia, com foto (contingência criada com o Edwin); MAGE_CONTINGENCY (a lista das prontas) nunca aberta |
| GUIJRNL/2 (GUIJRNL) | JOURNAL, EDIT_JOURNAL, UV_GUIA (o nosso guia) | feitos na cópia, com foto (anotação gravada) |
| GUIMAP/2 (GUIMAPAB), 5 | AREA_MAP, AREA_MAP_TITLE (o painel), NOTE_ADD | feito na cópia, com foto |
| GUIWMAP/2 (GUIMAPWB) | WORLD_MAP (tela cheia) | feito na cópia, com foto; viagem sem prova |
| GUIW08/7, 19, 21 (GUWBTP38, GMWDMMB8) | WORLD_DIALOG, WORLD_DIALOG_CONFIRM | feito na cópia, com foto (Imoen, resposta clicada) |
| GUIW08/8 (GUCONTB8), 17 | WORLD_CONTAINER, WORLD_QUICKLOOT, WORLD_DEATH | feitos na cópia; a morte apareceu, com as mensagens por cima: tirei as mensagens, falta a foto do conserto |
| GUISTORE/2 a 8 (GUISTBSB, IDB, ROB, DRB, BBB) | STORE_* (sete) | feitos na cópia, com foto: comprar, vender, marcar tudo, identificar, curar, doar, alugar, beber e bolsa pelo inventário; furto só com o ladrão apanhado |
| GUIOPT/2, 6 a 13 (STONEOPT, GOP*), GUIKEYS | ESC_MENU, OPTIONS_* (oito), START_OPTIONS | feitos na cópia, com foto e clique (mudar, Pronto, reabrir, Cancelar, trocar tecla e reverter) |
| GUILOAD, GUISAVE (GUISRSVB) | LOAD, SAVE, SAVE_NEWSAVE | feito na cópia, com foto (partida gravada e carregada) |
| GUICG/* (GUICGB) | CHARGEN* (21), CHARACTER_PORTRAIT, CHARACTER_SELECT | feitos na cópia, com foto e clique; sem foto: sub-raça, memorizar de clérigo, inimigo do mateiro, importar, exportar, classe dupla, habilidades de alto nível e subir de nível em jogo. A janela de cores é a do item, não a GUICG/13 |
| START/0, GUISP/0 e 10 | START* | só na cor da pedra (caveira e dourado do original) |
| GUICHAP (GUICHPxB) | CHAPTER, EPILOGUE | CHAPTER feito na cópia, com foto; as 24 pinturas dos capítulos na moldura do IWD2 |
| GUIMP, GUICONN | MULTIPLAYER, CONNECTION* | só na cor da pedra, sem foto |

## O que muda por falta de equivalente
- O livro: na roda, clique abre mago e botão direito sacerdote; dentro dele, as abas trocam. A conta no círculo é prontas/memorizadas.
- Placa esquerda da faixa = itens no chão; placa direita = salvamento rápido (direito = salvar com nome); os olhos do mago = destacar objetos.
- Escudo: o IWD2 tem quatro pares de arma e escudo; aqui há um escudo só, no par 1.
- Inventário: o IWD2 tem 24 lugares na mochila e 6 no chão; o jogo tem 16 e 8. O chão ganhou a terceira coluna e a terceira fileira da mochila virou placa (aviso, PACA0, dano, ataques).
- Ficha: as quatro abas são gerais, combate, proficiências e descrição do kit; as listas são as da LeUI (`recordStats`, `recordInfos`), só repartidas.
- Cores: o motor só muda cor por barra; a janela do IWD2 com quadradinhos não dá.
- Loja: o prato de doação não existe no IWD2, ficou o do jogo na coluna dele; a figura do tipo de loja (`store.icon`) saiu, o IWD2 não tem lugar para ela; o `+` ao lado de Grupo marca tudo; bebida se escolhe e se confirma em Beber (no IWD2 o clique já compra).

## Aparência e cores (24/12/2026)
Mod à parte: `mods/univo_aparencia`, montado por `ferramentas/gerar_aparencias.py` com os arquivos do próprio jogo. Só acrescenta números de animação:
0x5600 a 0x5645 bonecos do BG1, 0x5650 a 0x567F mantos do BG1, 0x6220 a 0x627F mantos novos. A entrega é ação de jogo, não magia do livro.

## Animações da interface (P106)
Medidas pelo univo-core nas 78 peças de `GUIbam.bif` do IWD2 comprado e nos menus dele; vistas em jogo em 25/12/2026, na cópia (componente 1120).

| Peça do IWD2 | O que é | Na saga | Prova ou motivo |
|---|---|---|---|
| CURSORS | 24 cursores, solto e apertado | feita | seis tipos vistos em jogo (`p106-cursor`): luva, andar, porta, proibido, atacar; o contorno é o do arquivo comprado |
| TOOLTIP | a moldura da dica que abre ao parar o mouse | feita (`BOX8.PVRZ`) | `p106-dica`. Filete do IWD2 e miolo na pedra clara dele: o fundo preto não serve, porque a cor do texto (48,16,0) está fixa no executável |
| CGEAR | globo que gira, na faixa de baixo | feita (`UI2GLOBO`) | aparece em toda foto da interface; falta conferir se para na pausa |
| Botões, abas, barras, marcadores | trocam de quadro ao apertar | feitas | `UI2BTN`, `UI2RODA`, `UI2ABA`, `UI2MARCA` |
| CURSARW, IBDR, LOCATER, FLASH | setas do mapa, brilho, marcador | nada a fazer | a arte da saga já é a mesma |
| CDIAL | mostrador do relógio | nada a fazer | no IWD2 os 24 quadros são transparentes |
| SKULANIM | losango que acende | não | nenhum menu da saga usa, e o motor não cita o nome |
| MMTRCHA, MMTRCHB | duas tochas do menu inicial | não | o menu inicial é a caveira do original, por escolha registrada na P83 |

Inventário: o IWD2 não tem animação própria nele. A figura é parada, e os lugares só mudam de quadro ao apertar.

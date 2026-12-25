# Raças, sub-raças, magias e convivência (pedidos do Rafael de 22/12/2026, ~03h)

## O pedido
1. Recrutável pode ter interjeição, mas nunca brigar até a morte, ir embora para sempre nem deixar de ser recrutável (exemplos dele: Viconia e Dorn).
2. Toda raça com sub-raças, como em Icewind Dale II; cada personagem com raça, sub-raça, habilidades, resistências e variáveis certas na ficha, que o
   EEKeeper leia. "Não é só elfos."
3. A equipe dele pronta para escolher, no nível 1, como os personagens padrão do jogo.
4. Magias de todas as classes dos jogos que compõem o EET. Nas parecidas (curas, ferimentos, Aceleração), vale a forma do Icewind Dale e do BG2.

## Feito: `mods/univo_eet`, componentes 600 e 610 (APROVADOS numa cópia, não instalados)
- O mod Subrace traz as 10 do IWD2 (aasimar, tiefling, drow, elfo selvagem e da lua, anão dourado e cinzento, halfling coração-forte e fantasma, gnomo das
  profundezas). Meio-elfo e meio-orc não tinham nenhuma. O 600 acrescenta 11: elfo do sol, do bosque e avariel; anão do escudo; pés-leves; gnomo das rochas;
  meio-elfo da lua, do bosque e meio-drow; meio-orc da montanha e cinzento. As do escudo, pés-leves, rochas, lua e montanha são as PADRÃO, sem bônus extra.
- [Certo] Os números das 11 NÃO vêm do IWD2: ele não tem essas. São nossos, no espírito do AD&D 2 (+1 num atributo, -1 noutro).
- 185 fichas de recrutáveis ganham a variável `SUBRACE` e, fora os humanos, ícone e bônus. Os atributos NÃO mudam: o número publicado já inclui a raça.
  Viconia, Baeloth, Haer'Dalis e Caelar já recebiam o pacote pelos scripts do mod Subrace. Hexxat, M'Khiin e Wilson: a raça da ficha já diz tudo.
- Drow (protagonista, Viconia, Baeloth): Luzes Dançantes e Escuridão 1 vez por dia, além do Fogo das Fadas 3 vezes. No grimório, Baeloth ganha as duas primeiras
  como magia e Viconia ganha o Fogo das Fadas.
- 610: as três magias já existiam no jogo, com pergaminho de duas delas, mas `HIDESPL.2DA` as escondia das escolhas.
- A tela da ficha mostra a sub-raça também dos recrutáveis, não só do protagonista.

| Personagem | Sub-raça | Certeza |
|---|---|---|
| Aerie | avariel | [Certo] wiki de Forgotten Realms |
| Viconia, Baeloth / Haer'Dalis | drow / tiefling | [Certo] wiki |
| Xan | elfo da lua | [Provável] carrega uma lâmina da lua |
| Kivan | elfo do bosque | [Provável] é da floresta de Shilmista |
| Neera | meio-elfo do bosque | [Provável] cresceu na Floresta Alta |
| Dorn | meio-orc da montanha | [Provável] é da Espinha do Mundo |
| Coran, Khalid, Jaheira | da lua | [Palpite] a fonte só diz "elfo" ou "meio-elfo" |
| Kagain, Yeslick, Korgan; Alora, Montaron, Mazzy; Quayle, Tiax, Glint, Jan | escudo; pés-leves; rochas | [Palpite] a fonte não diz; é a padrão da raça |

## Feito: a equipe dele, `ferramentas/equipe_padrao.py JOGO [--aplicar | --desfazer]`
- Usa os 6 `.chr` mais novos (07/07/2025): Rafael (lâmina drow), Elowen (druida totêmica, elfa selvagem), Valkyrja (dançarina das sombras, gnoma das
  profundezas), Astrid (sacerdotisa, anã cinzenta), Kaira (feiticeira, halfling fantasma) e Boddil (berserker, meio-orc). `--de PASTA` usa outro conjunto.
- Refaz a sub-raça com os índices do jogo de destino, acerta as vozes (texto do BG1 = número + 200000 no EET), troca 2 itens de mods ausentes e leva os retratos.
- Aplicar só DEPOIS do componente 600, no jogo final. Provado: gravar, repetir e desfazer numa cópia. NÃO provado: ver a lista na tela de criação.

## Magias: medidas (IWD:EE x EET, lidas dos arquivos)
- Curas leve, média, séria e crítica: iguais nos dois (8, 14, 17 e 27). Muda só quem não pode ser curado. Curar em Massa: +20 no nível 20 do BG2, +30 no nível 30 do IWD.
- Aceleração: mesmo efeito; no IWD a duração cresce até o nível 30 (BG2: 20) e cansa mais (7 contra 4).
- Faltam no EET 96 entradas do IWD (algumas são versões internas). O IWDification traz quase todas: 30 (arcanas), 40 (divinas), 50 (canções de bardo), 70 e 71 (druida),
  90 (Metamorfose), 100 e 160 (paladino), 110 e 170 (patrulheiro), 120 (ladrão), 150 (bardo). Têm de entrar ANTES do SCS, para os inimigos usarem as magias.
- Não tem tradução pt-BR: os textos existem em pt-BR no `Icewind Dale Enhanced Edition/lang/pt_BR`; dá para montar o `.tra` por lá em vez de traduzir.

## Convivência
- CDTweaks 3121 (reputação nunca expulsa) já estava na lista. 3123 (NPCs Don't Fight) instalou limpo numa cópia: mexe em 47 scripts e em `rasaa25j.dlg`; fica para a cópia nova (na `~/Jogos/EET` ele falha: `RASAA25J` mais curto, "internal label 95").
- Não basta: há 508 ações de diálogo em que alguém sai da equipe: 184 vão embora, 183 viram inimigo, 73 vão a um lugar e voltam, 55 saem com diálogo de volta,
  8 somem, 5 são cenas. (Contagem por prefixo de arquivo: pega alguns que não são de recrutável.)
- Componente 620 FEITO (22/12): `docs/NINGUEM-VAI-EMBORA.md`. A contagem acima (508) era parcial; a certa é 913.
- Ficam como no original (enredo): Yoshimo, mortes de Khalid e Dynaheir, cenas `Cut61a`, e o que acontece antes de a pessoa entrar na equipe.

# Correções do Icewind Dale e recrutáveis de todos os jogos (pedidos P48 e P49, 23/12/2026)

Fonte: lista da LCC (Copper Coronet), lida por `ferramentas/lista_mods.py` (marca os jogos que cada mod aceita). Só triagem: nenhum
mod daqui foi baixado para instalar, e nenhum `.tp2` foi lido, salvo o Unfinished Business do IWD. "Sim" abaixo = candidato.

## Regra do Rafael (23/12)
Correção, ponta solta, item errado ou oculto DO ORIGINAL: sim. Mod que inventa item: não. Missão a mais: só se fecha ponta solta.
Recrutável: todos os possíveis, com as missões deles, em todos os jogos. História original intocável (P31).
Leitura adotada: o equipamento pessoal que o recrutável traz não conta como "mod que inventa item"; loja ou pacote de itens junto dele, sim (fica fora).

## Icewind Dale: o que existe
O IWD da saga é o `iwd1_eet`/`iwd2_eet`: áreas e criaturas com OUTROS nomes. Mod feito para o IWD:EE não entra sozinho.
| Mod | Para | Situação |
|---|---|---|
| Icewind Dale Fixpack, Item Upgrade | IWD antigo | já dentro do IWD:EE [Certo: CamDawg, fórum G3, 2017]; falta conferir se o `iwd1_eet` saiu do IWD:EE |
| Unfinished Business do IWD v13 (tem pt-BR) | IWD, IWD:EE | quase tudo já está no IWD:EE; faltam Marketh's Ring, Shadows in Vale of Shadows e Wardstone. O `.tp2` só aceita EET com a marca "IWD-in-EET", que é de OUTRO projeto: precisa de adaptação nossa |
| "Minor Item Restorations" e "Restored Random Drops" (mesmo mod) | IWD antigo | são itens ocultos do original: conferir quais já aparecem no nosso jogo |
| Polymorph fixes for IWD:EE (D2-mods) | IWD:EE | não precisa: a parte de correção se desliga sozinha quando há EE Fixpack [Certo: README do mod], e ele está instalado; o resto é ajuste de gosto |
| Hotfix do lobo espiritual (Tresset) | IWD:EE 2.6 | não se aplica: repõe arquivos que o IWD:EE 2.6 estragou; aqui o motor e os arquivos do druida totêmico são os do BG2:EE [Provável] |
| Snow Maiden's Reaver Damage Mod | IWD:EE | não: aproxima o dano da versão de mesa, não corrige defeito. A espada daqui (`idreaver`) tem ficha e efeito iguais |
| iwd_eet-party-banter | EET com `iwd1_eet` | SIM, INSTALADO em 24/12 (zip `-nosso`: o publicado não instala nada): falas dos recrutáveis do BG dentro do IWD (serve também ao P11) |
| Orrick's Tower | IWD:EE | não: muda a loja e não desinstala |
| Snowytoes, Below & Below Inn, Lady Dreamless, Skineater, Blinking Dead, Rediscovery of Kuldahar, Bloom and Rot, Grove of Chaos | IWD:EE | não: missões e lugares inventados |
IWD2: nenhum mod de correção para EET na lista. O que houver de errado se acha por auditoria nossa.

## Recrutáveis do Icewind Dale
Cerca de 20 na lista (IWD NPC Project: Holvir, Korin, Nella, Severn, Teri; Bethany, Cassia, Dendjelion, Dusky, Guldruk, Hommet, Ina, Karihi, L'anna,
Minerva, Oak-Maw, Orra, Tipps, Turald, Urchin, Vito, T'viy, Athanasios, Nirik), TODOS só para o IWD:EE; nenhum declara EET.
Caminho: converter primeiro o IWD NPC Project (5 personagens, com voz e conversas) e só seguir se ele funcionar. IWD2: nenhum na lista.

## Recrutáveis do BG1, SoD e BG2 (declaram EET)
Mais de 150 entradas. A equipe tem 6 lugares, e cada um soma conversas, áreas e risco: entram em levas, cada leva testada antes da próxima.
1. **Gente do próprio jogo que some no caminho**: Ajantis, Alora, Branwen, Coran, Faldorn, Kivan e Deheriana, Quayle, Safana, Shar-Teel (SoD e BG2),
   Skie, Tiax, Xan, Yeslick, Xzar e Montaron, Brage, Corwin. Mais o BG1 NPC Project, se aceitar a nossa ordem.
2. **Personagens novos com missão própria, no tom do jogo**: Gavin (BG1 e BG2), Isra (BG1 e BG2), Sirene (BG1 e BG2), Drake, Aura, Valerie, Breagar,
   Finch, Mur'Neth, Angelo, Auren, Calin, Haldamir, Evandra, Ninde, Iylos, Fade, Foundling, Verr'Sza, Petsy, Gahesh, os da Skitia, e o resto da lista.
3. **Fora**: de outro universo ou piada (Zelink, Tyris Flare, Sub-zero, Aribeth, Xardas, Biff, Banana); marcados "obsoleto" ou "com problema" na LCC;
   sem tradução nem para o inglês; versão explícita (LCA Explicit).
4. **Pergunta ao Rafael**: Khalid BG2 e Dynaheir BG2 trazem de volta quem a história original mata.

## O preço
- Português: quase nenhum tem pt-BR; entram em inglês e aumentam o P19. Texto de mod é público e pode ser traduzido por IA.
- Espaço: 13 GB livres em 23/12 às 10h50.
- Ordem: conteúdo entra ANTES de PPE, CDTweaks e SCS. A foto `EET-iwd/_fotos/eet-ANTES-ppe-*` (quando existir) é o ponto de volta.
- Os retratos (P40, P41), equipamento (P26), sub-raças (P36) e "ninguém vai embora" (P35) têm de rodar de novo depois de cada leva.

## Medido em 23/12/2026 (~11h05), vale acima da triagem
Ferramentas (só leem): `ferramentas/itens_orfaos.py JOGO [--antes FOTO]` (item que ninguém consegue) e `ferramentas/comparar_iwd.py IWDEE EET [--equipamento]`
(o que o original entrega e a conversão perdeu). Original: `Icewind Dale Enhanced Edition/`. EET medido: foto `EET-iwd/_fotos/eet-ANTES-iwdification-20261223-100140`.
- O `iwd1_eet` JÁ TRAZ e instala: Icewind Dale Fixpack, Item Upgrade, Auril's Bane e 7 dos 9 componentes do Unfinished Business (Durdel, golens, Guello, anel de
  Marketh, Presio, escudo do Orrick, fiéis do High Baptist). Os sorteios restaurados (#2000) já estão na tabela. Do #1500 falta parte (abaixo). Não instalar o UB de novo.
- O `iwd_eet_end` mexe nos roteiros e diálogos dos recrutáveis que achar: mod de recrutável (P49) tem de entrar ANTES dele.

### Perdas da conversão do IWD1 (CONSERTADAS numa cópia em 23/12 ~11h20 pelo mod `itens_iwd`, de `ferramentas/itens_iwd.py`)
Sem par no conserto: `hlydeck` (rever depois do IWDification). Correções à tabela, medidas depois: as linhas são DE6TRES (`zzz6bc`), LD1TRES (`uhalb5a`),
RNGP1/2 (`hqbolt`), RNGP4 (`udart5a`), AROW_P1/2 (`hqarow`); as bestas `hqhxbow`/`hqlxbow` não eram da TFGTRES, e sim de 8 criaturas e do baú de ar9109.
O `plat02` do IWD é `zplat02z` no EET (lá, `plat02` é a Armadura de Fallorain). Falso alarme: `kalabac` (no EET os itens dele ficam na área id6003).
| O quê | Onde no original | No EET |
|---|---|---|
| sorteio EC1TRES (`ubswd1a` Presa e outros) | ar3503, baú (2151,434) | id3503 tem `rndgem01` no lugar |
| sorteio TG4TRES (`ushld2b` e outros) | ar3602, baú (1472,1684) | id3602 tem `tskelp2` |
| sorteio TG5TRES (`u1ham2a`, `umstr2a`, `umstr2b`) | ar4001, baú (553,873) | nada |
| RNDTRE89 (`uspot2a`, poções) | ar9717, baú (1751,522) | nada |
| sorteio DE5TRES (`uhalb3a/b`, `u2hax2a/3a`) | criatura `cdyucham` em ar4005 (3341,2524) | id4005 usa `yuchamp` ali |
| sorteio UD6TRES (`ulbow4a/b`) | criatura `kelly` | arco composto comum |
| sorteio EXTRES3 (`quost`, `stafbes`) | criatura `alpheus` | nada |
| `bdsumst` | criatura `highsumm` | nada |
| `zzz6bc`, `uhalb5a`, `udart5a`, `hqarow`, `hqbolt`, `hqhxbow`, `hqlxbow` | linhas DE6TRES, LD1TRES, RNGP4, AROW_P1/2, RNGP1/2, TFGTRES | fora das linhas |
Antes do conserto, só `quost`, `stafbes`, `zzz6bc` e `bdsumst` têm arquivo no EET; os outros vêm do jogo comprado. `hlydeck` depende de magias (sppr316, 421, 518) que só o IWDification traz.
Faltam também os sons `#eff_m08` e `#eff_m16` e os desenhos `ihlydeck` e `ibolt08`.
- Quinn do BG1 (`quinn.cre`, bg0157): 59 PV em vez de 7, e também CA, THAC0, resistências e XP trocados; o Fixpack o confundiu com o do IWD (`idquinn`). O `itens_iwd` repõe os 11 campos.
- `godbow` do BG também foi sobrescrito, mas só o `bddebug` o cita: sem efeito.
- `voice.cre` do BG foi sobrescrita, mas nenhuma área, roteiro ou diálogo do BG a usa: sem efeito.
- Pergaminhos ausentes: medir de novo DEPOIS do IWDification, antes de concluir.

### Pontas soltas do próprio IWD2
- Carta de Garradun (`z1gengle`): é relatório de espião. A versão aberta (`z1gengol`) existe e o Ingrat a aceita, mas nada abre a lacrada. Se abrir trocar o item,
  os ramos do Denham e do Ragni (pedem a lacrada) somem: manter a lacrada junto.
- Itens prontos que ninguém entrega: `z0flal96`, `z0leat99`, `z0ring77`, `z0ring86`, `z0shld89`, `z0shld90`, `z0shld95`, `z0bowp02`, `z0wand40` (o roteiro de Limha sabe usar, ela não o tem).


## Fechado em 24/12/2026
- P48: na versão final estão `iwd1_eet` (com Fixpack, Item Upgrade, Auril's Bane e 7 dos 9 componentes do Unfinished Business), `iwd2_eet`, `itens_iwd` (o que a conversão perdeu), `iwd_eet-party-banter` e os nossos
  800 (itens e carta do IWD2), 860 (defeitos) e 890 (aviso do fim). Todo mod achado tem sim ou não com motivo nas tabelas acima.
- P49, choque de pedidos: os mods que trazem Ajantis, Xan, Branwen, Coran, Kivan, Tiax ou Yeslick ao BG2 criam OUTRA cópia da pessoa, com ficha própria. O P56 e o P57 pedem o MESMO personagem, com XP e itens, e isso já está provado.
  Os de gente nova (Gavin, Isra, Sirene...) entram antes do `iwd_eet_end` e do EET_end: exigem remontar da foto `eet-ANTES-ppe` e refazer SCS, os nossos e a bateria. Decisão do Rafael.
- P49, lista completa com sim ou não e motivo de cada mod: `docs/RECRUTAVEIS-TODOS.md` (gerada por `ferramentas/recrutaveis.py`); vale acima das levas deste arquivo.

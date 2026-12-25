# Plano da saga única do Rafael (EET + IWD1 + IWD2), Bazzite (19/12/2026, Claude)

Pedido do Rafael (19/12): um jogo só, com BG1, SoD, BG2 (SoA+ToB), Black Pits 1 e 2, IWD1 (com HoW e TotLM) e IWD2. A mesma equipe
e os mesmos itens do começo ao fim, na ordem certa. Base = o BG:EE modificado dele, que NÃO pode ser alterado. HLA do BG2
valendo em tudo. Voz do IWD2 em todos. Correções e equilíbrio de classes, sem mudar magias, monstros nem itens originais.
Graus: [Certo] conferido nesta sessão; [Provável] fonte de fórum, README ou dedução forte; [Palpite] sem fonte.

## Premissas corrigidas (antes de tudo)
1. **O EE-Mod-Setup e o EEKeeper não fazem a união.** O EE-Mod-Setup (pasta `EE-Mod-Setup-master`) é um instalador de
   WINDOWS (`.vbs`/AutoIt), com banco de ordem de mods de **fev/2019** (`App/Config/EET/Game.ini`) [Certo: data do arquivo].
   Não conhece o IWD no EET (de 2023+) nem o WeiDU 251. O EEKeeper (4,8 MB) é editor de save e personagem [Certo: conteúdo
   da pasta]. O que eles têm de valioso, e que será usado: (a) a SELEÇÃO que o Rafael marcou no `App/Config/User.ini`
   (seção `[Save]`, 22 mods e componentes, de 07/04/2025) e o que ele descartou (`[DeSave]`, 58 mods); (b) o cache
   `Big World Downloads` (34 zips de 03/2025), que serve de reserva, mas o certo é baixar a versão nova de cada autor.
2. **O EET não roda sobre a pasta modificada.** Ele exige o BG:EE+SoD limpo, ou só com os mods da seção 1 da lista
   [Certo: readme]. Por isso "a base" é a LISTA de mods da pasta dele (o `WeiDU.log`, 14 mods e 138 componentes), reinstalada
   na versão compatível com o EET. A pasta dele fica intocada, como referência.
3. **Unir os jogos já existe e é público.** São os mods do Tipun (The-Gate-Project, GitHub, atualizados em 01/12/2026): o
   **IWD1_EET** (com Heart of Winter e Trials of the Luremaster) põe o IWD1 ENTRE o BG1 e o SoD, e o **IWD2_EET** põe o IWD2 no
   fim do SoA. É a MESMA equipe, por viagem no mapa-múndi [Certo: README do IWD_EET_Integration: "tipun's mods tune the IWD1
   content to be played in between BG1 and SoD, and tune the IWD2 content to be played in the late part of SoA"].
   Não precisa inventar sistema de viagem.
4. **Cronologia real x jogável.** Na história oficial, o IWD1 se passa ~1281 DR, o IWD2 ~1312 DR e o BG1 em 1368 DR: o IWD
   vem ~90 anos ANTES [Provável: de memória; conferir na Forgotten Realms Wiki]. Nenhum mod faz a mesma equipe jogar o IWD
   antes do BG1 com nível certo. O Tipun ajusta os monstros para quem chega do BG1 (nível ~8). A ideia do Rafael (um
   feitiço do tempo que deu errado) é o MOLDE NARRATIVO certo para o que o Tipun já faz: a equipe é lançada ao passado e volta.
   Dá para fazer um mod pequeno nosso (só diálogo e diário, sem mexer em item, magia ou monstro) que explique a viagem
   na entrada e na saída do IWD [Palpite: viável em WeiDU; escrever depois].
5. **Black Pits 1 e 2 não levam a equipe.** O EET traz os dois como campanhas separadas no menu [Provável: o EET v15 corrige
   a "Black Pits completion scene"]. São arenas com equipe própria. Na saga, ficam como modo à parte.
6. **"Sem mudar magia, monstro e item" já não vale para a base dele.** O BG:EE dele tem o SCS (muda a IA e algumas magias), o
   IWDification (acrescenta magias e itens do IWD), o MSFM (acrescenta itens) e Thrown Hammers. O User.ini ainda tinha o
   Spell Revisions MARCADO (muda magias), embora não instalado. A regra prática fica assim: o que está no WeiDU.log é o gosto
   dele e entra; o resto só se for correção (fixpack) ou equilíbrio de classe, e cada um vira pergunta na lista do fim.
7. **HLA em tudo.** No EET o motor e as tabelas do BG2 valem para a saga inteira. O IWD dentro do EET é mapa do BG2:EE, então
   as HLA chegam ao IWD sozinhas quando a equipe passa do limite de XP [Provável]. Não precisa de mod.
8. **Voz do IWD2 em todos.** O IWD2 não tem versão EE e a voz dele não vem nos EE [Provável]. O IWD2_EET traz 3.830 `.wav` do
   IWD2 [Certo: árvore do repositório], mas ainda falta conferir se os conjuntos de voz de personagem estão lá [Palpite].
   Outras opções são o "Graion's Soundsets" para EE 2.6 e o "Icewind Dale Voice Pack" [Provável: fórum Beamdog]. Fica para a
   2ª etapa, depois do jogo rodar.
9. **Ainda não temos o IWD2 em si.** O `.exe` da pasta é só o instalador do GOG Galaxy (514 KB) [Certo]. O IWD2_EET traz os
   arquivos dentro do próprio mod, e o `.tp2` não pede caminho do jogo [Certo: leitura do `iwd2_eet.tp2`].

## Atenção legal (decisão do Rafael)
O IWD1_EET e o IWD2_EET (1,4 GB cada) REDISTRIBUEM arte e som dos jogos originais (2.781 `.ogg` e 1.564 `.bam` no IWD1;
3.830 `.wav` no IWD2) [Certo: árvore dos repositórios]. São públicos no GitHub e a comunidade usa, mas o conteúdo é da Beamdog e
da Black Isle. A regra do projeto aceita "mods públicos" e jogos que o Rafael COMPROU. O IWD:EE ele tem (Steam, appid 321800).
O IWD2 precisa estar na conta GOG dele. Só baixo com o "sim" dele, depois de ele confirmar que tem o IWD2.

## Ordem de instalação proposta (tudo em CÓPIAS, no NVMe, WeiDU 251 de Linux)
SITUAÇÃO em 19/12, 20h (7ª sessão): os passos 1, 3 e 4 FORAM FEITOS pelo Hermes em `~/Jogos/EET/` (`bgee/` e `eet/`), e o passo 2 só
pela metade: o EE Fixpack entrou e o BG1UB NÃO. O jogo abre (2.7.3.0) e a música do BG1/SoD foi consertada (ver o ESTADO).
Fontes: readme do EET v15; README do IWD1_EET e do IWD2_EET (ordem do Tipun); lista de compatibilidade.
1. Cópia do BG:EE LIMPO da Steam → `~/Jogos/EET/bgee` e **DLC Merger v2.1** (junta o SoD da Steam).
2. Na cópia do BG:EE: **EE Fixpack** e **BG1 Unfinished Business** (seção 1, antes do EET).
3. Cópia do BG2:EE → `~/Jogos/EET/eet`: **EE Fixpack**.
4. **EET v15** na cópia do BG2:EE, apontando para a cópia do BG:EE.
5. Mods "OTHER MODS" do Tipun que vêm ANTES do IWD (os de conteúdo do BG).
6. **IWD1_EET** e **IWD2_EET** (se o Rafael autorizar).
7. O resto da base dele, na ordem do WeiDU.log: Endless BG1, Tweaks Anthology, IWDification, Rupert, SCS (por último entre os
   de conteúdo, porque lê o que os outros mudaram) [Provável: regra geral do SCS], MSFM (confirmado na lista, v1.55+), PPE, Hidden Gameplay
   Options, Thrown Hammers, Subrace, Lighting Pack e BGEE Classic Movies (perto do fim: sons, filmes e luz).
8. **IWD_EET_End** e o **IWD_EET_Integration** (fork do 11jo: 100 sim; 110, 115, 130 e 135 FORA, são para jogar o IWD
   SOZINHO; 150, 155 e 160 são escolha dele, ver o achado da 5ª sessão abaixo).
9. **EET_End** (obrigatório, último).
Cada passo tem conferência: `WeiDU.log` da cópia, `conferir_bif.py`, abrir o jogo, ver a 1ª área. O desfazer de cada passo é apagar
a cópia daquele ponto (snapshot com `cp --reflink` no btrfs, que custa quase zero de espaço) [Provável: o btrfs do Bazzite aceita reflink].

## Espaço (o que trava hoje)
NVMe: 21 GB livres, 96% usado [Certo]. A conta: BG:EE limpo ~5 GB, BG2:EE 3,6 GB, EET ≥ 2,65 GB, IWD1+IWD2 ~3 a 6 GB, mais 4,8 GB
livres durante a instalação, mais downloads (~3,5 GB, que podem ficar no SSD) [Provável]. Dá de 15 a 20 GB e deixaria o disco do
sistema perto de 100%. Saída mais limpa: apagar o BG:EE duplicado de 11 GB em `~/Jogos/Windows`. Ele é IGUAL ao do SSD (48.967
arquivos com o mesmo SHA-256) [Certo]. Decisão do Rafael.

## O que eu consigo fazer sem decisão dele (próximas sessões)
- `ferramentas/preparar_eet.sh`: simulação por padrão; `--aplicar` baixa o WeiDU 251, o DLC Merger v2.1 e o EET v15 para o cache no
  SSD (`downloads/`, fora de git), confere o SHA-256 e anota a versão. `--desfazer` apaga o cache. Não instala nada.
- FEITO 19/12: lista inteira lida; MSFM e CDTWEAKS confirmados, Subrace fora da lista (testar na cópia). Ver PESQUISA 3b.
- Rascunho do mod narrativo "feitiço do tempo" (só texto, para ele aprovar).

## Perguntas para o Rafael (deixadas para o fim, como ele pediu)
1. Pode apagar o BG:EE duplicado de `~/Jogos/Windows` (11 GB, cópia igual no SSD)? Sem isso não há espaço seguro no NVMe.
2. O IWD2 está na sua conta GOG? E autoriza baixar o IWD1_EET e o IWD2_EET, que trazem os arquivos dos jogos dentro?
3. IWD na saga (corrigido na 6ª sessão: a mesma equipe viaja pelo mago Maladernoth, em Ulgoth's Beard e em Athkatla, e DEIXA o
   equipamento no baú da partida; o "feitiço do tempo" teria de SUBSTITUIR a fala dele ou ser cortado):
   (a) jogo contínuo do Tipun, com o nosso texto do "feitiço do tempo" por cima; (b) só campanhas separadas no menu, do nível 1;
   ou (c) os dois: viagem no jogo E as campanhas no menu (componente 100), sem os ajustes de XP de "Full Campaign". Sugestão do Claude: (c).
4. Mods marcados no seu User.ini e NÃO instalados no BG:EE (ex.: Spell Revisions, que muda magias; EET_Tweaks; LeUI-SoD; S9
   Soundsets; ViconiaRevamped; bgqe): entram ou não?
5. Equilíbrio de classes: cada componente proposto (ex.: os de classe do Tweaks Anthology) vai numa lista curta para você marcar.
6. Idioma do jogo: português existe no BG:EE (o Endless BG1 dele está em pt-BR, `#7`), mas o EET e o IWD_EET não têm
   pt-BR [Certo: lista de idiomas do readme e dos `.tp2`]. Inglês para tudo, ou pt-BR onde houver (vai misturar)?

## Pedido 2 do Rafael (19/12/2026): "aparência de IWD2, somando tudo de todos os jogos"
Interface, sons, classes, subclasses e sub-raças como no IWD2; vozes de personagem de todos os jogos SOMADAS; HLA em tudo
(BG1, IWD1, IWD2); gráficos bonitos; as vozes de feitiço exatamente como no BG:EE modificado dele ("as primeiras, as ocultas").

| Desejo | Dá? | Como, e o limite |
|---|---|---|
| Vozes de personagem de BG1, BG2, IWD1 e IWD2 somadas | SIM | Conjuntos de voz são arquivos `.wav` com tabela (`CHARSND`); dá para somar. O IWD2_EET NÃO acrescenta voz de jogador (só sons de criaturas e NPCs, em BIFFs `IWCREWV1-3`) [Certo: `docs/DUET-IWD2EET-KITS.md` (c)]; há pacotes de IWD/IWD2 para EE (Graion's Soundsets, IWD Voice Pack) [Provável: fórum Beamdog]. Conferir se funcionam no EET v15 |
| HLA no BG1, no IWD1 e no IWD2 | SIM, com preço | O EET já usa o motor do BG2 em tudo, e o BG:EE dele já tem "Remove experience cap" (cdtweaks #2090) [Certo: WeiDU.log]. Mas HLA só vem com XP de nível alto (~3 milhões). Para aparecer no BG1 seria preciso baixar esse limite, e isso desequilibra o jogo (decisão dele) |
| Sub-raças | SIM | Ele já usa o Subrace mod 0.3.1, que se declara para "BG1, BG:SoD, BG2, EET" [Certo: WeiDU.log] |
| Kits (subclasses) do IWD | SIM, 10 kits | O IWD2_EET (1 componente só, o 0) traz 10 kits: clérigo de Ilmater, Selûne, Oghma, Bane e Mask; paladino de Ilmater, Helm e Mystra; monge da Velha Ordem e dos Quebrados (paladino e monge só humanos). Nenhuma sub-raça [Certo: `docs/DUET-IWD2EET-KITS.md`, linhas 28 a 30 e 923 do `.tp2` conferidas pelo Claude no commit e3edc8be2b, 01/12/2026] |
| Classes e regras do IWD2 (3ª edição: talentos, perícias, multiclasse livre) | NÃO de verdade | O motor dos EE é AD&D 2ª edição; o IWD2 tem outras regras e outro motor. Dá para APROXIMAR: o BG:EE dele já tem multiclasse livre (cdtweaks #2357), dupla classe ampliada e alinhamento 3E de druida [Certo: WeiDU.log] |
| Interface com cara de IWD2 | NÃO pronta (pesquisado 19/12) | Não existe interface IWD2 pronta para EET [Certo: `docs/DUET-UI-IWD2.md`, conferido no GitHub]. O único "tema IWD2" (trinit, 2020) é só BG2:EE, abandonado e traz arte do IWD2 dentro (não baixar). Hoje dá: IWDEE-UI-BGEE v1.9 (cara de IWD1, declara EET, tem `patch27`) ou Infinity UI++ v1.41 com skin IWD:EE. Cara de IWD2 de verdade = skin próprio sobre um desses, com arte tirada do IWD2 dele, só local: 40 a 80 h [Palpite do Duet] |
| "Gráficos excelentes" | LIMITADO | O jogo é 2D pré-renderizado. O máximo realista: o Lighting Pack (ele já usa, v3.0), zoom e resolução alta do EE e retratos (PPE) [Certo: WeiDU.log]. Não existe remasterização 3D |
| Vozes de feitiço "as primeiras, as ocultas" | SIM, origem achada (19/12) | São 105 arquivos soltos no `override` (CAS_* e CHA_*, todos os sons de conjuração), com data 17/09/2004 e formato WAVC V1.0, o ACM comprimido dos jogos CLÁSSICOS [Certo: cabeçalho lido]. Diferem por SHA-256 do mesmo som no BG:EE limpo da Steam, no BG2:EE e no IWD:EE [Certo: `ferramentas/origem_override.py`]. Nenhum backup do WeiDU os lista: foram copiados à mão, nenhum mod os recria. De qual clássico vieram (BG1, BG2 ou IWD) não dá para saber sem os arquivos clássicos [Palpite: BG1 original]. No EET: copiar os 105 para o `override` DEPOIS do EET_end e de qualquer mod de som; régua em `memoria/VOZES-FEITICO-2004.sha256` |

Regra de soma (dele): nada se troca, tudo se SOMA. Na prática: mod que SUBSTITUI arquivo (ex.: duas vozes para o mesmo
evento) faz a última instalada vencer. Nesses casos ele escolhe qual vence, e a escolha fica anotada aqui.

Achado CORRIGIDO 2 (19/12, 6ª sessão; VALE ESTE, o trecho "ida e volta" da 5ª sessão abaixo está errado) [Certo: código do
`The-Gate-Project/IWD_EET_End` (commit ae5728f, 15/08/2025) e do `11jo/Icewind_EET`, lidos pelo `gh` e clone parcial]:
- O instalador (`setup-iwd_eet_end.tp2`) NÃO inclui o `_icewind_eet_.tp2`. Por isso a cena da "Sherry" (`FCSHCUT1`), a troca da
  transição BG1→SoD em `BG0125` e a volta por `FC0125` NÃO são instaladas (são uma versão antiga, com texto só em russo).
- O `setup` fixa `ins_type = 1`, e com isso compila os scripts da pasta `baf/test_mode/`: apesar do nome, é a viagem DE VERDADE.
- Ida: um mago velho, **Maladernoth** (cópia do Elminster `AMELM01`, `FCIWDELM`), aparece na área `BG1001` quando `Chapter` > 6
  (fim do BG1) e na `AR0406` (Athkatla) quando `Chapter` > 17 (SoA). Ele pede ajuda contra o mal no Vale do Vento Gélido e
  teleporta a equipe (`IDSHCUT1` para `ID0000`; `IWSHCUT1` para `IW0000`). Ele mesmo diz ("We met once in Ulgoth Beard") que a
  `BG1001` fica em Ulgoth's Beard [Provável].
- O EQUIPAMENTO NÃO VAI JUNTO: o diálogo manda deixar tudo "atrás da lareira", e a cena tira TODOS os itens dos 6 (`TakeCreatureItems`
  para o baú `IWD_Container`) e zera o ouro (`IWD_PARTY_GOLD`) [Certo: `IDSHCUT1.baf` linha 46, texto `@1045` do `mod.tra` em inglês].
- Volta: ao mesmo lugar da partida (`IDTOEET1` leva a `BG1001`; `IWTOEET1` leva a `AR0406`), onde o baú espera.
- A MESMA equipe viaja (personagens, níveis e XP): isso continua valendo. O que muda: a ida é por diálogo opcional em Ulgoth's
  Beard/Athkatla, não pela passagem ao SoD, e a equipe chega ao Norte sem os itens do BG.
- Consequência para o "feitiço do tempo" (`docs/RASCUNHO-FEITICO-TEMPO.md`): o mod JÁ TEM a sua história (Maladernoth). Nosso
  texto conflita em três pontos (mago, lugar e itens). Pergunta 3 reescrita abaixo.

Achado CORRIGIDO (19/12, 5ª sessão; o da 4ª estava errado) — ATENÇÃO: o trecho de ida e volta (BG0125/FC0125) foi substituído pelo Achado CORRIGIDO 2 acima: a MESMA equipe viaja, nos dois IWD [Certo: código lido pelo `gh api`].
- IWD1_EET (`start_game/baf/ID0000.baf`): a equipe chega à área-ponte `ID0000`, o equipamento de cada um e o ouro ficam guardados
  (scripts `IDP1EQP`..`IDP6EQP`, `IDTKGLD`), e ela segue para Easthaven (`IDTO1006`). Há dois ramos, com e sem o fim do BG1
  (`IWDEET_BG1_COMPLETE`). Terminados IWD1 e HoW (`IWDEET_IWD1_COMPLETE` e `IWDEET_HOW_COMPLETE`), tudo é devolvido (`IDPLRES1..`) e o
  `IDTOEET` cura, ressuscita e devolve a equipe ao EET (área mestra `BG2700`).
- IWD2_EET (`IW0000.baf`): o MESMO mecanismo (cópia de `ID0000`/`IDTOEET` trocando o nome), com ramo pelo fim do SoA (`IWDEET_SOA_COMPLETE`).
- O XP 2.500.000 (e 64.000 no IWD1) da `IWSTARTA.2DA`/`IDSTARTA.2DA` é só a tabela de COMEÇO para quem joga a campanha avulsa
  (componente 100 do IWD_EET_Integration põe IWD1 e IWD2 no menu de campanhas do EET). Não vale para a equipe que viaja.
- Volta [Certo: `_icewind_eet_.tp2` e `IDTOEET1.baf` do IWD_EET_End, lidos em clone parcial só de texto]; ida pela `BG0125`, a área
  da transição BG1→SoD, que o mesmo `.tp2` altera logo depois [Provável: o trecho da ida não foi lido]. Na volta, o `IDTOEET1` põe a equipe em `FC0125` (cópia da `BG0125` feita pelo mod), com o baú de importação e uma
  saída "ToSoD" (região `FCSODTRN`) que salva o jogo e abre a cena de entrada do SoD. O comentário do autor (em russo) descreve o
  desenho: companheiros expulsos ou mortos vão para `ID0000` e voltam ao grupo lá. O mesmo `.tp2` registra 3 campanhas no
  `CAMPAIGN.2DA` (IWD1, IWD2 e uma terceira, `FCFTCHLD`, ainda não lida). O `IWD_EET_End` também recolhe itens listados em
  `iwdcrti1/2.2da` na volta (`TakeItemListParty`) e integra NPCs do IWD.
- IWD_EET_Integration na saga: 100 (campanhas no menu) pode entrar, só acrescenta opção; 110, 115, 130 e 135 (XP e monstros de
  "Full Campaign") FICAM FORA, inflam a XP da equipe que viaja [Certo: README do 11jo]; 150 (HoW em Athkatla), 155 (tira 3 armas +4/+5
  do HoW) e 160 (áreas do IWD1 como surpresa no SoA) são escolha dele.
Consequência: a resposta (a) da pergunta 3 não precisa de ponte nossa; o "feitiço do tempo" (`docs/RASCUNHO-FEITICO-TEMPO.md`) volta a
valer como camada de HISTÓRIA sobre a viagem que o Tipun já faz (diálogo e diário em `ID0000`/`IW0000` e na volta).

Perguntas novas (para o fim):
7. HLA no BG1: baixar o limite de XP das HLA (desequilibra) ou deixar como no BG2 (HLA chega quando a XP chegar)?
8. Interface: não há IWD2 pronta (pesquisa feita). Escolher entre IWDEE-UI-BGEE (cara de IWD1), Infinity UI++ com skin IWD:EE, ou a padrão do SoD; skin IWD2 próprio fica para o fim, se quiser.
9. A Jaheira editada (7 `.CRE` de 23/07/2025 no `override`) vai junto para o EET? Num jogo novo a Jaheira é outra (o EET cria as dele).
10. IWD_EET_Integration: Hjollder e o HoW também em Athkatla (150)? Tirar as 3 armas +4/+5 fáceis do HoW (155)? Áreas do IWD1 como
   missão escondida no SoA (160, só aparece se a equipe NÃO foi ao IWD1)? Sugestão do Claude: 155 sim, 150 e 160 não (a viagem já cobre).

11. (7ª sessão) O EET foi instalado SEM o BG1 Unfinished Business, que está no seu BG:EE e só entra ANTES do EET, no BG:EE. Opções:
   (a) refazer agora: foto do `bgee`, BG1UB nele, BG2:EE copiado de novo do SSD e EET de novo (~1 h de máquina, 3,6 GB a mais
   no NVMe durante a troca); (b) seguir sem o BG1UB. Sugestão do Claude: (a), agora, antes de pôr outros mods por cima,
   porque depois o custo é reinstalar tudo.

## Pedido 3 do Rafael (19/12/2026 ~20h): "retrô mas moderno"
Vídeos e logos clássicos como na versão modificada dele; HUD o mais antigo possível (o do BG1 de 1998: pedra verde, itens e fonte
clássicos); somar o melhor de cada versão; vozes com a versão modificada como BASE ("não pode faltar nada de lá").
Pesquisa da 7ª sessão (Claude, exa + páginas dos autores; nada baixado):

| Desejo | Dá? | Como, e o limite |
|---|---|---|
| Vídeos e logos clássicos | SIM | Ele já usa o BGEE Classic Movies v2.3.1 (#0 todos os filmes, #3 telas de capítulo/sonho do BG1, #6 logos clássicos) [Certo: WeiDU.log]. No EET, a versão nova 2.4.x tem "Fix double movies in EET" e suporta o tema SoD do EET [Certo: readme do Sam., histórico de versões]. Instalar os mesmos 3 componentes + o conserto do EET |
| HUD do BG1 original (pedra verde) | SIM, com risco no EET | **Classic BG UI v1.61** (dive-bomber/K4f4r, 28/01/2023): a interface de pedra verde do BG1 refeita para o EE, com ícones de contêiner, marcadores de mapa e telas do original [Certo: GitHub e fórum]. Não é WeiDU: arquivos no `override`, logo depois do DLC Merger. Feito para o BG:EE; no BG2:EE um usuário relatou o menu inicial sem a opção do ToB, e no EET "talvez não funcione" (o autor não testou); outro usuário tirou do override sem estragar save [Certo: fórum Beamdog]. Com SCS: mudar `iHaveSCS = true` no `UI.menu`. Teste numa FOTO do `eet`: se o menu de campanhas do EET (BG1/SoD/BG2/ToB/Black Pits) quebrar, cai para o plano B |
| Plano B do HUD | SIM | **LeUI-BG1EE** (lefreut): pele do BG1EE, telas "mais perto do visual da 1.3", declara EET [Certo: fórum]; é WeiDU e está na lista do EET [Provável: conferir a versão]. É clássico-EE, não o de 1998 |
| Itens, bonecos e sprites clássicos | SIM, com CONFLITO | **Nostalgia Pack v1.1** (skellytz, 05/04/2024): ícones e cores clássicos dos itens, paperdolls e sprites do BG1, Flaming Fist e guardas de Amn clássicos (este é para EET) [Certo: readme]. CONFLITO: o BG:EE dele usa "Unique Icons [Lava] -> Replace all icons" e "Icon Improvements" do Tweaks [Certo: WeiDU.log], que são ícones NOVOS. Os dois não convivem: o último instalado vence (pergunta 12). Sprites do BG1: bonecos sem duas armas visíveis, dupla classe troca o sprite e personagem novo precisa do EE Keeper [Certo: readme] |
| Fonte clássica | [Palpite] | Não achei mod só de fonte; a Classic BG UI pode trazer a fonte das telas. Conferir no pacote antes de prometer |
| Vozes: a modificada como base | SIM | Regra: tudo do BG:EE dele entra, e em conflito vence o dele. Os 105 sons de conjuração clássicos (`memoria/VOZES-FEITICO-2004.sha256`) vão por ÚLTIMO, depois de qualquer pacote de som (o Nostalgia Pack sugere o "Infinity Sounds"; se entrar, vem antes dos 105) |

DECISÃO do Rafael (19/12 ~20h15): HUD = o do IWD2 SE der por inteiro; se não, o tema clássico das primeiras versões (Classic BG UI,
pedra verde). Situação: não existe HUD do IWD2 pronto para EET [Certo: `docs/DUET-UI-IWD2.md`; o único "tema IWD2", do trinit (2020),
é só para BG2:EE, está abandonado e traz arte do IWD2 dentro]. Um skin IWD2 próprio, com a arte do IWD2 DELE, levaria 40 a 80 h
[Palpite do Duet] e só depois da resposta 2. Por isso vale o plano B dele: Classic BG UI v1.61 (e LeUI-BG1EE se o menu do EET quebrar).

Perguntas novas:
12. Ícones dos itens: os da sua versão (Lava, do Tweaks) ou os clássicos do BG1 (Nostalgia Pack)? Os dois juntos não dá: um apaga o
    outro. Sugestão do Claude: clássicos, que é o pedido 3, guardando os do Lava numa foto para voltar se não gostar.
13. Sprites e bonecos do BG1 (Nostalgia Pack): sim, sabendo dos limites (sem duas armas visíveis, EE Keeper para personagem novo)?

Achado lateral (19/12): 7 `.CRE` no `override` com data 23/07/2025 (JAHEIR, JAHEIR2/4/6/7, TTJAHIER, E36) fora do lote dos mods
de 20/07/2025. Parecem Jaheira editada à mão (EEKeeper?) [Palpite]. Perguntar ao Rafael se a mudança da Jaheira é para ir junto.

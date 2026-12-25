# Pesquisa: EET no Linux, IWD no EET, IWD2 e Lossless Scaling (19/12/2026, Claude)

Graus: [Certo] = conferido nesta sessão na fonte primária (GitHub, readme oficial) ou no próprio PC;
[Provável] = fonte de fórum/notícia ou dedução forte; [Palpite] = sem fonte direta.

## Resumo
O EET roda no Linux nativo. Desde o WeiDU 251 (01/03/2026) dá para instalar até num disco que diferencia
maiúscula de minúscula, como o btrfs do NVMe. A ordem é: BG:EE limpo da Steam, DLC Merger (o SoD da Steam vem
em zip), EE Fixpack e BG1 Unfinished Business no BG1, EE Fixpack no BG2:EE, EET no BG2:EE, os outros 11 mods
por cima e EET_end no fim. Dos 14 mods do BG:EE do Rafael, 2 entram ANTES do EET e 12 DEPOIS. O msfm ainda não
foi achado na lista de compatibilidade. O Icewind Dale entra no EET por mods de terceiros (Tipun e 11jo), e o
IWD2 roda inteiro no GemRB. O lsfg-vk existe para o Bazzite, mas tem relatos de travamento.

## 1. EET: versão, pré-requisitos e ordem
- EET **v15.0**, de 08/11/2026 [Certo: `gh api repos/K4thos/EET/releases`]. Novidades: "experimental Beamdog v2.7
  patch support", "remove binary dependencies, replace Lua with native WeiDU code, improve cross-platform
  compatibility" e melhor compatibilidade com o EE Fixpack [Certo: notas da v15.0].
- O readme pede o BG2:EE "clean" (traduções e vozes podem) e o BG:EE+SoD limpo ou só com os mods da seção 1 da
  lista de compatibilidade. O EET recusa a instalação se achar mod desconhecido no BG1 [Certo: readme e lista].
- O readme pede o patch mais recente; a versão citada é a v2.7.3.0, mas o suporte à 2.7 é "experimental" [Provável:
  o readme está sem data e "currently" pode estar velho]. **Versões nossas**: BG:EE do SSD (Windows) =
  **2.6.6.0** [Certo: `FileVersion` do Baldur.exe]. Os binários de Linux (BG2:EE e IWD:EE do SSD, BG:EE da Steam)
  são **2.7.3.0**, exatamente a que o readme do EET v15 pede ("latest patch (currently v2.7.3.0)", linhas 100 e 101 do
  `readme-EET.html` do pacote baixado) [Certo: 19/12, `ferramentas/versao_motor.py`, que lê CChitin::m_nVersion* no
  ELF; conferido também pelo `objdump`]. Consequência: os mods do BG:EE modado foram instalados para a 2.6; no EET
  (2.7.3.0) cada um vai na versão atual dele.
- SoD da Steam/GOG: instalar o **DLC Merger** (Argent77) na pasta do BG:EE+SoD ANTES de qualquer mod [Certo: readme].
  Última versão **v2.1**, de 03/07/2026, com pacote `lin-DlcMerger-v2.1.zip` [Certo: GitHub Argent77/A7-DlcMerger].
  No Linux, ele precisa do comando `unzip` [Provável: changelog da v1.8].
  O BG:EE do SSD já passou por isso: tem `sod-dlc.key` na raiz e `dlc/sod-dlc.disabled` [Certo: na pasta]. O
  BG:EE limpo da Steam do Linux ainda tem `dlc/sod-dlc.zip`, então vai precisar do DLC Merger [Certo: na pasta].
- Ordem do readme [Certo]: (1) mods compatíveis no BG:EE; (2) `setup-EET` na pasta do BG2:EE (a do `chitin.key`),
  apontando para o BG:EE+SoD; (3) mods com suporte nativo ao EET; (4) `setup-EET_end`, "REQUIRED ... AFTER ALL
  OTHER MODS"; (5) opcional: `setup-EET_gui` antes de outros mods de interface.
- Espaço: pelo menos 4,8 GB livres na instalação, mais 0,5 a 1 GB de memória virtual; o EET instalado ocupa ≥ 2,65 GB
  [Certo: readme]. Saves do BG:EE, SoD e BG2:EE originais não servem: o EET começa jogo novo [Certo: readme].
- O readme não diz se o EET escreve na pasta do BG:EE [Certo: lacuna do readme]. Por precaução, trabalhar
  sempre em CÓPIAS e manter os originais intocados.

## 2. Linux: WeiDU e maiúscula/minúscula (o ponto crítico)
- WeiDU **v251**, de 01/03/2026, é a última estável e tem pacote `WeiDU-Linux-251.zip` [Certo: GitHub
  WeiDUorg/weidu]. Há também nightlies da v252.01 (março/2026) [Certo]. A v251 tirou a exigência de disco
  insensível a maiúscula [Provável: notícia da Weasel Mods; o readme do EET confirma: "Version 251 or later is
  needed for case-sensitive partitions", "On Linux EET can be installed on case insensitive partitions as well as
  on case-sensitive partitions"].
- Ressalva da própria notícia da v251: nem todo mod instala num disco que diferencia maiúscula, sobretudo os que
  usam ações `AT_NOW` [Provável]. Cada mod da lista precisa ser testado.
- **O NTFS do SSD Kodak, montado pelo ntfs-3g, DIFERENCIA maiúscula** [Certo: teste de 19/12. Gravamos
  `Teste.TXT` e `teste.txt` na mesma pasta e os dois ficaram]. O conselho antigo dos fóruns ("instale num NTFS,
  que é insensível") NÃO vale aqui. Além disso, um tópico da Gibberlings3 relata o WeiDU derrubando o driver
  FUSE do NTFS no meio da instalação do EET [Provável: relato de fórum].
- **Conclusão**: instalar no NVMe (btrfs, que diferencia maiúscula) com o WeiDU 251, nunca no SSD por FUSE.
  Plano B, se algum mod falhar: ciopfs (pasta insensível a maiúscula por FUSE) [Provável: guia da G3]. Casefold do
  ext4 não serve, porque o NVMe é btrfs [Certo: `findmnt`].
- Espaço: o NVMe tem **21 GB livres** (96%) [Certo: `df`, 19/12]. A conta aproximada: BG2:EE 3,6 GB, BG:EE limpo
  ~5 GB e EET com mods ≥ 2,65 GB, mais 4,8 GB livres na hora [Provável]. Cabe, mas fica apertado. Antes disso, o
  Rafael decide sobre o BG:EE duplicado de 11 GB em `~/Jogos/Windows`.

## 3. Os 14 mods do BG:EE do Rafael contra a lista de compatibilidade do EET
Inventário: `python3 ferramentas/inventario_weidu.py "Baldur's Gate Enhanced Edition" --md` (14 mods e
138 componentes) [Certo]. A lista é a "EET Compatibility List" de K4thos. A leitura dela ficou cortada nos
40 mil caracteres, então o que veio do resumo está marcado [Provável].

| Ordem no log | Mod (versão nossa) | No EET | Versão mínima pedida |
|---|---|---|---|
| 1 | BG1UB, BG1 Unfinished Business (v16.4) | ANTES do EET, no BG:EE [Certo] | v14 [BETA] |
| 2 | EEFIXPACK, EE Fixpack (Alpha 1) | ANTES do EET, no BG:EE E no BG2:EE [Certo] | (sem número) |
| 3 | CDTWEAKS, Tweaks Anthology (v16) | depois do EET [Certo: lista inteira] | v1 |
| 4 | C#ENDLESSBG1, Endless BG1 (20) | depois do EET [Certo] | v1 |
| 5 | IWDIFICATION (v7) | depois do EET [Certo] | Beta3 |
| 6 | RUPERT, Rupert the Dye Merchant (v3.0.0) | depois do EET [Certo] | atual |
| 7 | STRATAGEMS, Sword Coast Stratagems (35.21) | depois do EET [Certo] | v32 RC5 |
| 8 | MSFM, More Style for Mages (v1.57, autor Pecca) | depois do EET [Certo: a lista escreve "More Styles for Mages"; a busca antiga errou o nome] | v1.55 |
| 9 | BGEECLASSICMOVIES (v2.3.1) | depois do EET [Certo] | v2.3.0 |
| 10 | LIGHTINGPACK (v3.0) | depois do EET [Certo] | v2.3 |
| 11 | PPE, Portraits Portraits Everywhere (1.01) | depois do EET [Certo] | v1.01 |
| 12 | HIDDENGAMEPLAYOPTIONS (4.7) | depois do EET [Certo: "Reveal Hidden Gameplay Options"] | v1.0 |
| 13 | HAMMERS, Thrown Hammers (v6.1.2) | depois do EET [Certo] | v6.0.1 |
| 14 | SUBRACE (0.3.1) | depois do EET [Provável: NÃO está na lista inteira (ausência conferida), mas o próprio componente se declara "(BG1, BG:SoD, BG2, EET)"] | testar na cópia |

Atenção: as cópias dos mods que estão DENTRO da pasta do BG:EE (`cdtweaks/`, `stratagems/` etc.) servem de
referência, mas o certo é baixar as versões novas do GitHub de cada autor. Várias versões novas suportam
o Linux com disco que diferencia maiúscula [Palpite: conferir em cada uma].

### 3b. Da lista inteira, o que interessa aos pedidos da saga (19/12/2026, [Certo: lista K4thos, commit 27/06/2026])
- Mods do User.ini dele (pergunta 4): Spell Revisions (vBeta+), EET Tweaks (v1.0+), Lefreut's enhanced UI / LeUI (v3.9.1+,
  "BGEE, SoD, BG2EE and EET"), Viconia Revamped (v6.0) e Quest Pack (v3.3) estão na lista; todos DEPOIS do EET.
- Vozes somadas: Voices Voices Extravaganza (BG e SoD, antes ou depois do EET_End), Graion's Soundsets ("os de BG1 e BG2 são
  redundantes no EET"), Kaelyn's Soundsets, High Quality soundclips for BG2EE, "NPCs keep BG1 sound sets during SoD".
- Interface: IWDEE-UI-BGEE (v1.6+) é a interface do IWD:EE (IWD1, não IWD2) para o BG; também Dragonspear UI++ e EEUITweaks.
  Interface "estilo IWD2" continua NÃO achada.
- IWD no EET pela lista oficial: IWD1-EET, IWD2-EET e IWD_EET_End "from The Gate Project" (são os do Tipun); IWDification Beta3.
- Kits/multiclasse que aproximam o IWD2: Multiclass Kits, Multiclassed Multikit Builder, Faiths and Powers, Might and Guile,
  5E-Style Spellcasting, 3.5e Weapon Style Rebalance (cada um é decisão de equilíbrio dele; nada instalado).

## 4. Icewind Dale (IWD:EE) dentro do EET
- Não é oficial. Existem mods de terceiros: "IWD in EET" (Tipun), que pede o IWD1_EET e o IWD2_EET, e
  **Icewind_EET** (11jo, GitHub, última atualização em 13/10/2026) [Certo: data por `gh api`; Provável: o resto,
  de fórum]. O WeiDU trata o IWD no EET como mod, não como jogo [Provável].
- Ordem sugerida nos fóruns: o IWD no EET cedo, depois os outros mods, e o Icewind_EET pouco antes do EET_end
  [Provável: fórum, sem guia oficial].
- Há debate na Gibberlings3 sobre a postura da comunidade com os mods do Tipun [Provável: título do tópico]. Ler
  antes de escolher. Recomendação: fazer primeiro o EET com os 14 mods e deixar o IWD para uma 2ª etapa. O IWD:EE
  nativo já roda sozinho no Linux.

## 5. Icewind Dale II (o instalador do GOG que está na pasta)
- O GemRB 0.9.4 (11/01/2025) foi a 1ª versão em que o IWD2 dá para jogar do começo ao fim [Provável: gemrb.org e
  GamingOnLinux]. A última versão é a **v0.9.5, de 23/03/2026** [Certo: GitHub gemrb]. Não tem multijogador
  no IWD2 [Provável].
- Falta um detalhe: o `GOG_Galaxy_Icewind_Dale_2_Complete.exe` daqui é só o INSTALADOR DO GALAXY (514 KB), não o
  jogo [Certo: tamanho]. Os dados do IWD2 vêm do instalador offline do GOG (conta do Rafael) ou do Galaxy pelo
  Proton/Heroic. Alternativa: o mod "IWD2 Enhanced Edition" da Red Chimera Group é feito para Windows
  [Provável: fórum].

## 6. Lossless Scaling no Bazzite (lsfg-vk)
- O lsfg-vk é uma camada Vulkan que usa o arquivo do Lossless Scaling COMPRADO na Steam [Provável: README].
  Versões: v1.0.0 (30/07/2025) e v2.0.0-dev (27/08/2026) [Certo: GitHub PancakeTAS/lsfg-vk].
- No Bazzite há o plugin Decky `decky-lsfg-vk` (comunidade). Um usuário relata travamento depois de um tempo e outro
  diz que o atalho não funciona no jogo [Provável: ProtonDB e fórum da Universal Blue].
- Na prática, o Infinity Engine é 2D e leve, e o ganho de gerar quadros nele é pequeno [Palpite]. Só com pedido do
  Rafael (regra do projeto), e a pasta `Lossless Scaling` daqui está vazia.

## Elo mais fraco e o que mudaria a conclusão
- RESOLVIDO em 19/12/2026 (2ª sessão): a lista foi lida INTEIRA (409 itens, `gh api` no K4thos/EET-Compatibility-List,
  último commit 27/06/2026). 13 dos 14 mods estão nela; só o Subrace falta (ele se declara EET). Confiança na seção 3: 9/10.
- RESOLVIDO em 19/12/2026 (3ª sessão): os binários de Linux são 2.7.3.0, a versão que o EET v15 pede. Nada de patch
  beta. Confiança: 9/10 (falta só conferir no menu do jogo).
- O WeiDU 251 em disco que diferencia maiúscula é novo (2026). Se um mod falhar, o plano B é o ciopfs. Confiança no
  caminho geral: 7/10.

## Fontes (acessadas em 19/12/2026)
- Readme do EET: https://cdn.jsdelivr.net/gh/K4thos/EET@master/EET/readme-EET.html (sem data)
- Lista de compatibilidade: https://cdn.jsdelivr.net/gh/K4thos/EET-Compatibility-List@master/EET-Compatibility-List.html
- Versões do EET: https://github.com/K4thos/EET/releases (v15.0, 08/11/2026)
- WeiDU: https://github.com/WeiDUorg/weidu/releases (v251, 01/03/2026); notícia: https://www.weaselmods.net/showthread.php?tid=2921
- DLC Merger: https://github.com/Argent77/A7-DlcMerger/releases (v2.1, 03/07/2026); https://forums.beamdog.com/discussion/71305/mod-dlc-merger-merge-steam-gog-sod-dlc-or-custom-dlcs-with-the-main-game/p3
- Guia Linux da G3: https://www.gibberlings3.net/forums/topic/28516-the-linux-users-guide-to-installing-mods-on-the-enhanced-editions/
- EET no Linux (relatos): https://www.gibberlings3.net/forums/topic/34777-eet-install-errors/
- IWD no EET: https://github.com/11jo/Icewind_EET ; https://www.gibberlings3.net/forums/topic/35964-how-to-start-iwd-in-eet/ ; https://forums.beamdog.com/discussion/88936/mods-for-iwd-in-iwd-in-eet
- GemRB: https://github.com/gemrb/gemrb/releases (v0.9.5, 23/03/2026); https://gemrb.org/2025/01/11/gemrb-0-9-4-released.html ;
  https://gamingonlinux.com/2026/03/infinity-engine-open-source-remake-gemrb-0-9-5-gets-baldurs-gate-ii-enhanced-edition-playable
- IWD2 EE (mod): https://forums.beamdog.com/discussion/79872/icewind-dale-2-enhanced-edition-is-here-and-the-red-chimera-group-is-looking-for-playtesters
- lsfg-vk: https://github.com/PancakeTAS/lsfg-vk ; https://github.com/xXJSONDeruloXx/decky-lsfg-vk ; https://www.protondb.com/app/993090 ;
  https://universal-blue.discourse.group/t/lsfg-vk-plugin-is-not-working/11010

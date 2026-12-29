# Ordem dos mods de personagem e prova de instalação (P78), com o parcial do P87

Parcial de 24/12/2026, 23h05: a prova foi PARADA por ordem do Rafael (a EET fica com 4 projetos) e passa para a sessão da EET. Parou entre dois mods; nenhum ficou pela metade.

**Conta:** 141 passadas (127 mods; alguns voltam no fim para a fala com outro mod). **48 entraram, 6 não entraram, 87 não foram tentadas.**

## Resultado completo (lido em 28/12/2026; vale acima do parcial abaixo)

A prova terminou em 25/12, 01h32: 141 passadas, **117 entraram inteiras, 24 não**, 107 min de instalação somados. O parcial abaixo (48, 6 e 87) é de antes disso.
P87 refeito na cópia completa: 142 componentes, 20 com GRAVE, 66 sem achado (`docs/HISTORIA-INTACTA.md`). O maior é a Rjali, que o parcial não tinha visto: componente 3 troca a condição de 288 respostas do original e o 4 some com 322 blocos de roteiro.
Resultado, registros de instalação, ordem e os dois WeiDU.log: `~/.cache/eet-p78-resgate` e, no SSD Kodak, `parise-backups/eet/resultados-velhos/p78-resgate`. Pacotes: os 127 de `downloads/personagens` testados por dentro, todos bons.
A cópia `p78/certa` foi apagada em 28/12 com o sim do Rafael (os comandos abaixo que a citam pedem uma cópia nova da `base`). Ela partia de uma montagem de 23/12, sem CDTweaks, SCS e EET_end: servia de ensaio, não de base da versão 2.

| não entrou inteiro | componentes | última linha do instalador |
|---|---|---|
| Brage's Redemption - Brage NPC [BG1+BG2] (passada 1) | 0 de 1 | The quest "Brage's Sword" from bgqe needs to be installed. |
| Compass Of Womanhood [BG2] (passada 1) | 0 de 1 | PASSOU DE 25 MIN |
| Kitanya [BG2] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS Kitanya Conversation/Romance Mod for BG2 |
| Chiara NPC [BG2] (passada 1) | 0 de 1 | /bin/sh: linha 1: chiara/chiadel.bat: Permissão negada |
| Moddie the vixen [BG2] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS Moddie, "the fox monster in your backpack" |
| Summon Bhaalspawn (Sandra NPC) [BG2] (passada 1) | 0 de 2 | /bin/sh: linha 1: weidu_external/sbs/languages/autotra/utf8/english/setup.tra: Arquivo ou diretório inexistente |
| Cassia-NPC [IWD] (passada 1) | 0 de 1 | This component must be installed on IWD:EE. |
| Dendjelion [IWD] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS Dendjelion NPC for IWD:EE |
| Guldruk NPC [IWD] (passada 1) | 0 de 1 | This component must be installed on IWD:EE. |
| Hommet [IWD] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS Hommet Shaw for IWD EE... because - hey, why not? I'm STARVING. What do they eat in Icewind Dale? Let's check it |
| Ina [IWD] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS Ina NPC for IWD:EE |
| IWD NPC Project [IWD] (passada 1) | 0 de 1 | /bin/sh: linha 1: iwdnpc/language/english/fl#utf8_setup-iwdnpc.tra: Arquivo ou diretório inexistente |
| Karihi NPC [IWD] (passada 1) | 0 de 1 | This component must be installed on IWD:EE. |
| Minerva NPC [IWD] (passada 1) | 0 de 1 | This component must be installed on IWD:EE. |
| Oak-Maw [IWD] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS Oak-Maw NPC for IWD:EE |
| Tipps [IWD] (passada 1) | 0 de 1 | This mod requires Geomantic Sorcerer - download the mod from Gibberlings Three website |
| Vito [IWD] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS Vito, the Kenku Diviner |
| Xikâsz's Grove of Chaos [IWD] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS Xikasz's Grove Of Chaos - a quest & companion mod for IWD:EE -> Yes, but don't patch existing save games. |
| Athanasios NPC [IWD] (passada 1) | 0 de 1 | This component must be installed on IWD:EE. |
| Nirik NPC [IWD] (passada 1) | 0 de 1 | This component must be installed on IWD:EE. |
| T'viy [IWD] (passada 1) | 0 de 1 | NOT INSTALLED DUE TO ERRORS T'viy NPC for IWD:EE |
| Love Conquers All [BG1+BG2] (passada 1) | 0 de 1 | FATAL ERROR: Sys_error("./LCA.tp2: No such file or directory") |
| Love Conquers All Explicit [BG1+BG2] (passada 1) | 0 de 1 | FATAL ERROR: Sys_error("./lca_explicit.tp2: No such file or directory") |
| Brage's Redemption - Brage NPC [BG1+BG2] (passada 2) | 0 de 1 | Brage's Redemption mod main component needs to be installed. |

## Retomar do ponto

```
cd ~/Projetos/"Enhanced Edition Trilogy (EET)"
systemd-run --user --unit=p78-prova -p MemoryMax=3G -p Nice=10 -p IOWeight=50 -E PYTHONUNBUFFERED=1 -E PATH="$PATH" --working-directory="$PWD" \
  python3 ferramentas/ordem_personagens.py --provar ~/.cache/entregas-pc-linux/p78/certa
systemd-run --user --unit=p78-cede bash ~/.local/state/parise-linux/p78-cede.sh
```

- Continua de onde parou e para sozinha abaixo de 1.500 MB livres (o mesmo comando segue). O `p78-cede` congela a prova enquanto houver jogo aberto. Uns 25 s por mod: perto de 40 min.
- Depois, o mesmo comando com `--refazer` tenta de novo os que não entraram (os consertos já estão no programa). Vale a última linha de cada mod em `~/.cache/eet-p78/prova.jsonl`.
- `p78/base` é o antes (cópia de `EET-iwd/_fotos/eet-ANTES-ppe-20261223-111157`): não mexer. `p78/certa` é onde se instala. Não apagar nenhuma nem `~/.cache/eet-p78` até o P87 fechar.
- Os autores pedem entrar DEPOIS do EET e ANTES de cdtweaks, stratagems e EET_end; 6 trechos de instalador recusam o EET_end já posto. A versão de hoje já tem os três: a ordem certa pede refazer dali em diante.

## Os que não entraram

| mod | motivo real | situação |
|---|---|---|
| Vienxay | pergunta o retrato no meio da instalação e a entrada estava vazia | consertado no programa (responde 1, a opção original); falta `--refazer` |
| Foundling | pergunta a classe no meio, igual | consertado; falta `--refazer` |
| Aura | erro meu: a pasta do pacote foi posta no lugar errado (valeria também para a Karihi) | consertado; falta `--refazer` |
| Ehlastra | o autor escreveu `Misc//HG_Chan.SPL`, que não abre no Linux | consertado na cópia; falta `--refazer` |
| Compass of Womanhood | trata o EET por dentro, mas a trava só aceita BG2:EE | trava aberta na cópia; falta `--refazer` e ver em jogo |
| Brage's Redemption | exige a missão "Brage's Sword" do mod `bgqe`, que não temos | fica fora, ou decidir baixar o `bgqe` (parte nova) |

Os consertos têm teste da montagem, mas ainda NÃO foram provados instalando.

## Vozes mudas (causa achada em 24/12/2026, 23h40)

`python3 ferramentas/vozes_mudas.py ~/.cache/entregas-pc-linux/p78/base ~/.cache/entregas-pc-linux/p78/certa` (só lê; diz em que pasta do pacote está cada som que falta). A hipótese do `sox` estava errada: no EE o instalador não converte nada.

| mod | sons mudos | causa | decisão |
|---|---|---|---|
| Adrian | 43 | a voz é um componente à parte (10, Phaelin, ou 11, Tatterdemalion) e só o 0 fora marcado | componente 10 na escolha: os 43 existem |
| Drake | 30 | as falas de conversa só têm som no componente 5 (voz original, BillyYank) | componente 5 na escolha: os 30 existem |
| Vienxay | 49 | o mod não tinha instalado | conferir depois do `--refazer` |
| Breagar | 116 | o autor só gravou em alemão (104 dos 116), e o jogo dele é em outra língua | entra sem voz |
| Arath | 50 | o som nunca foi publicado: os pacotes v5 e v6 do autor só têm uma música | entra sem voz |
| Gavin BG2 | 181 | não está na v24 publicada (49 sons, todos já no jogo) | essas falas ficam sem voz |
| Dace | 52 | não estão no pacote v5.1 publicado; as outras falas têm voz | essas falas ficam sem voz |
| Mur'Neth 11, Sirene 4, Angelo 2, e 1 ou 2 em seis outros | | não estão no pacote | ficam sem voz |

Regra do Rafael (24/12, 23h21): voz que não sai completa, o personagem entra sem ela.

## P87, parcial dos 59 componentes instalados

`python3 ferramentas/historia_intacta.py ~/.cache/entregas-pc-linux/p78/base ~/.cache/entregas-pc-linux/p78/certa --json ~/.cache/eet-p78/p87.json --md docs/HISTORIA-INTACTA.md` (só lê, uns 2 min).
Tabela em `docs/HISTORIA-INTACTA.md`, cada trecho antes e depois no `.json`. 50 sem GRAVE (os LEVES, como tabela e item mexidos, estão no `.json`); 9 têm GRAVE:

- **Jini: muda a história.** Em 9 arquivos do Siege of Dragonspear (Corwin, Neera, Safana, Viconia e 2 cenas) troca condição de romance por `False()` e desvia as variáveis de romance: 44 pontos. Pelo P87, fica fora ou entra sem esse trecho.
- **Afaaq (djinnicompanion):** 13 baús, 3 passagens, um bloco de `TRAN2209`, um de `TRRAK01` e o gênio escravizado. Ler antes de aceitar.
- **Evandra:** `OBSSOL01`, estado 25: a resposta vai ao estado 34 em vez do 26 e não volta. **Breagar:** tira as condições do `TELE0700`.
- **BTL:** Itona (`TRTHF01`) passa de neutra a inimiga e troca o roteiro. **Adrian:** troca o roteiro de `FFCUST01`.
- **Gavin, Brandock, Verr'Sza:** mudança pequena de ficha, porta ou gatilho de personagem comum.
- **Texto em português que volta ao inglês:** 4 do dialog.tlk (`EET_Swo`: 73926 e 239808; `InLoveUndeath`: 5684 "Destino Inalcançável" e 23084 "Horas de Viagem"), mais os nomes de 2 cortesãs (Gavin) e do gênio (Afaaq). Refazer a tradução depois.

O que o programa NÃO vê: história nova que contradiz a antiga sem tocar nela, e o efeito em jogo. Variável do original gravada com valor inédito sai como LEVE.

## A ordem

| nº | mod | instalador | componentes | prova |
|---|---|---|---|---|
| 1 | Bristlelick [BG1] | `bristlelick` | 0 | entrou |
| 2 | Drake NPC for BG:EE [BG1] | `drake` | 0 | entrou |
| 3 | Emily, a Half-Elf Archer [BG1] | `emily` | 0, 1 | entrou |
| 4 | Finch NPC Mod [BG1] | `finchnpc` | 0 | entrou |
| 5 | Gavin NPC Mod for BGEE, EET, BGT, or Tutu [BG1] | `gavin` | 0, 1, 2, 10 | entrou |
| 6 | Glam's NPC Pack [BG1] | `glamnpcpack` | 0 | entrou |
| 7 | Helga, a Dwarven Priestess of Haela Brightaxe [BG1] | `helga` | 0 | entrou |
| 8 | Indira NPC [BG1] | `indinpc` | 0 | entrou |
| 9 | Ishlilka the Wizard Slayer [BG1] | `ishlilkamod` | 500 | entrou |
| 10 | Jini NPC Romance [BG1] | `jini` | 0 | entrou |
| 11 | K'Velarin Au'dayrr [BG1] | `kvel_bg1` | 0 | entrou |
| 12 | Kale, a Halfling Barbarian [BG1] | `kale` | 0, 3 | entrou |
| 13 | Margarita Zelleod [BG1] | `margarita` | 0 | entrou |
| 14 | Mur'Neth NPC Mod [BG1] | `mur'neth` | 0 | entrou |
| 15 | Ophysia NPC [BG1] | `ophysiabg1` | 0, 10 | entrou |
| 16 | Recorder, a gnome lorekeeper NPC [BG1] | `recorder` | 0, 1 | entrou |
| 17 | Sirene NPC for BG:EE [BG1] | `sirene` | 0 | entrou |
| 18 | The Sword of Chaos [BG1] | `eet_swo` | 0 | entrou |
| 19 | Valerie NPC for BG [BG1] | `valerie` | 0 | entrou |
| 20 | Isra NPC for BG [BG1] | `isra` | 0 | entrou |
| 21 | Verr'Sza [BG1] | `verrsza` | 0 | entrou |
| 22 | Vienxay, an Elven Shadowdancer Mage [BG1] | `vienxay` | 0 | NÃO entrou |
| 23 | Walahnan [BG1] | `walahnan` | 0 | entrou |
| 24 | Zakrion [BG1] | `zakrion_bg1` | 1000 | entrou |
| 25 | Askaria Npc and Quest [BG1] | `chaosknight` | 0 | entrou |
| 26 | Askaria Npc and Quest [BG1] | `askaria` | 0 | entrou |
| 27 | Ascalon's Breagar [BG1+BG2] | `acbre` | 0 | entrou |
| 28 | Aura NPC [BG1+BG2] | `aura_bg1_2_eet` | 2, 3 | NÃO entrou |
| 29 | Brage's Redemption - Brage NPC [BG1+BG2] | `c#brage` | 0 | NÃO entrou |
| 30 | Brandock the Mage [BG1+BG2] | `c#brandock` | 0 | entrou |
| 31 | Grey the Dog NPC [BG1+BG2] | `c#greythedog` | 0 | entrou |
| 32 | Husam NPC [BG1+BG2] | `c#husam` | 0 | entrou |
| 33 | Adrian NPC [BG2] | `adrian` | 0 | entrou |
| 34 | Afaaq, the Djinni Companion [BG2] | `djinnicompanion` | 0 | entrou |
| 35 | Angelo NPC for BGII [BG2] | `angelo` | 0 | entrou |
| 36 | Arath NPC mod for Baldur's Gate 2: SoA & ToB [BG2] | `arath` | 0 | entrou |
| 37 | Auren Aseph NPC Mod for BG2 [BG2] | `aurenaseph` | 0 | entrou |
| 38 | Beyond the Law [BG2] | `btl` | 0 | entrou |
| 39 | Compass Of Womanhood [BG2] | `compassofwomanhood` | 0 | NÃO entrou |
| 40 | Dace NPC [BG2] | `dace` | 0 | entrou |
| 41 | Darian NPC [BG2] | `darian` | 0 | entrou |
| 42 | Dvaradime [BG2] | `dvaradime` | 0, 1 | entrou |
| 43 | Ehlastra [BG2] | `ehlastra` | 0 | NÃO entrou |
| 44 | Evandra [BG2] | `evandra` | 0 | entrou |
| 45 | Fade NPC [BG2] | `fade` | 0 | entrou |
| 46 | Fhaugy [BG2] | `fhaugy` | 0, 1 | entrou |
| 47 | Foundling: Between the Shades [BG2] | `foundling` | 0 | NÃO entrou |
| 48 | Fyalvara [BG2] | `fyalvara` | 0, 3 | entrou |
| 49 | Gahesh [BG2] | `gahesh` | 0 | entrou |
| 50 | Gavin NPC Mod for BG2EE, EET, BG2, or BGT [BG2] | `gavin_bg2` | 0 | entrou |
| 51 | Haldamir [BG2] | `haldamir` | 0 | entrou |
| 52 | Hubelpot the Vegetable Merchant NPC [BG2] | `hubelpot` | 0 | entrou |
| 53 | In Love, Undeath [BG2] | `inloveundeath` | 0, 2 | entrou |
| 54 | Isra NPC for BGII [BG2] | `isra_bg2` | 0 | entrou |
| 55 | Iylos NPC [BG2] | `iylos` | 0, 1 | falta |
| 56 | Juniper and the Stone Leech [BG2] | `juniperandthestoneleech` | 0, 1 | falta |
| 57 | Kiara Zaiya [BG2] | `kiara-zaiya` | 0 | falta |
| 58 | Killing Wolf NPC [BG2] | `kwolf` | 0 | falta |
| 59 | KimNPC [BG2] | `kimnpc` | 0 | falta |
| 60 | Kitanya [BG2] | `kitanya` | 0 | falta |
| 61 | Lena [BG2] | `lena` | 1 | falta |
| 62 | Nephele NPC [BG2] | `nephele` | 0 | falta |
| 63 | NikitaRedux [BG2] | `nikitaredux` | 0 | falta |
| 64 | Ninde NPC for BGII [BG2] | `ninde` | 0 | falta |
| 65 | Orelios [BG2] | `orelios` | 0 | falta |
| 66 | Pai'Na NPC for BG2:EE [BG2] | `paina` | 0 | falta |
| 67 | Petsy [BG2] | `petsy` | 0 | falta |
| 68 | Rjali Romance [BG2] | `rjali` | 3, 4 | falta |
| 69 | Sarah NPC Romance Mod for BG2: ToB [BG2] | `sarahtob` | 0 | falta |
| 70 | Silver Star NPC [BG2] | `star` | 0 | falta |
| 71 | SimeNPC [BG2] | `simenpc` | 0 | falta |
| 72 | Sirene NPC for BG2:EE [BG2] | `sirene_bg2` | 0 | falta |
| 73 | Skitia NPCs pack for BG2 [BG2] | `skitianpcs` | 0, 2, 12 | falta |
| 74 | Tashia NPC [BG2] | `tashia` | 0 | falta |
| 75 | The Beaurin Legacy [BG2] | `thebeaurinlegacy` | 1000 | falta |
| 76 | The Journey to the Whin Hill [BG2] | `whinhill` | 0, 2, 3 | falta |
| 77 | The Luxley Family [BG2] | `luxleysoa` | 0, 1 | falta |
| 78 | Tsujatha Melalor [BG2] | `tsujatha` | 0 | falta |
| 79 | Valen NPC [BG2] | `valenee` | 10 | falta |
| 80 | Solaufein NPC [BG2] | `solaufeinee` | 10, 30 | falta |
| 81 | Kelsey NPC MOD for Baldur's Gate 2 [BG2] | `kelsey` | 0 | falta |
| 82 | Keto NPC MOD For Baldur's Gate 2 [BG2] | `keto` | 0 | falta |
| 83 | Valkrana NPC [BG2] | `valkrana` | 0 | falta |
| 84 | Varshoon [BG2] | `varshoon` | 0 | falta |
| 85 | Verr'Sza [BG2] | `verrbg2` | 0 | falta |
| 86 | Walahnan [BG2] | `walahnanbg2` | 0, 1 | falta |
| 87 | Yvette Romance [BG2] | `yvette` | 0 | falta |
| 88 | Zakrion for BG2 [BG2] | `zakrion_bg2` | 1000 | falta |
| 89 | Alassa [BG2] | `alassa` | 0 | falta |
| 90 | Anishai one-day NPC [BG2] | `anishai` | 0 | falta |
| 91 | Cassius [BG2] | `cassius` | 0 | falta |
| 92 | Chiara NPC [BG2] | `chiara` | 0 | falta |
| 93 | Horace [BG2] | `horace` | 0 | falta |
| 94 | Jazon the revenant [BG2] | `derats_jazon` | 0 | falta |
| 95 | Kri'binn the semi-mechanical spider [BG2] | `derats_kribinn` | 0 | falta |
| 96 | Larsha NPC [BG2] | `larsha` | 0 | falta |
| 97 | Malthis [BG2] | `malthis` | 0 | falta |
| 98 | Mawgul NPC [BG2] | `mawgulnpc` | 0 | falta |
| 99 | Mhoram [BG2] | `mhoram` | 0 | falta |
| 100 | Moddie the vixen [BG2] | `foxmonster` | 0 | falta |
| 101 | Ninafer [BG2] | `nina` | 0 | falta |
| 102 | Summon Bhaalspawn (Sandra NPC) [BG2] | `sbs` | 0, 6 | falta |
| 103 | Thael NPC [BG2] | `thael` | 0 | falta |
| 104 | The ogre and the gnome, a story of Blue [BG2] | `derats_ogre` | 0 | falta |
| 105 | Tortured Soul Quest [BG2] | `ttsq` | 0 | falta |
| 106 | Touch the Moon NPC [BG2] | `touched` | 0 | falta |
| 107 | Bethany [IWD] | `bethany` | 0 | falta |
| 108 | Cassia-NPC [IWD] | `cassianpc` | 0 | falta |
| 109 | Dendjelion [IWD] | `dendjelion` | 0 | falta |
| 110 | Dusky [IWD] | `dusky` | 0 | falta |
| 111 | Guldruk NPC [IWD] | `guldruknpc` | 0 | falta |
| 112 | Hommet [IWD] | `hommet` | 0 | falta |
| 113 | Ina [IWD] | `ina` | 0 | falta |
| 114 | IWD NPC Project [IWD] | `iwdnpc` | 0 | falta |
| 115 | Karihi NPC [IWD] | `karihinpc` | 0 | falta |
| 116 | L'anna [IWD] | `lanna` | 0 | falta |
| 117 | Minerva NPC [IWD] | `minervanpc` | 0 | falta |
| 118 | Oak-Maw [IWD] | `oakmaw` | 0 | falta |
| 119 | Orra [IWD] | `orra` | 0 | falta |
| 120 | Tipps [IWD] | `tipps` | 0 | falta |
| 121 | Urchin [IWD] | `urchin` | 0 | falta |
| 122 | Vito [IWD] | `vito` | 0 | falta |
| 123 | Xikâsz's Grove of Chaos [IWD] | `groveofchaos` | 0 | falta |
| 124 | Athanasios NPC [IWD] | `athanasiosnpc` | 0 | falta |
| 125 | Nirik NPC [IWD] | `niriknpc` | 0 | falta |
| 126 | T'viy [IWD] | `tviy` | 0 | falta |
| 127 | Love Conquers All [BG1+BG2] | `lca` | 0 | falta |
| 128 | Love Conquers All Explicit [BG1+BG2] | `lca_explicit` | 0 | falta |
| 129 | Isra NPC for BG [BG1] (fala com outro mod) | `isra` | 1, 2 | falta |
| 130 | Ascalon's Breagar [BG1+BG2] (fala com outro mod) | `acbre` | 2 | falta |
| 131 | Brage's Redemption - Brage NPC [BG1+BG2] (fala com outro mod) | `c#brage` | 10 | falta |
| 132 | Brandock the Mage [BG1+BG2] (fala com outro mod) | `c#brandock` | 10 | falta |
| 133 | Grey the Dog NPC [BG1+BG2] (fala com outro mod) | `c#greythedog` | 10 | falta |
| 134 | Husam NPC [BG1+BG2] (fala com outro mod) | `c#husam` | 10 | falta |
| 135 | Adrian NPC [BG2] (fala com outro mod) | `adrian` | 20 | falta |
| 136 | Darian NPC [BG2] (fala com outro mod) | `darian` | 4 | falta |
| 137 | Evandra [BG2] (fala com outro mod) | `evandra` | 1 | falta |
| 138 | Isra NPC for BGII [BG2] (fala com outro mod) | `isra_bg2` | 1 | falta |
| 139 | Petsy [BG2] (fala com outro mod) | `petsy` | 1 | falta |
| 140 | Kelsey NPC MOD for Baldur's Gate 2 [BG2] (fala com outro mod) | `kelsey` | 1 | falta |
| 141 | Keto NPC MOD For Baldur's Gate 2 [BG2] (fala com outro mod) | `keto` | 1 | falta |

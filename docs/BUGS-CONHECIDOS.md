# Defeitos conhecidos na internet, medidos na nossa versão (P174 a P178; começado em 25/12/2026)

Fonte 1, FEITA: os repositórios dos mods no GitHub (26 repositórios, todos os relatos), por `ferramentas/bugs_conhecidos.py colher`. Os títulos abertos ou mexidos depois da nossa versão foram lidos; o texto, só dos 30 que podiam nos atingir.
Fonte 2, SÓ COMEÇADA: fóruns (Beamdog, Gibberlings3, SHS, Pocket Plane, Reddit, GOG). Três buscas gerais deram pouco; falta ler os fóruns por mod.
"Medido" = visto no arquivo da versão final (d6402bc2). Nada aqui foi jogado ainda, e nenhum conserto foi feito.

**Lista que o programa confere (desde 26/12/2026): `docs/bugs-conhecidos.json`, por `python3 ferramentas/bugs_conhecidos.py conferir JOGO`** (na auditoria, com o nome `conhecidos`). Relato novo entra lá; "aberto" reprova.

## Atinge a nossa versão (medido)
| # | Relato | O que causa | O que medi aqui | Conserto |
|---|---|---|---|---|
| 1 | [IWD1_EET 29](https://github.com/The-Gate-Project/IWD1_EET/issues/29) | trolls (ID4002), trolls da neve e revenants do Icewind Dale 1 não caem nem morrem; 3 pessoas | o anel `IDTRLREG` não tem o efeito 232 com condição 11 (`#TROLLRE`) que o `TROLLREG` do BG2 tem | provar em jogo; trocar pelos itens do BG2. Trocar só isso não bastou para uma das pessoas (fogo e ácido seguiram sem matar) |
| 2 | [EE_Fixpack 299](https://github.com/Gibberlings3/EE_Fixpack/issues/299) | EE Fixpack + SCS 8040: nenhum monstro nasce no 1º andar da Torre de Vigia (AR3001) | os dois blocos do `AR3001.BCS` começam com `False()` | devolver a condição do bloco `cdActivateSpawns` |
| 3 | [EET 210](https://github.com/Gibberlings3/EET/issues/210) | no BG1, o Defensor Anão usa Postura Defensiva mesmo com "usar habilidades" desligado | o bloco do `BDDEFAI.BCS` não confere `BDAI_DISABLE_SPECIAL` | acrescentar a condição |
| 4 | [IWD_EET_Integration 8](https://github.com/subtledoctor/IWD_EET_Integration/issues/8) | a campanha do IWD2 cita `D5IWYRS.2DA`, que não existe | falta o arquivo | copiar o do repositório |
| 5 | [EE_Fixpack 280](https://github.com/Gibberlings3/EE_Fixpack/issues/280) | `YOCHLO01` com a animação de outra criatura | 0x1100 | decidir: o próprio relato duvida |
| 6 | comparação das 173 áreas com o IWD comprado | a AR7002 perdeu a saída `Tp7003W` para a AR7003 | falta na ID7002 | ver se é do mod ou de propósito |

**Situação em 26/12/2026:** o 1 é o componente 1310 (visto em jogo); 2, 3 e 4 são o 1590 (no 2, o Stratagems trocava por `False()` também o bloco do Fixpack que liga os pontos de monstro; das quatro áreas em que ele faz essa troca, só a AR3001 perdia algo). O 5 fica: o relato duvida. **O 6 era alarme falso:** a saída existe, com o nome `To7003w`.

**Achado ao medir o IWD1_EET 36 (corrigido em 26/12; a 1ª leitura, "certos menos um", estava errada):** os pacotes `iwd1_eet` e `iwd2_eet` usam nas lojas o número que a magia tinha no jogo de 2000. Em 31 templos, Curar Ferimentos Moderados virou Utilizar Poder Sagrado (`SPPR214`); em 12 do IWD1, Curar Doença virou Curar Ferimentos Médios; no `00bashs1`, Restauração Maior virou Globo de Lâminas; o desconto do Zack se perdeu; cinco serviços mostravam uma fala solta; e cerca de 50 magias `iw*` tinham uma fala no lugar da descrição (só monstros, itens e um templo as usam). **Conserto: componente 1600** (`lib/templos_iwd.tph`), igual aos jogos comprados: `python3 ferramentas/templos_iwd.py JOGO` sai 0. Ainda não visto em partida.

## Não atinge (medido)
- [EET 220](https://github.com/Gibberlings3/EET/issues/220): no Linux, a EET 15.0 falha calada em mais de mil roteiros do BG1. O nosso instalador tem o fim de linha certo, e nenhum dos 481 roteiros BG cita área não convertida (só a BG2600 cita AR0020, a ver). A 15.1 foi prometida.
- [BP-BGT-Worldmap 20](https://github.com/Spellhold-Studios/BP-BGT-Worldmap/issues/20): o Bosque (AR2700) some do mapa na 14.0.0. No nosso, com a 13.1.1, ele está. **É motivo para NÃO atualizar esse mod agora.**
- [IWD1_EET 35](https://github.com/The-Gate-Project/IWD1_EET/issues/35), itens 3 e 4 (preso na casa do Malavon; Templo de Tempus que não abre): nenhuma das saídas sumiu dos arquivos, fora a do nº 6. **NÃO está descartado: a trava pode estar no roteiro ou no estado da porta.**

- EE Fixpack, achado aqui em 26/12/2026 (sem relato público conhecido): o `splprot_workaround.tph` cria as linhas de fogo e frio mágicos, corte, impacto, perfuração e projétil com IMUNE e VULNERÁVEL trocados (`0x103` = OU, `0x104` = nenhum dos dois). Medido na candidata: nenhuma magia, item, efeito ou ficha usa essas linhas. **Se um mod novo usar, conferir.**

## Defeitos dos jogos originais (P174; `DUET-BUGS-DOS-ORIGINAIS` 1 a 8, 26/12/2026)
O EE Fixpack Beta 2 está nos dois lados, antes do EET (`~/Jogos/EET/bgee/WeiDU.log` e a linha 4 do nosso). A medida dos arquivos 1, 2, 3, 4, 6 e 8 é do univo-core: `~/Projetos/univo-core/entregas-eet/P174-DEFEITOS-DOS-ORIGINAIS.md` (consertos 1470 e 1480, já na candidata).

Contagem de mortes, na saga toda: `ferramentas/contagens_de_mortes.py`. São 121 contagens; 74 pedem exatamente todas as criaturas que há (lista: `--justos`) e 3 pedem mais do que há:
| Contagem | O que medi (só arquivo, nada jogado) | Situação |
|---|---|---|
| Monstros sombrios do Beorn e do Guello (IWD1, `ID8004` e `LDGUELLO`) | pede 15 mortos; só há 3 (`cduh8004`, na `ID8003`). O IWD comprado é igual | defeito do original: a última conversa do Guello (`Beorn_Quest` 5) nunca abre. Conserto 1570 escrito (pc-linux); **falta a prova em partida** |
| Firamb01 (`FIRAMB02` e `03`) | pede 2 mortes; há 1 no mapa | certo (lido em 26/12): o feitiço da transformação (`SPIN851`) mata a forma humana e cria o lobisomem com o mesmo nome interno; são duas mortes |
| `playersvisible` (`61ARCHON`) | não é morte | motivo escrito |

- **Defesa de Kuldahar (IWD2, `IW6001`):** o relato procede como risco. A luta só fecha com Cedra e os sete grupos mortos, e cada grupo pede exatamente todos: 8 + 5 + 9 + 10 + 6 + 12 + 35. Jogado em 26/12 pela pc-linux (`univo-core/entregas-eet/GUELLO-E-KULDAHAR.md`, dez casos): comum, despedaçado, desintegrado, petrificado e morto por aliado contam; só o **aprisionado** não contava e travava a luta. **Conserto: componente 1690**, que vale para a saga inteira; a marca dele está no `IW6001` da zero (01/01/2027). Se a luta parece não acabar, faltam as duas guardas a oeste da ponte, que só viram inimigas depois da conversa entre elas.
- **Oito Cajados da Neera (ToB, `OHN_TOB_PLOT`):** lido na zero em 01/01/2027, não jogado. O conserto da Beamdog está lá: com Szass Tam hostil antes da hora (`OH_Arena_Hostile` > 0), a fala 40 do `OHNSZASS` põe 16 e a cena `OHNCUT33` devolve a equipe; o `OH6400` tem ramo para Neera viva e morta.
- **Rendição de Ponte-forte (Dragonspear, `bdcut25`):** a prova `rendicao` (`provar_rendicao.py`) joga os dois caminhos; resultado em `~/.cache/eet-por-cima/rendicao/saida.txt`.
- **Essência de Oria (IWD2):** no arquivo, ela é ativada quando o cajado se quebra (`41HPORIA`). Falta ver em jogo.
- **Icewind Dale 2, arquivo 7 (medido na `_prova-final` em 26/12, só arquivo; o resto está com o univo-core):**
  - Mandrágora: o item aqui é `z6genmm`; o `IW6102` o cria no ator `FakeRoot` e o `61PVROOT` o reconhece. Certo no arquivo.
  - Escama de Ogien: não se aplica. A ficha foi refeita nas regras do BG2, sem Destreza máxima, e o texto bate com o efeito.
  - Templo do Gelo no capítulo 5 (`IW4103`): a saída pede 31 demônios mortos e há 31. Contagem justa: um que suma sem morrer prende a cena. **A provar em jogo.**
  - Ponte de Shaengarne (`IW2102`): pede 25 mortos e há 25. Contagem justa, e é ela que faz o Ulbrec reconhecer a ponte. **A provar em jogo.**
  - Refeitório do Corvo Negro (`IW5200` a `IW5202`): toda saída tem chão alcançável. Obstáculo que "some depois" não aparece no arquivo.
  - Porta da Rainha Remorhaz e pagamento do Shawford: certos no arquivo, medidos pelo univo-core (as dez portas abrem com `z4amulhs`; ele paga 3.000 com a ponte limpa).
  - Nas duas contagens justas, nenhum dos que contam foge nem se apaga (univo-core, roteiros lidos). Sobra o jeito de matar: vale para as três o resultado da prova de Kuldahar, do pc-linux.

### Black Pits 1 e 2 (arquivo 5, inteiro; medido no arquivo em 26/12 por duas sessões, com o mesmo resultado)
Nada a consertar: o EE Fixpack instalado já cobre tudo.
| Relato | O que medi |
|---|---|
| Golens que se dividem sem fim na dificuldade máxima (BP2) | acaba: 1 maior > 5 comuns > 10 menores. O `ohb_t302` pede o item `immune1`, que o menor não tem; a dificuldade soma 12 níveis, e o comum fica em 23, abaixo do limite de 25 |
| Armadilhas que ignoram o uniforme (BP2) | os quatro `ohbloun` têm o bloco do Fixpack |
| Roteiro `BPPLOT` que segue com o personagem (BP1 > BG1) | sai sozinho fora das três arenas |
| Anel do Ladrão de Areia com 1 carga | 8 cargas nas lojas de nível 2 e 3 |
| Capa +2 fora da lista de exclusão | `CLCK31` está na `ITEMEXCL` |
| Hogarl usa a poção errada quando ferido | roteiro trocado para a de cura (`POTN52`) |
| Quedas do Llyrk e depois da vitória do BP2 | a primeira foi consertada na 2.6; a segunda é um relato de 2020 sem confirmação. **Não jogadas aqui** |

## Recompensas (P82; `DUET-RECOMPENSAS.md`, lido em 26/12/2026)
Quase tudo ali é escolha do jogador, e escolha é história: não se mexe. Os quatro casos com cara de defeito, lidos nos arquivos da `_prova-e` (nenhum jogado):
- **Caravana do Kagain (BG1): funciona.** O guia diz que está quebrada. Ao entrar na BG2800 começa um relógio de um dia; se ele chega ao corpo do rapaz a tempo, fala e paga 15 de ouro por integrante (`KagainPaid`). Só desiste com o relógio vencido. Ele anda por conta própria: ordem dada no meio do caminho atrasa.
- **Menires da Prin (SoD): os dois finais do Crommus pagam 6.000 de XP** e fecham o diário. O enigma aceito errado do relato não foi conferido.
- **Joril (IWD1):** a conversa pacífica entrega a insígnia, paga e fecha o diário. O roteiro da área paga a mesma quantia outra vez, porque a conversa não marca `JORIL_BADGE`; o IWD comprado faz igual, então fica. Soltar os escravos depende do Davin, não dele. A rendição citada no readme do Fixpack não existe como fala nesta conversa.
- **História para o Forthel August (BG1):** paga 4 em vez dos 200 prometidos, segundo o guia. Conversa não lida aqui; pelo relato é a piada do original.

## Um personagem só e Legado de Bhaal (P82; `DUET-SOZINHO`, lido em 27/12/2026)
- **"Recarregar tira o bônus do Legado dos monstros da área" (relato de 2016, versão 2.0): não existe nesta versão.** Lido no executável, não jogado: `CInfGame::Unmarshal` chama `InitDifficulty`, que lê `BD_NIGHTMARE_MODE` do save, antes de criar a equipe e de abrir a área; a criatura guarda no save a marca de já ter recebido o bônus (`NightmareUpgrade` a põe em 1), e `CGameSprite::Unmarshal` não soma outra vez nem tira enquanto o modo estiver ligado.
- **Nenhuma trava só por ter um personagem** foi relatada nos jogos originais. O que muda para quem joga sozinho, e não é defeito: a Esfera Planar pede Valygar ou o corpo dele; Safana entra sozinha na abertura de Dragonspear e pode sair; em Icewind Dale, Marketh pede o pergaminho de Amizade; em Icewind Dale 2, a porta com buraco no Templo do Gelo só serve a personagem pequeno, e o caminho principal não passa por ela.
- **Não conferido aqui:** as Oito Câmaras feitas por um personagem só; a corda de cânhamo que não entra em bolsa.

## Falta medir ou jogar (travam a história: primeiro)
- **Lidos em 01/01/2027, os dois consertos públicos ainda não publicados** ([IWD1_EET PR 38](https://github.com/The-Gate-Project/IWD1_EET/pull/38), [IWD2_EET PR 33](https://github.com/The-Gate-Project/IWD2_EET/pull/33); o autor não jogou nenhum):
  - Bebida Histachii e missão do Nheero (IW6102): o autor diz que roteiro de recipiente só roda com a armadilha. Os recipientes dos jogos comprados com os mesmos campos (altar do AR3001, altares do ID9801) desmentem. HIPÓTESE até a prova `bebida-histachii` sair. Se parar: 111 dos 249 roteiros de recipiente da saga têm bloco assim, e o conserto é geral.
  - `DNYM`: a resposta 281459 volta `Voice_Quest` a 1 mesmo com a missão em 2 ou 3, e ela pode ser refeita. ABERTO. Conserto: a mesma resposta em dois ramos, só o de `Voice_Quest` = 0 com a ação (as duas ocorrências, linhas 92 e 328 da conversa descompilada).
  - Trolls, saída do Malavon e Templo de Tempus: já têm prova nossa (`chefes-iwd`).
  - Idiotia dos magos yuan-ti (D4YUMAGE) sem fim num andar em que não se descansa: é a regra do feitiço, não mexido. Pesa para quem joga só com um mago: conferir se dá para sair do andar e curar.
  - `IDSHP45` do Morhiz: não existe, a conversa segue sem ela (motivo escrito em `referencias-motivos.json`).
- IWD1_EET 35: Purvis não embosca depois da casa do Baldemar; Vaarglan some na luta e a missão se fecha; saída do Malavon; Templo de Tempus no fim.
- [IWD1_EET 36](https://github.com/The-Gate-Project/IWD1_EET/issues/36): textos trocados nos serviços de templo; besouros que se ferem sozinhos; aranhas que não saltam.
- [EE_Fixpack 270](https://github.com/Gibberlings3/EE_Fixpack/issues/270): no Legado de Bhaal (a dificuldade dele), salvaguarda baixa vira 20. **CONFIRMADO no binário (26/12):** `NightmareUpgrade` tira 5 da ficha; `CDerivedStats::Reload` lê o TAC0 com sinal (`movsbw`, 0x4a) e as cinco salvaguardas SEM sinal (`movzbl`, 0x4c a 0x50); `CheckLimits` apara em -20..20. Então quem tinha 0 a 4 fica com 251 a 255 e cai em 20: falha quase sempre. Atinge toda ficha com alguma salvaguarda menor que 5 (2115 na candidata sem a bandeira 22: Firkraag, Fin-sol, Belhifet), e os invocados da equipe. **Conserto desenhado, não escrito (1610):** base 5 mais efeito permanente (33 a 37, p1 = 5 - S, p2 = 0): na dificuldade normal dá o mesmo S; no Legado dá S - 5, que o motor aceita negativo. Fora: quem tem a bandeira 22 e os recrutáveis (a base deles sobe com o nível).
- EE_Fixpack 305 (dela/a ela), 288 (música do menu do BG1), 287, 279, 277, 268, 266 (som da Graxa), 255, 171 (diário da Hexxat).
- Unfinished Business 66, 44, 40, 37 (Boo, Valygar, Acton Balthis); Banter Pack 2 (Jan); Nostalgia Pack 5; More Style for Mages 5; Thrown Hammers 6 e 7 (força no arremesso: importa para o Black Pits dele); BGGO 13; Classic Movies 18 (queda ao abrir: não acontece aqui, o jogo abre); iwdification 46; EET 207; IWD_EET_End 14.

## Versões (instalada x publicada, 25/12/2026)
Todos os mods com repositório e versão publicada estão na última, menos o mapa-múndi (13.1.1; saiu a 14.0.0 em 22/07/2026). IWD1_EET, IWD2_EET, IWD_EET_End e as conversas do IWD não publicam versões: o número é o do instalador. Tabela: `python3 ferramentas/bugs_conhecidos.py versoes JOGO`.
Consertos prontos nos repositórios e ainda sem versão publicada, a trazer um a um:
- **EE Fixpack**, depois da Beta 2 (04/05/2026): Ettin da Floresta Selvagem que trava o jogo; cena de entrada da Neera que se quebra; maiúsculas nos nomes de música no Linux; feitiços de Bhaal que a inteligência ignora; ouro sorteado do IWD; animação e sons.
- **Tweaks Anthology**: 60 mudanças lidas só no título (vida máxima não mexe em familiar; maestria da Lâmina Negra; Coran e as serpes).
- **iwdification**: 19, idem (a Nuvem de Pestilência e o paladino; Golpe Contra o Mal só no mal; guerreiro/druida e machado de duas mãos).
- **Unfinished Business**, **EET**, **BGGO** (BG0800, BG1100, BG1300N) e **IWD_EET_Integration**: ver.
- Sem repositório achado: `dw_lanthorn` e `subrace`.

## Projetos parecidos (P177)
Só começado: as três extensões do The-Gate-Project, a `IWD_EET_Integration` do subtledoctor e o tópico [megamod com IWD](https://www.gibberlings3.net/forums/topic/40929-yet-another-eet-megamod-help-request/), citado no relato 36 e ainda não lido.

## Medidos em 26/12/2026, à tarde (componente 1630)
- **EE_Fixpack 268, regra geral:** a tela fechava a missão para sempre na primeira anotação que conclui. Atingia 37 missões longas; agora vale a anotação mais recente.
- **EE_Fixpack 255, iwdification 46, Thrown Hammers 6 e 7:** consertados no mesmo componente. No executável, a força entra no dano com a marca 1 ou 4 e no acerto com a 1 ou 8.
- **Não atingem a saga:** EE_Fixpack 305, 288 e 277, IWD_EET_End 14, Unfinished Business 66 e 37. O motivo de cada um está em `bugs-conhecidos.json`.
- **Seguem abertos:** EE_Fixpack 270 (1610), 266 e 171, Banter Pack 2, MSFM 5 e BGGO 13.
- **Do jogo original, sem conserto nosso (medido pelo univo-core, 27/12/2026):** ferir um duque na luta do palácio (fim do BG1) estraga a cena: na sala, morte em 1 a 3 minutos; quem escapa fica sem o fim do BG1. Remédio: carregar o save de antes da luta e não atingir os duques com magia de área.

# Defeitos conhecidos na internet, medidos na nossa versão (P174 a P178; começado em 25/12/2026)

Fonte 1, FEITA: os repositórios dos mods no GitHub (26 repositórios, todos os relatos), por `ferramentas/bugs_conhecidos.py colher`. Os títulos abertos ou mexidos depois da nossa versão foram lidos; o texto, só dos 30 que podiam nos atingir.
Fonte 2, SÓ COMEÇADA: fóruns (Beamdog, Gibberlings3, SHS, Pocket Plane, Reddit, GOG). Três buscas gerais deram pouco; falta ler os fóruns por mod.
"Medido" = visto no arquivo da versão final (d6402bc2). Nada aqui foi jogado ainda, e nenhum conserto foi feito.

## Atinge a nossa versão (medido)
| # | Relato | O que causa | O que medi aqui | Conserto |
|---|---|---|---|---|
| 1 | [IWD1_EET 29](https://github.com/The-Gate-Project/IWD1_EET/issues/29) | trolls (ID4002), trolls da neve e revenants do Icewind Dale 1 não caem nem morrem; 3 pessoas | o anel `IDTRLREG` não tem o efeito 232 com condição 11 (`#TROLLRE`) que o `TROLLREG` do BG2 tem | provar em jogo; trocar pelos itens do BG2. Trocar só isso não bastou para uma das pessoas (fogo e ácido seguiram sem matar) |
| 2 | [EE_Fixpack 299](https://github.com/Gibberlings3/EE_Fixpack/issues/299) | EE Fixpack + SCS 8040: nenhum monstro nasce no 1º andar da Torre de Vigia (AR3001) | os dois blocos do `AR3001.BCS` começam com `False()` | devolver a condição do bloco `cdActivateSpawns` |
| 3 | [EET 210](https://github.com/Gibberlings3/EET/issues/210) | no BG1, o Defensor Anão usa Postura Defensiva mesmo com "usar habilidades" desligado | o bloco do `BDDEFAI.BCS` não confere `BDAI_DISABLE_SPECIAL` | acrescentar a condição |
| 4 | [IWD_EET_Integration 8](https://github.com/subtledoctor/IWD_EET_Integration/issues/8) | a campanha do IWD2 cita `D5IWYRS.2DA`, que não existe | falta o arquivo | copiar o do repositório |
| 5 | [EE_Fixpack 280](https://github.com/Gibberlings3/EE_Fixpack/issues/280) | `YOCHLO01` com a animação de outra criatura | 0x1100 | decidir: o próprio relato duvida |
| 6 | comparação das 173 áreas com o IWD comprado | a AR7002 perdeu a saída `Tp7003W` para a AR7003 | falta na ID7002 | ver se é do mod ou de propósito |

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
| Monstros sombrios do Beorn e do Guello (IWD1, `ID8004` e `LDGUELLO`) | pede 15 mortos; só há 3 (`cduh8004`, na `ID8003`). O IWD comprado é igual | defeito do original: a última conversa do Guello (`Beorn_Quest` 5) nunca abre. **Conserto a escrever** |
| Firamb01 (`FIRAMB02` e `03`) | pede 2 mortes; há 1 no mapa | certo (lido em 26/12): o feitiço da transformação (`SPIN851`) mata a forma humana e cria o lobisomem com o mesmo nome interno; são duas mortes |
| `playersvisible` (`61ARCHON`) | não é morte | motivo escrito |

- **Defesa de Kuldahar (IWD2, `IW6001`):** o relato procede como risco. A luta só fecha com Cedra e os sete grupos mortos, e cada grupo pede exatamente todos: 8 + 5 + 9 + 10 + 6 + 12 + 35. Um que suma sem morrer deixa `6001_Fight` em 1. **A provar em jogo.**
- **Essência de Oria (IWD2):** no arquivo, ela é ativada quando o cajado se quebra (`41HPORIA`). Falta ver em jogo.
- **Falta medir:** o resto do arquivo 7 (mandrágora, refeitório, Templo do Gelo, Shawford) e o 5 inteiro (Black Pits).

## Recompensas (P82; `DUET-RECOMPENSAS.md`, lido em 26/12/2026)
Quase tudo ali é escolha do jogador, e escolha é história: não se mexe. Os quatro casos com cara de defeito, lidos nos arquivos da `_prova-e` (nenhum jogado):
- **Caravana do Kagain (BG1): funciona.** O guia diz que está quebrada. Ao entrar na BG2800 começa um relógio de um dia; se ele chega ao corpo do rapaz a tempo, fala e paga 15 de ouro por integrante (`KagainPaid`). Só desiste com o relógio vencido. Ele anda por conta própria: ordem dada no meio do caminho atrasa.
- **Menires da Prin (SoD): os dois finais do Crommus pagam 6.000 de XP** e fecham o diário. O enigma aceito errado do relato não foi conferido.
- **Joril (IWD1):** a conversa pacífica entrega a insígnia, paga e fecha o diário. O roteiro da área paga a mesma quantia outra vez, porque a conversa não marca `JORIL_BADGE`; o IWD comprado faz igual, então fica. Soltar os escravos depende do Davin, não dele. A rendição citada no readme do Fixpack não existe como fala nesta conversa.
- **História para o Forthel August (BG1):** paga 4 em vez dos 200 prometidos, segundo o guia. Conversa não lida aqui; pelo relato é a piada do original.

## Falta medir ou jogar (travam a história: primeiro)
- IWD1_EET 35: Purvis não embosca depois da casa do Baldemar; Vaarglan some na luta e a missão se fecha; saída do Malavon; Templo de Tempus no fim.
- [IWD1_EET 36](https://github.com/The-Gate-Project/IWD1_EET/issues/36): textos trocados nos serviços de templo; besouros que se ferem sozinhos; aranhas que não saltam.
- [EE_Fixpack 270](https://github.com/Gibberlings3/EE_Fixpack/issues/270): na Herança de Bhaal, salvaguarda abaixo de 4 vira 20. Importa: ele joga na dificuldade máxima.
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

# O que cada passagem entre jogos tira da equipe (P50 e P51)

Levantado em 23/12/2026 nos roteiros da foto `eet-ANTES-iwdification` e no fonte do `iwd_eet_end`. "Provado" = visto em jogo, numa cópia.

| Passagem | O que tira | História ou perda | Situação |
|---|---|---|---|
| BG1 > SoD (`bdsodtrn`, `bd0103`) | a mochila vai ao baú do quarto no palácio (`PlayerChest00`); as coisas da Imoen, ao baú dela | história: tudo recuperável | lido; não jogado |
| SoD > BG2, equipe (`k#telbgt`, chamado por `bd6100`) | tira e destrói os Players 2 a 6, MENOS quem tem nome interno `None` | história para os recrutáveis | os 6 da equipe do Rafael têm `None` (conferido nas fichas): passam |
| SoD > BG2, itens (`k#telbgt`, `ar0602`) | TUDO de todos, e a mochila de Imoen, Jaheira e Minsc, vai ao `K#ImportContainer` da AR0602 | ser roubado é história; nunca reaver é PERDA | ver "Conserto do SoD > BG2"; o baú está em (88,76), a 69 células do chão alcançável, e nenhum outro roteiro o lê |
| SoD > BG2, o que volta | `IMPORT01` a `03` (20 itens) em três pontos da masmorra; 11 itens do SoD (`bdsodimp`) | do jogo original | a lista é por item: o resto se perde |
| SoD > BG2, ouro | vai a `K#ImportGold` (só `ar0602` cita a variável) | PERDA, provada em jogo | CONSERTADO numa cópia (4451 de 4451) |
| Ida ao IWD1 e IWD2 e VOLTA (`id0000`, `iw0000`) | `DestroyAllFragileEquipment(0)` | na ida, nada (a mochila já está no baú); na volta, TUDO o que veio do Icewind Dale | PERDA, provada em jogo em 26/12 (`provar_lista_vazia.py`: 6 itens, sobram 0; o "não destrói nada" daqui estava errado). Conserto `lib/volta_com_itens.tph`, em prova |
| Ida ao IWD, equipamento de início (`IDP1EQP` a `IDP6EQP`) | cria e veste armadura comum em cada um | RISCO: mochila cheia joga item no chão de uma área de passagem | só lido; testar com a mochila cheia |
| Volta do IWD, itens (`iwdcrti1` e `2`) | 194 linhas: bolsas (BAGH01 a 03, HOLDING), chaves, livros, a Lâmina de Aihonen, a Cimitarra das Almas | PERDA, e a bolsa deve ir com o conteúdo | CONSERTADO numa cópia, com controle |
| Volta do IWD, ouro (`idplres3`) | devolve o ouro da saga e só 10% do que se trouxe do IWD | PERDA | consertado; provado só no teste do script |
| Black Pits > BG1 (`uvbpbg1`) | nada | nada | provado em jogo (`provar_fossos.py`): equipe, níveis, abates, ouro, itens e bolsas iguais |
| BG2 > Trono (`cut100a`, `ar4000`) | o familiar: `K#FAMREM` o destrói e tira a vida extra, para ser chamado de novo na idade do Trono | PERDA pelos pedidos P229 e P236 | equipe, ficha, ouro, itens e bolsa provados em 26/12 (`provar_trono.py`, no univo-core); o familiar, só lido |

Os 2 convidados: BG2 > Trono provado em 26/12 (`provar_trono.py --convidados`, sem a `convidados.so`). Não provado: os dois na captura do SoD > BG2, e a passagem com a biblioteca. Não levantado: as saídas da equipe por diálogo.

## Conserto da volta do IWD
`ferramentas/gerar_continuidade.py --aplicar` monta `mods/univo_continuidade` (0 = itens, 1 = ouro). Entra DEPOIS do `iwd-fim`:
`./weidu --noautoupdate --no-exit-pause --skip-at-view --language 0 --force-install 0 --force-install 1 univo_continuidade/univo_continuidade.tp2`

## Conserto do SoD > BG2: componente 2 do `univo_continuidade`
A captura continua igual: a equipe acorda sem nada. Depois da cena da saída da masmorra (`CutScene01` = 5 na AR0700) o conteúdo do baú inalcançável vai para os
escombros ao lado de onde a equipe chega (baú `UVESCOMB`, 2744,906), o ouro volta, o Player1 avisa numa fala e o mapa ganha uma nota. Só acrescenta.
PROVADO numa cópia, com foto: cajado, espada, elmo, bolsa e o ouro inteiro (`provar_masmorra.py`). Não visto: bolsa CHEIA, salvar e recarregar no meio, a saída jogada
de verdade (na prova a cena final foi pulada pelo console) e a passagem desde o BD6100.
Só vale para save que ainda não entrou na AR0700. Instalar: `--force-install 2` na mesma linha dos outros dois componentes.

## Recrutáveis (P56 e P57), lido nos roteiros em 23/12
- `k#telbgt` tira os recrutáveis da equipe, mas o EET traz de volta A MESMA pessoa (`MoveGlobal`, em `EET/lib/bg2_BCS.tph`): Imoen, Jaheira e Minsc na AR0602 (Minsc também na AR0400),
  Dorn na AR0900, Edwin na AR0304, Viconia na AR1000, Neera na AR0500 (e OH6000), Rasaad na AR2000. Não são cópias novas.
  O que muda neles (diálogo, roteiros, magias `K#POR*`, itens dados) ainda não foi comparado campo a campo, nem jogado. Os itens deles vão ao mesmo baú da equipe.
- Safana não está nessa lista: falta ver o que acontece com ela.
- Os que só existem no BG1 e SoD (Kivan, Coran, Ajantis, Branwen, Yeslick, Alora, Garrick, Faldorn...) não têm versão no BG2: ir até o fim exige mod próprio ou nosso.
- Khalid e Dynaheir morrem na história original: ficam mortos; os itens deles voltam pelo baú.

## Conserto dos recrutáveis: componentes 3 e 4 do `univo_continuidade` (23/12, ~12h20)
Causa: o roteiro de cada recrutável do BG1 e de Dragonspear tem `!InPartyAllowDead(Myself)` + capítulo > 13 = `DestroySelf()`. No BG2 ele se apagava sozinho.
- **4, companheiros:** na Coroa de Cobre (AR0406), quem já andou com a equipe e está vivo aparece com a MESMA ficha e a fala de reencontro do próprio jogo (em português).
  São 22, com Garrick e Quayle (abaixo). Os 20 primeiros: Kivan, Coran, Safana, Ajantis, Branwen, Yeslick, Alora, Xan, Faldorn, Kagain, Shar-Teel, Eldoth, Xzar, Montaron, Tiax, Baeloth, Corwin, Glint, M'Khiin e Voghiln.
  O roteiro do BG1 sai deles (era ele que os apagava e que os fazia brigar). As respostas do CDTweaks 1075 que mandam às estalagens do BG1 fecham no BG2: seriam sem volta.
- **3, equipamento:** Edwin, Viconia, Dorn, Rasaad e Neera, se dispensados ANTES do BG2, perdiam tudo o que vestiam (`DestroyAllEquipment`). Agora mantêm, e ganham o que o EET já dava.
- PROVADO numa cópia, com foto (`provar_companheiros.py`, `--mkhiin`, `--edwin`): Kivan e M'Khiin na Coroa de Cobre, conversa em pt-BR, entram na equipe, XP e atributos iguais;
  mochila igual na M'Khiin. Edwin manteve tudo.
- Garrick e Quayle (23/12, à noite): o BG2 tem outra ficha com o MESMO nome interno, e a cena da Aerie pegaria a pessoa errada. Resolvido no componente 4: a ficha do BG2 passa a se chamar `UVGARRI` e `UVQUAY` por dentro, em 9 diálogos e 2 roteiros
  (`REBATIZA` no `gerar_continuidade.py`); nenhuma fala muda. PROVADO numa cópia (`provar_lote.py --grupo 5`): os 2 iguais na Coroa de Cobre. FALTA: jogar a cena da Aerie no circo com os dois na equipe. Khalid, Dynaheir e Skie: a história os mata.
- PROVADOS OS 20 numa cópia (`provar_lote.py`, 23/12 12h55), capturados na equipe: XP, níveis, vida, atributos, magias, itens com cargas, abates e inimigo mais forte iguais dentro do save, e todos na Coroa de Cobre.
  O único "difere" foi o Baeloth: perdeu 10 efeitos, [Provável] magia temporária que acabou na viagem (o relógio salta dias); não conferi a duração deles.
- Não provado: dispensados ANTES da captura (`--dispensados`), salvar e recarregar no BG2, conteúdo das bolsas, a ida ao Trono de Bhaal, a passagem inteira desde o BD6100, dispensar no BG2.
- Fica repetido: Ajantis, Coran, Safana, Tiax, Faldorn, Xzar e Montaron têm uma ponta própria no BG2, com outro nome interno. A cena original continua lá, então a pessoa pode aparecer duas vezes.

## Versão final: o que a prova dos 22 achou (23/12 ~18h45)
- Capturados NA equipe, 20 de 22 iguais; dispensados antes, 22 de 22. As duas diferenças eram defeitos de verdade:
- **35 itens únicos sumiam** (Varscona, Elmo de Balduran, Defensora, Chapéu de Bardo...): `k#telbgt.bcs`, e depois `bdsodimp.bcs` na AR0602 (11 deles), tiram da equipe para espalhar pelo BG2 como achado.
  O Chapéu de Bardo do Garrick não estava em área nenhuma do save depois da passagem. Conserto: componente 5 do `univo_continuidade`; o dono fica com o dele. Preço: no BG2 essas peças deixam de aparecer como achado (seriam as mesmas).
- **Baeloth com 54 magias por dia em vez de 6**: erro NOSSO (componente 600). O `ADD_MEMORIZED_SPELL` do WeiDU iguala as vagas às magias anotadas, e no feiticeiro anotadas = conhecidas x vagas. Conserto: componente 700 do `univo_eet`. Era o único dos 17 feiticeiros.

## A passagem inteira com a equipe criada (23/12 ~22h): BG1 > Dragonspear > BG2
- `ferramentas/provar_passagem.py` (na bateria: `provar_final.sh jogo passagem`): uma partida só, os seis do Rafael, pelos roteiros do próprio jogo (BDSODTRN, BD0103, a emboscada da BD6100, `k#telbgt`, AR0602) até os escombros da AR0700.
- RESULTADO numa cópia: mesmos seis, fichas idênticas (XP, níveis, vida, atributos, magias, efeitos, abates e inimigo mais forte), 4.411 de ouro, os itens todos (os 9 únicos que o `k#telbgt` levaria inclusive) e a bolsa com o conteúdo.
- O EET vai direto do fim do BG1 ao palácio (BD0103), sem parar na tumba da Korlasz. As mochilas estão no baú do quarto.
- Se a Imoen for aceita na masmorra com seis na equipe, o jogo abre a tela "Remover Membros da Equipe": é do original.
- Não provado aqui: abrir o baú e os escombros com o mouse (o conteúdo foi lido no save), jogar Dragonspear inteiro entre uma ponta e outra, e a ida ao Trono de Bhaal.

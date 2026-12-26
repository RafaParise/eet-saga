# Ninguém vai embora para sempre (componente 620 do `univo_eet`, 22/12/2026)

Pedido do Rafael: nenhum recrutável se perde. Regra: a FALA não muda; muda só o destino. Quem se despedia para sempre passa a esperar na estalagem
e pode ser chamado de volta (`KickedOut` = 1, o ramo que o próprio jogo usa para quem foi dispensado).

## Medida (lida do jogo instalado, `ferramentas/saidas_da_equipe.py`)
913 saídas em 127 diálogos: 325 viram inimigo, 308 vão embora, 171 ficam no lugar, 96 mudam de lugar e esperam, 8 somem, 5 são cenas. (A conta antiga,
508, só olhava parte dos arquivos.) São poucas falas distintas, repetidas uma vez por combinação de quem está na equipe.

## Feito: 110 falas de 42 pessoas (tabela em `ferramentas/gerar_espera.py`)
- BG1, térreo do Braço Amigo (bg2301, 27 lugares): quem saía por prazo vencido ou trato desfeito; as duplas (Xzar e Montaron, Minsc e Dynaheir, Eldoth e
  Skie, Khalid e Jaheira), cada um no próprio lugar; e as despedidas do romance do Dorn (`*Z`). Nesse romance sai UM companheiro, com o par dele, depois do
  duelo com o Dorn; não é a equipe inteira, como este documento dizia.
- BG2, Coroa de Cobre (ar0406): Aerie (e Haer'Dalis, quando saem juntos), Anomen, Viconia, Cernd, Dorn, Edwin, Jaheira, Keldorn, Korgan, Mazzy, Nalia,
  Neera, Rasaad (inclusive as da missão dele e a da Bodhi) e Valygar.
- `espera.d` é GERADO: mudar a tabela no `.py` e rodar `gerar_espera.py --aplicar`. Provar: `provar_univo_eet.py PASTA --so 620`.
- As 42 pessoas têm fala de volta (`KickedOut` = 1) no diálogo que o jogo usa em cada campanha (`BGDIALOG.2da` no BG1, `PDIALOG.2da` no BG2).

## O laço (defeito da 1ª etapa, achado e corrigido em 22/12)
Em 19 das 66 falas da 1ª etapa a pessoa voltaria e iria embora de novo: a saída não mexia no gatilho da despedida (prazo vencido, conversa de romance).
Kivan, Eldoth, Safana, Korgan, Aerie, Anomen, Haer'Dalis e Viconia. A prova antiga só via o destino da saída. Conserto em `FECHA`: o prazo vencido vai para mil
dias (um curto venceria enquanto ela espera) e a conversa de romance conta mais uma. Detector: `ferramentas/lacos_da_espera.py PASTA_COM_D`; a prova o roda.
Não é laço: a Nalia (192) só diz aquilo na sala do trono da fortaleza.

## Fora, de propósito
| O quê | Por quê |
|---|---|
| Reputação (`HappinessLT`) | o CDTweaks 3121 já resolve; é o caso da maior parte das duplas |
| Saídas com volta própria: Keldorn (família), Nalia (funeral), Jan (Lissa), Jaheira (101 a 104, Harpistas; 527), Cernd (filho), Edwin (dez dias), Hexxat (361 e 886 a 896), Haer'Dalis (joia) | a missão depende delas |
| Jaheira 61, 293 e 294 (maldição) | o diálogo de volta dela não tem fala enquanto a maldição dura: ficaria muda no salão |
| Hexxat 766, 767, 776 e 777 (morte da Cabrina), 750 e 785 | as de Throne of Bhaal não têm como voltar a Athkatla; 766 e 767 nenhum script abre [Provável] |
| Skie 13 | ela chama os guardas da própria casa: hostil |
| Cenas (`Cut61a`), fim do BG1 e de Dragonspear (`DestroyAllFragileEquipment`) | são o enredo |
| Throne of Bhaal (`BAERIE25`, `BANOME25`, `BVICON25`, `MAZZY25A`) | de lá não se volta a Athkatla; o lugar teria de ser outro |

## Decidido pelo Rafael (22/12): as hostis (325 saídas) ficam como no original
Quase todas são resposta a uma escolha má do jogador (massacrar inocentes, envenenar o bosque, roubar os ovos da dragoa). A pessoa diz "vou te impedir" e
ataca. Não mexer.

## 26/12/2026: o que faltava (componentes 1440 e 1450)
- O 620 ia pelo NÚMERO da fala e 15 números não pegavam nada, nem na candidata nem na final, sem aviso. O 1450 acha cada saída pela ação e pelo texto; não achou uma, a instalação para.
- 1440: Sequestro do Boo. 17 despedidas do Minsc e da Aerie; ele espera na Coroa de Cobre com o Boo, ela no circo.
- 1450: 49 falas (BG1, BG2 e Throne of Bhaal), lista em `mods/univo_eet/saidas.json`. No Trono de Bhaal o lugar é o Plano de Bolso, com a ação da dispensa do próprio jogo.
- Motivos daqui que estavam ERRADOS: Edwin "dez dias" (os roteiros começam com `False()`), Jaheira 527 (ninguém lê `JaheiraHunt`), Hexxat 361, Haer'Dalis da joia e a cena `Cut61a` (só cuida do Valygar). Todas entraram no 1450.
- Conferem: `boo_volta.py JOGO`, `gerar_saidas.py conferir JOGO` (na bateria `leitura`) e, em jogo, `provar_boo.py`.

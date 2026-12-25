# Auditoria da versão final (25/12/2026 03h51)
Gerado por `python3 ferramentas/auditar_tudo.py`. Prova em jogo só vale se foi feita numa cópia idêntica ao jogo de agora.

## Leituras: 18 de 31
| O quê | Resultado | Detalhe |
|---|---|---|
| vozes-feitico | passou |  |
| mapa-leitura | passou |  |
| telas-iwd2 | **NÃO** |  |
| corpo-volta | **NÃO** |  |
| flecha | **NÃO** |  |
| vozes | passou |  |
| racas-tabela | passou |  |
| vozes-iwd2 | passou |  |
| arsenal | passou |  |
| itens-iwd | **NÃO** |  |
| magias | passou |  |
| sons | **NÃO** |  |
| acertos | **NÃO** |  |
| criaturas-iwd | **NÃO** |  |
| kits-iwd2 | **NÃO** |  |
| recrutas | passou |  |
| lojas | passou |  |
| wiki | passou |  |
| defeitos | passou |  |
| textos | **NÃO** |  |
| retratos | passou |  |
| iwd2 | passou |  |
| campos | passou |  |
| fichas | passou |  |
| corpos-racas | **NÃO** |  |
| universo | passou |  |
| oficio | passou |  |
| unicos | passou |  |
| referencias | **NÃO** |  |
| nomes | **NÃO** |  |
| mao | **NÃO** |  |

## Comparações: 3 de 3
| O quê | Resultado | Detalhe |
|---|---|---|
| matriz mod x jogo | passou | 256 componentes, 0 celula(s) sem efeito e sem motivo, em 0 componente(s) |
| versão modificada dele | passou | 138 componentes dele: 138 presentes ou com motivo, 0 sem |
| só acréscimo na história | passou | 4715 dialogos de antes conferidos; 0 coisa(s) original(is) mudada(s) |

## Provas em jogo: 38 de 46
| O quê | Resultado | Detalhe |
|---|---|---|
| mapa | passou |  |
| racas | passou |  |
| paladino | **NÃO** |  |
| kits-jogo | **NÃO** |  |
| dominios | **NÃO** |  |
| subraca | passou |  |
| hla | passou |  |
| objetos | passou |  |
| classes | passou |  |
| unidas | passou |  |
| pericias | passou |  |
| tela | passou |  |
| cancelar | passou |  |
| arma | passou |  |
| reforma | passou |  |
| lote | passou |  |
| dispensados | passou |  |
| passagem | passou |  |
| semkit | passou |  |
| familiar | passou |  |
| convite | passou |  |
| compra | passou |  |
| soltos | passou |  |
| guia | passou |  |
| avisos | passou |  |
| viagem | passou |  |
| viagem2 | passou |  |
| vale2 | passou |  |
| fossos | passou |  |
| fimdovale | passou |  |
| trono | passou |  |
| arca | passou |  |
| volta | passou |  |
| falas | passou |  |
| espera | passou |  |
| magia_iwd | passou |  |
| edicao | passou |  |
| som | passou |  |
| quadros | passou |  |
| surtos | **NÃO** |  |
| formas | **NÃO** |  |
| progressao | passou |  |
| duplas | **NÃO** |  |
| corpos | passou |  |
| racas-jogo | **NÃO** |  |
| corpo-fica | **NÃO** |  |

## Pedidos: 78 de 159 prontos
| Pedido | Estado | Prova |
|---|---|---|
| P1 | pronto | {'quando': '2026-12-23 22:49', 'como': 'bash ferramentas/provar_final.sh vale passagem && python3 ferramentas/provar_campanhas.py ~/Jogos/EET-iwd/eet ~/.cache/eet-final/campanhas --so-comparar', 'cmd' |
| P2 | pronto | {'quando': '2026-12-23 19:34', 'como': 'python3 ferramentas/provar_campanhas.py ~/Jogos/EET-iwd/eet ~/.cache/eet-final/campanhas-iwd iwd1 iwd2', 'cmd': True} |
| P3 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale viagem viagem2', 'cmd': True} |
| P4 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale viagem viagem2', 'cmd': True} |
| P5 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale fossos', 'cmd': True} |
| P6 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale fossos', 'cmd': True} |
| P7 | pronto | {'quando': '2026-12-23 21:18', 'como': 'python3 ferramentas/provar_arsenal.py ~/Jogos/EET-iwd/eet ~/.cache/eet-final/arsenal-final', 'cmd': True} |
| P8 | pronto | {'quando': '2026-12-23 21:56', 'como': 'python3 ferramentas/mapa.py ~/Jogos/EET-iwd/eet --conferir && bash ferramentas/provar_final.sh vale mapa', 'cmd': True} |
| P9 | copia | IWD1 provado com foto numa cópia; som nunca ouvido |
| P10 | pronto | {'quando': '2026-12-24 11:56', 'como': 'python3 ferramentas/vozes_iwd2.py --conferir ~/Jogos/EET-iwd/eet', 'cmd': True} |
| P11 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale falas', 'cmd': True} |
| P12 | pronto | {'quando': '2026-12-23 21:28', 'como': 'bash ferramentas/provar_final.sh vale hla', 'cmd': True} |
| P13 | pronto | {'quando': '2026-12-23 21:28', 'como': 'bash ferramentas/provar_final.sh vale hla', 'cmd': True} |
| P14 | pronto | {'quando': '2026-12-24 02:00', 'como': "bash -c 'cd ~/Jogos/_fotos-provas/interface && for f in menu importar inventario ficha diario mapa; do test -s $f.png // exit 1; done'", 'cmd': True} |
| P15 | pronto | {'quando': '2026-12-24 02:00', 'como': "bash -c 'test -s ~/Jogos/_fotos-provas/abertura/logo.png && grep -q ^0 ~/Jogos/_fotos-provas/abertura.saida'", 'cmd': True} |
| P16 | pronto | {'quando': '2026-12-23 19:16', 'como': 'python3 ferramentas/vozes_feitico.py ~/Jogos/EET-iwd/eet --conferir', 'cmd': True} |
| P17 | pronto | {'quando': '2026-12-24 03:33', 'como': 'bash ferramentas/provar_final.sh vale magia_iwd', 'cmd': True} |
| P18 | pronto | {'quando': '2026-12-24 02:15', 'como': 'python3 ferramentas/comparar_versao_dele.py ~/Jogos/EET-iwd/eet', 'cmd': True} |
| P19 | pronto | {'quando': '2026-12-24 09:04', 'como': 'python3 ferramentas/traduzir_local.py ~/Jogos/EET-iwd/eet conferir && python3 ferramentas/corrigir_textos.py ~/Jogos/EET-iwd/eet - |
| P20 | pronto | {'quando': '2026-12-24 04:31', 'como': 'bash ferramentas/provar_final.sh vale quadros', 'cmd': True} |
| P21 | pronto | {'quando': '2026-12-24 02:34', 'como': 'test -s docs/MODS-VERSAO-FINAL.md', 'cmd': True} |
| P22 | pronto | {'quando': '2026-12-24 02:15', 'como': 'bash -c \'! grep -q "/ aberto" docs/PONTAS-SOLTAS.md && python3 ferramentas/defeitos.py ~/Jogos/EET-iwd/eet --conferir\'', 'cmd': True} |
| P23 | pronto | {'quando': '2026-12-23 23:28', 'como': 'bash ferramentas/provar_final.sh vale hora', 'cmd': True} |
| P24 | pronto | {'quando': '2026-12-23 22:01', 'como': "grep -q 'EET-iwd' memoria/crashes/20261223-220140-51573.md && systemctl --user is-active -q eet-crash.path", 'cmd': True} |
| P25 | fazendo | '3 - A enquanto tiverem missao depois vai para pousada' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)): vao os livres mais Kivan, Coran, Eldoth e Faldorn; quem tem missao no lug |
| P26 | pronto | {'quando': '2026-12-24 01:35', 'como': 'python3 ferramentas/medir_recrutaveis.py ~/Jogos/EET-iwd/eet', 'cmd': True} |
| P27 | pronto | {'quando': '2026-12-23 19:32', 'como': 'python3 ferramentas/lojas_itens.py ~/Jogos/EET-iwd/eet --conferir', 'cmd': True} |
| P28 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale compra', 'cmd': True} |
| P29 | pronto | {'quando': '2026-12-24 03:33', 'como': 'bash ferramentas/provar_final.sh vale guia', 'cmd': True} |
| P30 | pronto | {'quando': '2026-12-24 03:33', 'como': 'bash ferramentas/provar_final.sh vale avisos fimdovale', 'cmd': True} |
| P31 | pronto | {'quando': '2026-12-24 02:34', 'como': 'python3 ferramentas/so_acrescimo.py ~/Jogos/EET-iwd/eet --antes ~/Jogos/EET-iwd/_fotos/eet-ANTES-eet-end-20261223-164700', 'cmd':  |
| P32 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale volta', 'cmd': True} |
| P33 | pronto | {'quando': '2026-12-24 00:13', 'como': 'bash ferramentas/provar_final.sh vale convite', 'cmd': True} |
| P34 | pronto | {'quando': '2026-12-23 23:36', 'como': 'bash ferramentas/provar_final.sh vale familiar', 'cmd': True} |
| P35 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale espera', 'cmd': True} |
| P36 | pronto | {'quando': '2026-12-23 21:57', 'como': 'bash ferramentas/provar_final.sh vale subraca racas', 'cmd': True} |
| P37 | pronto | {'quando': '2026-12-24 01:35', 'como': 'python3 ferramentas/conferir_magias.py ~/Jogos/EET-iwd/eet', 'cmd': True} |
| P38 | pronto | {'quando': '2026-12-23 19:52', 'como': 'python3 ferramentas/provar_equipe.py ~/Jogos/EET-iwd/eet ~/.cache/eet-final/equipe --so-comparar', 'cmd': True} |
| P39 | pronto | {'quando': '2026-12-23 19:53', 'como': 'python3 ferramentas/retratos.py ~/Jogos/EET-iwd/eet --conferir && python3 ferramentas/provar_equipe.py ~/Jogos/EET-iwd/eet /home/R |
| P40 | pronto | {'quando': '2026-12-23 19:16', 'como': 'python3 ferramentas/retratos.py ~/Jogos/EET-iwd/eet --conferir', 'cmd': True} |
| P41 | pronto | {'quando': '2026-12-23 19:16', 'como': 'python3 ferramentas/retratos.py ~/Jogos/EET-iwd/eet --conferir', 'cmd': True} |
| P42 | espera | depois do PC, ordem dele; antes, medir espaço e versão do motor do A12 |
| P43 | pronto | {'quando': '2026-12-24 03:28', 'como': 'python3 ferramentas/provar_dele.py', 'cmd': True} |
| P44 | espera | perguntado de novo em 24/12 (em que jogo e cena, 23/12 1h09); ele nao respondeu |
| P45 | pronto | {'quando': '2026-12-24 09:04', 'como': 'test -s docs/DUET-ACHADOS-20261223.md && bash ferramentas/provar_final.sh vale fossos avisos convite mapa passagem', 'cmd': True} |
| P46 | pronto | {'quando': '2026-12-24 03:33', 'como': 'python3 ferramentas/campos_fichas.py ~/Jogos/EET-iwd/eet --conferir', 'cmd': True} |
| P47 | pronto | {'quando': '2026-12-24 03:33', 'como': 'bash ferramentas/provar_final.sh vale edicao', 'cmd': True} |
| P48 | pronto | {'quando': '2026-12-24 02:34', 'como': 'bash -c \'for m in IWD1_EET IWD2_EET ITENS_IWD IWD_EET-PARTY-BANTER; do grep -q "^~$m/" ~/Jogos/EET-iwd/eet/WeiDU.log // exit 1; done; grep -q "F |
| P49 | fazendo | triagem de TODOS os mods em docs/RECRUTAVEIS-TODOS.md (112 sim, 20 a converter, 290 nao, cada um com motivo; pela ficha da lista, nenhum instalador lido); nada instalado. Instalar exige remontar da fo |
| P50 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale fossos passagem trono viagem viagem2', 'cmd': True} |
| P51 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale fossos passagem trono viagem viagem2 arca', 'cmd': True} |
| P52 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale arca trono', 'cmd': True} |
| P53 | pronto | {'quando': '2026-12-24 02:15', 'como': "bash -c 'python3 ferramentas/matriz_mods.py ~/Jogos/EET-iwd/eet --md docs/MATRIZ-MODS.md && ! grep -q aberto docs/MATRIZ-MODS.md'", 'cmd': True} |
| P54 | pronto | {'quando': '2026-12-24 01:35', 'como': 'python3 ferramentas/universo.py ~/Jogos/EET-iwd/eet --conferir', 'cmd': True} |
| P55 | pronto | {'quando': '2026-12-24 09:04', 'como': 'python3 ferramentas/auditar_tudo.py', 'cmd': True} |
| P56 | pronto | {'quando': '2026-12-24 02:32', 'como': 'bash ferramentas/provar_final.sh vale passagem lote trono viagem viagem2', 'cmd': True} |
| P57 | pronto | {'quando': '2026-12-24 03:33', 'como': 'bash ferramentas/provar_final.sh vale trono lote', 'cmd': True} |
| P58 | pronto | {'quando': '2026-12-24 02:04', 'como': "bash -c 'python3 ferramentas/auditar_fichas.py ~/Jogos/EET-iwd/eet >/dev/null && test -s ~/Jogos/_fotos-provas/grupos/iwd.png'", 'cmd': True} |
| P59 | pronto | {'quando': '2026-12-23 19:22', 'como': 'python3 ferramentas/auditar_fichas.py ~/Jogos/EET-iwd/eet && python3 ferramentas/gerar_objetos.py ~/Jogos/EET-iwd/eet --conferir', |
| P60 | pronto | {'quando': '2026-12-23 21:52', 'como': 'python3 ferramentas/auditar_fichas.py ~/Jogos/EET-iwd/eet', 'cmd': True} |
| P61 | pronto | {'quando': '2026-12-24 01:35', 'como': 'python3 ferramentas/defeitos.py ~/Jogos/EET-iwd/eet --conferir', 'cmd': True} |
| P62 | pronto | {'quando': '2026-12-24 03:33', 'como': 'bash ferramentas/provar_final.sh vale soltos', 'cmd': True} |
| P63 | pronto | {'quando': '2026-12-24 03:33', 'como': 'bash ferramentas/provar_final.sh vale soltos', 'cmd': True} |
| P64 | pronto | {'quando': '2026-12-24 03:33', 'como': 'python3 ferramentas/fichas_wiki.py ~/Jogos/EET-iwd/eet --conferir', 'cmd': True} |
| P65 | pronto | {'quando': '2026-12-23 23:36', 'como': 'bash ferramentas/provar_final.sh vale unidas semkit', 'cmd': True} |
| P66 | pronto | {'quando': '2026-12-23 22:33', 'como': 'test -s docs/CLASSES-TABELA.md && bash ferramentas/provar_final.sh vale classes', 'cmd': True} |
| P67 | pronto | {'quando': '2026-12-23 21:28', 'como': 'bash ferramentas/provar_final.sh vale pericias cancelar', 'cmd': True} |
| P68 | pronto | {'quando': '2026-12-23 21:28', 'como': 'bash ferramentas/provar_final.sh vale tela arma', 'cmd': True} |
| P69 | pronto | {'quando': '2026-12-23 21:28', 'como': 'bash ferramentas/provar_final.sh vale tela cancelar', 'cmd': True} |
| P70 | pronto | {'quando': '2026-12-23 21:28', 'como': 'bash ferramentas/provar_final.sh vale racas && python3 ferramentas/conferir_racas.py ~/Jogos/EET-iwd/eet', 'cmd': True} |
| P71 | pronto | {'quando': '2026-12-23 21:42', 'como': 'python3 -c "from pathlib import Path; b=(Path.home()/\'Jogos/EET-iwd/eet/characters/OGBERSER.chr\').read_bytes(); raise SystemExit(b.count(b\'T-HAMM03\')!=2)" & |
| P72 | pronto | {'quando': '2026-12-23 21:42', 'como': "grep -q '^digital()' ferramentas/provar_final.sh && ! bash ferramentas/provar_final.sh vale prova-que-nao-existe", 'cmd': True} |
| P73 | pronto | {'quando': '2026-12-23 21:42', 'como': 'test ! -e ~/.gradle/caches/8.10.2', 'cmd': True} |
| P74 | pronto | {'quando': '2026-12-24 01:56', 'como': "bash -c 'python3 ~/Projetos/univo-telemetria/scripts/tokens.py relatorio --dias 1 --projeto eet / grep -q US && grep -q 29% docs/ECONOMIA-TOKENS.md'", 'cmd': Tr |
| P75 | pronto | {'quando': '2026-12-24 11:56', 'como': "grep -q 'tudo passou' ~/.cache/eet-final/TUDO.txt", 'cmd': True} |
| P76 | pronto | {'quando': '2026-12-24 11:59', 'como': "grep -q '34 mods, 256 componentes escolhidos' docs/COMPONENTES-INSTALADOS.txt", 'cmd': True} |
| P77 | pronto | {'quando': '2026-12-24 12:24', 'como': 'Rafael: certo pode tentar instalar todos os mods de personagens aqueles que conseguir', 'cmd': False} |
| P78 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P79 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P80 | aberto | 24/12: programa e teste prontos (asterisco.py); hoje 0 recrutavel de mod no jogo; so se aplica depois do P78 e do P79 |
| P81 | aberto |  |
| P82 | aberto |  |
| P83 | fazendo | 24/12: na copia _prova-iwd2ui, com foto: HUD, inventario, ficha, magias, contingencia, diario, guia, mapas, recipiente, dialogo, carregar, gravar, capitulo, loja, todas as opcoes e a criacao de person |
| P84 | aberto |  |
| P85 | pronto | {'quando': '2026-12-24 12:35', 'como': 'python3 ferramentas/interface_classica.py conferir ~/Jogos/EET-iwd/eet && python3 ferramentas/test_interface_classica.py', 'cmd': True} |
| P86 | aberto |  |
| P87 | aberto |  |
| P88 | pronto | {'quando': '2026-12-24 12:35', 'como': 'test -s docs/COMO-FUNCIONA-O-IWD2.md', 'cmd': True} |
| P89 | aberto |  |
| P90 | aberto |  |
| P91 | aberto |  |
| P92 | pronto | {'quando': '2026-12-24 13:48', 'como': 'Rafael: vamos adicionar todos os kits e o que não tem sempre mais', 'cmd': False} |
| P93 | fazendo | 25/12: na copia, as 48 magias novas lancadas em jogo, 126 de 126 casos certos; falta nova aprendida por pergaminho e uvmmon7 no livro do clerigo; nada na versao final |
| P94 | aberto |  |
| P95 | copia | 24/12 23h53: kits_saga.py em 0; os 15 kits do IWD2 criados na tela com foto (provar_dominios_jogo.py, na bateria como dominios); falta so a versao final |
| P96 | fazendo | 25/12, na cópia: kits (970) e domínios (980) provados em jogo com foto, inclusive a escolha e o lançamento. Faltam: alto nível, armas das formas e versão final |
| P97 | fazendo | 24/12 23h36, na copia: lista com os 6 no topo, foto de cada um em jogo e no inventario, provar_equipe.py em 0 contra a ficha pronta (cores, pericias, magias, biografia); falta comparar animacao e equi |
| P98 | fazendo | 24/12 (7): janela pronta e provada na copia _prova-iwd2ui: escolher na criacao, com nome e boneco. Falta docs com todas as animacoes e a versao final |
| P99 | fazendo | 24/12 noite: na copia, prontos e lista da criacao em 0 (33 arquivos); faltam 149 rostos repetidos entre personagens (decisao dele) e a foto em jogo |
| P100 | copia | 24/12: na copia _prova-iwd2ui, com foto: carregar, gravar, todas as opcoes, capitulo, menu inicial, criacao, importar e loja em pedra. Falta foto de campanha e multijogador, o aviso do diario (moldura |
| P101 | fazendo | 24/12 (7): janela pronta e provada na copia _prova-iwd2ui: lista por raca com as formas do manto, foto de cinco. Falta docs com cada modelo e a versao final |
| P102 | copia | 24/12 (7): janela pronta e provada na copia _prova-iwd2ui: as sete cores escolhidas na criacao chegaram a ficha gravada. Falta a versao final |
| P103 | copia | 24/12 (8): dois guerreiros criados do zero na mesma equipe, classico do BG1 e novo, lado a lado em foto (iwd2ui-grupo). Falta a versao final |
| P104 | aberto |  |
| P105 | aberto |  |
| P106 | aberto |  |
| P107 | aberto |  |
| P108 | copia | 24/12 23h: na cópia, nomes.py em 0 (16 nomes acertados, 5 inventados recusados com motivo, 1 descrição de escudo, a da faixa de cabelo e a das balas); falta a final |
| P109 | aberto |  |
| P110 | fazendo | 24/12 (7): janela pronta e provada na copia _prova-iwd2ui: a mesma janela abre pelos quadrados de cor do inventario, em qualquer jogo; modelo e cor trocados e gravados. Falta a versao final |
| P111 | copia | 24/12 noite: as nove racas do livro na criacao, na copia; cada uma criada clicando, com foto (racas-novas/criacao.png) e save conferido; provar_racas_novas.py em 0; falta levar a final |
| P112 | fazendo | 24/12 noite: na copia, nove racas na criacao iguais ao livro; o corpo agora volta depois de ressuscitar e de entrar em Dragonspear (componente 3); falta corpo de armadura completa no mapa (nivel4.patc |
| P113 | copia | 24/12 (8): tres magos com o MESMO manto e tres aparencias; anao, halfling e gnomo com touca em foto. Falta a versao final |
| P114 | copia | 24/12 (7): janela pronta e provada na copia _prova-iwd2ui: 256 quadrados por parte, boneco pintado na hora em quatro armaduras; ficha gravada com as cores da previa. Falta a versao final |
| P115 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P116 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P117 | aberto |  |
| P118 | aberto |  |
| P119 | fazendo | 24/12 23h23, na copia: nove racas com figura propria, corpos_racas.py em 0, mapa e inventario olhados. Faltam: foto de todas as racas juntas, gnomo ao lado do anao, versao final |
| P120 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P121 | aberto |  |
| P122 | aberto |  |
| P123 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P124 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P125 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P126 | aberto |  |
| P127 | aberto |  |
| P128 | copia | 24/12: provado na copia _prova-iwd2ui (provar_rupert.py 0, fotos em _fotos-provas/rupert). Falta a versao final e o Rupert do BG2 e ToB em jogo |
| P129 | aberto |  |
| P130 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P131 | copia | 24/12: provado na copia _prova-iwd2ui (provar_rupert.py 0, fotos em _fotos-provas/rupert). Falta a versao final e o Rupert do BG2 e ToB em jogo |
| P132 | copia | 24/12: provado na copia _prova-iwd2ui (provar_rupert.py 0, fotos em _fotos-provas/rupert). Falta a versao final e o Rupert do BG2 e ToB em jogo |
| P133 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P134 | fazendo | 24/12 noite: as nove racas novas com corpo proprio, equipamento a vista e figura, nos dois sexos, instaladas na copia e provadas em luta; falta a final e escolher na criacao |
| P135 | pronto | {'quando': '2026-12-24 17:19', 'como': 'python3 ferramentas/guardar_pedidos.py --conferir', 'cmd': True} |
| P136 | pronto | {'quando': '2026-12-24 17:35', 'como': 'test "$(readlink -f "$HOME/Projetos/Enhanced Edition Trilogy (EET)")" = "$(pwd -P)" && test "$(stat -c %d .)" = "$(stat -c %d "$HOME")" && test -z "$(find "$HOM |
| P137 | pronto | {'quando': '2026-12-24 17:46', 'como': 'python3 ferramentas/abrir_projeto.py / grep -q "ja ha conversa aberta na pasta nova" && test -f ~/.local/share/applications/continuar-eet.desktop && python3 fer |
| P138 | fazendo | 24/12 noite: na copia, 76 textos certos, 181 itens do IWD com os numeros do original (docs/ITENS-DO-IWD.md), auditoria de feiticos com 1 achado (CDDETECT). Faltam 134 numeros de item em duvida, as cri |
| P139 | fazendo | 24/12: tabelas e subida conferidas (P141); falta uso de cada poder em jogo e as magias (P138) |
| P140 | copia | 24/12: as 49 classes duplas (todas as origens com kit) sobem e trocam de classe no jogo com 0 diferenca das tabelas; defeito 640 (virar patrulheiro fechava a tela) consertado na copia, falta levar a f |
| P141 | copia | 24/12: as 71 classes, kits e multiclasses sobem a 5, 10, 20 e 40 no jogo com 0 diferenca das tabelas (provar_progressao.py, 15 grupos); 0 defeito nas tabelas da final |
| P142 | aberto |  |
| P143 | fazendo | 24/12 noite: femininos de todas as racas novas na copia, provados em jogo; a figura de inventario da lobisomem femea e fixa no motor (so pela interface) |
| P144 | fazendo | 24/12 noite: macho e femea em jogo na copia, criatura e transformacao, corpos diferentes; falta a final e a figura do inventario da femea |
| P145 | copia | 24/12: 31 transformacoes do jogador, ida e volta, 0 sobra (docs/TRANSFORMACOES.md) |
| P146 | copia | 24/12: 54 magias de surto forcadas em jogo (docs/MAGIA-DESVAIRADA.md): so a linha 98 deixa tres cores trocadas, e a janela de cores devolve; a 72 petrifica e tira da equipe (regra do motor) |
| P147 | fora | VERSAO 2, por decisao dele, NAO cancelado: '2 sim' a pergunta 'vao para a versao 2 os 9 pedidos grandes, P78 e P79?' (Rafael, 24/12 23h53, na conversa do univo-core (frase conferida la)). Lista em mem |
| P148 | fazendo | 24/12: auditoria_unica.py roda 72 conferencias em 26 s e responde por pedido; hoje 25 reprovam ou faltam provar (docs/AUDITORIA-UNICA-RESULTADO.md) |
| P149 | copia | 24/12 23h: na cópia, 663 criaturas e as 38 armas com os números do original; os dois --conferir em 0; goblin, remorhaz e Belhifet lutaram e a ficha viva no save bate (provar_criaturas_iwd.py); falta a |
| P150 | aberto |  |
| P151 | aberto |  |
| P152 | fazendo | 25/12: docs/MAGIAS-IGUAIS.md pronto (261 magias); falta citar para ele e gerar de novo depois do P93 |
| P153 | aberto | 25/12: lista do univo-core recebida (FEITICOS-IGUAIS-E-ESCONDIDOS.md); resposta dele relatada: manter todos; falta conferir a lista e o programa aqui |
| P154 | copia | 25/12: componente 985 na _prova-iwd2ui: 120 textos, 8 pergaminhos, 5 arquivos e as 21 sub-racas (auditar_subracas.py em 0). texto_efeito.py: 0 texto e 0 arquivo por corrigir; sobra so o sppr419, que e |
| P155 | copia | 25/12: componente 977 na _prova-iwd2ui: 7 copias em numero livre + Porta Dimensional, Escuridao e Luzes Dancantes. docs/FEITICOS-OCULTOS.md: 685 fora de alcance, todos com destino (programa em 0). Tra |
| P156 | copia | 25/12: 9 pergaminhos a venda nos seis jogos (gerar_ocultos.py --conferir em 0); no jogo, os 9 comprados na loja do Orrick, copiados para o livro e memorizados, e Invocar Vaca lancada do livro (provar_ |
| P157 | copia | 25/12: iwd2_ui instalado na _prova-iwd2ui; opcoes_motor.py --conferir em 0 (215 opcoes, 0 ocultas); fotos da pagina na partida e no menu inicial; uma opcao mudada, gravada pelo Sair e relida ao reabri |
| P158 | copia | 25/12: circulo visto e MEDIDO em jogo na _prova-iwd2ui (provar_mira.py saida 0): Bola de Fogo 257 contra 256 do projetil, SPWI628 122 contra 120, SPWI712 201 contra 200; cone da SPWI806 visto; fotos e |
| P159 | fazendo | 25/12: na copia, console aberto com foto e opcoes na pagina; falta a partida de prova sem queda com elas ligadas |

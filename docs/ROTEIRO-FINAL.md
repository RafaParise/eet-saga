# Da cópia à versão final da EET (roteiro e simulação, 24/12/2026)

Escrito pelo univo-core só lendo: `~/Jogos/_leitura-24dez` (congelada às 19h46) contra `~/Jogos/EET-iwd/eet`. Quem aplica é a sessão da EET.

**Recomendação: trocar a pasta pela cópia provada. Não reinstalar na final.**

| | Trocar a pasta | Reinstalar na final |
|---|---|---|
| O que ele joga | os mesmos bytes que passaram nas provas | uma montagem nova, que teria de ser provada de novo |
| Tempo com a final parada | menos de 1 s (duas trocas de nome) | os quatro instaladores (a parte das aparências já levou 6 min 25 s) |
| Conserto do patrulheiro (640) | já vem junto | pelo WeiDU mexeria nos 32 componentes instalados depois do 640; o caminho seria copiar 2 arquivos à mão |
| Voltar atrás | duas trocas de nome | desinstalar quatro componentes |
| Disco | +911 MB medidos para duas cópias (reflink); há 174 GB livres | parecido |

## O que difere hoje, por conteúdo
- 163.838 arquivos iguais. **Nada da final falta na cópia**: os 719 que pareciam faltar são os mesmos com maiúscula trocada no nome.
- 114 mudaram com o mesmo nome: 93 artes da interface; `ui.menu`; as 4 conversas do Rupert; `dialog.tlk` e `dialogf.tlk`; `chitin.key`; `WeiDU.log`; `animate.ids`, `race.ids`, `splstate.ids`;
  `BGRACTXT.2DA` e `SODRACE.2DA`; `baldur.bcs` e `baldur25.bcs`; 3 criaturas lobisomem; e `m_uvdupl.lua` com o `duplatela.lua` (o conserto do patrulheiro, igual ao do projeto).
- 34.694 são novos de verdade: as pastas `univo_aparencia` e `iwd2_ui`, seis BIFs e as famílias `UV*`, `UI2*`, `M_UV*` e INI de animação. Os dois de nome comum (`CBUTT.BAM`, `GUISCRP.BAM`) são arte do iwd2_ui.
- `WeiDU.log`: os mesmos 256 componentes na mesma ordem, mais 5 no fim (iwd2_ui 0; univo_aparencia 0, 1, 2 e 3; o 3 devolve o corpo a quem ressuscita).
- Textos: 305.827 viram 305.848. Os antigos ficam no mesmo número; só 42 mudaram de conteúdo (os dois primeiros que li são as correções de número).
- Nenhum arquivo de texto da cópia guarda o caminho `_prova-iwd2ui`. Nenhum gancho de prova achado no `ui.menu`.

## Efeito nos saves dele
- **Hoje não há save dele na EET**: a pasta `~/.local/share/Baldur's Gate - Enhanced Edition Trilogy/save` só tem `saves.tra` e `saves.txt`, do instalador. A troca não toca nela nem no `Baldur.lua`.
- Save feito na final de agora deve abrir na nova: números de texto preservados e nenhum arquivo removido. [Provável: conferido por arquivo, não abri save.] Área já visitada guarda as criaturas como eram (lobisomens de lá não mudam de corpo).
- **Sem volta garantida:** save feito DEPOIS da troca pode ter raça nova, corpo novo ou tinta `UVT*`, que a pasta antiga não conhece. Desfazer vale até ele começar a gravar a saga na nova.

## O portão: 42 provas em jogo que ainda não valem
Às 20h40 a lista da candidata tinha 42 provas: as 36 antigas e as 6 que vocês acabaram de pôr. As 36 de `provar_final.sh` registradas têm a impressão digital da final de AGORA (`e7bc20e9...`). Nenhuma foi registrada com a interface nova.
**Risco:** várias clicam em posição fixa da LeUI (`foto_jogo.CRIAR`, `APARENCIA`, `FICHA`; `provar_mapa` clica 40,91 e 640,36; `racas`, `lote`, `campanhas`, `subraca`, `volta`). Se uma cair, olhar a foto antes de culpar o jogo: pode ser só o botão que mudou de lugar.
Na última bateria elas ocuparam das 11h01 às 11h55, uma de cada vez.

## Antes de congelar (24/12 21h40, combinado com a sessão da EET, que aplica)
**Já na cópia (dito pela sessão da EET, 24/12, depois das 22h40; não conferi):** nível 4, `CHMW4A6`, flecha na corda, tintas, os 3 ícones e os lobos. Para refazer: `bash ferramentas/refazer_aparencia.sh COPIA` (~12 min, em `systemd-run`, sem limite de tempo; só aceita pasta `_prova*`; saída 0 = instalado e conferido).
A flecha agora sai da própria montagem: não copiar mais os 52 BAMs à mão.
**Já na cópia também (sessão da EET, 24/12 22h40; não conferi):** P149, criaturas e as 38 armas de monstro juntas: 663 criaturas, os dois `--conferir` em 0; em jogo, goblin, remorhaz e Belhifet com a ficha do original no save. O `criaturas_originais.py` mora agora em `ferramentas/` da EET e está no portão. O `univo_eet` ganhou o componente 960 (as Balas Atordoantes nas 6 lojas onde faltavam).
**Se a cópia for refeita do zero**, depois do WeiDU, todos com `--aplicar` e NESTA ordem: `corrigir_textos.py`, `itens_do_iwd.py`, `criaturas_originais.py`, `acertos_fichas.py`. Itens e criaturas do IWD vão SEMPRE juntos.
**`univo_vidente` (P286 a P288), por último:** entra com `python3 ~/Projetos/univo-core/entregas-eet/luth_na_copia.py` (ler o uso no cabeçalho), que refaz a tabela dos livros depois do mod. Por outro caminho: `python3 ferramentas/livros_da_saga.py COPIA --montar PASTA_VAZIA`, copiar o `m_uvlivd.lua` dela por cima do que está no `override` e `--conferir` em 0. Sem isso 16 páginas do mago caem no livro errado do diário (medido na leva 16, 30/12/2026).
**Falta antes de congelar:** ver em jogo a Proteção contra o Mal do paladino tocando OUTRO personagem; as figuras do P119 (`corpos_racas.py` ainda sai 1 e não está no portão).
Sem resposta da EET se já entraram: `provar_corpos.py` com o caso g, `tinta_original.tph` e os cliques de `CLIQUES-FIXOS.md` (o Carregar, 982,122, já está trocado e provado em jogo).
Entregues às 22h15, sem resposta da EET ainda: `golpes_variados.tph` (P118; INCLUDE depois do `cdtweaks` 60 e de todo mod de arma) e `tinta_do_texto.tph` (P121, 8 itens desde 24/12 23h; o de 4 itens que já tiver entrado sai antes; depois do `tinta_original.tph`).
Se o `tinta_original.tph` já entrou, não refazer por causa da versão nova: ela só acrescenta o BLUN13 e dispensa SW2H02, SW2H08 e SW2H20, que já ficavam perto da cor.
`cor_que_segura.tph` (P127, `ia/pc/entregas-eet`, 20 itens cuja cor vence na hora; provado em miniatura): depois de todo mod de itens e do `tinta_original.tph`; portão `aceita_tinta.py $C --originais` (os jogos comprados) em 0.
`kits_iwd2.tph` (P96, da a12, `aparelhos/a12/entregas-eet`; li inteiro e repeti a prova no WeiDU em miniatura: 0 erros; NADA visto em jogo): componente do `univo_eet` depois do 760; os 9 ícones saem do IWD2 dele com `provar_kits_iwd2.py --icones PASTA`.
`dominios_iwd2.tph` (P96, 2º remendo da a12, mesma pasta; li inteiro e repeti a prova em 24/12 23h34: 0 erros, 78 menus, 52 cópias; NADA visto em jogo): DEPOIS do `kits_iwd2.tph` e entre os últimos, porque põe proteção em 161 magias, itens e criaturas, e mod posterior não conheceria as cópias.
Os pares se geram NA HORA, com os mods anteriores já instalados: `bash ferramentas/instalar_na_prova.sh $C 980` gera os pares e instala (componente 980 do `univo_eet`; no `instalar_mods.py` é o último passo).
Se magia do P93 for criada depois, gerar de novo e reinstalar (21 das 162 ainda não existem; Talos 3, Helm 17 e Bane 17 ficam sem menu).
Portão dos dois: `kits_iwd2.py $C` sai 0. Personagem já criado não ganha os poderes: provar com clérigo novo. Em jogo: Ilmater nível 1 abre a escolha; Talos nível 11, Cadeia de Raios com a força do nível 11.
Emoção (`uvw411`, Bane e Mask) dorme 54 s em qualquer nível, com ícones de até 132 s: o efeito 146 com parâmetro 0 pega sempre a 1ª forma da `spwi411b`. Vem da magia original e vale igual para mago (lido no executável, não visto em jogo); não é defeito do remendo.
`simbolos.patch` (P107, `ia/paridade/entregas-eet/simbolos`): aplicar no `gerar_aparencias.py` ANTES de refazer a aparência; sem ele o EEKeeper mostra 172 aparências como número. Portão: `catalogo.py $C --conferir` em 0.
Defeito a decidir pela EET: a tinta paga ao Rupert some quando a pessoa morre ("quando" 1 em vez de 9); conserto proposto em `ia/pc/entregas-eet/TINTA-NOS-ITENS.md`, falta ver em jogo.
Portões de leitura novos no passo 2: `golpes_variados.py` em 0 (com o remendo aplicado); `cobertura_bonecos.py` sem linha CORPO (ia/paridade/entregas-eet) (nem CORPO VAZIO sem motivo), `mao_e_arma.py` em 0 e `flecha_na_corda.py` sem `--saida` em 0 (ia/pc/entregas-eet).

## Passos
Na pasta do projeto; `C=~/Jogos/EET-iwd/eet-candidata`.
1. Terminar o "não provado" do bloco 13, fechar os jogos e congelar:
   `cp -a --reflink=always ~/Jogos/_prova-iwd2ui $C` (24 s aqui, e pesa no disco: são 165 mil arquivos; fazer sem partida rodando, e o mesmo ao apagar cópia). Daqui em diante ninguém mexe em `$C`; se algo mudar, recomeçar daqui.
2. Leitura: `JOGO=$C bash ferramentas/provar_final.sh leitura`, e:
   `python3 ferramentas/iwd2_ui.py conferir $C`; o mesmo com `gerar_aparencias.py`, `gerar_tintas.py` e `gerar_racas.py`; `so_acrescimo.py $C --antes ~/Jogos/EET-iwd/eet`; `auditar_progressao.py $C`.
   Ensaiei as 25 na cópia congelada: **24 em 0**. A que sai 1 é `iwd2_ui.py conferir` ("menu CHARGEN nao e o do projeto"), e é **alarme falso**: o componente das raças troca ali `zzCreateCharInfo(` por `uvRacaInfo(`, de propósito. Descontada essa palavra, o menu é igual. Consertar o conferidor para aceitar as duas.
3. Provas em jogo, numa cópia da candidata:
   `JOGO=$C COPIA=~/Jogos/_prova-final-p bash ferramentas/provar_final.sh copiar` e depois `... jogo faltam`. Para dividir em filas, copiar também para `-q` e `-r` e dar nomes diferentes a cada uma.
4. Provas ainda fora do `provar_final.sh`, na mesma `_prova-final-p`: `provar_rupert.py` e `provar_criacao_racas.py`. (As de corpos, raças, progressão, duplas, surtos e formas já entraram na bateria.)
5. `JOGO=$C COPIA=~/Jogos/_prova-final-p bash ferramentas/provar_final.sh jogo lista` tem de sair vazio. (`COPIA` é obrigatória: a pasta padrão `_prova-final` não existe mais e sem ela o script sai 2.)
6. Simular: `python3 trocar_final.py $C`. Recusa se houver jogo aberto, arquivo da final faltando na candidata ou prova sem valer.
7. Trocar: o mesmo com `--aplicar`. A final de hoje fica INTEIRA em `~/Jogos/EET-iwd/eet-ANTES-interface-DATA`: é a cópia da pasta inteira que ele pediu.

**Se for preciso reinstalar na cópia antes de congelar**, a ordem é a do bloco 12: `gerar_tintas.py tirar`, `gerar_aparencias.py instalar`, `gerar_tintas.py instalar`, `gerar_racas.py instalar`, todos com a cópia e `--aplicar`, sem limite de tempo. O `iwd2_ui` vem antes das raças, porque elas alteram o `ui.menu` dele: reinstalar o `iwd2_ui` depois exige tirar as raças antes e pô-las de volta.

## Depois da troca
1. `bash ferramentas/provar_final.sh leitura` e `COPIA=~/Jogos/_prova-final-p ... jogo lista` (vazio: a troca de nome não muda tamanho nem data, então as provas continuam valendo).
2. Abrir pelo atalho dele (`jogar-eet-iwd.desktop`, que aponta para o mesmo caminho) e tirar uma foto do menu, de um jogo novo e do inventário.
3. `python3 ferramentas/crash_eet.py pendentes` em 0.
4. `eet-testes-noite.timer` vai ver que o jogo mudou e rodar de madrugada: é o esperado.
5. **Selo da saga** (ideia do Duet, 24/12: save guarda número de texto; mod posto no meio da saga embaralha as falas). Uma vez, depois de tudo em 0: `python3 ferramentas/conferir_pasta.py ~/Jogos/EET-iwd/eet/override --manifesto ~/Jogos/_saves-backup/selo-override.json`, e o mesmo para `lang/pt_BR`. Antes de gravar uma sessão: `--comparar`, saída 0. Mudou de propósito = selo novo e partida nova.

## Desfazer
`python3 trocar_final.py --desfazer ~/Jogos/EET-iwd/eet-ANTES-interface-DATA` simula; com `--aplicar`, volta. A versão nova fica guardada em `eet-DESFEITA-...`. Nada é apagado.

## O que provei e o que não
- Provado numa pasta de ensaio (já removida): cópia, troca e volta, com a impressão digital igual nos dois sentidos; e os testes do `trocar_final.py`.
- Não provado: nenhuma partida aberta; save atravessando a troca. A `_prova-iwd2ui` segue em uso, então os números acima são os das 19h46: repetir o passo 2 na candidata.

**P155 e P156, provados na `_prova-iwd2ui` (25/12):** componente **977** do `univo_eet` (feitiços ocultos), entre o 975 e o 980; no `instalar_mods.py` é o passo `univo-ocultos`. O `gerar_ocultos.py` roda na hora de instalar.
Porta Dimensional (P155): na final, `provar_porta.py` em 0 (grade passa, maciça segura) e `porta_dimensional.py JOGO --doc docs/PORTA-DIMENSIONAL.md` de novo, porque mod novo traz área nova. Clérigo com as três do P93: `provar_aprender.py --casos clerigo`.
`instalar_na_prova.sh COPIA 977` já tira e refaz o 980 e o 985 na ordem certa (~2 min). Conferir: `gerar_ocultos.py COPIA --conferir` em 0, depois o portão do P154 (`projetos.py rodar univo-core eet-texto-efeito`) em 0.

**Componentes 990 a 1100 (25/12), no fim da pilha, nesta ordem; portão de cada um (saída 0):** 990 `alto_nivel.py JOGO`; 995 `golpes_variados.py JOGO`; 1000 `provar_estalagem.py` (depois de `prova_criacao_iwd2.sh JOGO p25 estalagem`) e `--recrutar`; 1010 `gerar_espera.py --inicial --conferir PASTA_DESCOMPILADA` e `provar_depois.py`; 1020 `auditar_itens_texto.py JOGO`; 1030 `aceita_tinta.py JOGO --originais ...`; 1040 `habilidades_originais.py JOGO`; 1050 `cobertura_bonecos.py`. 1060 a 1080: `cobertura_bonecos.py` e `flecha_na_corda.py JOGO`; 1090 `conferir_aihonen.py JOGO` e, de novo, `auditar_itens_texto.py JOGO`; 1100 `conferir_cancoes.py JOGO`.

**Componentes 1110 a 1140 (25/12), passo próprio `univo-figuras` no `instalar_mods.py`, depois do `univo-estalagem` (o 1130 lê os bonecos que o 1050 e o 1060 mudaram); portão de cada um (saída 0):** 1110 ícones com a cor do texto (P121): `medir_p121.sh JOGO PASTA` do univo-core; 1120 cursores do IWD2 (P106): foto; 1130 elmos e bordão (P129): `cor_e_figura.py JOGO --ferramentas ferramentas --motivos docs/p129-motivos.json --originais BG1 BG2 IWD` e, de novo, `cobertura_bonecos.py JOGO --motivos docs/cobertura-motivos.json --originais ...`; 1140 a cor do surto 98 passa em um dia (P146): `provar_surtos.py --grupos 10` (o grupo do `SPWM198` no `--listar`). Fotos: `provar_corpos.py --casos j,k`.
Refazer a aparência: antes, desinstalar o 1130; o gerador recusa rodar com ele instalado.

**Biografias revistas e sobrenomes (P360 a P368):** o `equipe_padrao.py` só os usa se existir `docs/biografias/LIDAS.txt`. Criar o arquivo quando o Rafael disser que leu e aprovou, nunca antes.
**Herói importado (25/12):** o `equipe_padrao.py` grava também `override/M_UVPRON.lua` (corpo e cores dos prontos). Se as fichas já estiverem no jogo, `equipe_padrao.py JOGO --so-lista --aplicar` refaz só a lista, sem tocar nelas. Portão: `provar_importado.py COPIA DESTINO` em 0.

**Componentes 1150 e 1160 (25/12):** 1150 no passo `univo-figuras`; 1160 em passo próprio, `univo-tintas`, SEMPRE o último, porque lê o ícone e as tintas que o 1110 deixou. Portões: `test_kit_vazio.py` e o Baeloth em `provar_recrutaveis_nivel.py`; `aceita_tinta.py` e `cor_e_figura.py`.
**Componentes 1170 e 1175 (25/12, P93 e P154):** no passo `univo-figuras`, depois do 1150. 1170: cinco magias do druida (`classes_divinas.py JOGO` em 0); 1175: Concha Divina (`defeitos.py JOGO --conferir` em 0). A interface também muda: o aviso do diário em pedra (`textflash.menu`, `UI2AVISO.MOS`), que pede `iwd2_ui.py montar` completo, sem `--rapido`.
**Componentes 1180 e 1190 (25/12, P109):** no passo `univo-figuras`, ANTES do 1160. 1180 termina sete itens (quatro Poções de Poder de classe, Pedra Fria, diário da Vicross, Carta do Traidor); 1190 destroca 14 falas de homem e mulher e acerta uma da Safana. Portões no `provar_final.sh`, só para o jogo que tem o 1180: `itens_inacabados.py JOGO` (leitura) e `inacabados-jogo` (`provar_inacabados.py`, ~65 s). Teste: `test_inacabados.py`. Lista de todos: `docs/ITENS-INACABADOS.md`.
**Tudo o que está nos dois parágrafos acima entrou no `provar_final.sh` em 25/12:** 11 leituras (alto-nivel, golpes, itens-texto, habilidades, aihonen, cancoes-leitura, ocultos, tinta-itens, cor-figura, bonecos, pasta) e 6 provas (estalagem, depois, porta, cancoes, aprender, recrutaveis-nivel). Portão que fica só neste texto não é portão.
**Candidata de 25/12, 15h:** `~/Jogos/EET-iwd/eet-candidata`, 975 a 1160. Resultados em `~/.cache/eet-candidata` (rodar com `JOGO=$C Q=~/.cache/eet-candidata`); as provas em jogo rodam em `_prova-cand-p` e `_prova-cand-q`.

# Recrutáveis na Friendly Arm Inn, equipados (pedido do Rafael, 22/12/2026)

## O que ele pediu
1. Todos os recrutáveis ficam na Friendly Arm Inn, em segurança e disponíveis, em grupos por interesse ou afinidade.
2. Todos com equipamento bom (a maioria com arma +2 ou melhor), seguindo o que ele JÁ fez; completar os que faltam no mesmo padrão.
3. Munição mágica: ter, sem exagero.
4. Manter as proficiências que ele já fez. Cada um tem primeiro 1 ou 2 proficiências, uma de perto e uma a distância; aprimorar a de DISTÂNCIA primeiro.

## O molde (só leitura): `override` do BG:EE modificado, `.cre` de 20 e 23/07/2025
Prontos: Ajantis, Alora, Baeloth, Coran, Corwin, Dorn, Dynaheir, Edwin, Eldoth, Faldorn, Garrick, Glint, Imoen, Jaheira, Kagain, Khalid, Kivan, Minsc.
Padrão: elmo, armadura, escudo, luvas (BRAC05 ou BDBRAC14), BELT01, BDMISC35, arma de perto, arma a distância, munição e, em vários, 3 poções.
Leitura terminada em 22/12 por `ferramentas/molde_personagens.py PASTA [--so NOME] [--resumo]` (só lê, com teste). 31 dos 33 estão prontos (faltam Branwen e M'Khiin).

### O que falta ou está torto no molde
- **Vazios ou originais:** Branwen (0 itens nas 2 versões; tem martelo de guerra 1 e funda 1), M'Khiin (SoD, original) e a versão minsc2.
- **Skie: besta com flechas.** A Foice do Exército (xbow06) é besta e a aljava só tem arow05: não atira. Trocar por setas (bolt).
- **Edwin:** tem 3 pilhas de bala e nenhuma funda (os dardos funcionam). Bala fora.
- **Abaixo de +2** (o pedido é "a maioria +2 ou melhor"): Ajantis, Alora, Eldoth, Faldorn, Kagain, Kivan, Montaron, Quayle, Shar-Teel, Tiax, Xan, Xzar,
  Yeslick e a espada da Skie estão com +1. Os outros já têm +2/+3, e servem de padrão para subir estes.
- **Níveis achatados:** ele copiou o mesmo .cre para todas as versões, com a XP da primeira (ajanti6 com 2.263, o normal é 37.129): recrutado mais tarde, o
  personagem entra fraco. O nosso mod mexe SÓ em itens e proficiências; a XP de cada versão fica a do EET.

### Itens do molde que o EET ainda não tem (medido na prova, antes do fim do SCS)
- Trajes rgclc14a/15a/16a/17a/17b (Xan, Dynaheir, Neera, Xzar, Baeloth): vêm do More Styles for Mages, que está na lista da cópia nova.
- dw#ptn13 e dw#ptn37 (Safana): prefixo do SCS [Provável]; conferir quando ele acabar.

## Onde eles nascem no EET (lido no jogo, 22/12)
- Os 25 clássicos ficam TODOS no `baldur.gam` (lista de fora do grupo: nome em +0x0c, área em +0x18, x/y em +0x20, blocos de 0x160). Mover = trocar área e
  posição ali, como fazem os componentes 1251 a 1256 do CDTweaks, que também trocam a área no script e nos diálogos do personagem. Copiar o método.
  Só vale para JOGO NOVO: partida salva já tem a lista dela.
- Neera, Rasaad, Dorn e Baeloth não estão no .gam: nascem por script de área (bg3300, bg4800, bg2300...) com cena própria. Tratar à parte.
- **ARMADILHA DE NOMES:** no EET o nome sem sublinhado pode ser o do BG2. Do BG1/SoD: `viconi6_`, `xzar_`, `xan_`, `quayle_`, `minsc7_`, `jaheir7_`, `edwin7_`.
  `viconi6`, `minsc7`, `jaheir7`, `edwin7`, `xzar` e `quayle` são outros. Copiar os .cre dele pelo nome estragaria o BG2. Conferir pelo diálogo
  (+0x2cc): BG1 = `viconi_`, `edwin_`, `quayle_`; SoD = `bd...`.
- Salas (coordenadas livres ainda a medir no mapa de busca): bg2301 térreo, bg2302 1º andar, bg2303 2º andar. Khalid e Jaheira já estão no térreo.

## Proposta de grupos (o Rafael pode trocar)
| Lugar | Grupo |
|---|---|
| Térreo (bg2301) | Harpistas e aliados: Khalid, Jaheira, Ajantis, Kivan, Coran, Branwen, Yeslick |
| 1º andar (bg2302) | Rashemen: Minsc e Dynaheir. Curiosos: Xan, Quayle, Garrick, Alora, Safana, Faldorn |
| 2º andar (bg2303) | Os maus: Xzar, Montaron, Edwin, Viconia, Shar-Teel, Kagain, Tiax, Eldoth e Skie |
Edwin (quer matar Dynaheir) fica em andar diferente do dela. Imoen segue no começo da estrada: a cena dela depende disso.

## Como fazer
- Mod WeiDU NOSSO (com desfazer), nunca editar a pasta dele. No EET os recursos do BG1 podem mudar de nome: conferir nome a nome.
- Instalar depois dos mods de conteúdo e de itens (os itens têm de existir) e antes do EET_end; conferir a posição em relação ao SCS.
- Antes de escrever: ver se SCS ou CDTweaks já têm componente que move recrutáveis para estalagem. Nenhum está no `WeiDU.log` dele.
- Cada personagem tem várias versões por nível (ajanti, ajanti4, ajanti6): o jogo escolhe uma; equipar todas.
- RISCOS: quem tem missão no lugar original (Dynaheir na fortaleza dos gnolls, Coran, Eldoth e Skie, Branwen petrificada, Shar-Teel) pode quebrar a missão se
  sumir de lá. Tratar um a um: mover e ajustar a missão, ou mover só depois dela. Inimigos naturais (Khalid e Jaheira x Xzar e Montaron) ficam em salas separadas.
- BG2 e SoD: o pedido cita a Friendly Arm, que é do BG1. Suposição: vale para o BG1; no BG2 seria a Coroa de Cobre, só com o "sim" dele.

## Método do CDTweaks, lido em 22/12 (`cdtweaks/lib/comp_1251.tpa` a `1256`; 1252, 1253 e 1255 ainda por ler)
1. `baldur.gam`: acha o nome em +0x0c do bloco (0x160 cada, tabela em 0x30, quantidade em 0x34); grava área em +0x18 e x/y em +0x20/+0x22.
2. Script do personagem: troca a variável de área antiga pela nova (`REPLACE_TEXTUALLY ~,"AREA_ANTIGA",~`).
3. O que é preso ao lugar, um a um: Alora (o script do Salão das Maravilhas ganha uma condição, e há um .d para o diálogo); Shar-Teel (a luta de entrada está no script da
   área antiga: desligar com `False()` e levar o bloco para a nova, mais `shartel2.bcs`); Viconia (o Punho Flamejante e o ponto de fuga têm coordenadas no diálogo).

## Decisão técnica de 22/12 (~02h30): quem vai e quem fica, pela regra "nunca reescrever a história"
Lidos os scripts de área, os scripts e os diálogos dos 22 clássicos. Tirar todos do lugar quebraria encontros que SÃO a missão. Três grupos:

| Grupo | Quem | O que se faz |
|---|---|---|
| Livres: nada no jogo os prende ao lugar | Ajantis (térreo); Minsc, Quayle, Safana (1º andar); Edwin, Tiax (2º andar) | componente 400 do `univo_eet`: esperam na estalagem desde o começo |
| Só a fala estranha o lugar ("nesta floresta", "tão longe da civilização") | Kivan, Coran, Eldoth, Faldorn | ficam onde estão, até o Rafael dizer; incluir é uma linha na tabela do `estalagem.tpa` |
| O encontro é a missão | Dynaheir (cativa dos gnolls), Xan e Yeslick (prisioneiros), Branwen (petrificada), Viconia (fugindo do Punho Flamejante), Shar-Teel (duelo), Garrick (Silke), Skie (mansão), Alora (furto à noite), Kagain (a loja e a caravana), Xzar e Montaron (a estrada; somem depois do capítulo 2) | ficam; depois de conhecidos, vão à estalagem pela conversa de despedida |

- **CDTweaks 1075** ("Send BioWare NPCs to an Inn", aceita EET, já em pt-BR): põe "espere por mim na Estalagem do Braço Amigo" na despedida de todos os
  clássicos, com posição própria para cada um. ENTRA na cópia nova. O jogo original já faz isso com Dorn, Neera e Yeslick (`EscapeAreaMove("BG2301",...)`).
- **Posições**: `ferramentas/posicoes_livres.py PASTA bg2302=8 --mapa` (5 testes) lê o mapa de busca e garante chão livre, distância de gente, baú e escada, e
  que ninguém tranca a passagem. Cabem as 22 pessoas da proposta original (5 + 8 + 9).
- **Componente 400** APROVADO numa cópia por `rodar eet provar-mod`: em `baldur.gam` mudam só a área e a posição dos 6. Não provado: ver em jogo.
- Minsc na estalagem continua mandando a equipe à fortaleza dos gnolls, e Edwin continua pedindo a morte da Dynaheir: as missões seguem iguais.
- EQUIPAMENTO e proficiências (o molde), para todos, inclusive os que ficam no lugar: componente 500, abaixo.

## Componente 500 (22/12): equipamento e proficiências dos 33, BG1 e Dragonspear
- Tabela GERADA do molde: `python3 ferramentas/gerar_equipamento.py --aplicar` escreve `mods/univo_eet/lib/equipamento.tpa`. Mudar gosto ou item = mudar o gerador, nunca
  o `.tpa`. Provar: `rodar eet provar-mod`, ou só alguns: `python3 ferramentas/provar_univo_eet.py --quem viconi dynahe`.
- Entram TODAS as versões por nível do BG1 e do SoD (106 fichas, com o nome certo do EET: `xan_`, `minsc7_`, `viconi6_`...). As do BG2 não mudam.
- Muda só item e proficiência. XP, nível, atributos, magias e demais efeitos ficam os do EET (conferido ficha a ficha).
- **Proficiências:** exatamente as do molde. **Armas +1 viraram as +2 genéricas**, nunca um item único. A Foice do Exército da Skie segue +1, por ser a dele.
- **Munição sem exagero:** 2 pilhas de cada um (o molde tinha até 9). Poções: no máximo 6 de cada tipo.
- Item mágico ou próprio que o personagem já trazia não some: se a posição foi usada, vai para a mochila (Rancor do Dorn, Boo, amuleto do Edwin).
- **Consertos do molde:** Skie com setas (a besta tinha flechas); Edwin sem balas (não tem funda); Faldorn com os dardos na mão, não na mochila; Xan com adaga +2 de
  perto; Dynaheir com Poção de Defesa (maga não bebe Invulnerabilidade); Rasaad com Cura Extra (monge não usa Óleo de Velocidade).
- **Branwen e M'Khiin**, que o molde não tinha: Branwen com martelo +2, funda +2, placas e escudo +2; M'Khiin fica com o que é dela e ganha arco curto +2.
- Armadilhas do EET: `wand12` lá é a Vara Imprevisível do BG2 (a de Projéteis Mágicos é `wand12_`); os trajes `rgclc*` vêm do More Styles for Mages e, sem ele,
  entra o Traje equivalente do jogo (`clck14` a `clck17`).
- Não provado: ver em jogo.

# Os objetos das seis biografias (P379), os capacetes (P380) e o conjunto de cada um (P382): PROPOSTA

Gerado por `ferramentas/objetos_das_biografias.py --md`. Não editar à mão: os dados estão em `docs/objetos/`. No jogo quem os põe é o componente 2660 (`lib/itens_da_equipe.tph`); confere: `itens_da_equipe_certos.py JOGO`.

## Os itens propostos

Cada um dos seis tem o seu conjunto. Arma: a melhor versão comum do tipo (obra-prima, +1 no ataque), sem ser mágica. Botas e braçais: um efeito simples cada. No máximo um item com bônus de companheiro por pessoa. O capacete não dá bônus a ninguém.
O programa confere, item por item: nenhum comum do mesmo tipo é melhor, e sempre há um mágico que dá mais. Fonte de cada número na coluna; sem fonte, não entra (P341).

Cores: o ícone de cada item sai de `icones_da_equipe.py`, com as cores da ficha do dono. No corpo, o item com `cores` usa as dele; arma ou escudo sem `cores` pinta cada parte com a cor da mesma parte da ficha.

O monte do chão (P381) é calculado destes itens por `monte_da_equipe.py`; a lista pronta está em `docs/objetos/monte.json`.

Ficaram fora da comparação, por não serem item comum: `bow01` (proibido a bardo no jogo; so guerreiro); `z0bowc02` (o mesmo); `ulbow1a` (Forca minima de gigante, custa Classe de Armadura); `uvj244` (copia do anterior); `orrshld` (e +3 no nome); `z1shldts` (nome proprio, do IWD2); `helm35` (Elmo Espelhado: nome proprio); `z0boot15` (pele de monstro, feita de encomenda por 700 a 1000 pecas); `z0brac18` (pele de monstro, feita de encomenda por 700 a 1000 pecas); `z0helm19` (pele de monstro, feita de encomenda por 700 a 1000 pecas); `z0boot14` (pele de monstro, feita de encomenda por 700 a 1000 pecas); `z0brac17` (pele de monstro, feita de encomenda por 700 a 1000 pecas); `z0helm18` (pele de monstro, feita de encomenda por 700 a 1000 pecas).

| Dono | Item | Tipo | O que faz | Fonte | Conta | Base e ícone |
|---|---|---|---|---|---|---|
| Rafael | **Maça-Estrela do Jejum** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `hqmstar`, ícone de `hqmstar` |
| Rafael | **Mangual da Outra Mão** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `z0flal99`, ícone de `z0flal99` |
| Rafael | **Arco de Uma Nota Só** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `z0bowl02`, ícone de `z0bowl02` |
| Rafael | **Capuz do Cantor** | capacete | não protege de golpe crítico, como o diadema comum |  |  | `band01`, ícone de `rogue`, figura JB |
| Rafael | **Botas da Muralha** | peça | Resistência a frio: +5% | Botas Costuradas Élficas, item comum do próprio jogo (elfboot); traje de frio: +5 contra o clima (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | o mesmo número da melhor bota comum do jogo | `bdmisc35`, ícone de `bdmisc35` |
| Rafael | **Punhos Manchados de Tinta** | peça | Furtar Bolsos: +10% | Ferramenta obra-prima: +2 na perícia (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | +2 em 20 são +10 em 100; as Tecno-Luvas Jansen, item não mágico de companheiro, dão 20 | `brac05`, ícone de `brac05` |
| Rafael | **Cachimbo da Muralha** | lembrança | nada: lê-se |  |  | `misc02`, ícone de `misc9m` |
| Elowen | **Clava do Carvalho Velho** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o jogo não tem esta arma "de Mestre": é a comum com o +1 da obra-prima | `blun01`, ícone de `blun01` |
| Elowen | **Funda de Ielenia** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `z0slng95`, ícone de `z0slng95` |
| Elowen | **Carapaça do Velho Paciente** | sem bônus | o mesmo que a base |  |  | `beetshld`, ícone de `beetshld` |
| Elowen | **Elmo do Ramo Verde** | capacete | protege de golpe crítico, como o capacete comum |  |  | `elfhelm`, ícone de `helm02`, figura H2 |
| Elowen | **Botas de Meliamne** | peça | Resistência a frio: +5% | Botas Costuradas Élficas, item comum do próprio jogo (elfboot); traje de frio: +5 contra o clima (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | o mesmo número da melhor bota comum do jogo | `bdmisc35`, ícone de `elfboot` |
| Elowen | **Faixas da Enfermaria** | peça | Resistência a veneno: +5% | Antitoxina, item não mágico: +5 no salvamento contra veneno por 1 hora (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | +5 em 20 seriam 25%, por uma hora; aqui 5%, sempre | `brac05`, ícone de `elfglov` |
| Elowen | **Folha que Nunca Secou** | bônus | Salvamento contra Morte: +1 | Pedra da Boa Sorte: +1 em todos os salvamentos, perícias e atributos (SRD 3.5, https://www.d20srd.org/srd/magicItems/wondrousItems.htm) | o mesmo +1, num só dos cinco salvamentos | `bdamul12`, ícone desenhado aqui |
| Elowen | **A Carta de Ilivarra** | lembrança | nada: lê-se |  |  | `bdscrl03`, ícone de `bdure2a` |
| Elowen | **Cachimbo de Meliamne** | lembrança | nada: lê-se |  |  | `misc02`, ícone de `misc9m` |
| Valkyrja | **Clava de Fungo-Lenho** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o jogo não tem esta arma "de Mestre": é a comum com o +1 da obra-prima | `blun01`, ícone de `blun01` |
| Valkyrja | **Arco Curto de Hilde** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o jogo não tem esta arma "de Mestre": é a comum com o +1 da obra-prima | `bow05`, ícone de `bow05` |
| Valkyrja | **Broquel da Galeria** | sem bônus | o mesmo que a base |  |  | `shld09a`, ícone de `shld09a` |
| Valkyrja | **Capuz da Costureira** | capacete | não protege de golpe crítico, como o diadema comum |  |  | `band01`, ícone de `helm29`, figura JB |
| Valkyrja | **Braceletes de Costureira** | peça | Encontrar e Desarmar Armadilhas: +10% | Ferramenta obra-prima: +2 na perícia (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | +2 em 20 são +10 em 100; os Espectroscópios Jansen, item não mágico de companheiro, dão 25 | `brac05`, ícone de `brac05` |
| Valkyrja | **Sapatos de Valkyrja** | bônus | Mover-se em Silêncio: +10% | Ferramenta obra-prima: +2 na perícia (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | +2 em 20 são +10 em 100, a mesma conta das Botas Silenciosas (docs/ITENS-EM-EQUILIBRIO.md); as Botas Élficas daqui dão 30 | `bdmisc35`, ícone de `bdmisc35` |
| Valkyrja | **Cogumelos da Dose Certa** | lembrança | nada: lê-se |  |  | `misc02`, ícone desenhado aqui |
| Astrid | **Maça do Peso Certo** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `hqmace`, ícone de `hqmace` |
| Astrid | **Funda da Oração** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `z0slng95`, ícone de `z0slng95` |
| Astrid | **Escudo de Siefried** | sem bônus | o mesmo que a base |  |  | `shld02p`, ícone de `shld02p` |
| Astrid | **Elmo da Vigilância** | capacete | protege de golpe crítico, como o capacete comum |  |  | `helm09`, ícone de `helm09`, figura H3 |
| Astrid | **Botas de Galeria** | peça | Resistência a frio: +5% | Botas Costuradas Élficas, item comum do próprio jogo (elfboot); traje de frio: +5 contra o clima (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | o mesmo número da melhor bota comum do jogo | `bdmisc35`, ícone de `bdmisc35` |
| Astrid | **Braçais das Rinhas** | peça | Resistência a esmagamento: +5% | Adamante, material não mágico: redução de 1/- na armadura leve (SRD 3.5, https://www.d20srd.org/srd/specialMaterials.htm) | 1 ponto são 5%, a conta do Couro Rústico (docs/ITENS-EM-EQUILIBRIO.md); só contra um dos tipos de golpe | `brac05`, ícone de `brac05` |
| Astrid | **Manopla de Helm** | bônus | Expulsar mortos-vivos como se tivesse 1 nível a mais | Filactério de Expulsar Mortos-Vivos: 4 níveis a mais (SRD 3.5, https://www.d20srd.org/srd/magicItems/wondrousItems.htm); o Escudo dos Egons, do próprio jogo, dá 1 | o número do Escudo dos Egons (bdshld03): 1 dos 4 níveis do livro | `bdamul12`, ícone de `symhelm` |
| Kaira | **Cajado da Fonte Quieta** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `z0staf95`, ícone de `z0staf95` |
| Kaira | **Funda dos Seixos** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `z0slng95`, ícone de `z0slng95` |
| Kaira | **Tiara de Solveig** | capacete | não protege de golpe crítico, como o diadema comum |  |  | `band01`, ícone de `band02`, figura JB |
| Kaira | **Botas de Muitos Meses** | peça | Resistência a frio: +5% | Botas Costuradas Élficas, item comum do próprio jogo (elfboot); traje de frio: +5 contra o clima (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | o mesmo número da melhor bota comum do jogo | `bdmisc35`, ícone de `bdmisc35` |
| Kaira | **Punhos de Estudo** | peça | Saber: +5 | Ferramenta obra-prima: +2 na perícia (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | +2 em 20 são +10 em 100; aqui metade | `brac05`, ícone de `brac05` |
| Kaira | **Pedra de Rio** | bônus | Salvamento contra Feitiço: +1 | Pedra da Boa Sorte: +1 em todos os salvamentos, perícias e atributos (SRD 3.5, https://www.d20srd.org/srd/magicItems/wondrousItems.htm) | o mesmo +1, num só dos cinco salvamentos | `bdamul12`, ícone de `bdmisc05` |
| Bodil | **Martelo de Bodil** | arma | +1 no ataque, da obra-prima | Arma obra-prima: +1 no ataque, sem ser mágica (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm) | o número da base, que já é a obra-prima do jogo | `hqhamm`, ícone de `hqhamm` |
| Bodil | **Escudo-Torre da Hornraven** | sem bônus | o mesmo que a base |  |  | `shld02p`, ícone de `shld02p` |
| Bodil | **Elmo da Hornraven** | capacete | protege de golpe crítico, como o capacete comum |  |  | `helm01`, ícone de `helm01`, figura H1 |
| Bodil | **Botas do Desterro** | peça | Resistência a frio: +5% | Botas Costuradas Élficas, item comum do próprio jogo (elfboot); traje de frio: +5 contra o clima (SRD 3.5, https://www.d20srd.org/srd/equipment/goodsAndServices.htm) | o mesmo número da melhor bota comum do jogo | `bdmisc35`, ícone de `bdmisc35` |
| Bodil | **Braçais da Forja** | peça | Resistência a fogo: +5% | Botas Costuradas Élficas, item comum do próprio jogo (elfboot): 5% contra um elemento | o mesmo número, contra fogo em vez de frio | `brac05`, ícone de `brac05` |

### Os textos

**Maça-Estrela do Jejum** (Rafael)

> Aço de treino da Fortaleza da Vela, para antes da primeira refeição. Jondalar não pegava leve, e raro era o dia sem hematomas. Cada golpe ensinou Rafael a evitar o seguinte. Quem está do outro lado dela costuma ainda estar no primeiro.

**Mangual da Outra Mão** (Rafael)

> Uma mão marca o compasso; a outra responde fora dele. O mangual é a resposta. Rafael levou anos, e muito hematoma, para que as duas parassem de se atrapalhar.

**Arco de Uma Nota Só** (Rafael)

> Longo, rígido e sempre deixado para o fim da aula, quando o braço já falhava. A corda, bem tensa, dá uma nota só. Rafael jura que é um lá.

**Capuz do Cantor** (Rafael)

> Rafael o usava entre os visitantes da Fortaleza da Vela, que já se assustavam o bastante com um drow. À noite, na estalagem de Winthrop, tirava-o para cantar. Foi assim que a fama saiu pelo portão antes dele.

**Botas da Muralha** (Rafael)

> Forradas de lã, para as noites na muralha da Fortaleza da Vela, onde o vento do mar não respeita artista. Foi lá em cima que Rafael cantava sozinho, até a noite em que deixou de estar sozinho.

**Punhos Manchados de Tinta** (Rafael)

> Um deles tem uma mancha de tinta que não sai, de um tinteiro que Gorion o fez devolver. Rafael ficou com a mancha e com a lição: da próxima vez, a mão tem de ser mais leve.

**Cachimbo da Muralha** (Rafael)

> Fecha o dia na muralha, com a erva que as caravanas deixavam com Winthrop. A fumaça acalma e solta o verso. O cânhamo, que alegra os humanos, Rafael provou uma vez só: aos elfos ele adoece, e não saiu verso nenhum.

**Clava do Carvalho Velho** (Elowen)

> Um galho que o carvalho mais velho de Meliamne deixou cair, sem corte nem serra. Os pais ensinaram Elowen a usá-lo, e a agradecer à árvore antes.

**Funda de Ielenia** (Elowen)

> Fibra trançada pela mãe de Elowen, que lhe ensinou a acertar o galho acima do lobo, e não o lobo. Hoje, quando a filha a chama, só o silêncio responde. A funda continua acertando.

**Carapaça do Velho Paciente** (Elowen)

> Um besouro-rinoceronte veio morrer de velho à porta de Elowen, sem ferida que ela pudesse curar. Ela lhe fez companhia até o fim. Ele deixou a carapaça, e quem segue o Pai Carvalho não desperdiça um presente.

**Elmo do Ramo Verde** (Elowen)

> Um elmo élfico leve, aberto no rosto e recortado atrás da orelha, onde Elowen leva um ramo verde que nunca murchou.

**Botas de Meliamne** (Elowen)

> Costura élfica, com forro para a neve, do jeito que se fazia em Meliamne. Não sobrou lá quem as faça. Elowen as remenda ela mesma, e não aceita outras.

**Faixas da Enfermaria** (Elowen)

> Tiras de linho fervidas em ervas tantas vezes que o cheiro ficou. Elowen as enrolava nos braços para tratar mordida e picada de bicho assustado. O bicho melhorava, e ela aprendia.

**Folha que Nunca Secou** (Elowen)

> Uma folha de carvalho que vento nenhum trouxe, pousada em pleno inverno na mão de uma menina de três anos. É o símbolo sagrado que Silvanus deu a Elowen. Nunca secou. Tudo o que morre volta à terra e à roda da vida; a folha, por enquanto, não tem pressa, e Elowen também não.

**A Carta de Ilivarra** (Elowen)

> A letra é de Elowen; a voz, não. Quem ditou estas linhas foi uma drow que cantava ao luar e que já não estava entre os vivos.
> 
> "Dizem-me que ele cresce entre livros. Não sei que nome lhe deram, nem quem lhe ensina as horas do dia. Deixei-lhe uma canção, e pedi a quem a guardasse. Se encontrares um filho criado entre livros, pergunta-lhe se canta. Se cantar, entrega-lhe isto, e diz que perguntei por ele. Ilivarra."
> 
> Ninguém em Meliamne conhecia o nome. Elowen guardou o recado até o dia em que, na arena de Baeloth, ouviu um drow cantar.

**Cachimbo de Meliamne** (Elowen)

> A erva era dela, da semente à secagem; nunca o cânhamo, que envenena o sangue dos elfos. Enquanto a fumaça lhe aquieta o corpo, o espírito vai mais longe. Às vezes volta com um recado.

**Clava de Fungo-Lenho** (Valkyrja)

> Nas profundezas não há árvores. Hilde e Valkyrja cultivaram um fungo que endurece até fazer as vezes da madeira, e este foi dos primeiros a prestar. Quem leva com ele não pergunta a espécie.

**Arco Curto de Hilde** (Valkyrja)

> Curto, para caber nos túneis. Hilde mandava a filha atirar de olhos fechados, para o alvo não ver no escuro duas brasas violeta e adivinhar o resto.

**Broquel da Galeria** (Valkyrja)

> Hilde treinava com um e a filha com o outro. O de Hilde ficou na galeria que ela segurou para que as crianças escapassem. Este é o par, e Valkyrja o leva do lado em que a mãe lutava.

**Capuz da Costureira** (Valkyrja)

> Corte e costura de Valkyrja, a quem bastava olhar um corpo para guardar as medidas. A aba desce o suficiente para esconder dois olhos violeta que sempre a denunciavam no escuro.

**Braceletes de Costureira** (Valkyrja)

> Couro fino, com agulhas, ganchos e um dedal presos por dentro. Servem para costurar. Armadilha também tem linha, e Valkyrja sabe por onde se descose.

**Sapatos de Valkyrja** (Valkyrja)

> Aos sete anos Valkyrja já vestia só o que criava, e isto inclui os sapatos. A sola é macia, o corte é justo, e não há uma costura fora do lugar. Quem os ouve ouviu outra coisa.

**Cogumelos da Dose Certa** (Valkyrja)

> Do cultivo de Hilde, e a filha os conhece um a um. Valkyrja come a dose certa, fecha os olhos, encosta as mãos na rocha e jura que, nessas horas, ela não zumbe: canta. A dose errada ela não recomenda. Também é por isso que ninguém mais mexe nesta bolsa.

**Maça do Peso Certo** (Astrid)

> Astrid treinou a vida toda com equipamento pesado demais, de propósito. Esta maça tem o peso certo. No primeiro dia, ela quase a atirou no teto.

**Funda da Oração** (Astrid)

> Para o que espreita longe demais da maça. Astrid reza enquanto gira a funda, sempre a mesma oração, e solta a bala no último verso: "Não errarei se estiveres vigiando."

**Escudo de Siefried** (Astrid)

> Siefried Ironthew passou a vida ensinando a filha a ficar de pé, e na despedida não achou o que dizer. Entregou-lhe este escudo dourado, que forjara em segredo, porque sempre soubera que um deus não empresta uma filha para sempre.

**Elmo da Vigilância** (Astrid)

> Um elmo fechado, à semelhança do cavaleiro imenso que encheu a sala do templo sem tocar o teto, pousou o punho de aço no ombro de Astrid e disse uma só palavra: "Vigilância."

**Botas de Galeria** (Astrid)

> Sola cravejada e forro grosso, para galeria molhada. Um rio que ninguém conhecia levou os pais de Astrid antes que ela nascesse. Estas botas são de quem pretende continuar onde está.

**Braçais das Rinhas** (Astrid)

> Metal duergar, amassado dos dois lados por adversários que já se aposentaram. Sob o olhar de Siefried, o corpo de Astrid aprendeu a resistir a golpes de todo tipo. Os braçais aprenderam junto.

**Manopla de Helm** (Astrid)

> Uma manopla de aço com um olho aberto na palma, do tamanho de um pingente, num colar. Surgiu enorme e luminosa na galeria condenada em que Astrid se perdera aos sete anos, invisível, e a enxergou. Fechou-se na mão dela e ali ficou.

**Cajado da Fonte Quieta** (Kaira)

> Madeira simples, sem enfeite nem runa. No mosteiro, de manhã carregava-se água com ele, e à tarde treinava-se com ele. Kaira nunca soube dizer qual das duas era a aula.

**Funda dos Seixos** (Kaira)

> Kaira escolhe cada bala pelo peso e calcula cada disparo pela anatomia do alvo. A pedra do seu clã não entra na conta: essa não se atira.

**Tiara de Solveig** (Kaira)

> Uma tiara de prata. Na despedida, Solveig a pôs nos cabelos da filha e, pela primeira vez em anos, falou em voz alta. Disse: "Volta."

**Botas de Muitos Meses** (Kaira)

> De Luiren à Costa da Espada são meses a pé, e o inverno pega qualquer um no caminho. Já foram ressoladas mais vezes do que Kaira admite. Nenhuma das vezes por mágica: ela acha que seria trapaça.

**Punhos de Estudo** (Kaira)

> Por dentro, onde ninguém olha, há fórmulas em letra miúda: as que Solveig a fez repetir até não precisar mais delas. Kaira não precisa. Gosta de saber que estão ali.

**Pedra de Rio** (Kaira)

> Uma pedra lisa de rio, a lembrança que os ghostwise levam da terra do seu clã quando partem. Perdê-la é pecado. Estava no cesto em que Kaira foi deixada, e na face de baixo alguém riscou dois nomes: Andry e Merric.

**Martelo de Bodil** (Bodil)

> Forjado em Mirabar, na oficina de Eberk Ungart, por quem ia usá-lo. Bodil o fez para si aos vinte e seis anos, e foi com ele que passou a ganhar a vida: é martelo de guerra e é ferramenta de trabalho. Baeloth tirou dela quase tudo. As armas, deixou.

**Escudo-Torre da Hornraven** (Bodil)

> Bodil o forjou em Mirabar, com o martelo e o elmo, e com ângulos pensados para que corte e flecha escorram. Eberk achou que era grande demais para uma pessoa só. Era mesmo, e ela demorou a descobrir para quem era o resto.

**Elmo da Hornraven** (Bodil)

> Chifres de touro, à altura do nome da mãe. Bodil o forjou aos vinte e seis anos, com o martelo e o escudo. De Gunnhild ela só recebeu um nome do Norte; pôs os chifres para que ninguém o esquecesse.

**Botas do Desterro** (Bodil)

> Atravessaram com ela os desertos de neve, da tribo que a expulsou até Mirabar. Bodil já ganhou para comprar melhores e já soube fazer melhores. Fica com estas.

**Braçais da Forja** (Bodil)

> Couro de avental, chamuscado nos anos de bigorna com Eberk Ungart. Ela começou no ofício de ressaca, no dia seguinte à primeira bebida da vida, e a marca mais funda é desse dia.

## Todos os objetos citados

### Rafael

| Objeto | Decisão | Para onde vai, ou o motivo | Trechos |
|---|---|---|---|
| cachimbo e erva-de-cachimbo | item | Cachimbo da Muralha | com um cachimbo da erva que as caravanas |
| cânhamo | fora | provou uma vez e não quis mais; aos elfos adoece | O cânhamo, que alegra |
| capuz | item | Capuz do Cantor | andava de capuz entre; tirava o capuz à noite |
| anel de ferro | fora | é o Anel Escravo do jogo (bprng1), que todo prisioneiro de Baeloth recebe e perde na arena; não é dele (correção do Rafael, P382) | um anel de ferro preso ao dedo |
| maça-estrela | item | Maça-Estrela do Jejum | maça-estrela numa mão |
| mangual | item | Mangual da Outra Mão | mangual na outra |
| arco longo composto | item | Arco de Uma Nota Só | rígido arco longo composto |
| harpa das lições de Lureene | fora | é da aula, na cozinha da Fortaleza; o foco dele é a garganta, não um instrumento | acordes de harpa |
| harpa que ninguém toca | fora | é do deus ou da visão, não uma coisa que se carregue | notas de harpa que ninguém; uma harpa invisível |
| pena e tinteiro furtados | fora | Gorion o fez devolver | uma pena ou um tinteiro ao bolso |
| orbe, livro e varinha | fora | o texto os cita para dizer que ele não os usa | não era orbe, livro nem varinha |
| componentes de magia | fora | o texto diz que o canto os substitui | fórmulas, componentes, rituais; os componentes materiais |
| instrumentos do culto de Eilistraee | fora | é o que o povo dela faz ou usa, contado em geral; nenhuma peça é dela | fazem música e instrumentos; Com trompa, flauta, harpa, canto, espada e dança |
| livro valioso da entrada | fora | é de outra pessoa ou de uma cena que passou; ela não ficou com o objeto | traz um livro valioso |
| livros da Fortaleza | fora | ficou para trás, com a vida que Baeloth interrompeu | entre livros e regras; criado entre livros, que |
| bolsos e tesouros dos hóspedes | fora | é de outra pessoa ou de uma cena que passou; ela não ficou com o objeto | com os bolsos ao alcance; Os tesouros maiores |
| vidros e objetos que a voz mexe | fora | é de outra pessoa ou de uma cena que passou; ela não ficou com o objeto | vibrar os vidros; movia objetos sem |
| palavras sem objeto | fora | sentido figurado, nome próprio ou verbo: não há objeto | Costa da Espada; claridade de prata; não tem lembrança dela; levam a mensagem; cabelos de prata; azul da pedra-da-lua; mestre de armas |

### Elowen

| Objeto | Decisão | Para onde vai, ou o motivo | Trechos |
|---|---|---|---|
| cachimbo e erva-de-cachimbo | item | Cachimbo de Meliamne | a erva-de-cachimbo que ela mesma cultivava |
| cânhamo | fora | ela nunca o usa: envenena o sangue dos elfos | nunca o cânhamo |
| carta de Ilivarra | item | A Carta de Ilivarra | Só uma carta ficou sem dono; Elowen guardou o recado; dono da carta que guardava |
| folha de carvalho | item | Folha que Nunca Secou | o seu símbolo sagrado; uma folha de carvalho |
| ramo verde | item | Elmo do Ramo Verde | um ramo verde que nunca murchou |
| clava | item | Clava do Carvalho Velho | artes marciais, clava e |
| escudo | item | Carapaça do Velho Paciente | clava e escudo |
| funda | item | Funda de Ielenia | pontaria com a funda |
| mensagens psicografadas | fora | ela as entregou a quem precisava; só a de Ilivarra ficou | as mensagens e as entregava |
| flecha da corça | fora | é de outra pessoa ou de uma cena que passou; ela não ficou com o objeto | uma flecha no flanco |
| remédio e suprimentos | fora | ficou para trás, com a vida que Baeloth interrompeu | com remédio, magia, suprimentos |
| berço | fora | ficou para trás, com a vida que Baeloth interrompeu | em volta do berço |
| galhada do Caçador de Chifres | fora | é do deus ou da visão, não uma coisa que se carregue | de galhada de cervo; Caçador de Chifres |
| broto e flor do Caçador | fora | é do deus ou da visão, não uma coisa que se carregue | nasceu um broto; O broto cresceu e deu flor |
| palavras sem objeto | fora | sentido figurado, nome próprio ou verbo: não há objeto | Meliamne, vilarejo que nenhum mapa registra; até o vilarejo que nenhum mapa registra; fendido como madeira; como folha contra o sol; chamavam de Trigo; Senhor das Folhas; filho criado entre livros |

### Valkyrja

| Objeto | Decisão | Para onde vai, ou o motivo | Trechos |
|---|---|---|---|
| cogumelos que ela come | item | Cogumelos da Dose Certa | ficou com os cogumelos |
| roupa que ela mesma faz | item | Capuz da Costureira | fazer a roupa que |
| sapatos que ela faz | item | Sapatos de Valkyrja | braceletes e sapatos |
| braceletes que ela faz | item | Braceletes de Costureira | couro, braceletes |
| clava | item | Clava de Fungo-Lenho | com clava |
| escudo pequeno | item | Broquel da Galeria | escudo pequeno |
| arco curto | item | Arco Curto de Hilde | arco curto |
| armaduras de couro | fora | armadura fica fora do monte, por ordem do Rafael (fala 645035d6) | armaduras de couro |
| ferramentas e máquinas de costura | fora | ficou para trás, com a vida que Baeloth interrompeu | com ferramentas e máquinas |
| poções e pergaminhos | fora | ficou para trás, com a vida que Baeloth interrompeu | poções e escreviam pergaminhos |
| picaretas, dardos, bestas, estrepes e granadas | fora | é o que o povo dela faz ou usa, contado em geral; nenhuma peça é dela | picaretas leves, dardos e bestas, além de dardos ácidos, estrepes de cristal e granadas de luz |
| fungo que ela levava aos cinco anos | fora | apagou-se no túnel | a luz do seu fungo |
| cogumelos, algas, líquens e tecido | fora | matéria-prima ou lugar da natureza, não um objeto | cultivava cogumelos, algas e líquens; alimento, remédio, alquimia e tecido; cultivo de cogumelos; render tecido e um substituto da madeira; aos fungos exóticos; os fungos fosforescentes |
| comida da mesa svirfneblin | fora | comida, bebida ou mantimento: não vira item único | fungos variados, peixe cego; carne de rothé; comeu carne: prefere fungos, tubérculos, líquens e algas |
| gogondy, o vinho com rubi, e cogumelos alucinógenos | fora | comida, bebida ou mantimento: não vira item único | vinho forte com rubi em pó; certos cogumelos alucinógenos |
| pedras preciosas, gemas e o rubi da lenda | fora | é o que o povo dela faz ou usa, contado em geral; nenhuma peça é dela | trato das pedras preciosas; No Festival do Rubi; escondeu as gemas; o grande rubi da lenda |
| mão de pedra de Callarduran | fora | é do deus ou da visão, não uma coisa que se carregue | uma mão de pedra polida |
| runas da cidadela | fora | ficou para trás, com a vida que Baeloth interrompeu | runas antigas |
| armadilhas | fora | são dos outros: ela as desarma | achar e desarmar armadilhas; desarma armadilhas, percebe |
| palavras sem objeto | fora | sentido figurado, nome próprio ou verbo: não há objeto | guiada pela pedra; guardar as medidas; a costura no pano; de poucos bens; atravessam a pedra; é Callarduran Mãos Lisas, o Mestre da Pedra; a pedra, a não cair; conhece portais; honrar o Mestre da Pedra |

### Astrid

| Objeto | Decisão | Para onde vai, ou o motivo | Trechos |
|---|---|---|---|
| pingente da manopla, símbolo de Helm | item | Manopla de Helm | a manopla se fechou na sua mão; tamanho de um pingente: era o símbolo sagrado do deus, num colar |
| escudo dourado de Siefried | item | Escudo de Siefried | o escudo dourado que forjara |
| elmo fechado do cavaleiro | item | Elmo da Vigilância | armadura completa e elmo fechado |
| maça | item | Maça do Peso Certo | escudo, maça e funda; a maça, o escudo grande |
| escudo grande | item | Escudo de Siefried | armadura, escudo, maça; a maça, o escudo grande |
| funda | item | Funda da Oração | maça e funda; pontaria da funda |
| armadura | fora | armadura fica fora do monte, por ordem do Rafael (fala 645035d6) | lutar com armadura |
| manopla que apareceu na galeria | fora | é do deus ou da visão, não uma coisa que se carregue | Uma manopla de aço surgiu |
| espada da energia de Helm | fora | é um poder, não um objeto: o kit de Helm já tem a Espada do Buscador; a decisão é do P370 e do P378 | uma espada feita da energia; qualquer lâmina |
| cesta de comida e vinho | fora | é de outra pessoa ou de uma cena que passou; ela não ficou com o objeto | uma cesta de comida e vinho |
| casa, móveis e comida dos Ironthew | fora | ficou para trás, com a vida que Baeloth interrompeu | os móveis, a comida |
| dinheiro das rinhas | fora | ficou para trás, com a vida que Baeloth interrompeu | bom dinheiro |
| equipamento e provisões da partida | fora | palavra geral, sem objeto definido | com equipamento pesado; reuniu equipamento e provisões |
| palavras sem objeto | fora | sentido figurado, nome próprio ou verbo: não há objeto | como metal na forja; não lança feitiços; presa na obra |

### Kaira

| Objeto | Decisão | Para onde vai, ou o motivo | Trechos |
|---|---|---|---|
| pedra lisa de rio | item | Pedra de Rio | uma pedra lisa de rio, a lembrança; guardou a pedra de rio |
| tiara de prata de Solveig | item | Tiara de Solveig | a sua tiara de prata |
| cajado de madeira | item | Cajado da Fonte Quieta | armas simples, que não a prendessem: um cajado de madeira |
| funda | item | Funda dos Seixos | uma funda com |
| balas de pedra | monte | `bull01` | pequenas balas de pedra |
| robe | fora | armadura fica fora do monte, por ordem do Rafael (fala 645035d6) | O robe escondia |
| cesto do abandono | fora | ficou para trás, com a vida que Baeloth interrompeu | deixaram num cesto; No cesto havia; no cesto, na noite |
| escudo com a cornucópia | fora | é do deus ou da visão, não uma coisa que se carregue | um escudo com uma cornucópia |
| pergaminhos dos magos | fora | o texto diz que ela não depende deles | de pergaminhos alheios |
| componentes colhidos | fora | ficou para trás, com a vida que Baeloth interrompeu | colhia componentes |
| ouro recusado | fora | ela não o aceitava | sem aceitar ouro |
| palavras sem objeto | fora | sentido figurado, nome próprio ou verbo: não há objeto | não está na armadura pesada; seu corpo em arma; correntes sutis; enche a minha taça; instrumento de combate; Balança da Vida; Costa da Espada |

### Bodil

| Objeto | Decisão | Para onde vai, ou o motivo | Trechos |
|---|---|---|---|
| martelo de guerra | item | Martelo de Bodil | o martelo de guerra, sua ferramenta de trabalho |
| elmo com chifres de touro | item | Elmo da Hornraven | um elmo com chifres de touro |
| escudo-torre | item | Escudo-Torre da Hornraven | o escudo-torre |
| martelos de arremesso e escudos grandes | monte | `bdhamm03` | martelos de guerra e de arremesso, escudos grandes |
| as armas que Baeloth deixou | monte | `bdhamm03` | menos as armas |
| armadura completa | fora | armadura fica fora do monte, por ordem do Rafael (fala 645035d6) | a armadura completa, adornada |
| fios vermelhos das tranças | fora | estão no cabelo e no retrato; não se tiram | com fios vermelhos |
| martelo da luta contra os cinco | fora | era o da tribo: ela fez o seu depois, em Mirabar | feriu com o martelo |
| machado | fora | é de outra pessoa ou de uma cena que passou; ela não ficou com o objeto | com um machado |
| lança em chamas de Gruumsh | fora | é do deus ou da visão, não uma coisa que se carregue | uma lança em chamas |
| livros e pergaminhos da tribo | fora | ficou para trás, com a vida que Baeloth interrompeu | poucos livros e pergaminhos |
| saques da tribo | fora | ficou para trás, com a vida que Baeloth interrompeu | armas, ouro, animais e comida; Tomavam riquezas |
| carne e bebida | fora | comida, bebida ou mantimento: não vira item único | comiam carne; ao consumo da carne; a primeira bebida |
| armas do treino | fora | palavra geral, sem objeto definido | do corpo e do equipamento; armas pesadas demais |
| equipamento e roupas da agressão | fora | é de outra pessoa ou de uma cena que passou; ela não ficou com o objeto | o equipamento e as roupas |
| o que ela forjava para vender | fora | ficou para trás, com a vida que Baeloth interrompeu | todo tipo de metal e minérios em armaduras, armas e ferramentas, com adornos e gravuras |
| palavras sem objeto | fora | sentido figurado, nome próprio ou verbo: não há objeto | um mapa de cicatrizes; anão do escudo |

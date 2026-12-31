# Itens em equilíbrio: componente 2420 (P321 e P340), decidido em 30/12/2026

Vale a lei do equilíbrio (P341). Medido na leva 12 ainda montando (até o 2280): `itens_dominados.py` (univo-core/entregas-eet) deu 35 dominados; `armas_fora_da_curva.py` deu 7 armas acima de 1,5 vez a régua.
**Estado: escrito (`equilibrio_de_itens.tph`, teste e conferidor), ainda NÃO instalado numa cópia inteira nem jogado.** Páginas conferidas pela parise-linux: `univo-core/entregas-eet/PAGINAS-DO-2420.md`. Os números "depois" das armas são simulação.

Regras de escrita: achar o item pelo NOME (as cópias `uvj*` mudam de número a cada montagem; `z0*`, `u*` e `uvj*` têm o mesmo texto de nome), trocar o texto de cada descrição (cada cópia tem a sua), escrever o valor final, instalar depois do 2300 e do 2410 e antes do 1690.

## Muda
| Item (nome exato) | Hoje | Fica | Fonte |
|---|---|---|---|
| Anel de Resistência ao Gelo, a Choque, a Ácido | 15% (efeitos 28, 29, 27) | 40% | O IWD2 dá 3/- aos quatro anéis; o do Fogo já está em 40% na cópia (`zring02z`), como o do BG2 (`ring02`) |
| Anel de Regeneração (`z0ring97`, `uvj538`) | 1 ponto a cada 10 rodadas (98: 60, 3) | 1 por rodada (98: 6, 3) | BG2, `ring31`, mesmo nome. Não mexer no `bdwolfd1` |
| Anel da Regeneração Maior | 1 a cada 3 rodadas (98: 18, 3) | 1 a cada 3 segundos (98: 3, 3; conferir no `ring39`) | BG2, Anel de Gaxx |
| Anel de Desvio de Projéteis | 10% contra projétil | mais CA +4 contra projétil (0: 4, 2) | IWD, Escudo Grande +1 de Desvio de Projéteis (`ushld2b`), mesma magia |
| Anel de Ação Livre (`uvj729`, `zring09z`) | falta a imunidade à `spcl522` | ganha o efeito 206 (-1, 175, `spcl522`) | BG2, `bdring09`, mesmo item |
| Escudos Pequenos da Fortitude, da Fortitude Aumentada, da Invisibilidade +1 e Loucura do Soldado | CA contra projétil -1 ou -2 | +1 | **Erro de conversão**: no IWD2 (`00shld91` a `93`, `00shldff`) é "+1 vs. missile weapons". O texto passa a dizer |
| Cabeça-Dura e Penhascos de Targos | -3 e -2 contra projétil e perfuração | -1 nos dois | O broquel comum do IWD2 e do BG perde só o 1 de base; o encanto vale contra tudo |
| Escudo das Estrelas Cadentes (`shld07`, `shld07a`) | +4 contra projétil | mais 10% de resistência a projétil (89) | IWD, `ushld2b`: é o mesmo escudo do DMG, tabela 107 (+1, +4 contra projéteis) |
| Armadura de Placas de Mithril (`plat09`, `uvj130`; NÃO o `bruenpla`) | 70 libras, Força 15, `plat09` sem descrição | 35 libras, sem Força mínima, com descrição | Metade do peso: SRD 3.5, mithral. Sem Força mínima: 5ª edição, Mithral Armor. |
| Botas Silenciosas | furtividade +7 | +25 | SRD 3.5, botas élficas: +5 em Mover-se em Silêncio, 5% por ponto. |
| Botas do Galho Seco | "Entangle" em inglês | "Emaranhar" | A proibição a druida (319) e a patrulheiro (marca) está no texto do IWD2: fica |
| Anel do Inverno | 35% de frio | 60% | No IWD2 ele é 7/- e o de Resistência ao Gelo 3/-: 4 pontos a mais, 5% cada, sobre os 40% |
| Devastadora +6 (`halb11`) | 3d6 de veneno | 2d6 | 2d6 é o maior dano extra fixo de arma no SRD 3.5 (Holy, Bane); passava de 1,5 quando os arcos desceram |
| Devastadora +6 (`halb11`) | decapita em 10% dos golpes | 5% | SRD 3.5, *Vorpal*: só no 20 natural, 5% (a confirmação do crítico não foi descontada). De 1,52 para 1,33 vez a régua (conta do núcleo, 31/12) |
| Armadura do Antílope (`plat16`, `palplat`) | perdia em tudo para a de Shuruppak (`plat22`) | mais imunidade ao medo e ao pânico | O texto do item ("infundindo-a com sua coragem e nobreza"); tamanho: SRD 3.5, *Aura of Courage*. Juntar as duas é decisão nossa (P341) |
| Chapéu, coroa, diadema, capuz e lenço (10 nomes) | protegem de golpe crítico, sem dizer | não protegem | O texto nunca prometeu, e só elmo protege; é a marca que as pedras Ioun já têm |
| Seis elmos (Espelhado, Patriota, Gritaria, Mãos Negras, Visão de Dragão, Bocarra) | protegem de golpe crítico, sem dizer | o texto diz | São elmos |
| Pedra Ioun Rosa Empoeirada (`helm19`) | CA +1 | CA +1 e salvamentos +1 (33 a 37) | DMG da 2ª edição, pedras Ioun: "+1 protection". |
| Capa do Caçador Errante | esconder-se +10 | esconder-se +20 e furtividade +20 | IWD2 dá +2; a capa élfica é +5 no SRD e 50 no BG2, 10 por ponto; na 5ª edição esconder-se e mover-se são uma perícia só. As botas da família (+3, hoje 15) seguem a mesma conta: +30 e +30 |
| Capa de Proteção Melhorada (`clck31`) | à venda na Cerca Alta, nível 1 | sai do `highhedg.sto`, vai ao `ribald.sto`, com bloco no `baldur.bcs` como o do `blackpits.baf` | Aceleração Melhorada é magia de 6º círculo: não é do nível 1 |
| Crom Faeyr (`hamm09`) | Força 25, +5 elétrico | Força 21, +1d6 elétrico | O próprio cinturão da receita dá 21 (`belt08`); elétrico: SRD 3.5, Shock |
| Espigão de Ixil +6 (`sper12`) | preso, sofre 1d6+5 por rodada | 1d6 por rodada (só os efeitos 12 atrasados perdem o +5) | SRD 3.5, dano de energia +1d6 |
| Arco Longo +4: Martelo e Arco Curto do Entusiasmo +3 | 3 ataques | 2 (efeito 1: 2; e o 177 `uvarct` vira `uvarcp`) | PHB, tabela 45: arco 2/1 |
| Arco Longo Composto de Mestre (`z0bowc02`) | +2 e +2 | acerto +2, dano +1 (o comum, `bow01`, é +1 e +1) | IWD2: a obra-prima só soma 1 no acerto |
| Gorro do Gigante Triste (`z1shldsg`, `uvj662`) | CA +4, e 0 contra projétil e perfuração, sem dizer | +4 (+3 contra os dois) | A mesma regra do Cabeça-Dura: o broquel perde só o 1 de base (leva 14) |
| Sentinela (`shld22`, `chalshld`) | só CA +5: perdia em tudo para o Escudo de Kazrah | mais fator de velocidade da arma +2 | 5ª edição (DMG) e BG3, *Sentinel Shield*: vantagem ou +3 na iniciativa. A iniciativa da 2ª edição é o fator de velocidade (d10); o passo é o da pedra Ioun do SoD (`bdioun02`) |
| Couro Rústico (`leat25`) | -15 em Mover-se em Silêncio e mais nada | mais 5% contra corte, esmagamento, perfuração e projétil | O texto do próprio item: "compensa em resistência, protegendo contra os golpes mais duros". Conta: SRD 3.5, armadura leve de adamante, 1/-; 5% por ponto. Passa a ter loja |
| Elmo de Dragão (`helm21`) | 25% de fogo, frio e raio: o Elmo da Rocha dá o mesmo e mais | mais 3 no salvamento contra sopro | 5ª edição (DMG), *Dragon Scale Mail*: vantagem contra sopro de dragão; vantagem vale 3,3 no d20 |
| Presente da Paz (`chalhelm`) | 50% de fogo, frio e raio, com o texto de 20% | 20% | O `helm04`, o mesmo elmo, e o texto dos dois |
| Anel do Camaleão Menor, normal e Maior | esconder-se +5, +10, +15 (o texto do Maior diz +3) | +10, +20 e +30, também em Mover-se em Silêncio | A conta da Capa e das Botas do Caçador Errante, acima: 10 por ponto do IWD2, uma perícia só |
| Besta Pesada da Velocidade +2 (`uhxbw3b`, `uvj241`) | acerto +4, dano +4 | acerto +2, dano +4 | BG2, Besta Pesada +2 (`xbow07`) e Harold. Com +4 passava de 1,5 da régua no nível 7 (1,57) |

Simulado: Martelo 1,81 para 1,29; Entusiasmo 1,71 para 1,22; Espigão 1,50 para 1,25; Crom Faeyr 1,83 para 1,53 só com a Força (falta simular com o 1d6).

## Fica, com motivo (vai para um `docs/itens-dominados-motivos.json`)
- **Escada de +N com nome próprio:** Armadura de Fallorain, Bastião de Magma, Cota dos Mortos, Protetora da Segunda, Penhascos de Targos, e os 9 da escada do relatório do parise-linux.
- **Força mínima 12 contra 15:** Graça Salvadora e Pena de Coruja; é a própria história da Pena ("slender warriors"). O programa não olha atributo mínimo.
- **Capa Élfica:** só perde para a Piwafwi do Solaufein, que vira pó na luz (`ar2500.bcs`).
- **Capa do Fazendeiro e Anel Aramita:** já consertados pelo 2300.
- **Dardo, no nível 1 (1,70):** o livro dá 3 por rodada (PHB, tabela 45); são 3 pontos de dano a mais, e no nível 7 já não passa.
- **Mangual Lacerante dos Elementos +5 (1,50):** no limite; fogo e frio de 1d6 são do SRD e do IWD2.

## Régua consertada
`armas_fora_da_curva.py` dava 5 pontos de perícia no nível 1; a criação só deixa 2. Agora usa 2.

## Componente 2610 (30 e 31/12/2026): seis itens que a equipe forte não podia dispensar
O `equipe_de_itens.py`, na leva 16, deu os dois primeiros como obrigatórios no nível 16: sem o Amuleto de Barreiras a equipe ficava em 88%; sem as Faixas de Foco, em 93% (o limite é 95%). Nos dois, o número não era da fonte.

| Item | Hoje | Fica | Fonte e conta |
|---|---|---|---|
| Faixas de Foco (`z0brachf`) | 15% contra os quatro tipos de golpe | 5% | Icewind Dale 2, texto do item: "Damage reduction 5/+1", ou seja, 5 pontos, e só contra golpe **sem** +1. 5% por ponto (a conta do Couro Rústico) dá 25%. Na 2ª edição, quem tem mais de 4 dados de vida já fere como +1 (Dungeon Master Guide, tabela 48, "4+1 or more": https://adnd2e.fandom.com/wiki/Immunity_to_Weapons_(DMG), transcrição de fã); medido na leva 16, dos inimigos só 16% no BG2 e 10% no Trono de Bhaal têm até 4 níveis e nenhuma arma +1. 25% x 16% = 4%, arredondado para 5% |
| Amuleto de Barreiras (`fcaml01`) | 50% de resistência à magia | 20% | O item não existe no Icewind Dale 2: é do autor do conversor. SRD 3.5, Mantle of Spell Resistance: resistência 21. O conjurador joga 1d20 + nível contra 21; com nível 16, o do momento em que o item pesava, falha com 1 a 4: 4 em 20. O Reflexo Frio, do Icewind Dale 2, também dá 20%. CA +2, a proteção contra petrificação e o veto a lançar magia ficam |
| Armadura de Placa Sarevok (`c#stsrva`) | 30% de resistência à magia, placa completa +2 | 10%, a mesma placa +2 | Não existe em nenhum dos jogos nem em livro: é do autor do Endless BG1. SRD 3.5, [Magic Armor](https://www.d20srd.org/srd/magicItems/magicArmor.htm), propriedade Spell Resistance: 13, 15, 17 ou 19. Mesma conta do amuleto, com a maior: 1d20 + 16 contra 19 falha com 1 e 2, 2 em 20 |
| Escudo Torre +3 (`ushld3b`) | 15% contra corte, esmagamento e perfuração | 5% nos três; CA +4, -2 no ataque e 15% de fogo ficam | O número é do Icewind Dale, mas nenhum livro dá redução de golpe a escudo. Fica o menor degrau, 1/-, 5% por ponto (a conta do Couro Rústico). O -2 no ataque é o do escudo de corpo no SRD 3.5 |
| Escudo Argent +2 (`argent`) | 25% de resistência à magia | 10%, o mesmo +3 | SRD 3.5, Spell Resistance em escudo: 13, 15, 17 ou 19. A conta da Armadura de Sarevok, com a maior |
| Grande Unidade de Metal (`secret05`) | CA -10 | CA -4 | Placa completa é CA 1 (Player's Handbook) e o maior encanto de armadura do Dungeon Master Guide é +5. Golpe pelas costas, 5% de magia e os vetos (feitiço, esconder-se, ladrão) ficam. Empata com a Placas Completa Drow +5 |

**A armadura, medida em 30/12 no nível 16** (conta de papel, equipe do topo fixa, Defensor já com a postura do Pathfinder; parte da força que sobra sem ela, em dois cenários): com 30%, 94 e 93%; com 20%, 96 e 95%; **com 10%, 98 e 97%**; com 0, 100 e 99%. Tirar também um ponto de armadura não muda a conta: fica o +2.

O Amuleto de Diorito `chalcy3` (50% o tempo todo) não entra: só o Preferido de Cyric o leva, marcado para não cair. A conta o dava como da equipe; o `balanco_armas.py` passou a respeitar essa marca.

**Escudos e Grande Unidade de Metal, medidos em 31/12/2026** (conta de papel; parte da força que sobra sem a peça, cenários 0 a 3; o limite é 95% e a busca erra até uns 2 pontos):

| Sem o quê | Antes | Depois |
|---|---|---|
| escudo, nível 16 | 95 / 94 / 94 / 93% | 99 / 96 / 96 / 96% |
| Grande Unidade de Metal, nível 30 | 98 / 91 / 94 / 92% | 98 / 97 / 97 / 98% |

Só um dos dois escudos no número novo não bastava em todo cenário. No nível 30 os escudos já estavam com o número novo e o Kensai sem armadura (2560). Nada disto foi jogado.

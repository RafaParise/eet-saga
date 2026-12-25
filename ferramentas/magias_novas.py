"""magias_novas.py - P93: as 48 magias do Icewind Dale 2 que a saga nao tinha (33 por criar, 15 parecidas), em dados. Quem monta: gerar_magias_iwd2.py.

Numeros: a ficha original (fichas_magias_iwd2.py). Conversoes da 3a para a 2a edicao, as mesmas dos kits (docs/kits-iwd2-conversoes.json):
rodada de 7 s -> 6 s; resistencia X/- -> 5% por ponto; Fortitude -> morte, Reflexos -> sopro, Vontade -> feiticos; 8o e 9o nivel divino -> 7o, o maior da 2a edicao.
"""
MORTE, SOPRO, FEITICO = 4, 2, 1
CORTE, FRIO, ELET, FOGO, MAGICO = 0x100, 2, 4, 8, 0x40
METADE = 0x100
EU, OUTRO = 1, 2


def e(op, p1=0, p2=0, dur=0, t=None, alvo=OUTRO, res="", prob=(0, 100), dado=(0, 0), salva=0, bonus=0, esp=0, resiste=3):
    """um efeito; res '@' = o arquivo da propria magia. t: 0 com duracao, 1 na hora, 4 depois de dur"""
    return dict(op=op, p1=p1, p2=p2, dur=dur, t=(0 if dur else 1) if t is None else t, alvo=alvo, res=res, prob=prob, dado=dado, salva=salva, bonus=bonus, esp=esp, resiste=resiste)


def dano(tipo, qtd, faces, mais=0, salva=0, metade=True, **k):
    return e(12, mais, tipo << 16, dado=(qtd, faces), salva=salva, esp=METADE if salva and metade else 0, resiste=1, **k)


def brilho(res, alvo=OUTRO):
    return e(215, res=res, alvo=alvo, resiste=2)


def so_uma(alvo=OUTRO):
    """nao acumula consigo mesma: tira a anterior antes de por a nova"""
    return e(321, res="@", alvo=alvo, resiste=2)


def convoca(lista, dur):
    """lista: (criatura do IWD2, quantas, de %, ate %)"""
    return [e(67, 0, 0, dur=dur, t=0, alvo=EU, res=c, prob=(a, b), resiste=2) for c, q, a, b in lista for _ in range(q)] + [e(215, 0, 2, alvo=EU, res="spmonsum", resiste=2)]


def atributo(op, dur):
    """1d4+1: quatro faixas de 25%, como na ficha original"""
    return [e(op, v, dur=dur, prob=p) for v, p in ((2, (0, 25)), (3, (26, 50)), (4, (51, 75)), (5, (76, 100)))]


VEM = "As criaturas convocadas lutam ao lado do lançador até serem mortas ou o feitiço acabar."
MONSTRO = [("spwi124", "I", 1, [("dog", 1, 0, 33), ("beetl", 1, 34, 66), ("gobln", 1, 67, 100)], "um cachorro, um besouro ou um goblin"),
           ("spwi230", "II", 2, [("spidr", 1, 0, 33), ("wolf", 1, 34, 66), ("orc", 1, 67, 100)], "uma aranha, um lobo ou um orc"),
           ("spwi309", "III", 3, [("elzds", 1, 0, 25), ("enoro", 1, 26, 50), ("lmr", 1, 51, 75), ("wwlf", 1, 76, 100)], "um homem-lagarto de elite, um neo-orog de elite, um lêmure ou um lobisomem"),
           ("spwi407", "IV", 4, [("hkh", 1, 0, 25), ("min", 1, 26, 50), ("mum", 1, 51, 75), ("rmyc", 1, 76, 100)], "um horror farpado, um minotauro, uma múmia ou um micônida vermelho"),
           ("spwi505", "V", 5, [("fsal", 1, 0, 33), ("sal", 1, 34, 66), ("yeti", 1, 67, 100)], "uma salamandra do gelo, uma salamandra ou um yeti"),
           ("spwi611", "VI", 6, [("oty", 1, 0, 50), ("uhk", 1, 51, 100)], "um otyugh ou um monstro da úmbria"),
           ("spwi703", "VII", 7, [("gmum", 1, 0, 50), ("scg", 1, 51, 100)], "uma múmia maior ou um scrag"),
           ("spwi803", "VIII", 8, [("bsc", 1, 0, 25), ("cyc", 1, 26, 50), ("dnd", 1, 51, 75), ("raba", 1, 76, 100)], "um carniceiro, um ciclope, um afogador ou um abishai vermelho"),
           ("spwi902", "IX", 9, [("frgnt", 1, 0, 25), ("gfyr", 1, 26, 50), ("gwwlf", 1, 51, 75), ("rem", 1, 76, 100)], "um gigante do gelo, um feyr maior, um lobisomem maior ou um remorhaz")]
ANIMAL = [("sppr150", "I", 1, [("dog", 1, 0, 33), ("cat", 3, 34, 67), ("drat", 3, 68, 100)], "um cachorro, três gatos ou três ratos terríveis"),
          ("sppr250", "II", 2, [("wlf", 1, 0, 33), ("snk", 1, 34, 67), ("dog", 2, 68, 100)], "um lobo, uma cobra ou dois cachorros"),
          ("sppr350", "III", 3, [("bber", 1, 0, 19), ("snk", 1, 20, 40), ("wlf", 2, 41, 60), ("abor", 1, 61, 80), ("pnt", 1, 81, 100)],
           "um urso negro, uma cobra, dois lobos, um javali ártico ou uma pantera"),
          ("sppr402", "IV", 4, [("dwlf", 1, 0, 33), ("bber", 2, 34, 67), ("pnt", 2, 68, 100)], "um lobo terrível, dois ursos negros ou duas panteras"),
          ("sppr501", "V", 5, [("cber", 1, 0, 25), ("dwlf", 2, 26, 50), ("bber", 4, 51, 75), ("wrg", 1, 76, 100)], "um urso das cavernas, dois lobos terríveis, quatro ursos negros ou um worg"),
          ("sppr602", "VI", 6, [("gvpr", 1, 0, 16), ("dber", 1, 17, 33), ("slon", 1, 34, 50), ("wtwlf", 1, 51, 67), ("cber", 2, 68, 83), ("wrg", 1, 84, 100)],
           "uma víbora gigante, um urso terrível, um leão malhado, um lobo das estepes, dois ursos das cavernas ou um worg"),
          ("sppr750", "VII", 7, [("ear16", 1, 0, 16), ("wat16", 1, 17, 33), ("pber", 2, 34, 50), ("wtwlf", 2, 51, 67), ("cber", 4, 68, 84), ("wrg", 4, 85, 100)],
           "um elemental da terra, um elemental da água, dois ursos polares, dois lobos das estepes, quatro ursos das cavernas ou quatro worgs"),
          ("sppr850", "VIII", 7, [("ear20", 1, 0, 20), ("wat20", 1, 21, 40), ("ear16", 2, 41, 60), ("wat16", 2, 61, 80), ("pber", 4, 81, 100)],
           "um elemental da terra maior, um grande elemental da água, dois elementais da terra, dois elementais da água ou quatro ursos polares"),
          ("sppr950", "IX", 7, [("ear24", 4, 0, 16), ("wat24", 4, 17, 33), ("ear20", 2, 34, 50), ("wat20", 2, 51, 67), ("ear16", 4, 68, 83), ("wat16", 4, 84, 100)],
           "de dois a quatro elementais da terra ou da água, dos comuns aos anciãos")]
RESSALVA_NIVEL = "No Icewind Dale 2 é de {}º nível; na 2ª edição o maior nível divino é o 7º."

# iwd2, nomes (pt, en), onde = [(tipo, nivel, quem)] tipo 1 arcana, 2 divina; quem: C clerigo, D druida, so nas divinas; '-' = so por dominio, '+' = clerigo recebe pela tabela da classe
# alvo: 1 criatura, 4 lugar, 5 proprio; proj: numero do cabecalho ou nome do projetil novo; niveis: onde a ficha muda; f(nivel) -> efeitos
M = []


def magia(iwd, pt, en, onde, alvo, f, texto, niveis=None, proj=1, hostil=False, dur="Instantânea", area="Especial", salva="Nenhuma", alcance="Visão do lançador", escudo=False, clona=None):
    M.append(dict(iwd=iwd, pt=pt, en=en, onde=onde, alvo=alvo, f=f, texto=texto, niveis=list(niveis or range(1, 31)), proj=proj, hostil=hostil, dur=dur, area=area, salva=salva, alcance=alcance, clona=clona))


POR_NIVEL, UMA = "1 rodada/nível", [1]
for iwd, rom, nv, lista, quais in MONSTRO:
    cl = [(2, nv, "C")] if nv < 7 else [(2, 7, "+")]
    magia(iwd, f"Invocar Monstro {rom}", f"Summon Monster {rom}", [(1, nv, "")] + cl, 4, lambda n, x=lista: convoca(x, 18 + 6 * n),
          f"Este feitiço convoca, ao acaso, {quais}. {VEM}", dur="3 rodadas + 1 rodada/nível")
for iwd, rom, nv, lista, quais in ANIMAL:
    magia(iwd, f"Invocar Aliado da Natureza {rom}", f"Summon Nature's Ally {rom}", [(2, nv, "D")], 4, lambda n, x=lista: convoca(x, 6 * n),
          f"Este feitiço convoca, ao acaso, {quais}. {VEM}" + (" " + RESSALVA_NIVEL.format({"VIII": 8, "IX": 9}[rom]) if rom in ("VIII", "IX") else ""), dur=POR_NIVEL)

magia("spwi909", "Égide", "Aegis", [(1, 9, "")], 5, lambda n: [so_uma(EU)]
      + [e(op, 75, dur=60, alvo=EU) for op in (27, 28, 29, 30)] + [e(0, 5, 0, dur=60, alvo=EU), e(166, 15, dur=60, alvo=EU), e(325, 2, dur=60, alvo=EU), e(218, min(10, max(1, n // 2)), dur=60, alvo=EU)]
      + [e(102, k, dur=60, alvo=EU) for k in (1, 2, 3)] + [e(101, 0, k, dur=60, alvo=EU) for k in (157, 154, 158, 109, 40, 126, 175, 16)] + [e(142, 0, 63, dur=60, alvo=EU), brilho("abjurh", EU)],
      "Protege o lançador com 75% de resistência a ácido, frio, fogo e eletricidade, 5 pontos a mais na Classe de Armadura, 15% de resistência a magia e +2 em todas as jogadas de salvamento, além dos efeitos de "
      "Pele de Pedra (uma pele a cada 2 níveis, até 10), Globo Menor de Invulnerabilidade (feitiços de 1º a 3º nível) e Ação Livre.", niveis=[1, *range(4, 21, 2)], dur="10 rodadas", area="O lançador", alcance="0")
magia("sppr729", "Aura de Vitalidade", "Aura of Vitality", [(2, 7, "D")], 5, lambda n: [so_uma()] + [e(op, 4, dur=6 * n) for op in (44, 15, 10)] + [e(142, 0, 177, dur=6 * n), brilho("alterh")],
      "O druida emana uma energia que dá +4 de Força, Destreza e Constituição a todos os aliados na área.", proj="uvma5", dur=POR_NIVEL, area="Raio de 1,5 metro", alcance="0")
magia("spwi525", "Esferas de Relâmpago", "Ball Lightning", [(1, 5, "")], 5, lambda n: [e(111, 8 if n >= 15 else max(4, n // 2), dur=6 * n, t=0, alvo=EU, res="blightn"), brilho("invoch", EU)],
      "Cria pequenas esferas de eletricidade para arremessar, até 5 por rodada. A esfera que acerta estoura e causa 2d6 pontos de dano elétrico a todos num raio de 1,5 metro. "
      "O feitiço cria 1 esfera a cada 2 níveis do lançador (mínimo de 4, máximo de 8); elas somem quando a duração acaba.", dur=POR_NIVEL, area="O lançador", alcance="0")
magia("spwi323", "Piscar", "Blink", [(1, 3, "")], 5, lambda n: [so_uma(EU), e(272, 1, 3, dur=6 * n, alvo=EU, res="uvmblnk"), e(54, -4, dur=6 * n, alvo=EU), e(60, 20, 0, dur=6 * n, alvo=EU), e(60, 20, 1, dur=6 * n, alvo=EU),
                                                              e(142, 0, 166, dur=6 * n, alvo=EU), brilho("alterh", EU)],
      "O lançador oscila entre o plano material e o etéreo. Metade dos ataques com armas contra ele falha, mas os ataques dele também sofrem (4 de penalidade, 20% no dado) e seus feitiços têm 20% de chance de falhar.",
      dur=POR_NIVEL, area="O lançador", alcance="0")
magia("spwi228", "Armadura da Morte", "Death Armor", [(1, 2, "")], 5, lambda n: [so_uma(EU), e(177, 0, 2, dur=6 * n, alvo=EU, res=f"uvmdar{max(1, min(5, n // 2))}"), e(142, 0, 68, dur=6 * n, alvo=EU), brilho("necroh", EU)],
      "Uma energia negra envolve o lançador e fere quem o atinge em combate corpo a corpo: 1d4 pontos de dano mágico, mais 1 ponto a cada 2 níveis do lançador (máximo de 1d4+5). Mortos-vivos e golens não são afetados.",
      dur=POR_NIVEL, area="O lançador", alcance="0")
MANDA = [e(324, 6, 98, res="@", resiste=2), e(177, 0, 2, res="destself", salva=FEITICO, resiste=2), e(215, res="abjurh", salva=FEITICO, resiste=2)]
magia("spwi524", "Dispensar", "Dismissal", [(1, 5, ""), (2, 4, "C")], 1, lambda n: MANDA,
      "A criatura convocada escolhida volta ao lugar de onde veio, se falhar na jogada de salvamento. Não tem efeito em criaturas que não foram convocadas.", niveis=UMA, hostil=True, area="1 criatura", salva="Feitiço anula")
magia("spwi718", "Banimento", "Banishment", [(1, 7, ""), (2, 6, "C")], 4, lambda n: MANDA,
      "Todas as criaturas convocadas na área voltam ao lugar de onde vieram, se falharem na jogada de salvamento. Não tem efeito em criaturas que não foram convocadas.", niveis=UMA, proj="uvmt15", hostil=True,
      area="Raio de 4,5 metros", salva="Feitiço anula")
magia("sppr901", "Legião Elemental", "Elemental Legion", [(2, 7, "D")], 4, lambda n: convoca([("ear16L", 1, 0, 100), ("wat16L", 1, 0, 100), ("fir16L", 1, 0, 100), ("air16L", 1, 0, 100)], 18 + 6 * n),
      "Convoca quatro elementais de 16 dados de vida, um de cada plano elemental. Eles atacam qualquer criatura à vista, inclusive o lançador e seus companheiros, que não esteja sob Proteção contra o Mal. " + RESSALVA_NIVEL.format(9),
      dur="3 rodadas + 1 rodada/nível")
magia("spwi419", "Emoção: Fúria", "Emotion: Rage", [(1, 4, "")], 4, lambda n: [so_uma(), e(44, 2, dur=30), e(10, 2, dur=30), e(37, 1, dur=30), e(0, -1, 0, dur=30), e(142, 0, 4, dur=30), brilho("enchah")],
      "Cria a emoção da fúria. Todas as criaturas na área recebem +2 de Força e de Constituição e +1 nas jogadas de salvamento contra feitiços, mas pioram a Classe de Armadura em 1 ponto.", niveis=UMA, proj="uvmt10",
      dur="5 rodadas", area="Raio de 3 metros")
magia("spwi910", "Olhos do Carrasco", "Executioner's Eyes", [(1, 9, "")], 5, lambda n: [so_uma(), e(278, 4, dur=60), e(301, 4, dur=60), brilho("divinh")],
      "Os aliados na área enxergam as fraquezas de todas as criaturas: +4 nas jogadas de ataque e +4 na margem de acerto crítico (quem acerta crítico com 20 passa a acertar com 16 a 20).", niveis=UMA, proj="uvma15",
      dur="10 rodadas", area="Raio de 4,5 metros", alcance="0")
magia("spwi810", "Esfolar", "Flaying", [(1, 8, "")], 1, lambda n: [dano(CORTE, max(16, n), 4, salva=MORTE)] + [e(12, max(3, n // 5), 0, dur=6 * k, t=4, salva=MORTE, resiste=1) for k in range(1, 11)] + [brilho("necroh")],
      "Arranca a carne do alvo: 1d4 pontos de dano de corte por nível do lançador (máximo de 30d4). A ferida ainda sangra por 10 rodadas, com 1 ponto de dano por rodada a cada 5 níveis do lançador (mínimo de 3). "
      "Quem passa na jogada de salvamento sofre metade do dano inicial e não sangra.", niveis=[1, *range(17, 31)], hostil=True, dur="10 rodadas", area="1 criatura", salva="Morte reduz à metade")
magia("sppr117", "Dedos de Gelo", "Frost Fingers", [(2, 1, "D")], 4, lambda n: [dano(FRIO, 1, 3, mais=min(10, n), salva=SOPRO), e(40, dur=12, salva=SOPRO, resiste=1)],
      "Um frio cortante sai das mãos do druida em leque. Cada criatura atingida sofre 1d3 pontos de dano por frio, mais 1 ponto por nível do lançador (máximo de 1d3+10), e fica lenta por 2 rodadas. "
      "Quem passa na jogada de salvamento sofre metade do dano e não fica lento.", niveis=range(1, 11), proj=449, hostil=True, area="Leque de 1,5 metro", salva="Sopro reduz à metade", alcance="1,5 metro")
magia("spwi227", "Laço Elétrico de Gedlee", "Gedlee's Electric Loop", [(1, 2, "")], 5, lambda n: [e(324, 0, 43, res="@", resiste=2), dano(ELET, max(1, min(5, n // 2)), 6, salva=SOPRO), e(45, dur=6, salva=SOPRO, resiste=1), e(215, alvo=EU, res="geloopx", resiste=2)],
      "Um anel de eletricidade parte do lançador: 1d6 pontos de dano elétrico a cada 2 níveis (máximo de 5d6) em todas as outras criaturas na área, que ficam atordoadas por 1 rodada. "
      "Quem passa na jogada de salvamento sofre metade do dano e não fica atordoado.", niveis=[1, 4, 6, 8, 10], proj=452, hostil=True, area="Raio de 1,5 metro", salva="Sopro reduz à metade", alcance="0")
magia("sppr801", "Aura Sagrada", "Holy Aura", [(2, 7, "C")], 5, lambda n: [so_uma(), e(0, 4, 0, dur=6 * n), e(166, 25, dur=6 * n), e(325, 4, dur=6 * n), e(101, 0, 5, dur=6 * n), e(101, 0, 241, dur=6 * n),
                                                                         e(177, 0, 2, dur=6 * n, res="uvmholy"), e(142, 0, 0, dur=6 * n), brilho("abjurh")],
      "Uma luz divina envolve os aliados na área: 4 pontos a mais na Classe de Armadura, +4 em todas as jogadas de salvamento, 25% de resistência a magia e imunidade a encantamento e domínio. "
      "A criatura maligna que atingir um protegido em combate corpo a corpo fica cega por 3 rodadas se falhar na jogada de salvamento contra morte. " + RESSALVA_NIVEL.format(8), proj="uvma20", dur=POR_NIVEL, area="Raio de 6 metros", alcance="0")
magia("sppr428", "Lâmina de Gelo", "Ice Blade", [(2, 3, "C"), (2, 2, "D")], 5, lambda n: [e(111, dur=24 + 6 * n, t=0, alvo=EU, res="iblade"), brilho("invoch", EU)],
      "Um pedaço do frio mais profundo toma na mão do lançador a forma de uma cimitarra. Ela causa 1d8+6 pontos de dano por frio, e quem é atingido fica lento por 2 rodadas se falhar na jogada de salvamento. "
      "A Força do lançador não aumenta o dano: a lâmina não tem matéria.", dur="4 rodadas + 1 rodada/nível", area="O lançador", salva="Especial", alcance="0")
magia("spwi122", "Adaga de Gelo", "Ice Dagger", [(1, 1, "")], 1, lambda n: [e(333, 1, 9, res="effik", resiste=2), dano(FRIO, min(5, n), 4)],
      "O lançador arremessa um estilhaço mágico de gelo: 1d4 pontos de dano por frio por nível (máximo de 5d4) no alvo e 1 ponto de dano por frio em cada criatura a até 1,5 metro dele.", niveis=range(1, 6), proj=405, hostil=True,
      area="1 criatura")
magia("spwi911", "Dominação em Massa", "Mass Dominate", [(1, 9, "")], 4, lambda n: [e(324, 0, k, res="@", resiste=2) for k in (1, 27, 9)] + [e(5, 0, 1003, dur=6 * n, salva=FEITICO, resiste=1), e(142, 0, 43, dur=6 * n, salva=FEITICO, resiste=1),
                                                                                  e(215, res="enchah", salva=FEITICO, resiste=1)],
      "Todos os inimigos na área passam a obedecer ao lançador, como no feitiço Dominação, se falharem na jogada de salvamento. Mortos-vivos, golens e elementais não são afetados.", proj="uvmi20", hostil=True, dur=POR_NIVEL,
      area="Raio de 6 metros", salva="Feitiço anula")
magia("sppr802", "Cura Completa em Massa", "Mass Heal", [(2, 7, "CD")], 5, None,
      "Livra de cegueira, doença, debilidade mental e veneno todos os aliados na área e devolve a eles todos os pontos de vida. " + RESSALVA_NIVEL.format(8), clona=("sppr607", ()), proj="uvma30", area="Aliados num raio de 9 metros", alcance="0")
magia("sppr226", "Fagulhas da Lua", "Moon Motes", [(2, 2, "-")], 4, lambda n: [dano(MAGICO, 4, 4, salva=SOPRO), brilho("wowispt")],
      "Um jorro de esferas brilhantes, da ligação de Selûne com a luz da lua, causa 4d4 pontos de dano mágico a cada criatura no caminho.", niveis=UMA, proj="uvmfagu", hostil=True, area="Cone de 6 metros", salva="Sopro reduz à metade",
      alcance="6 metros")
magia("sppr723", "Monte Cambaleante", "Shambler", [(2, 7, "D")], 4, lambda n: convoca([("shm", 1, 0, 100)], 2400),
      "Convoca um monte cambaleante, que luta ao lado do lançador até ser morto ou o feitiço acabar. " + RESSALVA_NIVEL.format(9), niveis=UMA, dur="8 horas")
magia("sppr524", "Picada de Cobra", "Snakebite", [(2, 3, "D")], 5, lambda n: [e(111, dur=6 * n, t=0, alvo=EU, res="snakebi"), brilho("alterh", EU)],
      "As mãos e os braços do lançador viram cobras, que atacam duas vezes por rodada. Cada ataque causa 1d3 pontos de dano de perfuração, e o alvo que falhar na jogada de salvamento contra morte é envenenado: "
      "fica paralisado e sofre 6 pontos de dano por rodada durante 4 rodadas.", dur=POR_NIVEL, area="O lançador", salva="Especial", alcance="0")
magia("sppr222", "Casco de Tartaruga", "Tortoise Shell", [(2, 3, "D")], 1, None,
      "Um grande casco cobre a criatura escolhida e a isola do mundo: ela não pode agir, e nada a atinge até o feitiço acabar.", niveis=UMA, clona=("iwpr222", (), [e(185, 0, 2, dur=60)]), dur="10 rodadas", area="1 criatura")
magia("sppr719", "Tremor", "Tremor", [(2, 7, "CD")], 5, lambda n: [dano(0, 4, 10, mais=2), e(39, 0, 1, dur=18, salva=SOPRO, resiste=1), e(269, 60, 1, dur=2, resiste=2), e(174, res="eff_p92", resiste=2)],
      "Um tremor rasga o chão. Os inimigos à vista do lançador sofrem 4d10+2 pontos de dano de esmagamento e ficam inconscientes por 3 rodadas se falharem na jogada de salvamento. " + RESSALVA_NIVEL.format(8), niveis=UMA,
      proj="uvmivis", hostil=True, area="Visão do lançador", salva="Sopro anula a inconsciência", alcance="0")
magia("spwi719", "Vômito de Víboras", "Vipergout", [(1, 7, "")], 5, lambda n: [e(272, 6, 3, dur=6 * n, alvo=EU, res="uvmvibo"), e(145, dur=6 * n, alvo=EU), e(145, 0, 1, dur=6 * n, alvo=EU), e(142, 0, 181, dur=6 * n, alvo=EU), brilho("conjuh", EU)],
      "O lançador cospe uma víbora por rodada enquanto o feitiço durar. Cada víbora cai aos pés dele, ataca os inimigos e fica por 3 rodadas. Até cuspir todas, ele não pode lançar feitiços.", dur=POR_NIVEL, area="O lançador", alcance="0")
magia("sppr427", "Muralha de Fogo", "Wall of Fire", [(1, 4, ""), (2, 5, "D")], 4, lambda n: [dano(FOGO, 2, 6, mais=max(7, min(20, n)))],
      "Uma cortina de chamas de 6 metros de comprimento queima quem passa por ela: 2d6 pontos de dano por fogo, mais 1 ponto por nível do lançador (máximo de 2d6+20).", niveis=[1, *range(8, 21)], proj=475, hostil=True,
      dur="5 rodadas", area="Muralha de 6 metros por 1,5 metro")
magia("spwi214", "Força do Touro", "Bull's Strength", [(1, 2, ""), (2, 2, "C")], 1, lambda n: [so_uma(), *atributo(44, 300 * n), e(142, 0, 21, dur=300 * n), brilho("alterh")],
      "Dá à criatura tocada 1d4+1 pontos de Força.", dur="1 hora/nível", area="1 criatura", alcance="Toque")
magia("spwi107", "Esplendor da Águia", "Eagle's Splendor", [(1, 2, "")], 1, lambda n: [so_uma(), *atributo(6, 60 * n), e(142, 0, 53, dur=60 * n), brilho("alterh")],
      "A criatura tocada fica mais segura, eloquente e marcante: ganha 1d4+1 pontos de Carisma.", dur="10 rodadas/nível", area="1 criatura", alcance="Toque")
magia("spwi712", "Barreira Elemental", "Elemental Barrier", [(1, 7, ""), (2, 7, "CD")], 1, lambda n: [so_uma()] + [e(op, 75, dur=6 * n) for op in (27, 28, 29, 30)] + [e(142, 0, 20, dur=6 * n), brilho("abjurh")],
      "Dá à criatura tocada 75% de resistência a ácido, fogo, frio e eletricidade. No Icewind Dale 2 são 15 pontos a menos de cada dano; este motor só tem porcentagem, e cada ponto vale 5%.", dur=POR_NIVEL, area="1 criatura", alcance="Toque")
magia("sppr210", "Barreira Elemental Menor", "Minor Elemental Barrier", [(1, 2, ""), (2, 2, "CD")], 1, lambda n: [so_uma(), e(30, 20, dur=6 * n), e(28, 20, dur=6 * n), e(142, 0, 20, dur=6 * n), brilho("abjurh")],
      "Dá à criatura tocada 20% de resistência a fogo e a frio. No Icewind Dale 2 são 4 pontos a menos de cada dano; este motor só tem porcentagem, e cada ponto vale 5%.", dur=POR_NIVEL, area="1 criatura", alcance="Toque")
magia("spwi623", "Aceleração em Massa", "Mass Haste", [(1, 6, "")], 4, None,
      "Todos os aliados na área dobram a velocidade e ganham um ataque a mais por rodada, sem o cansaço da Aceleração comum. Não acumula consigo mesma nem com feitiços parecidos e anula Diminuir Velocidade. "
      "O lançamento de feitiços não é acelerado.", clona=("spwi305", (93,)), proj="uvma20", dur="3 rodadas + 1 rodada/nível", area="Raio de 6 metros")

# projetil novo: (molde na saga, raio). Medido na saga (25/12): 66 feiticos de raio 256 dizem 4 a 4,5 metros, 171 diz 3, 512 diz 9: 1 pe = 17,07.
# INAREA pega todos, INAREAPA os aliados, INAREANP os inimigos; o numero no nome e o raio em pes (vis = ate onde se enxerga)
PE = 256 / 15
PROJETEIS = {nome: (molde, round(pes * PE)) for nome, molde, pes in (
    ("uvmt15", "inarea", 15), ("uvmt10", "inarea", 10), ("uvma5", "inareapa", 5), ("uvma15", "inareapa", 15), ("uvma20", "inareapa", 20), ("uvma30", "inareapa", 30), ("uvmi20", "inareanp", 20),
    ("uvmfagu", "idmoonmt", 20))} | {"uvmivis": ("inareanp", 448)}
# do iwd2_eet, com raio 30 (meio metro) e, no ELOOP, a forma do leque dos Dedos de Gelo: o anel lancado em si mesmo nao acertava ninguem. Refeitos no lugar: a versao que as criaturas dele lancam melhora junto
REFEITOS = {"eloop": ("inarea", round(5 * PE)), "ffinger": ("ffinger", round(5 * PE))}
# magias do iwd2_eet refeitas no lugar, porque as criaturas dele lancam essas: {arquivo: (tudo no alvo?, efeitos a mais)}. Em todas a imunidade a nivel (102) vai para o fim, senao barra o resto da propria magia
CONSERTADAS = {"iwpr222": (True, [e(185, 0, 2, dur=60)]), "iwwi601": (False, [])}
NOMES_CRE = {"dber": "Urso Terrível", "drat": "Rato Terrível", "mum": "Múmia", "slon": "Leão Malhado", "wwlf": "Lobisomem"}

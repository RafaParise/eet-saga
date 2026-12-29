"""poderes_do_livro.py - os poderes das fichas (docs/fichas-classes.json) que entram no jogo, escritos como efeitos do motor. Quem monta: classes_do_livro.py. P319, P322 (29/12/2026).

Uma linha por poder; o nome e o da ficha, de onde saem nivel, regra e texto (o teste cobra). Formas:
  sempre(kit, nome, {nivel: [efeitos]})                      vale para sempre, a partir de cada nivel; os niveis somam
  dado(kit, nome, [niveis em que ganha um uso], forma, ...)  poder nato. forma(n) = efeitos no nivel n; vira uma forma por numero que muda
  menu(kit, nome, [niveis], [(titulo, forma)], ...)          poder nato que abre uma escolha (efeito 214); a opcao pode trazer {alvo, alcance, hostil} dela, e a lista pode mudar por nivel: [(1, [...]), (8, [...])]
  usos(kit, nome, [niveis], magia)                           mais usos de um poder que o jogo ja tem
  junto(kit, nome)                                           so o texto: o efeito esta no feitico de outro poder da mesma ficha
No lugar do recurso: [efeitos] = um feitico so para eles; Golpe(efeitos) = o proximo golpe os leva e acaba (248 ou 249), Golpe(efeitos, False) = todo golpe; Area(projetil, hostil, efeitos) = lanca em volta de si (146),
ou de rodada em rodada, no 272. ef("=MAGIA") copia os efeitos da magia sem mexer, com o nome dela trocado pelo do poder; p1 = um opcode que nao vai.
Efeito: ef(opcode, p1, p2, segundos, recurso, ...). Segundos 0 = na hora; None = para sempre. Sinais conferidos em itens do jogo: positivo e bom para quem recebe em 0, 33 a 37, 278, 325, 189, 190 e 301.
"""
from collections import namedtuple

Ef = namedtuple("Ef", "op p1 p2 dur res alvo prob dado salva mr esp")
Poder = namedtuple("Poder", "kit nome jeito niveis forma alvo alcance projetil hostil icone vel troca titulo livre")
Golpe = namedtuple("Golpe", "efs uma", defaults=(True,))
Area = namedtuple("Area", "projetil hostil efs")
PODERES = []
SI, ALIADO, INIMIGO, PONTO = 5, 1, 1, 4  # o "alvo" da forma do feitico: 5 = quem lanca, 1 = criatura, 4 = ponto
AREA_ALIADOS_9M, AREA_INIMIGOS_9M, AREA_ALIADOS_3M, AREA_INIMIGOS_3M = "UVMA30", "UVMI30", 342, "UVPLAUR"
AREA_ALIADOS_VISTA, AREA_INIMIGOS_VISTA = "UVMAVIS", "UVMIVIS"
MORTE, FEITICO, SOPRO, PARALISIA = 4, 1, 2, 4  # tipo de salvaguarda (paralisia, veneno e morte sao a mesma)
MAGOS = ("ABJURER", "CONJURER", "DIVINER", "ENCHANTER", "ILLUSIONIST", "INVOKER", "NECROMANCER", "TRANSMUTER")
ACIDO, FRIO, ELETRICO, FOGO, MAGICO, IMPACTO, PERFURA = 0x10000, 0x20000, 0x40000, 0x80000, 0x400000, 0, 0x100000
METADE = 0x100  # no dano: metade se passar na salvaguarda
RODADA, TURNO, HORA, DIA = 6, 60, 300, 7200


def ef(op, p1=0, p2=0, dur=None, res="", alvo=2, prob=100, dado=(0, 0), salva=(0, 0), mr=0, esp=0):
    return Ef(op, p1, p2, dur, res, alvo, prob, dado, salva, mr, esp)


def sempre(kit, nome, niveis, troca=None):
    PODERES.append(Poder(kit, nome, "sempre", niveis, None, SI, 0, 1, False, "", 0, troca, nome, False))


def dado(kit, nome, niveis, forma, alvo=SI, alcance=1, projetil=1, hostil=False, icone="SPPR101", vel=1, troca=None, titulo=None, livre=False):
    PODERES.append(Poder(kit, nome, "dado", list(niveis), forma, alvo, alcance, projetil, hostil, icone, vel, troca, titulo or nome, livre))


def menu(kit, nome, niveis, opcoes, alvo=SI, alcance=1, projetil=1, hostil=False, icone="SPPR101", vel=1, livre=False):
    PODERES.append(Poder(kit, nome, "menu", list(niveis), opcoes, alvo, alcance, projetil, hostil, icone, vel, None, nome, livre))


def usos(kit, nome, niveis, magia):
    PODERES.append(Poder(kit, nome, "usos", list(niveis), magia, SI, 0, 1, False, "", 0, None, nome, False))


def junto(kit, nome, nivel):
    PODERES.append(Poder(kit, nome, "texto", [nivel], None, SI, 0, 1, False, "", 0, None, nome, False))


def aura(projetil, hostil, efs, dur=None):
    """de rodada em rodada, enquanto durar"""
    return ef(272, RODADA, 3, dur, Area(projetil, hostil, efs))


def golpe(efs, dur=TURNO, longe=False):
    return ef(249 if longe else 248, 0, 0, dur, Golpe(efs))


def imune(*ops, dur=None):
    return [ef(101, 0, o, dur) for o in ops]


def faixa(n, *degraus):
    """o valor do ultimo degrau (nivel, valor) que n alcanca"""
    return ([v for k, v in degraus if n >= k] or [degraus[0][1]])[-1]


def foco(kit, nome, nivel, atributos, *degraus):
    """um atributo vai ao valor da faixa, os outros dois caem 2, por 1 rodada por nivel; quem ja tem mais nao usa"""
    opcoes = []
    for titulo, op, linha in atributos:
        outros = [o for _, o, _ in atributos if o != op]

        def forma(n, op=op, linha=linha, outros=outros):
            v = faixa(n, *degraus)
            extra = [ef(97, 100, 1, RODADA * n)] if op == 44 and v == 18 else []
            return [ef(324, v if not extra else 19, linha, 0, "*", mr=0), ef(321, res="*", dur=0), ef(op, v, 1, RODADA * n), *extra, *[ef(o, -2, 0, RODADA * n) for o in outros]]
        opcoes.append((titulo, forma))
    menu(kit, nome, [nivel], opcoes, icone="SPWI416")


FOR, DES, CON, INT, SAB, CAR = ("Força", 44, 124), ("Destreza", 15, 122), ("Constituição", 10, 126), ("Inteligência", 19, 128), ("Sabedoria", 49, 130), ("Carisma", 6, 132)

# ---- adivinho
sempre("DIVINER", "Pressentimento", {1: [ef(292, 0, 1), ef(189, 1)], **{n: [ef(189, 1)] for n in (8, 12, 16, 20)}})
dado("DIVINER", "Sorte do adivinho", [1] * 6, lambda n: [ef(278, max(1, n // 2), 0, RODADA), ef(325, max(1, n // 2), 0, RODADA)], ALIADO, icone="SPPR108")
sempre("DIVINER", "Terceiro olho", {10: [ef(63), ef(193, 0, 1)]})
dado("DIVINER", "Achar armadilhas", [11] * 3, lambda n: [ef(146, 0, 1, 0, "SPPR205", alvo=1)], icone="SPPR205")
for m in MAGOS:
    foco(m, "Foco mental", 12, (INT, SAB, DES), (12, 18), (17, 19), (21, 20), (26, 21), (30, 22))

# ---- abjurador
menu("ABJURER", "Resistência", [1], [(t, lambda n, o=o: [ef(321, res="**", dur=0), *[ef(x, faixa(n, (1, 25), (11, 50), (20, 100)), 0, DIA) for x in o]])
                                     for t, o in (("Fogo", (30, 84)), ("Frio", (28, 85)), ("Ácido", (27,)), ("Eletricidade", (29,)))], icone="SPWI316")
dado("ABJURER", "Campo de proteção", [1] * 6, lambda n: [ef(321, res="*", dur=0), ef(0, 1 + n // 5, 0, 3 * RODADA)], projetil=AREA_ALIADOS_3M, icone="SPPR301")
sempre("ABJURER", "Vontade de ferro", {8: [ef(33, 1)]})
sempre("ABJURER", "Pele protegida", {11: [ef(0, 1)]})
sempre("ABJURER", "Livre de amarras", {14: imune(109, 175, 185)})

# ---- conjurador
dado("CONJURER", "Dardo de ácido", [1] * 6, lambda n: [ef(12, n // 2, ACIDO, 0, dado=(1, 6), salva=(FEITICO, 0), esp=METADE)], INIMIGO, 30, "SPWI211", True, "SPWI211")
dado("CONJURER", "Transposição", [6], "SPWI402", icone="SPWI402")

# ---- encantador
dado("ENCHANTER", "Toque que atordoa", [1] * 6, lambda n: [ef(324, n, "NIVEL>n", 0, "*"), ef(45, 0, 0, RODADA, mr=2), ef(142, 0, 55, RODADA, mr=2)], INIMIGO, 1, 1, True, "SPWI113")
dado("ENCHANTER", "Ação livre", [11], lambda n: [ef("SPPR403", dur=HORA)], ALIADO, icone="SPPR403")
sempre("ENCHANTER", "Mente própria", {14: imune(5, 241)})

# ---- ilusionista
dado("ILLUSIONIST", "Raio que cega", [1] * 6, lambda n: [ef(326, n, "NIVEL<=n", 0, [ef(74, 0, 0, RODADA, salva=(FEITICO, 0), mr=2)]), ef(326, n, "NIVEL>n", 0, [ef(278, -1, 0, RODADA, salva=(FEITICO, 0), mr=2)])],
     INIMIGO, 30, 1, True, "SPWI106")
dado("ILLUSIONIST", "Ver o invisível", [6] * 3, "SPWI203", icone="SPWI203")
dado("ILLUSIONIST", "Campo de invisibilidade", [8], lambda n: [ef(20, 0, 1, RODADA * n)], icone="SPWI405", vel=0)
dado("ILLUSIONIST", "Eu ilusório", [10] * 3, lambda n: [ef(159, 1, 0, 10 * TURNO)], icone="SPWI212", vel=0)

# ---- invocador
sempre("INVOKER", "Magia intensa", {1: [ef(332, 15, t) for t in (1, 2, 3, 5)]})
dado("INVOKER", "Míssil de força", [1] * 6, lambda n: [ef(12, n // 2, MAGICO, 0, dado=(1, 4), mr=2)], INIMIGO, 40, "SPWI112", True, "SPWI112")
sempre("INVOKER", "Casca grossa", {11: [ef(346, 1, 0, esp=6)]})

# ---- necromante
dado("NECROMANCER", "Toque da cova", [1] * 6, lambda n: [ef(324, 0, 1, 0, "*"), ef(278, -2, 0, RODADA * max(1, n // 2), mr=2), ef(325, -2, 0, RODADA * max(1, n // 2), mr=2)], INIMIGO, 1, 1, True, "SPWI314")
sempre("NECROMANCER", "Acostumado à morte", {10: imune(216)})

# ---- transmutador
dado("TRANSMUTER", "Punho telecinético", [1] * 6, lambda n: [ef(12, n // 2, IMPACTO, 0, dado=(1, 4), salva=(FEITICO, 0), mr=2, esp=METADE)], INIMIGO, 30, 1, True, "SPWI112")
menu("TRANSMUTER", "Reforço físico", [5, 20], [(t, lambda n, o=o: [ef(321, res="*" if n >= 20 else "**", dur=0), ef(o, faixa(n, (1, 1), (15, 2)), 0, DIA)]) for t, o, _ in (FOR, DES, CON)], icone="SPWI214")
menu("TRANSMUTER", "Pedra do transmutador", [6], [(t, lambda n, e=e: [ef(321, res="**", dur=0), *e]) for t, e in (
    ("Visão no escuro", [ef(63, dur=DIA)]), ("Passo rápido", [ef(176, 133, 2, DIA)]), ("Resistir a ácido", [ef(27, 50, 0, DIA)]), ("Resistir a frio", [ef(28, 50, 0, DIA), ef(85, 50, 0, DIA)]),
    ("Resistir a fogo", [ef(30, 50, 0, DIA), ef(84, 50, 0, DIA)]), ("Resistir a eletricidade", [ef(29, 50, 0, DIA)]))], ALIADO, icone="SPWI214")
dado("TRANSMUTER", "Mudar de forma", [8], "SPWI416", icone="SPWI416")
sempre("TRANSMUTER", "Corpo que não muda", {11: [ef(346, 1, 0, esp=8)]})

# ---- druidas e patrulheiros
dado("TOTEMIC_DRUID", "Aura do espírito", [2], lambda n: [ef(321, res="*", dur=0), ef(18, 5 + n, 0, TURNO)], projetil=AREA_ALIADOS_9M, icone="SPPR101")
dado("BEAST_FRIEND", "Recuperação natural", [2], lambda n: [ef(261, faixa(n, (1, 1), (3, 2), (5, 3), (7, 4), (9, 5), (11, 6)), 1, 0)], icone="SPPR103", vel=9)
sempre("BEAST_FRIEND", "Passo da terra", {6: imune(154, 157, 158)})
sempre("BEAST_FRIEND", "Proteção da natureza", {10: imune(25, 78)})
sempre("RANGER", "Evasão", {9: "CDIEVAD"})
sempre("FERALAN", "Evasão", {9: "CDIEVAD"})
sempre("FERALAN", "Arqueiro esquivo", {13: [ef(0, 2, 2)], 17: [ef(0, 2, 2)]})
sempre("FERALAN", "Defesa à distância", {19: [ef(89, 25)]})
dado("STALKER", "Mortalha umbral", [3] * 3, lambda n: [ef(20, 0, 0, 10 * TURNO)], icone="SPWI206")
sempre("STALKER", "Emboscador", {3: [ef(190, 1)]})
sempre("STALKER", "Mente de ferro", {7: [ef(37, 3)]})
sempre("STALKER", "Rajada do perseguidor", {11: [ef(1, 6)]})
dado("STALKER", "Truque da invisibilidade", [17] * 3, lambda n: [ef(20, 0, 1, RODADA * n)], icone="SPWI405")

# ---- monges
dado("OLD_ORDER", "Postura paciente", [2, 5, *range(9, 50, 4)], lambda n: [ef(0, 5, 0, RODADA), ef(36, 5, 0, RODADA)], icone="SPWI114", vel=0, troca=("SPCL811", None))
sempre("OLD_ORDER", "Ação livre", {7: [ef("SPPR403")]})
dado("OLD_ORDER", "Curar a si mesmo", [7], lambda n: [ef(17, 3 * n, 0, 0)], icone="SPCL815", troca=("SPCL815", None))
dado("OLD_ORDER", "Tranquilidade", [11], lambda n: [ef(153, dur=DIA)], icone="SPPR109")
dado("BROKEN_ONES", "Curar pelas mãos", [3], lambda n: [ef(17, 2 * n, 0, 0)], ALIADO, icone="SPCL815", troca=("SPCL815", None))
dado("BROKEN_ONES", "Favor de Ilmater", [5], lambda n: [ef(46, dur=0), ef(242, dur=0), ef(77, dur=0), ef(212, dur=0), ef(321, res="SPWI104", dur=0), *imune(45, dur=TURNO * n)], ALIADO, icone="SPPR102", troca=("SPCL817", None))
sempre("BROKEN_ONES", "Sem medo", {7: imune(24)}, troca=("SPCL820", None))
dado("BROKEN_ONES", "Resistência de Ilmater", [7], lambda n: [ef(18, 200, 2, RODADA * (1 + n)), ef(325, 2, 0, RODADA * (1 + n)), *imune(39, 235, dur=RODADA * (1 + n))], icone="SPPR108")
sempre("BROKEN_ONES", "Sofrimento Sagrado", {10: [ef(232, 0, 2, res=[ef(206, 0, 0, 5 * RODADA, "*"), ef(278, 5, 0, 5 * RODADA), ef(325, 5, 0, 5 * RODADA)])]})

# ---- classes puras (o guerreiro/mago nao ganha: ver classes_do_livro.PURAS)
dado("CLERIC", "Curandeiro perito", [1], "SPPR103", icone="SPPR103")
sempre("CLERIC", "Mão pronta", {1: [ef(189, 1)]})
sempre("CLERIC", "Vigor do ofício", {n: [ef(18, 1)] for n in range(1, 10)})
dado("CLERIC", "Preservar a Vida", [2] * 3, lambda n: [ef(17, 2 * n, 0, 0)], projetil=AREA_ALIADOS_9M, icone="SPPR103")
dado("CLERIC", "Vontade divina", [10], lambda n: imune(3, 5, 24, 241, dur=RODADA * n), icone="SPPR108")
foco("CLERIC", "Força divina", 10, (FOR, SAB, CAR), (10, 18), (15, 19), (20, 20), (25, 21), (30, 22))
dado("CLERIC", "Invencibilidade", [21], lambda n: imune(13, 45, 55, 74, 80, 109, 134, 175, 185, 216, dur=RODADA * faixa(n, (1, 5), (24, 10), (27, 15))), icone="SPPR701")
sempre("THIEF", "Esquiva sobrenatural", {8: [ef(292, 0, 1)]})
foco("THIEF", "Foco interior", 11, (DES, INT, CON), (11, 18), (16, 19), (21, 20), (26, 21))
sempre("THIEF", "Indetectável", {16: [ef(69)]})
dado("FIGHTER", "Retomar o fôlego", [1] * 3, lambda n: [ef(17, 2 * n // 3, 0, 0, dado=(1, 7))], icone="SPPR103", vel=0)
sempre("FIGHTER", "Treino com arma", {n: [ef(278, 1), ef(73, 1)] for n in (5, 9, 13, 17)})
foco("FIGHTER", "Foco interior", 10, (FOR, DES, CON), (10, 18), (15, 19), (20, 20), (25, 21), (30, 22))
dado("FIGHTER", "Resistência do veterano", [15], lambda n: imune(13, 45, 55, 74, 109, 134, 175, 185, 216, dur=RODADA * faixa(n, (1, 5), (20, 10), (25, 15), (30, 20))), icone="SPPR701", vel=0)
sempre("FIGHTER", "Mestre da armadura", {19: [ef(o, 15) for o in (86, 87, 88, 89)]})
dado("FIGHTER", "Olhar que intimida", [21] * 3, lambda n: [ef(326, 4, "NIVEL<=n", 0, [ef(24, 0, 0, 10 * RODADA)]), ef(326, 4, "NIVEL>n", 0, [ef(o, -2, 0, 10 * RODADA, salva=(MORTE, faixa(n, (1, 0), (24, -2), (27, -4), (30, -6)))) for o in (278, 325)])],
     projetil=AREA_INIMIGOS_9M, hostil=True, icone="SPCL908", vel=0)

# ---- kits de guerreiro
sempre("DWARVEN_DEFENDER", "Escudo do ofício", {n: [ef(0, 1)] for n in (8, 11, 14, 17)})
sempre("DWARVEN_DEFENDER", "Costas guardadas", {13: [ef(292, 0, 1)]})
sempre("KENSAI", "Desviar flechas", {15: [ef(0, 4, 2)]})
sempre("KENSAI", "Mestre do iaijutsu", {19: [ef(190, 10)]})
sempre("KENSAI", "Mestria da arma", {20: [ef(301, 1)]})
sempre("WIZARD_SLAYER", "Superstição", {n: [ef(37, 1)] for n in (2, 10, 18, 26)})
sempre("WIZARD_SLAYER", "Caçador de bruxos", {n: [ef(321, res="-", dur=0), *[ef(179, c, 5, esp=i) for c in (1, 3, 5, 7, 8, 10, 11, 13, 14, 15, 16, 17, 18, 19, 21)]] for i, n in enumerate((2, 6, 10, 14, 18), 1)})

# ==== segunda fornada (29/12): golpes, auras, menus por nivel, furia e postura, e as fichas de paladino, bardo, ladrao e monge
TODAS = (33, 34, 35, 36, 37)
MORRE = ef(13, 0, 4, 0)
SAGRADO = 0x400000


def morre(tipo=MORTE, bonus=0):
    return MORRE._replace(salva=(tipo, bonus))


# ---- magos
menu("DIVINER", "Presságio", [2, 2, 6], [("Um inimigo falha", lambda n: [ef(325, -10, 0, RODADA)], {"alvo": INIMIGO, "alcance": 40, "hostil": True}), ("Um aliado passa", lambda n: [ef(325, 10, 0, RODADA)], {"alvo": ALIADO, "alcance": 40})], icone="SPPR108")
dado("ENCHANTER", "Aura de desespero", [8], lambda n: [ef(321, res="*", dur=0), aura(AREA_INIMIGOS_9M, True, [ef(321, res="*", dur=0), *[ef(o, -2, 0, RODADA + 1) for o in (278, 73, 325)]], RODADA * n)], icone="SPWI409")

# ---- classes puras
dado("CLERIC", "Eminência", [10], lambda n: [ef(321, res="*", dur=0), aura(AREA_INIMIGOS_9M, True, [ef(206, res="*", dur=RODADA * n), ef(326, 3, "NIVEL<=n", 0, [ef(24, 0, 1, RODADA * n)]), ef(326, 3, "NIVEL>n", 0, [ef(24, 0, 1, RODADA * n, salva=(FEITICO, 0))])],
                                                                                    RODADA * n)], icone="SPCL908")
dado("CLERIC", "Detectar o engano", [15], lambda n: [ef(321, res="*", dur=0), aura(AREA_INIMIGOS_9M, True, [ef(221, 9, 3, 0)], faixa(n, (1, 60), (18, 120), (21, 180)))], icone="SPPR503")
dado("FIGHTER", "Golpe de morte", [15], lambda n: [ef(321, res="*", dur=0), golpe([ef(324, n, "NIVEL>n", 0, "*"), morre()])], icone="SPCL905", vel=0)
dado("RANGER", "Presa marcada", [11], lambda n: [ef(321, res="*", dur=0), ef(0, faixa(n, (1, -2), (19, -4)), 0, TURNO)], INIMIGO, 60, 1, True, "SPWI420", 0, livre=True)
menu("THIEF", "Golpe que debilita", [4], [(t, lambda n, e=e: [ef(321, res="**", dur=0), ef(340, res=[ef(321, res="*", dur=0), e(faixa(n, (1, 2), (10, 3), (16, 4)))])]) for t, e in (
    ("Abrir a guarda", lambda v: ef(0, -v, 0, RODADA)), ("Atrapalhar o braço", lambda v: ef(278, -v, 0, RODADA)), ("Atrapalhar a perna", lambda v: ef(176, 50, 2, RODADA)))], icone="SPCL905", vel=0, livre=True)
menu("THIEF", "Golpe improvisado", [16, 21, 26], [(t, lambda n, e=e: [ef(321, res="**", dur=0), golpe(e(n))]) for t, e in (
    ("Cegar", lambda n: [ef(74, 0, 0, 2 * RODADA, salva=(SOPRO, 0))]), ("Desarmar", lambda n: [ef(111, 1, 0, RODADA, "FIST", salva=(16, 0))]), ("Segurar", lambda n: [ef(175, 0, 2, RODADA, salva=(MORTE, 0))]),
    ("Atordoar", lambda n: [ef(45, 0, 0, 5 * RODADA, salva=(SOPRO, 0))]), ("Matar", lambda n: [ef(324, n, "NIVEL>n", 0, "*"), morre()]))], icone="SPCL905", vel=0)

# ---- furias e postura: o feitico do jogo com o que o livro soma por nivel, no lugar dele
FURIA = [1, *range(5, 50, 4)]
AREA_DE_MEDO = [ef(24, 0, 0, 2 * RODADA + 3, salva=(FEITICO, -5))]
dado("BARBARIAN", "Fúria maior", FURIA, lambda n: [ef("=SPCL152"), *([ef(o, faixa(n, (11, 2), (20, 4)), 0, 5 * RODADA) for o in (44, 10)] if n >= 11 else []), *([ef(37, 2, 0, 5 * RODADA)] if n >= 14 else []),
                                                   *([ef(146, 0, 1, 0, Area(AREA_INIMIGOS_9M, True, AREA_DE_MEDO), alvo=1)] if n >= 24 else [])], icone="SPCL152", vel=0, troca=("SPCL152", "novo"), titulo="Fúria Bárbara")
junto("BARBARIAN", "Vontade de ferro", 14)
junto("BARBARIAN", "Fúria apavorante", 24)
dado("BERSERKER", "Frenesi", FURIA, lambda n: [ef("=SPCL321", 146 if n >= 17 else 0), *([ef(1, 6, 0, TURNO)] if n >= 6 else []), *([ef(73, 1, 0, TURNO)] if n >= 9 else []),
                                               *([ef(232, 0, 4, TURNO, [ef(208, 1, 0, RODADA)], esp=1)] if n >= 12 else []), *([ef(278, 2, 0, TURNO), ef(73, 2, 0, TURNO)] if n >= 20 else [])],
     icone="SPCL321", vel=0, troca=("SPCL321", "novo"), titulo="Enfurecer")
junto("BERSERKER", "Frenesi sem morte", 12)
junto("BERSERKER", "Fôlego de ferro", 17)
junto("BERSERKER", "Fúria poderosa", 20)
dado("DWARVEN_DEFENDER", "Defesa sem medo", [1, *range(4, 49, 4)], lambda n: [ef("=SPDWD02", 176 if n >= 15 else 0), *([ef(101, 0, 24, TURNO), ef(161, dur=0)] if n >= 11 else []), *([ef(176, 75, 2, TURNO)] if n >= 15 else [])],
     icone="SPDWD02", vel=0, troca=("SPDWD02", "novo"), titulo="Postura Defensiva")
junto("DWARVEN_DEFENDER", "Defesa que anda", 15)
dado("DWARVEN_DEFENDER", "Defesa renovada", [17], lambda n: [ef(324, 81, 111, 0, "*"), ef(17, 0, 0, 0, dado=(5, 8))], icone="SPPR401", vel=0)
dado("WIZARD_SLAYER", "Quebra-feitiço", [6, 12, 18], lambda n: [ef(321, res="*", dur=0), golpe([ef(58, n, 2, 0)])], icone="SPWI326", vel=0)
dado("FERALAN", "Flecha da morte", [15], lambda n: [ef(321, res="*", dur=0), golpe([morre(bonus=-faixa(n, (1, 1), (16, 2), (19, 3), (22, 4), (25, 5), (28, 6)))], longe=True)], icone="SPCL905", vel=0)

# ---- paladinos
usos("PALADIN", "Destruir o Mal", [5, 10, 15, 20, 25, 30], "cdiplse")
sempre("PALADIN", "Golpe divino maior", {11: [ef(248, res=Golpe([ef(326, 0, 37, 0, [ef(12, 0, SAGRADO, 0, dado=(1, 8))])], False))]})
sempre("PALADIN", "Aura da fé", {14: [ef(345, 3, 0, esp=3)]})
sempre("CAVALIER", "Mão de cavaleiro", {n: [ef(284, 1)] for n in (3, 9, 15)})
sempre("CAVALIER", "Escudo contra o sopro", {9: "CDIEVAD"})
sempre("CAVALIER", "Estandarte maior", {14: [aura(AREA_ALIADOS_9M, False, [ef(321, res="*", dur=0), ef(37, 2, 0, RODADA + 1)])]})
JUIZOS = (("Castigo", lambda n: [ef(73, 1 + n // 3, 0, TURNO)]), ("Justiça", lambda n: [ef(278, 1 + n // 5, 0, TURNO)]), ("Proteção", lambda n: [ef(0, 1 + n // 5, 0, TURNO)]), ("Pureza", lambda n: [ef(325, 1 + n // 5, 0, TURNO)]))


def juizos(quantos):
    from itertools import combinations
    return [(" e ".join(t for t, _ in c), lambda n, c=c: [ef(321, res="**", dur=0), *[e for _, f in c for e in f(n)]]) for c in combinations(JUIZOS, quantos)]


menu("INQUISITOR", "Julgamento", range(1, 20, 3), [(1, juizos(1)), (8, juizos(2)), (16, juizos(3))], icone="SPPR108", vel=0)
junto("INQUISITOR", "Segundo julgamento", 8)
sempre("INQUISITOR", "Nada o engana", {15: [ef(204, 0, 5)]})
dado("INQUISITOR", "Julgamento final", [20], lambda n: [ef(321, res="*", dur=0), golpe([morre(bonus=-3)])], icone="SPCL905", vel=0)
dado("UNDEAD_HUNTER", "Tirar a paralisia", [1, 1, 1, 5, 10, 15, 20], "SPPR308", icone="SPPR308")
sempre("UNDEAD_HUNTER", "Expulsar como clérigo", {1: [ef(323, 2)]})
sempre("UNDEAD_HUNTER", "Aura da vida", {8: [aura(AREA_INIMIGOS_3M, True, [ef(326, 0, 1, 0, [ef(321, res="*", dur=0), ef(37, -4, 0, RODADA + 1)])])]})
dado("UNDEAD_HUNTER", "Aniquilar", [11], lambda n: [ef(321, res="*", dur=0), golpe([ef(324, 0, 2, 0, "*"), ef(324, 2 * n, "NIVEL>n", 0, "*"), morre(FEITICO)])], icone="SPCL905", vel=0)
sempre("BLACKGUARD", "Bênção sombria", {8: [ef(325, 2)]})
sempre("BLACKGUARD", "Aura da depravação", {17: [ef(o, 15) for o in (86, 87, 88, 89)]})
sempre("PL_HELM", "Vigília", {1: [ef(292, 0, 1)]})
dado("PL_HELM", "Glifo de proteção", [3], "SPPR304", icone="SPPR304", vel=3)
dado("PL_HELM", "Exaltação", [5], lambda n: [ef(161, dur=0), ef(2, dur=0), ef(242, dur=0), ef(46, dur=0), ef(77, dur=0), *imune(24, 39, 128, 45, 76, dur=RODADA * n)], ALIADO, icone="SPPR108")
dado("PL_ILMATER", "Favor de Ilmater", [5], lambda n: [ef(2, dur=0), ef(242, dur=0), ef(77, dur=0), *imune(5, 39, 76, 128, 241, dur=TURNO)], ALIADO, icone="SPPR102")
dado("PL_ILMATER", "Resistência de Ilmater", [7], lambda n: [ef(18, 200, 2, RODADA * (1 + n)), ef(325, 2, 0, RODADA * (1 + n))], ALIADO, icone="SPPR108")
usos("PL_ILMATER", "Curar mais vezes", [6, 12, 18], "SPCL211")
sempre("PL_ILMATER", "A dor passa por ele", {12: imune(45)})
sempre("PL_MYSTRA", "Filho da Trama", {1: [ef(37, 2)]})
dado("PL_MYSTRA", "Dissipar Magia", [5], "SPPR303", icone="SPPR303", vel=3)
sempre("PL_MYSTRA", "Conjuração rápida", {7: [ef(189, 3)]})

# ---- bardos
dado("BARD", "Inspiração", [3, 3, 3, 5, 8], lambda n: [ef(321, res="*", dur=0), *[ef(o, faixa(n, (1, 3), (5, 4), (10, 5)), 0, RODADA) for o in (278, 325)]], ALIADO, 40, icone="SPPR101", vel=0)
dado("BARD", "Heroísmo", [15, 18], lambda n: [ef(321, res="*", dur=0), ef(0, 4, 0, TURNO), ef(325, 4, 0, TURNO)], ALIADO, 40, icone="SPPR108")
dado("BARD", "Canção fatal", [20], lambda n: [ef(45, 0, 0, RODADA, mr=2), morre(FEITICO, -3)._replace(mr=2)], INIMIGO, 40, 1, True, "SPWI420")
dado("BLADE", "Exibição de armas", [3] * 3, lambda n: [ef(321, res="*", dur=0), ef(278, 1, 0, RODADA * n)], projetil=AREA_ALIADOS_VISTA, icone="SPCL905", vel=0)
dado("BLADE", "Sede de lâmina", [6], lambda n: [ef(321, res="*", dur=0), *[ef(o, faixa(n, (1, 1), (9, 2), (12, 3), (15, 4), (18, 5)), 0, TURNO) for o in (278, 73)], ef(345, faixa(n, (1, 1), (9, 2), (12, 3), (15, 4), (18, 5)), 0, TURNO, esp=3)], ALIADO, icone="SPWI417")
sempre("BLADE", "Ataque extra", {7: [ef(1, 6)], 13: [ef(1, 6)]})
sempre("BLADE", "Graça", {10: [ef(36, 2)]})
sempre("JESTER", "Sorte do bobo", {1: [ef(325, 1), ef(0, 1)]})
sempre("JESTER", "Mente de bufão", {1: imune(128), 10: imune(5, 241)})
dado("JESTER", "Palavras cortantes", [3] * 3, lambda n: [ef(321, res="*", dur=0), ef(278, -3, 0, TURNO, mr=2), ef(73, -3, 0, TURNO, mr=2)], INIMIGO, 40, 1, True, "SPWI420", 0)
dado("JESTER", "Melodia assustadora", [14], lambda n: [ef(24, 0, 0, RODADA * (n // 2), salva=(FEITICO, -1))], projetil=AREA_INIMIGOS_9M, hostil=True, icone="SPCL908")
dado("SKALD", "Canto antes da batalha", [3, 9, 15], lambda n: [ef(321, res="*", dur=0), ef(18, n, 0, TURNO)], projetil=AREA_ALIADOS_VISTA, icone="SPPR101")
dado("SKALD", "Canto fúnebre", [10], lambda n: [ef(321, res="*", dur=0), ef(278, -2, 0, TURNO), ef(325, -2, 0, TURNO)], projetil=AREA_INIMIGOS_9M, hostil=True, icone="SPCL908")
dado("SKALD", "Canção dos caídos", [14], "SPPR504", icone="SPPR504", vel=5)

# ---- ladroes
sempre("ASSASIN", "Sangue frio", {n: [ef(33, 1)] for n in (7, 9, 11, 13, 15)})
dado("ASSASIN", "Invisível", [9], lambda n: [ef(20, 0, 1, RODADA * n) if n >= 15 else ef(20, 0, 0, 10 * TURNO)], icone="SPWI206")
sempre("BOUNTY_HUNTER", "Passo de caçador", {n: [ef(176, 2)] for n in (8, 11, 14)})
sempre("BOUNTY_HUNTER", "Olho que não perde", {11: [ef(193, 0, 1)]})
sempre("BOUNTY_HUNTER", "Movimento livre", {13: [ef("SPPR403")]})
sempre("SWASHBUCKLER", "Audácia", {3: [ef(190, 1)], 10: [ef(190, 1)]})
menu("SWASHBUCKLER", "Golpe sujo", [4] * 3, [(t, lambda n, e=e: [ef(321, res="**", dur=0), golpe([e._replace(salva=(SOPRO, 0))])]) for t, e in (
    ("Cegar", ef(74, 0, 0, RODADA)), ("Desarmar", ef(111, 1, 0, RODADA, "FIST")), ("Atrapalhar o braço", ef(278, -2, 0, 5 * RODADA)))], icone="SPCL905", vel=0)
sempre("SWASHBUCKLER", "Aparar flechas", {16: [ef(0, 4, 2)]})
sempre("SHADOWDANCER", "Esquiva sobrenatural", {7: [ef(292, 0, 1)]})
dado("SHADOWDANCER", "Salto nas sombras", [9, 11, 13, 15], "SPWI402", icone="SPWI402")

# ---- monges
sempre("MONK", "Evasão", {7: "CDIEVAD"})
dado("MONK", "Curar a si mesmo", [7], lambda n: [ef(17, 3 * n, 0, 0)], icone="SPCL815", troca=("SPCL815", None))
dado("MONK", "Passo abundante", [12], "SPWI402", icone="SPWI402")
dado("DARK_MOON", "Manto de sombra", range(5, 50, 4), lambda n: [ef(20, 0, 0, 10 * TURNO)], icone="SPWI206")
sempre("DARK_MOON", "Evasão", {7: "CDIEVAD"})
dado("DARK_MOON", "Golpe da sombra", [11], lambda n: [ef(321, res="*", dur=0), golpe([ef(12, 0, IMPACTO, 0, dado=(3, 8))])], icone="SPCL905", vel=0)
sempre("SUN_SOUL", "Evasão", {7: "CDIEVAD"})
usos("SUN_SOUL", "Punhos mais vezes", [9, 15, 21], "SPCL238")
usos("SUN_SOUL", "Sol Maior mais vezes", [18], "SPCL237")

"""poderes_do_livro.py - os poderes das fichas (docs/fichas-classes.json) que entram no jogo, escritos como efeitos do motor. Quem monta: classes_do_livro.py. P319, P322 (29/12/2026).

Uma linha por poder; o nome e o da ficha, de onde saem nivel, regra e texto (o teste cobra). Formas:
  sempre(kit, nome, {nivel: [efeitos]})                      vale para sempre, a partir de cada nivel; os niveis somam
  dado(kit, nome, [niveis em que ganha um uso], forma, ...)  poder nato. forma(n) = efeitos no nivel n; vira uma forma por numero que muda
  menu(kit, nome, [niveis], [(titulo, forma)], ...)          poder nato que abre uma escolha (efeito 214); a opcao pode trazer {alvo, alcance, hostil} dela, e a lista pode mudar por nivel: [(1, [...]), (8, [...])]
  usos(kit, nome, [niveis], magia)                           mais usos de um poder que o jogo ja tem
  junto(kit, nome)                                           so o texto: o efeito esta no feitico de outro poder da mesma ficha
No lugar do recurso: [efeitos] = um feitico so para eles; Golpe(efeitos) = o proximo golpe os leva e acaba (248 ou 249), Golpe(efeitos, False) = todo golpe; Area(projetil, hostil, efeitos) = lanca em volta de si (146),
ou de rodada em rodada, no 272. ef("=MAGIA") copia os efeitos da magia sem mexer, com o nome dela trocado pelo do poder; p1 = o opcode, ou os opcodes entre parenteses, que nao vao.
Efeito: ef(opcode, p1, p2, segundos, recurso, ...). Segundos 0 = na hora; None = para sempre. Sinais conferidos em itens do jogo: positivo e bom para quem recebe em 0, 33 a 37, 278, 325, 189, 190 e 301.
"""
from collections import namedtuple

Ef = namedtuple("Ef", "op p1 p2 dur res alvo prob dado salva mr esp")
Poder = namedtuple("Poder", "kit nome jeito niveis forma alvo alcance projetil hostil icone vel troca titulo livre")
Golpe = namedtuple("Golpe", "efs uma", defaults=(True,))
Area = namedtuple("Area", "projetil hostil efs")
# arma feita de outra do jogo: encanto, dado, efeitos a mais no golpe e enquanto esta na mao; so=True tira os de fabrica (a mudanca de corpo)
Arma = namedtuple("Arma", "base encanto dado golpe mao so nome soma", defaults=(None, (), (), False, None, None))
# bicho feito de outro do jogo ("@nome" = o que o .eff chama): vida, niveis a mais, armadura melhor, acerto, dano, ataques e atributos
Bicho = namedtuple("Bicho", "base nome vida niveis ca acerto dano ataques forca destreza arma servo", defaults=(None, 0, 0, 0, 0, 0, 0, 0, 0, None, False))  # servo: com o roteiro de quem e chamado, no lugar do de inimigo; "parado" = sem roteiro, sem fala e so com a arma dada
Tardio = namedtuple("Tardio", "de")  # de() = a lista de um feitico que tambem cita quem o cita: o nome entra no fim da montagem
Passados = namedtuple("Passados", "kit nomes")  # os degraus ja vencidos destes poderes, que perguntaram por uma escolha antes de ela ser feita; o nome entra no fim da montagem
Escolha = namedtuple("Escolha", "opcoes")  # outra janela de escolha, aberta por uma opcao: ((titulo, forma), ...); fazer fora do lambda, para ser sempre a mesma
Copia = namedtuple("Copia", "magia")  # a magia do jogo como poder nato, com o nome e a descricao dela
Eff = namedtuple("Eff", "op p1 p2 esp p3 p4")  # efeito V2 inteiro, para o que so ele diz (o 345 por tipo de arma); entra pelo 177
FICA = -1  # na hora, e so sai se outro tirar (111 e 112: tempo 4, como as formas do jogo)
PODERES = []
BIBLIOTECA = []  # (regra, kit, nivel, titulo do poder que da a magia ou ""): o que so a pericias.so faz, pela uvpoder.txt


class Depois(int):
    """segundos ate o efeito acontecer, e ai ele fica (tempo 4)"""


A_VISTA = []  # (kit, nivel)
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


def menu(kit, nome, niveis, opcoes, alvo=SI, alcance=1, projetil=1, hostil=False, icone="SPPR101", vel=1, livre=False, troca=None):
    PODERES.append(Poder(kit, nome, "menu", list(niveis), opcoes, alvo, alcance, projetil, hostil, icone, vel, troca, nome, livre))


def usos(kit, nome, niveis, magia):
    PODERES.append(Poder(kit, nome, "usos", list(niveis), magia, SI, 0, 1, False, "", 0, None, nome, False))


def vida(kit, nome, niveis):
    """+1 de vida em cada nivel. A vida maxima permanente (18) entra na ficha e nao sai mais: dada de novo em todo nivel, como em sempre(), o clerigo chegou ao 30 com 374 (partida de 29/12)"""
    PODERES.append(Poder(kit, nome, "vida", list(niveis), None, SI, 0, 1, False, "", 0, None, nome, False))


def por_estado(kit, nome, niveis, opcoes, icone="SPDD03", vel=0, troca=None):
    """poder nato que muda com um estado da ficha: {estado: (titulo, forma, {alvo, alcance, projetil})}"""
    PODERES.append(Poder(kit, nome, "estado", list(niveis), opcoes, PONTO, 30, 1, True, icone, vel, troca, nome, False))


def junto(kit, nome, nivel):
    PODERES.append(Poder(kit, nome, "texto", [nivel], None, SI, 0, 1, False, "", 0, None, nome, False))


def dominio(kit, circulo, magias):
    """uma magia de dominio por dia, escolhida entre as do circulo; so a primeira linha leva o texto da ficha"""
    if len(magias) == 1:
        dado(kit, "Magias de domínio", [2 * circulo - 1], magias[0], icone=magias[0], vel=0)
    else:
        menu(kit, "Magias de domínio", [2 * circulo - 1], [(None, m) for m in magias], icone=magias[0], vel=0)
    PODERES[-1] = PODERES[-1]._replace(titulo=f"Domínio, {circulo}º círculo")


def canto(kit, nome, nivel, musica, forma):
    """efeito a mais em quem ouve a cancao do kit; forma(n) e pelo nivel do bardo"""
    PODERES.append(Poder(kit, nome, "canto", [nivel], forma, ALIADO, 1, 1, False, "SPPR101", 0, (musica, "canto"), nome, False))


def curandeiro(kit, nome, nivel):
    """toda magia de sacerdote que cura outra pessoa devolve vida a quem lancou, se for deste kit e deste nivel: 2 mais o circulo"""
    PODERES.append(Poder(kit, nome, "cura", [nivel], None, ALIADO, 1, 1, False, "SPPR103", 0, None, nome, False))


def a_vista(kit, nome, nivel):
    """esconde-se com inimigo olhando: quem age e a biblioteca pericias.so, pela tabela uvavista.txt que o componente escreve"""
    A_VISTA.append((kit, nivel))
    junto(kit, nome, nivel)


def biblioteca(kit, nome, nivel, regra, efs=None):
    """quem age e a pericias.so (regras no alto do pericias.c); efs = a magia que ela lanca em quem levou o golpe"""
    PODERES.append(Poder(kit, nome, "biblioteca", [nivel], efs, INIMIGO, 1000, 1, False, "SPPR101", 0, None, nome, False))
    if efs:
        PODERES[-1] = PODERES[-1]._replace(titulo=f"{nome} {nivel}")
    BIBLIOTECA.append((regra, kit, nivel, PODERES[-1].titulo if efs else ""))


def formas(kit, nome, nivel, efs):
    """efeitos a mais em cada mudanca de forma que o jogo da ao kit, do nivel em diante"""
    PODERES.append(Poder(kit, nome, "formas", [nivel], efs, SI, 1, 1, False, "SPPR101", 0, None, nome, False))


def aura(projetil, hostil, efs, dur=None):
    """de rodada em rodada, enquanto durar"""
    return ef(272, RODADA, 3, dur, Area(projetil, hostil, efs))


def golpe(efs, dur=TURNO, longe=False):
    return ef(249 if longe else 248, 0, 0, dur, Golpe(efs))


def imune(*ops, dur=None):
    return [ef(101, 0, o, dur) for o in ops]


SEM_ENCANTO = [ef(321, res=x, dur=0) for x in ("SPWI104", "SPPR204", "SPPR405", "SPWI316", "SPWI506", "SPWI720")]  # nao ha efeito que cure encanto: tira as magias que o poem


def favor_de_ilmater(n):
    """dor e atordoamento (45); tira e impede"""
    return [ef(2, dur=0), ef(46, dur=0), ef(242, dur=0), ef(77, dur=0), *SEM_ENCANTO, *imune(5, 39, 45, 76, 128, 241, dur=TURNO)]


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
sempre("DIVINER", "Pressentimento", {1: [ef(292, 0, 1), ef(189, 1)], 8: [ef(189, 1)]})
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
dado("ENCHANTER", "Ação livre", [11], lambda n: [ef("SPPR403", dur=HORA), ef(142, 0, 19, HORA)], ALIADO, icone="SPPR403")  # 142: a copia sai sem o icone, e este poder acaba: quem o recebe ve no retrato ate quando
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
# o animal chamado entra na conta uma vez, pelo estado; so quem foi chamado, e so animal
SO_CHAMADO = [ef(324, 0, "NOT_SUMMONED_CREATURE", 0, "*"), ef(324, 0, "GENERAL!=ANIMAL", 0, "*")]
dado("TOTEMIC_DRUID", "Aura do espírito", [2], lambda n: [ef(321, res="*", dur=0), ef(18, 5 + n, 0, TURNO), *([ef(146, 0, 1, 0, [ef(321, res="*", dur=0), aura(AREA_ALIADOS_VISTA, False, [*SO_CHAMADO, ef(17, n // 2, 0, 0)], TURNO)], alvo=1)] if n >= 10 else [])], projetil=AREA_ALIADOS_9M, icone="SPPR101")
dado("BEAST_FRIEND", "Recuperação natural", [2], lambda n: [ef(261, faixa(n, (1, 1), (3, 2), (5, 3), (7, 4), (9, 5), (11, 6)), 1, 0)], icone="SPPR103", vel=9)
sempre("BEAST_FRIEND", "Passo da terra", {6: imune(154, 157, 158)})
sempre("BEAST_FRIEND", "Proteção da natureza", {10: imune(25, 78)})
sempre("RANGER", "Evasão", {9: "CDIEVAD"})
sempre("FERALAN", "Evasão", {9: "CDIEVAD"})
sempre("FERALAN", "Arqueiro esquivo", {13: [ef(0, 2, 2)], 17: [ef(0, 2, 2)]})
sempre("FERALAN", "Defesa à distância", {19: [ef(89, 15)]})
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
dado("BROKEN_ONES", "Favor de Ilmater", [5], lambda n: [ef(46, dur=0), ef(242, dur=0), ef(77, dur=0), ef(212, dur=0), *SEM_ENCANTO, *imune(45, dur=TURNO * n)], ALIADO, icone="SPPR102", troca=("SPCL817", None))
sempre("BROKEN_ONES", "Sem medo", {7: imune(24)}, troca=("SPCL820", None))
dado("BROKEN_ONES", "Resistência de Ilmater", [7], lambda n: [ef(18, 200, 2, RODADA * (1 + n)), ef(325, 2, 0, RODADA * (1 + n)), *imune(39, 235, dur=RODADA * (1 + n))], icone="SPPR108")
sempre("BROKEN_ONES", "Sofrimento Sagrado", {10: [ef(232, 0, 2, res=[ef(206, 0, 0, 5 * RODADA, "*"), ef(278, 5, 0, 5 * RODADA), ef(325, 5, 0, 5 * RODADA)])]})

# ---- classes puras (o guerreiro/mago nao ganha: ver classes_do_livro.PURAS)
dado("CLERIC", "Curandeiro perito", [1], "SPPR103", icone="SPPR103")
sempre("CLERIC", "Mão pronta", {1: [ef(189, 1)]})
vida("CLERIC", "Vigor do ofício", range(1, 10))
dado("CLERIC", "Preservar a Vida", [2] * 3, lambda n: [ef(17, 2 * n, 0, 0)], projetil=AREA_ALIADOS_9M, icone="SPPR103")
dado("CLERIC", "Vontade divina", [10], lambda n: [*imune(3, 5, 24, 241, dur=RODADA * n), *[ef(206, res=x, dur=RODADA * n) for x in ("SPPR102", "SPPR512")]], icone="SPPR108")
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
junto("DWARVEN_DEFENDER", "Escudo do ofício", 1)  # a armadura do livro vai dentro da postura, no lugar dos 50% de resistencia (P341)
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
dado("BARBARIAN", "Fúria maior", FURIA, lambda n: [ef("=SPCL152", (44, 10)), *[ef(o, faixa(n, (1, 2), (11, 3), (20, 4)), 0, 5 * RODADA) for o in (44, 10)], *([ef(37, 2, 0, 5 * RODADA)] if n >= 14 else []),
                                                   *([ef(232, 0, 4, 5 * RODADA, [ef(208, 1, 0, RODADA), ef(206, res="*", dur=DIA)], esp=1)] if n >= 11 else []),  # 206: uma vez por dia
                                                   *([ef(146, 0, 1, 0, Area(AREA_INIMIGOS_9M, True, AREA_DE_MEDO), alvo=1)] if n >= 24 else [])], icone="SPCL152", vel=0, troca=("SPCL152", "novo"), titulo="Fúria Bárbara")
junto("BARBARIAN", "Fúria que não cai", 11)
junto("BARBARIAN", "Vontade de ferro", 14)
junto("BARBARIAN", "Fúria apavorante", 24)


def a_parte(gatilho):
    """o motor perde o que vem depois de um 232 com o mesmo alvo (Frenesi, partida do nucleo, 29/12): o gatilho vai num feitico so dele"""
    return ef(146, 0, 1, 0, [gatilho], alvo=1)


dado("BERSERKER", "Frenesi", FURIA, lambda n: [ef("=SPCL321", (0, 278, 73, 18, 17, 12, *([146] if n >= 17 else []))), ef(278, 1, 0, TURNO), ef(73, 3, 0, TURNO), ef(18, 5, 3, TURNO), ef(17, 5, 0, 0), *([ef(1, 6, 0, TURNO)] if n >= 6 else []), *([ef(73, 1, 0, TURNO)] if n >= 9 else []),
                                               *([a_parte(ef(232, 2, 1, TURNO, [ef(24, 0, 0, 2 * RODADA, salva=(FEITICO, 0))], esp=1))] if n >= 10 else []),
                                               *([a_parte(ef(232, 0, 4, TURNO, [ef(208, 1, 0, RODADA)], esp=1))] if n >= 12 else []), *([ef(278, 2, 0, TURNO), ef(73, 2, 0, TURNO)] if n >= 20 else [])],
     icone="SPCL321", vel=0, troca=("SPCL321", "novo"), titulo="Enfurecer")
junto("BERSERKER", "Presença que intimida", 10)
junto("BERSERKER", "Frenesi sem morte", 12)
junto("BERSERKER", "Fôlego de ferro", 17)
junto("BERSERKER", "Fúria poderosa", 20)
dado("DWARVEN_DEFENDER", "Defesa sem medo", [1, *range(4, 49, 4)], lambda n: [ef("=SPDWD02", (86, 87, 88, 89, *([176] if n >= 15 else []))), ef(0, 2, 0, TURNO), ef(44, 1, 0, TURNO), ef(10, 2, 0, TURNO), *([ef(101, 0, 24, TURNO), ef(161, dur=0)] if n >= 11 else []), *([ef(176, 75, 2, TURNO)] if n >= 15 else [])],
     icone="SPDWD02", vel=0, troca=("SPDWD02", "novo"), titulo="Postura Defensiva")
junto("DWARVEN_DEFENDER", "Defesa que anda", 15)
# reducao 1, 3 e 5 do Stalwart Defender (Pathfinder) no 5, 7 e 10 de prestigio: C17 e C18. No lugar dos 5% a cada 5 niveis do jogo (P341: com os 20% e a postura de 4 nenhuma equipe forte o dispensava)
sempre("DWARVEN_DEFENDER", "Couro de pedra", {n: ([ef(321, res="-", dur=0)] if n > 12 else []) + [ef(o, v) for o in (86, 87, 88, 89)] for n, v in ((12, 3), (14, 9), (17, 15))}, troca=("SPDWD01", None))
dado("DWARVEN_DEFENDER", "Defesa renovada", [17], lambda n: [ef(324, 81, 111, 0, "*"), ef(17, 0, 0, 0, dado=(5, 8))], icone="SPPR401", vel=0)
dado("WIZARD_SLAYER", "Quebra-feitiço", [6, 12, 18], lambda n: [ef(321, res="*", dur=0), golpe([ef(326, 0, "UV_NAO_INCHADA", 0, [ef(58, n, 2, 0)]), ef(326, 0, "UV_INCHADA", 0, [ef(58, n + 12, 2, 0)])])], icone="SPWI326", vel=0)  # no Legado de Bhaal o nivel do alvo tem 12 a mais (1250)
dado("FERALAN", "Flecha da morte", [15], lambda n: [ef(321, res="*", dur=0), golpe([morre(bonus=-faixa(n, (1, 1), (16, 2), (19, 3), (22, 4), (25, 5), (28, 6)))], longe=True)], icone="SPCL905", vel=0)

# ---- paladinos
dado("PALADIN", "Destruir o Mal", [1, 5, 10, 15, 20, 25, 30], lambda n: [ef("=CDIPLSE", 12), ef(12, 6 * min(11, 1 + n // 3) if n >= 20 else 0, MAGICO, 0, dado=(min(11, 1 + n // 3), 6) if n < 20 else (0, 0))],
     INIMIGO, 100, "CDIPLSE", True, "CDIPLSE", 0, troca=("cdiplse", "novo"))
junto("PALADIN", "Campeão sagrado", 20)  # a cura pelas maos ja e fixa, 2 por nivel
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
dado("PL_ILMATER", "Favor de Ilmater", [5], favor_de_ilmater, ALIADO, icone="SPPR102")
dado("PL_ILMATER", "Resistência de Ilmater", [7], lambda n: [ef(18, 200, 2, RODADA * (1 + n)), ef(325, 2, 0, RODADA * (1 + n))], ALIADO, icone="SPPR108")
dado("PL_ILMATER", "Misericórdias", [1, 6, 12, 18], lambda n: [ef("=SPCL211", 17), ef(17, 2 * n, 0, 0), *[ef(o, 0, t, 0) for de, os in ((3, ((93, 1), (161, 0))), (6, ((79, 0), (46, 0))), (9, ((11, 0), (26, 0))), (12, ((75, 0), (81, 0), (162, 0)))) if n >= de for o, t in os]],
     ALIADO, icone="SPCL211", troca=("SPCL211", "novo"), titulo="Curar pelas Mãos")
junto("PL_ILMATER", "Curar mais vezes", 6)
sempre("PL_ILMATER", "A dor passa por ele", {12: imune(45)})
sempre("PL_MYSTRA", "Filho da Trama", {1: [ef(37, 2)]})
dado("PL_MYSTRA", "Dissipar Magia", [5], "SPPR303", icone="SPPR303", vel=3)
sempre("PL_MYSTRA", "Conjuração rápida", {7: [ef(189, 2)]})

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

# ---- discipulo de dragao (P200): a cor fica gravada num estado, e os poderes seguintes perguntam por ela em todo nivel
ELEMENTOS = {211: ACIDO, 212: ELETRICO, 213: ACIDO, 214: FOGO, 215: FRIO, 216: FOGO}  # estado: elemento; 211, 212 e 216 sopram em linha
RESISTE = {ACIDO: (27,), ELETRICO: (29,), FOGO: (30, 84), FRIO: (28, 85)}
TIPO332 = {FOGO: 1, FRIO: 2, ELETRICO: 3, ACIDO: 4}
CORES = (("Negro", 211), ("Azul", 212), ("Verde", 213), ("Vermelho", 214), ("Branco", 215), ("Latão", 216), ("Bronze", 212), ("Cobre", 211), ("Prata", 215), ("Ouro", 214))


def pela_cor(efs):
    """os efeitos que cada cor recebe"""
    return [ef(326, e, "SPLSTATE=n", 0, efs(x)) for e, x in ELEMENTOS.items()]


DA_COR = Passados("DRAGON_DISCIPLE", ("Sopro", "Resistência da cor", "Afinidade elemental", "Garras e mordida"))  # quem escolhe a cor depois do nivel deles (convidado, personagem criado em nivel alto) os recebe na escolha
menu("DRAGON_DISCIPLE", "Cor do dragão", [1], [(t, lambda n, e=e: [ef(328, 0, e, esp=1), ef(326, 0, 0, Depois(1), DA_COR), ef(172, res="^", dur=0, alvo=1)]) for t, e in CORES], icone="SPDD03", vel=0)
sempre("DRAGON_DISCIPLE", "Escamas", {1: [ef(0, 7, 16)]})
vida("DRAGON_DISCIPLE", "Vigor dracônico", range(1, 51))
SOPRO_DADOS = (1, 3), (6, 4), (9, 5), (12, 6), (15, 7), (18, 8), (22, 10), (26, 12), (30, 14)
por_estado("DRAGON_DISCIPLE", "Sopro", [3, 17, 20], {e: ("Sopro de " + t, lambda n, x=ELEMENTOS[e]: [ef(324, 0, 63, 0, "*"), ef(12, 0, x, 0, dado=(faixa(n, *SOPRO_DADOS), 8), salva=(SOPRO, 0), esp=METADE)], {"projetil": j}) for e, t, j in (
    (211, "ácido", 483), (212, "eletricidade", 476), (213, "ácido", "UVMACID"), (214, "fogo", 322), (215, "frio", 250), (216, "fogo", 482))}, troca=("SPDD03", None))
junto("DRAGON_DISCIPLE", "Sopro duas e três vezes", 17)
sempre("DRAGON_DISCIPLE", "Resistência da cor", {n: ([ef(321, res="-", dur=0)] if n > 4 else []) + pela_cor(lambda x, v=v: [ef(321, res="*", dur=0), *[ef(o, v) for o in RESISTE[x]]]) for n, v in ((4, 25), (8, 50), (12, 75), (15, 100))}, troca=("SPDD02", None))
sempre("DRAGON_DISCIPLE", "Afinidade elemental", {6: pela_cor(lambda x: [ef(321, res="*", dur=0), ef(332, 15, TIPO332[x])])})
sempre("DRAGON_DISCIPLE", "Força de dragão", {7: [ef(44, 1)], 9: [ef(44, 1)]})
sempre("DRAGON_DISCIPLE", "Sentido às cegas", {10: [ef(193, 0, 1)]})
dado("DRAGON_DISCIPLE", "Asas", [14], lambda n: [ef("=SPWI402")], PONTO, 60, "SPWI402", icone="SPWI402", vel=0, livre=True)
sempre("DRAGON_DISCIPLE", "Asas", {14: imune(154, 158)})
sempre("DRAGON_DISCIPLE", "Apoteose", {15: [*imune(39, 109, 154, 158, 175, 185), ef(44, 2), ef(6, 1), ef(63)]}, troca=("UVDDAP", None))

# ---- garras do discipulo de dragao: arma propria, sem mudar o corpo; recolher tira a arma
CORTE = 0x1000000


def garras(n, x):
    """duas garras de 1d4 e mordida de 1d6: tres ataques de 1d5 (a mesma media); do 11 em diante, magicas e com 1d6 da cor"""
    a = Arma("CDBRBRP", 1 if n >= 11 else 0, (1, 5), (ef(12, 0, x, 0, dado=(1, 6)),) if n >= 11 else (), (ef(1, 3, 1),), True, "Garras de dragão")
    return [ef(111, 1, 0, FICA, a, alvo=1), ef(171, res="*", dur=0, alvo=1), ef(171, res=[ef(112, 0, 0, 0, a), ef(172, res="*", dur=0)], dur=0, alvo=1)]


por_estado("DRAGON_DISCIPLE", "Garras e mordida", [7], {e: ("Garras de dragão", lambda n, x=ELEMENTOS[e]: garras(n, x), {"alvo": SI, "alcance": 1, "hostil": False}) for e in ELEMENTOS}, icone="SPCL643")
junto("DRAGON_DISCIPLE", "Garras do elemento", 11)

# ---- metamorfo: as armas das duas formas, uma por degrau
LOBO = lambda base, n: Arma(base, faixa(n, (1, 2), (9, 3), (11, 4)), None, ((ef(12, 0, CORTE, 0, dado=(1, faixa(n, (1, 6), (8, 8), (12, 10)))),) if n >= 4 else ()), ((ef(18, min(60, 5 * n)), ef(328, 0, 230, esp=1)) if n >= 2 else ()))  # noqa: E731
dado("SHAPESHIFTER", "Vida da fera", [1, 3, 5, 7, 9, 11], lambda n: [ef("=SPCL643", 111), ef(111, 1, 0, FICA, LOBO("CDBRBRP", n), alvo=1)], icone="SPCL643", vel=1, troca=("SPCL643", "novo"), titulo="Lobisomem")
dado("SHAPESHIFTER", "Garras que crescem", [13, 15, 17, 19, 21, 23, 25], lambda n: [ef("=SPCL644", 111), ef(111, 1, 0, FICA, LOBO("CDBRBRP2", n), alvo=1)], icone="SPCL644", vel=1, troca=("SPCL644", "novo"), titulo="Lobisomem maior")
junto("SHAPESHIFTER", "Golpe primitivo", 6)

# ---- mestre das feras: o companheiro cresce com ele; volta uma vez por dia
FERAS = (("Urso", "BEARBRSU", None), ("Javali", "BDBOAR02", None), ("Corvo atroz", "EAGLE", "P1-4"), ("Lobo", "WOLFSU", None), ("Aranha-lobo", "SPIDGISU", None))


def fera(n, base, nome, arma):
    d = min(6, n // 6)  # um degrau a cada 6 niveis, ate o 36
    laco = faixa(n, (1, 0), (5, 3), (9, 4))
    return Bicho(base, nome, min(n, 40), 2 * d, 2 * d + laco, 0, laco, 1 if n >= 11 else 0, d, d, arma)


menu("BEASTMASTER", "Companheiro animal", [1], [(t, lambda n, b=b, t=t, a=a: [ef(67, 0, 0, DIA, fera(n, b, t, a))]) for t, b, a in FERAS], PONTO, 30, icone="SPPR402", vel=1)
for nome, nivel in (("Laço que fortalece", 1), ("Laço de combate", 5), ("Animal que cresce", 6), ("Fúria bestial", 11)):
    junto("BEASTMASTER", nome, nivel)

# ---- druida totemico: o espirito cresce mais tres vezes, e quatro animais acodem quando a vida fica por um fio
ESPIRITOS = (("Cobra", "A"), ("Urso", "B"), ("Leão", "C"), ("Lobo", "D"))
menu("TOTEMIC_DRUID", "Espírito que não para de crescer", [1, *range(6, 50, 5)], [("Espírito de " + t, lambda n, x=x: [
    ef(67, 0, 0, 6 * TURNO, Bicho(f"@SPIRSU{x}{faixa(n, (1, 1), (3, 2), (5, 3), (7, 4), (10, 5))}", None, 0, 2 * k, 2 * k, 0, 0, 0, k, k)) for k in [faixa(n, (1, 0), (12, 1), (15, 2), (18, 3))]]) for t, x in ESPIRITOS],
     PONTO, 30, icone="SPCL621", vel=1, troca=("SPCL621", "novo"))
dado("TOTEMIC_DRUID", "Chamado fiel", [14], lambda n: [ef(321, res="*", dur=0), ef(232, 0, 4, DIA, [ef(67, 0, 0, 10 * TURNO, "WOLFSU")] * 4, esp=1)], icone="SPPR402", vel=1)

# ==== quinta fornada (29/12): os dez sacerdotes, druida, xama, feiticeiro, mago e mago desvairado
VENENO = 0x200000
GUERREIROS = (2, 6, 7, 8, 9, 10, 12, 16, 17, 18)  # guerreiro, paladino e patrulheiro, sozinhos ou em multiclasse


def inspirar_medo(kit, nivel):
    """a magia de medo do 4o circulo no livro: cone de 18 m com 9 m na ponta, 1 rodada por nivel; morto-vivo nao sofre"""
    dado(kit, "Inspirar Medo", [nivel] * 2, lambda n: [ef(324, 0, 1, 0, "*"), ef(24, 0, 0, RODADA * n, salva=(FEITICO, 0), mr=1), ef(142, 0, 36, RODADA * n, salva=(FEITICO, 0), mr=1)], PONTO, 30, "UVMICON", True, "SPWI428", 4)


def golpe_divino(kit, tipo):
    sempre(kit, "Golpe divino", {8: [ef(248, res=Golpe([ef(12, 0, tipo, 0, dado=(1, 8))], False))]})


def furia_de_batalha(kit):
    dado(kit, "Fúria de batalha", [1] * 3, lambda n: [ef(326, c, "CLASS=n", 0, [ef(321, res="*", dur=0), ef(161, dur=0), ef(278, 2, 0, 6 * TURNO), ef(73, 2, 0, 6 * TURNO), *imune(24, dur=6 * TURNO)]) for c in GUERREIROS], ALIADO, 30, icone="SPPR108")


def sugestao(kit, niveis=(1, 1, 1)):
    # 90% do elfo e 30% do meio-elfo resistem a sono e encanto (linhas 15 e 19 da splprot), como na SPWI506; o racas_numeros.tph poe o mesmo em copia de antes
    dado(kit, "Sugestão", niveis, lambda n: [ef(324, 0, 15, 0, "*", prob=89), ef(324, 0, 19, 0, "*", prob=29), ef(5, 0, 1003, 5 * RODADA, salva=(FEITICO, 0), mr=1), ef(142, 0, 43, 5 * RODADA, salva=(FEITICO, 0), mr=1)], INIMIGO, 40, 1, True, "SPWI506", 3)


for k, nivel in (("TALOS", 5), ("OHTYR", 3), ("OHTEMPUS", 5), ("OHSELUNE", 5), ("OHBANE", 1)):
    inspirar_medo(k, nivel)
for k, tipo in (("TALOS", ELETRICO), ("OHTYR", IMPACTO), ("OHTEMPUS", IMPACTO), ("OHMASK", VENENO)):
    golpe_divino(k, tipo)
for k in ("OHTEMPUS", "OHBANE"):
    furia_de_batalha(k)
for k in ("OHMASK", "OHOGHMA", "OHSELUNE"):
    sugestao(k)

sempre("HELM", "Sempre de guarda", {1: [ef(292, 0, 1)]})
sempre("HELM", "Clarão protetor", {1: [ef(0, 1)], 6: [aura(AREA_ALIADOS_3M, False, [ef(324, 0, "SOURCE", 0, "*"), ef(321, res="*", dur=0), ef(0, 1, 0, RODADA + 1)])]})
sempre("HELM", "Braço da guarda", {7: [ef(1, 6)], 13: [ef(1, 6)]})
sempre("LATHANDER", "Vida que não se drena", {1: imune(216)})
dado("LATHANDER", "Radiância do Amanhecer", [2] * 3, lambda n: [ef(12, n, MAGICO, 0, dado=(2, 10), salva=(MORTE, 0), esp=METADE)], projetil=AREA_INIMIGOS_9M, hostil=True, icone="SPPR701")
# uma vez por rodada: a cada rodada ele arma um troco so, que some ao ser usado
sempre("TALOS", "Ira da tempestade", {1: [ef(272, RODADA, 3, None, Area(1, False, [ef(321, res="*", dur=0), ef(232, 1, 0, RODADA + 1, [ef(12, 0, ELETRICO, 0, dado=(2, 8), salva=(FEITICO, 0), esp=METADE)], esp=1)]))]})
dado("TALOS", "Ira destrutiva", [2] * 3, lambda n: [ef(321, res="*", dur=0), ef(332, 70, 3, RODADA)], icone="SPPR302", vel=0)
GUIADO = lambda n: [ef(321, res="**", dur=0), ef(278, 10, 0, RODADA)]  # noqa: E731
menu("OHTYR", "Golpe guiado", [2] * 3, [(1, [("Em si mesmo", GUIADO)]), (6, [("Em si mesmo", GUIADO), ("Num aliado", GUIADO, {"alvo": ALIADO, "alcance": 30})])], icone="SPPR101", vel=0)
junto("OHTYR", "Bênção do deus da guerra", 6)
dado("OHTEMPUS", "Sacerdote da guerra", [1, 1, 1, 5, 8, 11], lambda n: [ef(321, res="*", dur=0), ef(1, 1, 0, RODADA)], icone="SPCL905", vel=0)
dado("OHMASK", "Bênção do trapaceiro", [1], lambda n: [ef(321, res="*", dur=0), ef(275, 25, 0, 8 * HORA), ef(59, 25, 0, 8 * HORA)], ALIADO, icone="SPWI206")
dado("OHMASK", "Manto de sombras", [6] * 3, lambda n: [ef(20, 0, 0, 10 * RODADA)], icone="SPWI206")
dado("OHOGHMA", "Palavra que acalma", [1] * 3, lambda n: [ef(161, dur=0), ef(4, dur=0)], ALIADO, 30, icone="SPPR108")
sempre("OHOGHMA", "Mente firme", {1: imune(76, 128)})
sempre("OHOGHMA", "Língua de todos", {n: [ef(21, 1)] for n in range(5, 51)})
sempre("OHSELUNE", "Olhos da lua", {1: [ef(63)]})
dado("OHILMATER", "Tirar medo e dor", [1] * 3, lambda n: [ef(161, dur=0), ef(46, dur=0)], ALIADO, icone="SPPR108")
sempre("OHILMATER", "Mãos limpas", {1: [ef(33, 2), *imune(78)]})
dado("OHILMATER", "Força do mártir", [3], lambda n: [ef(321, res="*", dur=0), *[ef(o, min(6, max(1, n // 3)), 0, RODADA * n) for o in (44, 15, 10)]], icone="SPPR412")
dado("OHILMATER", "Favor de Ilmater", [5], favor_de_ilmater, ALIADO, icone="SPPR102")
dado("OHILMATER", "Fôlego do mártir", [7], lambda n: [ef(321, res="*", dur=0), ef(18, 200, 2, RODADA * (1 + n)), ef(325, 2, 0, RODADA * (1 + n))], ALIADO, icone="SPPR108")
sempre("OHILMATER", "A dor passa por ele", {12: imune(45)})

# ---- Tyr: uma magia de dominio por circulo, como os outros nove deuses
for circulo, magias in enumerate((("SPPR107", "SPPR111"), ("SPPR201", "SPPR213"), ("SPPR408",), ("SPPR313", "SPPR412"), ("SPPR503", "SPWI507"), ("SPPR603",), ("SPPR710", "SPWI815"), ("SPPR745", "SPWI715"), ("SPPR762", "SPWI912")), 1):
    dominio("OHTYR", circulo, magias)

RECUPERA = lambda tipo: lambda n: [ef(261, faixa(n, (1, 1), (3, 2), (5, 3), (7, 4), (9, 5)), tipo, 0)]  # noqa: E731
sempre("DRUID", "Filho do tempo", {1: [ef(o, 10) for o in (30, 84, 29)]})
dado("DRUID", "Recuperação natural", [2], RECUPERA(1), icone="SPPR103", vel=9)
TERRA = [("Pele de Casca de Árvore", "SPPR202"), ("Imobilizar Pessoa", "SPPR208")]
menu("DRUID", "Magias da terra", [3, 5], [(1, TERRA), (5, [*TERRA, ("Convocar Raios", "SPPR302"), ("Aceleração", "SPWI305")])], icone="SPPR202", vel=0)
sempre("DRUID", "Passo da terra", {6: imune(154, 157, 158)})
sempre("DRUID", "Guarda da natureza", {10: imune(78)})
foco("DRUID", "Força divina", 10, (FOR, SAB, CAR), (10, 18), (15, 19), (20, 20), (25, 21), (30, 22))
menu("SHAMAN", "Favor do espírito menor", [1], [("Oração do antepassado", "SPPR316"), ("Animais do espírito", "SPPR402")], icone="SPPR316", vel=0)
menu("SHAMAN", "Favor do espírito maior", [5], [("Animais do espírito", "SPPR501"), ("Correr como o bicho", lambda n: [ef(176, 200, 2, TURNO)])], icone="SPPR501", vel=0)
menu("SHAMAN", "Favor do grande espírito", [9], [("Herói da tribo", "SPPR504"), ("Animais do Grande Bicho", "SPPR602")], icone="SPPR602", vel=0)
dado("SORCERER", "Magia acelerada", [3, 12], lambda n: [ef(188, 0, 1, RODADA)], icone="SPWI305", vel=0)
dado("SORCERER", "Magia reforçada", [3, 12], lambda n: [ef(321, res="*", dur=0), ef(37, -5, 0, RODADA)], INIMIGO, 40, 1, True, "SPWI420", 0)
sempre("SORCERER", "Magia sutil", {10: imune(38)})
dado("MAGE", "Recuperação arcana", [1], RECUPERA(0), icone="SPWI214", vel=9)
for m in ("MAGE", "WILDMAGE"):
    foco(m, "Foco mental", 12, (INT, SAB, DES), (12, 18), (17, 19), (21, 20), (26, 21), (30, 22))
dado("WILDMAGE", "Marés do caos", [1] * 3, lambda n: [ef(321, res="*", dur=0), ef(278, 5, 0, RODADA), ef(325, 5, 0, RODADA), ef(280, 0, 2, RODADA, prob=50)], icone="SPWI222", vel=0)
menu("WILDMAGE", "Dobrar a sorte", [6, 6, 6, 12, 12, 12], [("Azar de um inimigo", lambda n: [ef(321, res="**", dur=0), ef(278, -2, 0, RODADA), ef(325, -2, 0, RODADA)], {"alvo": INIMIGO, "alcance": 40, "hostil": True}),
                                                           ("Sorte de um aliado", lambda n: [ef(321, res="**", dur=0), ef(278, 2, 0, RODADA), ef(325, 2, 0, RODADA)], {"alvo": ALIADO, "alcance": 40})], icone="SPPR108", vel=0)
dado("WILDMAGE", "Caos controlado", [11] * 3, lambda n: [ef(280, 0, 1, DIA)], INIMIGO, 40, 1, True, "SPWI222", 0)  # o surto forcado vale para qualquer um: o executavel so olha o estado

# ==== sexta fornada (29/12): o que ja cabe nas formas de cima
PELOS_DADOS = {1: (17, 34, 50, 67, 84, 100), 2: (0, 3, 8, 17, 28, 42, 58, 72, 83, 92, 97, 100)}  # chance acumulada de 1d6 e de 2d6, em 100


def por_dado(dados, e):
    """o efeito com a duracao sorteada em 1d6 ou 2d6 rodadas: uma copia por resultado, cada uma com a sua faixa de sorteio"""
    c = PELOS_DADOS[dados]
    return [e._replace(dur=RODADA * (k + 1), prob=(c[k] - 1, c[k - 1] if k else 0)) for k in range(len(c)) if c[k] > (c[k - 1] if k else 0)]


sempre("DIVINER", "Mente fechada", {14: [ef(69), *[ef(206, res=x) for x in ("SPPR104", "SPWI202")]]})
MESMA_ARTE = ("SPWI112", "SPWI118", "SPWI122", "SPWI204", "SPWI213", "SPWI215", "SPWI217", "SPWI229", "SPWI304", "SPWI308", "SPWI325", "SPWI327")  # as de invocacao que ferem ou prendem, ate o 3o circulo
menu("INVOKER", "Imune à própria arte", [14], [("@" + x, lambda n, x=x: [ef(206, res=x), ef(172, res="^", dur=0, alvo=1)]) for x in MESMA_ARTE], icone="SPWI304", vel=0)
dado("NECROMANCER", "Comandar morto-vivo", [1] * 6, lambda n: [ef(324, 4, "GENERAL!=n", 0, "*"), ef(324, n, "NIVEL>n", 0, "*"), ef(241, 4, 1003, RODADA * n, salva=(FEITICO, 0)), ef(142, 0, 43, RODADA * n, salva=(FEITICO, 0))], INIMIGO, 30, 1, True, "SPWI720", 4)
sempre("NECROMANCER", "Resistir aos mortos", {14: [ef(219, 4, 3)]})
QUEIMA = [ef(12, 0, MAGICO, 0, dado=(6, 8), salva=(SOPRO, 0), esp=METADE)]
dado("CLERIC", "Golpe divino", [18], lambda n: [ef(146, 0, 1, 0, Area(faixa(n, (1, "UVMIC30"), (21, "UVMIC50"), (24, "UVMIC70"), (27, "UVMIC90"), (30, "UVMIC110")), True, QUEIMA))], INIMIGO, 100, 1, True, "SPPR503", 5)
menu("THIEF", "Golpe de mestre", [20], [(t, lambda n, e=e: [ef(321, res="**", dur=0), ef(340, res=[*[x._replace(salva=(MORTE, -3)) for x in e], ef(206, res="*", dur=DIA)])]) for t, e in (
    ("Adormecer", [ef(39, 0, 0, TURNO)]), ("Paralisar", por_dado(2, ef(175, 0, 2))), ("Matar", [MORRE]))], icone="SPCL905", vel=0, livre=True)
menu("ASSASIN", "Ataque mortal", [16], [(t, lambda n, e=e: [ef(321, res="**", dur=0), ef(340, dur=DIA, res=Golpe([x._replace(salva=(MORTE, -2)) for x in e]))]) for t, e in (("Matar", [MORRE]), ("Paralisar", por_dado(1, ef(175, 0, 2))))], icone="SPCL905", vel=0)
sempre("FIGHTER", "Fura-proteção", {n: [ef(345, 1, 0, esp=3)] for n in (21, 24, 27, 30)})
menu("KENSAI", "Guarda elaborada", [13], [("Ligar", lambda n: [ef(321, res="**", dur=0), ef(278, -4), ef(0, faixa(n, (1, 7), (14, 8), (15, 9), (16, 10)))]), ("Desligar", lambda n: [ef(321, res="**", dur=0)])], icone="SPWI114", vel=0, livre=True)
menu("MONK", "Rajada de golpes", [3], [("Ligar", lambda n: [ef(321, res="**", dur=0), ef(1, 1), *([ef(278, faixa(n, (1, -2), (5, -1)))] if n < 9 else [])]), ("Desligar", lambda n: [ef(321, res="**", dur=0)])], icone="SPCL811", vel=0, livre=True)
dado("MONK", "Corpo vazio", [19], lambda n: [ef(120, 0, 1, 5 * RODADA), ef(120, 0, 2, 5 * RODADA), ef(1, 0, 1, 5 * RODADA)], icone="SPWI611", vel=0)
RACAS = (("BEHOLDER", 123), ("DEMONIC", 121), ("DRAGON", 146), ("ELEMENTAL", 145), ("ETTERCAP", 107), ("FAIRY", 120), ("GENIE", 147), ("GHOUL", 108), ("GOLEM", 144), ("HOBGOBLIN", 111), ("IMP", 141), ("KOBOLD", 112), ("KUO-TOA", 135), ("LICH", 150),
         ("LYCANTHROPE", 122), ("MEPHIT", 139), ("MIND_FLAYER", 124), ("OGRE", 113), ("OTYUGH", 127), ("RAKSHASA", 128), ("SAHUAGIN", 131), ("SHADOW", 132), ("SLIME", 119), ("SPIDER", 116), ("TROLL", 129), ("UMBERHULK", 130), ("VAMPIRE", 125), ("ORC", 143))
def odio(raca):
    """+1 no 25 e +2 no 30, de rodada em rodada: vale tambem para a raca escolhida antes"""
    def degrau(k, linha, classe):
        return ef(326, k, linha, 0, [ef(324, 18, classe, 0, "*"), ef(321, res="*", dur=0), ef(178, raca, 4, RODADA + 1, esp=1), ef(179, raca, 4, RODADA + 1, esp=1)])
    return ef(272, RODADA, 3, None, Golpe([degrau(k, linha, classe) for k in (24, 29) for linha, classe in (("NIVEL>n", "CLASS=n"), ("NIVEL2>n", "CLASS!=n"))], False))


for nivel in (5, 10, 15, 20):
    menu("RANGER", "Mais uma presa", [nivel], [("@" + t, lambda n, r=r: [ef(178, r, 4, esp=4), ef(179, r, 4, esp=4), odio(r), ef(172, res="^", dur=0, alvo=1)]) for t, r in RACAS], icone="SPWI420", vel=0)
    PODERES[-1] = PODERES[-1]._replace(titulo=f"Inimigo predileto do nível {nivel}")
dado("FERALAN", "Chuva de flechas", [13], lambda n: [ef(12, 0, PERFURA, 0, dado=(1, 6))], projetil=AREA_INIMIGOS_VISTA, hostil=True, icone="SPCL905", vel=0)
sempre("BLACKGUARD", "Aura do ódio", {7: [ef(285, 3), aura(AREA_ALIADOS_3M, False, [ef(326, v, q, 0, [ef(324, 0, "SOURCE", 0, "*"), ef(321, res="*", dur=0), ef(285, 3, 0, RODADA + 1)]) for v, q in ((4, "GENERAL=n"), (121, "RACE=n"), (141, "RACE=n"), (190, "RACE=n"))])]})
dado("BLACKGUARD", "Destruir o Bem", [8, 11, 16], lambda n: [*([ef(324, 0, "ALIGNMENTBITS!=GOOD", 0, "*")] if n < 20 else []), ef(12, 0, MAGICO, 0, dado=(min(11, 1 + n // 3), 6))], INIMIGO, 100, "CDIPLSE", True, "CDIPLSE", 0)
dado("BARD", "Canção da liberdade", [12], lambda n: [*SEM_ENCANTO, ef(242, dur=0), ef(161, dur=0), ef(2, dur=0), ef(26, dur=0)], projetil=AREA_ALIADOS_VISTA, icone="SPPR101")
sugestao("JESTER", [6])
dado("SHADOWDANCER", "Sombra companheira", [8], lambda n: [ef(67, 0, 0, TURNO * n, Bicho("SHADOWSU", "Sombra", 0, 2 * k, k, 0, 0, 0, k, k)) for k in [min(6, (n - 8) // 3 if n > 8 else 0)]], PONTO, 30, icone="SPWI525", vel=1)
dado("SHADOWDANCER", "Rolamento defensivo", [10], lambda n: [ef(321, res="*", dur=0), ef(232, 0, 4, DIA, [ef(o, 50, 0, RODADA) for o in (86, 87, 88, 89)], esp=1)], icone="SPWI212", vel=0)
dado("DARK_MOON", "Passo da sombra", range(6, 50, 4), lambda n: [ef("=SPWI402"), ef(278, 5, 0, RODADA, alvo=1)], PONTO, 60, "SPWI402", icone="SPWI402", vel=0)
a_vista("RANGER", "Esconder-se à vista", 17)
a_vista("ASSASIN", "Esconder-se à vista", 13)

# ==== setima fornada (29/12)
# a chance muda com a diferenca de nivel: uma pergunta por nivel do alvo, cada uma com a sua chance de tirar as ilusoes (220, escola 5)
dado("ILLUSIONIST", "Dissipar ilusão", [11] * 3, lambda n: [ef(326, n - 10, "NIVEL<=n", 0, [ef(220, 9, 5, 0)]), *[ef(326, n + d, "NIVEL=n", 0, [ef(220, 9, 5, 0, prob=50 - 5 * d)]) for d in range(-9, 10)]], INIMIGO, 90, 1, True, "SPWI221", 3)
dado("CONJURER", "Mandar embora", [14] * 3, lambda n: [ef(324, 0, "NOT_SUMMONED_CREATURE", 0, "*"), ef(324, 5, "NIVEL>n", 0, "*"), ef(68, 0, 1, 0)], projetil=AREA_INIMIGOS_9M, hostil=True, icone="SPWI402", vel=3)
SERVOS = (1, "SKELSU01"), (7, "SKELSU07"), (11, "SKELSU11"), (15, "SKELWASU")  # os mesmos da Animar os Mortos do jogo, nos mesmos niveis
dado("NECROMANCER", "Servos mortos", [6], lambda n: [ef(67, 0, 0, 8 * HORA, Bicho(faixa(n, *SERVOS), None, n))] * 2, PONTO, 30, icone="SPWI501", vel=5)
FRACO = (218, 219, 220, 221)  # estados: ja perdeu 1, 2, 3 e 4 de Forca
TIRA = [[ef(44, -1, 0, 5 * RODADA), ef(328, 0, s, 5 * RODADA, esp=1)] for s in FRACO]
# do ultimo degrau para o primeiro: assim um golpe so nunca desce dois
sempre("BOUNTY_HUNTER", "Golpe que enfraquece", {10: [ef(248, res=Golpe([*[ef(326, FRACO[k - 1], "SPLSTATE=n", 0, [ef(324, FRACO[k], "SPLSTATE=n", 0, "*"), *TIRA[k]]) for k in (3, 2, 1)], ef(326, FRACO[0], "SPLSTATE!=n", 0, TIRA[0])], False))]})
canto("SKALD", "Pele de canção", 9, "SPCL542A", lambda n: [ef(o, faixa(n, (1, 3), (14, 6), (19, 9)), 0, RODADA + 1) for o in (86, 87, 88, 89)] if n >= 9 else [])
# Medido na equipe de 6 (equipe_de_seis.py, 30/12/2026): com os +2 e +4 do jogo e o meio ataque do Mestre escaldo, a melhor equipe sem o escaldo ficava em 78% a 91% da melhor de todas nos niveis 1, 5 e 20.
# Inspirar Coragem do 3.5 (+1, +2 no 8, +3 no 14), sem o +4 do 20, mais o +1 de armadura do canto de guerra da 2a edicao: 95% ou mais em todo nivel, e ele segue em equipe do topo.
NUMEROS_DA_CANCAO = {"SPCL542A": (278, 73, 0)}  # cancao do jogo: opcodes que saem dela, porque quem os da agora e o canto
SAI_DO_TEXTO = {  # kit: os trechos da descricao original que diziam os numeros velhos, e o que fica no lugar de cada um
    "SKALD": ((r", e varia de acordo com o n[^-]*confus[^-.]*\.", " (Canto de guerra, abaixo)."),),
    "DWARVEN_DEFENDER": ((r"o An[^ ]* Defensor ganha 50% de resist[^,]*,", "o Anão Defensor ganha 2 pontos de Classe de Armadura, 1 de Força e 2 de Constituição,"),
                         (r"- Ganha 5% de resist[^.]*\.[^-]*", "")),  # a linha da ficha (Couro de pedra) entra no lugar
    "BARBARIAN": ((r"ganha \+4 de For", "ganha +2 de For"),),
    "BERSERKER": ((r"um b[^ ]*nus de \+2 para atingir e dano, bem como para sua Classe de Armadura, e se torna", "+1 para atingir e +3 no dano, e se torna"),
                  (r"ganha 15 pontos de vida tempor[^,]*, os quais s[^,]*, o que", "ganha 5 pontos de vida temporários, os quais são removidos ao final da fúria, o que")),
}
canto("SKALD", "Canto de guerra", 1, "SPCL542A", lambda n: [ef(321, res="*", dur=0), *[ef(o, faixa(n, (1, 1), (8, 2), (14, 3)), 0, RODADA + 1) for o in (278, 73)], *([ef(0, 1, 0, RODADA + 1)] if n >= 3 else [])])

# Ataque furtivo inteiro da 5a edicao: 1d6 a cada 2 niveis, uma vez por rodada. O motor nao diz se ha aliado perto do alvo nem se ele foi pego de lado: vale sempre, e a rodada se conta no alvo (dois ladroes no mesmo alvo dividem um).
# Medido: os cinco ladroes nunca entravam em equipe do topo (90 a 94%); com ele chegam a 95 a 99% e a melhor equipe sem ladrao nao perde nada.
FURTIVO = 234
for ladrao in ("THIEF", "ASSASIN", "BOUNTY_HUNTER", "SWASHBUCKLER", "SHADOWDANCER"):
    sempre(ladrao, "Ataque furtivo", {2 * k - 1: ([ef(321, res="-", dur=0)] if k > 1 else []) + [ef(248, res=Golpe([ef(324, FURTIVO, "SPLSTATE=n", 0, "*"), ef(12, 0, PERFURA, 0, dado=(k, 6)), ef(328, 0, FURTIVO, RODADA, esp=1)], False))]
                                      for k in range(1, 11)})
dado("BLACKGUARD", "Servo do abismo", [11], lambda n: [ef(67, 0, 0, TURNO * n, Bicho("IMPQUA01", "Quasit", 0, 2 * k, k, 0, k, 0, k, k, None, True)) for k in [faixa(n, (1, 0), (13, 1), (16, 2), (19, 3))]], PONTO, 30, icone="SPWI525", vel=3)
dado("PL_HELM", "Espada de busca", [7], lambda n: [ef(67, 0, 0, 2 * RODADA * n, Bicho("SWORD01", "Lâmina de Helm", ataques=3, arma=Arma("MORSWORD", 4, (2, 4), nome="Lâmina de Helm", soma=0)))], PONTO, 30, icone="SPWI716", vel=1)

# ---- escolhas entre as magias do jogo: a lista sai do jogo instalado, por circulo


# O 2290 vem DEPOIS e muda estas: a Armadura passa a tocar outra pessoa e as duas de detectar passam a durar. Sem isto, o menu montado antes dele nao as traz, todos os que vem depois andam uma casa e o conferidor, que le o jogo pronto, reprova (leva 10b, 29/12/2026)
TOCA_NO_2290, DURA_NO_2290 = {"spwi102"}, {"SPWI202", "SPWI203", "SPWI301"}  # 301: a Clarividencia da parte 12 (leva 11, 30/12/2026)


def do_circulo(l, sigla, circulo, em_outro=False):
    """as magias que se aprendem naquele circulo; em_outro = so as que se lancam em alguem ou num lugar"""
    import struct
    ja = l.__dict__.setdefault("do_circulo", {})
    if (sigla, circulo, em_outro) in ja:
        return ja[sigla, circulo, em_outro]
    fora = {x.split()[0].lower() for x in l.ler("hidespl", "2da").decode("latin1").splitlines()[3:] if x.split()}
    out = []
    for n in l.nomes("spl"):
        if n[:5] == f"{sigla}{circulo}" and len(n) == 7 and n[5:].isdigit() and n not in fora:
            b = l.ler(n, "spl")
            if len(b) >= 0x9A and len(l.txt(struct.unpack_from("<i", b, 0x50)[0])) > 60 and not (em_outro and n not in TOCA_NO_2290 and b[struct.unpack_from("<I", b, 0x64)[0] + 12] in (5, 7)):
                out.append((l.txt(struct.unpack_from("<i", b, 8)[0]), n.upper()))
    ja[sigla, circulo, em_outro] = [n for _, n in sorted(out)]
    return ja[sigla, circulo, em_outro]


def por_circulo(grupos, forma):
    """opcoes de um menu: um grupo por circulo, e dentro dele as magias"""
    def opcoes(l):
        out = []
        for titulo, sigla, circulo, outro in grupos:
            dentro = Escolha(tuple(("@" + m, lambda n, m=m: [*forma(m), ef(172, res="^", dur=0, alvo=1)]) for m in do_circulo(l, sigla, circulo, outro)))
            out.append((titulo, lambda n, dentro=dentro: [ef(214, 0, 0, 0, dentro, alvo=1)]))
        return out
    return opcoes


for vez in ("Primeiro", "Segundo"):
    menu("BARD", "Segredos mágicos", [10], por_circulo([(f"{c}º círculo", "sppr", c, False) for c in range(1, 5)], lambda m: [ef(171, 0, 0, 0, Copia(m))]), icone="SPPR316", vel=0)
    PODERES[-1] = PODERES[-1]._replace(titulo=f"{vez} segredo mágico")
for vez in ("Primeiro", "Segundo", "Terceiro"):
    menu("PL_MYSTRA", "Imune a três feitiços", [15], por_circulo([(f"{nome}, {c}º círculo", s, c, True) for nome, s, ate in (("Mago", "spwi", 9), ("Sacerdote", "sppr", 7)) for c in range(1, ate + 1)], lambda m: [ef(206, res=m)]), icone="SPWI316", vel=0)
    PODERES[-1] = PODERES[-1]._replace(titulo=f"{vez} feitiço que não o afeta")

# ==== oitava fornada (29/12)
FLECHA = 5  # ITEMCAT.IDS
sempre("FERALAN", "Flechas encantadas", {n: ([ef(321, res="-", dur=0)] if k > 1 else []) + [ef(177, 0, 2, res=Eff(345, k, 0, 1, 0, FLECHA))] for k, n in enumerate((6, 8, 10, 12, 14), 1)})


def garras_de_lobo(n):
    a = Arma("CDBRBRP", 0, (1, 3), (), (ef(1, 2, 1),), True, "Garras")
    return [ef(111, 1, 0, FICA, a, alvo=1), ef(171, res=[ef(112, 0, 0, 0, a), ef(172, res="*", dur=0)], dur=0, alvo=1)]


dado("SHAPESHIFTER", "Garras sem mudar o corpo", [7], garras_de_lobo, icone="SPCL643", vel=0)
dado("UNDEAD_HUNTER", "Dissipar o Mal", [5, 10, 15, 20], lambda n: [ef(324, 0, "NOT_SUMMONED_CREATURE", 0, "*"), ef(324, 0, "ALIGNMENTBITS!=EVIL", 0, "*"), ef(68, 0, 1, 0, salva=(FEITICO, 0))], INIMIGO, 1, 1, True, "SPPR303", 3)
curandeiro("CLERIC", "Curandeiro abençoado", 6)

# ==== nona fornada (29/12): o que faltava das fichas. Metade delas pergunta quem lancou, e isso so a biblioteca sabe
CURA_PROPRIA = 0x55560000  # no campo especial da cura: 0100 + circulo = gasta uma magia decorada; 0200 = parte da vida perdida
ESCULPE_DADO, ESCULPE_TEMPO, CACA, FERA, ANIMAL = 222, 223, 229, 230, 224
TOTENS = {225: ("Urso", "BEARBR", 7, 3, (1, 4), (103,)), 226: ("Lobo", "WOLFCHAR", 7, 1, (1, 5), (117,)), 227: ("Leão", "CATLIOSU", 5, 3, (1, 6), (137,)), 228: ("Cobra", "BDSNAKEH", 6, 1, (1, 1), (183,))}  # estado: corpo, armadura, ataques, dado, raças
biblioteca("CLERIC", "Discípulo da Vida", 1, "cura")
biblioteca("CONJURER", "Encanto do invocador", 1, "chama")
biblioteca("FIGHTER", "Coragem", 2, "coragem")
sempre("FIGHTER", "Coragem", {18: imune(24)})
for nivel, dados in ((12, 1), (17, 2)):
    biblioteca("SWASHBUCKLER", "Golpe preciso", nivel, "preciso", lambda n, d=dados: [ef(12, 0, PERFURA, 0, dado=(d, 6))])
biblioteca("STALKER", "Olho de rua", 3, "busca")
sempre("STALKER", "Olho de rua", {n: ([ef(321, res="-", dur=0)] if n > 3 else []) + [ef(91, 15 + 10 * (n - 3), 1)] for n in range(3, 12)})
dado("STALKER", "Olho de rua", [3], lambda n: [ef("=UVDESAR")], PONTO, 30, icone="SPPR205", vel=0, livre=True, titulo="Desarmar o que achou")

PACIENTE = lambda n: [ef(0, 5, 0, RODADA), ef(36, 5, 0, RODADA)]  # noqa: E731
menu("MONK", "Postura paciente", [1, *range(5, 50, 4)], [(1, [("@SPCL811", "SPCL811")]), (2, [("@SPCL811", "SPCL811"), ("Postura paciente", PACIENTE)])], icone="SPCL811", vel=0, troca=("SPCL811", "novo"))

# ---- druida totemico: um totem para sempre; a forma dele, e os bichos da especie nao atacam


def do_totem(n, e):
    corpo, cre, ca, ataques, dados, _ = TOTENS[e]
    veneno = (ef(25, RODADA, 2, 5 * RODADA, salva=(MORTE, 0)),) if corpo == "Cobra" else ()
    a = Arma("BRBRP", 0, dados, veneno, (ef(135, 0, 0, 0, cre), ef(335, 247, -1, 0, "SPINHUM"), ef(144, 0, 7, 0), ef(272, 1, 0, 0, "CDWSTYL1"), ef(0, ca, 16), ef(1, ataques, 1)), True, corpo)
    return [ef(146, 0, 1, 0, "SPINHUMR", alvo=1), ef(111, 1, 0, FICA, a, alvo=1)]


def bichos_da_especie(racas):
    """uma vez em cada bicho: se o druida atacar, ele revida"""
    return aura(AREA_INIMIGOS_VISTA, False, [ef(324, 0, "GENERAL!=ANIMAL", 0, "*"), *[ef(326, r, "RACE=n", 0, [ef(72, 128, 0, 0), ef(206, res="*")]) for r in racas]])


menu("TOTEMIC_DRUID", "Fala dos bichos", [1], [(t[0], lambda n, e=e, t=t: [ef(328, 0, e, esp=1), bichos_da_especie(t[5]), ef(172, res="^", dur=0, alvo=1)]) for e, t in TOTENS.items()], icone="SPPR101", vel=0)
PODERES[-1] = PODERES[-1]._replace(titulo="Animal do totem")
dado("TOTEMIC_DRUID", "Forma do totem", [1, *range(3, 50, 3)], lambda n: [ef(326, e, "SPLSTATE=n", 0, do_totem(n, e)) for e in TOTENS], icone="SPCL612", vel=1)
sempre("TOTEMIC_DRUID", "Invocador poderoso", {6: [aura(AREA_ALIADOS_VISTA, False, [*SO_CHAMADO, ef(324, ANIMAL, "SPLSTATE=n", 0, "*"), *[ef(326, k, "NIVEL=n", 0, [ef(18, 2 * k)]) for k in range(1, 21)], ef(328, 0, ANIMAL, esp=1)])]})
junto("TOTEMIC_DRUID", "Espírito guardião", 10)

menu("BEAST_FRIEND", "Arma a mais", [1], [(t, lambda n, k=k: [ef(233, 1, k, esp=1), ef(172, res="^", dur=0, alvo=1)]) for t, k in (("Cimitarra", 95), ("Adaga", 96), ("Clava", 115), ("Lança", 98), ("Bordão", 102), ("Dardo", 106), ("Funda", 107))], icone="SPPR101", vel=0)
menu("SHAPESHIFTER", "Cura lunar", [2], [(2 * c - 1, [(f"{k}º círculo", lambda n, k=k: [ef(324, FERA, "SPLSTATE!=n", 0, "*"), ef(17, 0, 0, 0, esp=CURA_PROPRIA | 0x100 | k)]) for k in range(1, c + 1)]) for c in range(1, 8)], icone="SPPR103", vel=0, livre=True)
formas("DRUID", "Vida nova na forma", 7, [ef(17, 0, 0, 0, esp=CURA_PROPRIA | 0x200)])

# ---- salta de sombra em sombra: so escondido; o uso volta uma hora depois, ou na hora se nao estava escondido
dado("THIEF", "Voo nas sombras", [21], lambda n: [ef(326, 0, "VISIVEL", 0, [ef(171, res="^", dur=0)], alvo=1), ef(324, 0, "VISIVEL", 0, "*", alvo=1), ef("=SPWI402"), ef(171, res="*", dur=Depois(HORA), alvo=1)], PONTO, 60, "SPWI402", icone="SPWI402", vel=0)

# ---- a imagem do sacerdote de Mask: parada, e quem luta ao lado dela acerta mais
IMAGEM = Bicho("PGOND", "Duplicata", arma=Arma("BRBRP", 0, (1, 1), (), (aura(AREA_ALIADOS_3M, False, [ef(321, res="*", dur=0), ef(278, 5, 0, RODADA + 1)]),), True, "Duplicata"), servo="parado")
dado("OHMASK", "Duplicata", [2] * 3, lambda n: [ef(67, 0, 0, 10 * RODADA, IMAGEM)], PONTO, 30, icone="SPWI212", vel=1)

# ---- patrulheiro: a biblioteca sabe quem e predileto, tambem os escolhidos depois
dado("RANGER", "Mestre caçador", [20], lambda n: [ef(321, res="*", dur=0), ef(328, 0, CACA, DIA, esp=1)], icone="SPWI420", vel=0)
biblioteca("RANGER", "Mestre caçador", 20, "caca", lambda n: [ef(321, res="@Mestre caçador", dur=0, alvo=9), morre(bonus=-3)])


sempre("RANGER", "Ódio antigo", {25: [ef(326, r, "PREDILETO=n", 0, [odio(r)]) for r in (*dict(RACAS).values(), 104, 109, 110, 115)]})


# ---- a magia esculpida: a escolha fica na ficha, e a biblioteca aumenta os efeitos dela
BHAAL = "UV_INCHADA"  # a linha da splprot que so vale no Legado de Bhaal (pelo nome, 01/01/2027: o numero muda a cada montagem): fora dele o subfeitico nao roda, e o efeito da propria magia (Atordoar, Dormir) e do motor
MARCAS = (50, 61, 139, 140, 141, 142, 174, 215, 233, 282, 328)  # desenho, som, texto, icone e estado: dobrar so isto nao muda a magia


TRAVAS = (206, 318, 324)  # "imune a esta magia por tanto tempo": magia que so tem isto que dure nao ganha nada com o dobro. A Muralha de Fogo feriria metade das vezes, e a Transmutar Lancador so demoraria mais a poder ser usada de novo (30/12/2026)


def da_magia(l, m, ja=(), bhaal=None):
    """os efeitos da magia e os dos subfeiticos que ela lanca (146 e 326): a pericias.so tambem os reconhece (29/12/2026: a Barreira Elemental Menor tem tudo em dois deles)"""
    import struct
    from splprot import linha as numero
    bhaal = numero(l, BHAAL) if bhaal is None else bhaal
    b = l.ler(m, "spl")
    if not b or len(b) < 0x72:
        return []
    e, out = struct.unpack_from("<I", b, 0x6A)[0], []
    for x in (b[i:i + 48] for i in range(e, len(b) - 47, 48)):
        out.append(x)
        op, linha, filho = struct.unpack_from("<H", x)[0], struct.unpack_from("<i", x, 8)[0], x[20:28].split(b"\0")[0].decode("latin1").lower()
        if filho and filho not in (m, *ja) and (op == 146 or op == 326 and linha != bhaal):
            out += da_magia(l, filho, (m, *ja), bhaal)
    return out


def esculturas(circulo):
    """duas janelas: o que muda, e depois a magia, entre as do circulo que tem o que mudar"""
    import struct

    def opcoes(l):
        out = []
        for titulo, estado, serve in (("2 dados de dano a mais", ESCULPE_DADO, lambda x: struct.unpack_from("<H", x)[0] == 12 and x[28] > 0),
                                      ("O dobro da duração", ESCULPE_TEMPO, lambda x: x[12] in (0, 10) and struct.unpack_from("<I", x, 14)[0] >= RODADA and struct.unpack_from("<H", x)[0] not in MARCAS + TRAVAS)):
            magias = []
            for m in do_circulo(l, "spwi", circulo):
                if estado == ESCULPE_TEMPO and m in DURA_NO_2290 or any(serve(x) for x in da_magia(l, m.lower())):
                    magias.append(m)
            dentro = Escolha(tuple(("@" + m, lambda n, m=m, estado=estado: [ef(328, 0, estado, res=m, esp=1), ef(172, res="^", dur=0, alvo=1)]) for m in magias))
            if magias:
                out.append((titulo, lambda n, dentro=dentro: [ef(214, 0, 0, 0, dentro, alvo=1)]))
        return out
    return opcoes


for c, nivel in enumerate(range(12, 31, 3), 1):
    titulo = f"Esculpir magia do {c}º círculo"
    menu("MAGE", "Escultor de magia", [nivel], esculturas(c), icone="SPWI120", vel=0)
    PODERES[-1] = PODERES[-1]._replace(titulo=titulo)
    for k in MAGOS:
        usos(k, "Escultura de feitiço", [nivel], ("MAGE", titulo))
        PODERES[-1] = PODERES[-1]._replace(titulo=titulo)

# ==== P334 (29/12): fora da mata o patrulheiro se esconde pela metade, como no livro, e escolhe em que terreno isso nao vale
# a aura olha a marca da area a cada rodada: rua e casa sao cidade (Pathfinder: "buildings, streets, and sewers"); a masmorra vem por ultimo, porque tambem nao e ar livre
TERRENOS = (("Cidade", 231), ("Subterrâneo", 232), ("Mata e campo", 233))


def terreno(kit, do_kit):
    """do_kit: o que o kit soma na furtividade (275 e 59) mora noutro campo, e a metade em porcento nao o alcanca: metade dele sai a parte (nucleo, 29/12: 60 no lugar de 50).
    A perda e o ganho tiram um ao outro: na masmorra o ganho posto na mesma volta entra depois da limpeza, e o +10 da cidade ficava (nucleo, em partida, 29/12: 55 no lugar de 45; com isto, 12 de 12)"""
    perda = [ef(321, res="*", dur=0), ef(321, res=Tardio(lambda: ganho), dur=0), ef(321, res=Tardio(lambda: dobro), dur=0), ef(275, 50, 2), ef(59, 50, 2), *([ef(275, -do_kit), ef(59, -do_kit)] if do_kit else [])]
    mais = [ef(275, 10, 0, 2 * RODADA + 1), ef(59, 10, 0, 2 * RODADA + 1), ef(190, 1, 0, 2 * RODADA + 1)]  # 13 s: com 7, a troca de area atrasava a volta e o bonus caia por 3 a 4 s (univo-core, em partida: 6 quedas em 48 trocas; com 13, nenhuma)
    dobro = [ef(321, res="*", dur=0), *mais]
    ganho = [ef(321, res="*", dur=0), ef(321, res=perda, dur=0), *mais, ef(326, 17, "NIVEL>n", 0, dobro)]
    limpa = [ef(321, res=perda, dur=0), ef(321, res=ganho, dur=0)]
    paga = lambda e: [*limpa, ef(326, e, "SPLSTATE!=n", 0, perda), ef(326, e, "SPLSTATE=n", 0, ganho)]  # noqa: E731
    cidade, masmorra, mata = (x for _, x in TERRENOS)
    sempre(kit, "Longe da mata", {1: [ef(272, RODADA, 3, None, Area(1, False, [*limpa, ef(326, 0, "OUTDOOR", 0, [*limpa, ef(326, mata, "SPLSTATE=n", 0, ganho)]),
                                                                              ef(326, 0, "CIDADE", 0, paga(cidade)), ef(326, 0, "NOTOUTDOOR", 0, paga(cidade)), ef(326, 0, "MASMORRA", 0, paga(masmorra))]))]})
    for nivel, titulo in ((1, "Terreno predileto"), (8, "Segundo terreno predileto")):
        menu(kit, "Terreno predileto", [nivel], [(t, lambda n, e=e: [ef(324, e, "SPLSTATE=n", 0, "*"), ef(328, 0, e, esp=1), ef(172, res="^", dur=0, alvo=1)]) for t, e in TERRENOS], icone="SPCL922", vel=0)
        PODERES[-1] = PODERES[-1]._replace(titulo=titulo)
    sempre(kit, "Terreno predileto", {13: [ef(328, 0, e, esp=1) for _, e in TERRENOS]})


for k, do_kit in (("RANGER", 0), ("FERALAN", 0), ("STALKER", 10), ("BEASTMASTER", 7)):
    terreno(k, do_kit)

# ==== P335 (29/12): o sacerdote de Ilmater do livro: sem armadura e sem expulsar; o voto e o raio pagam a conta
VOTO = {n: [ef(321, res="-", dur=0), ef(181, 2), ef(181, 12), ef(144, 0, 6), ef(0, 6 - faixa(n, (1, 0), (3, 1), (6, 2), (9, 3), (12, 4), (15, 5), (18, 6)), 16),
            *([ef(0, k)] if (k := (n >= 6) + (n >= 8) + (n >= 12) + (n >= 16) + (n >= 18)) else [])] for n in (1, 3, 6, 8, 9, 12, 15, 16, 18)}
sempre("OHILMATER", "Voto de pobreza", VOTO)
DOR_PASSOU = [ef(12, 1, MAGICO, 0, dado=(1, 4)), ef(176, 50, 2, RODADA), ef(278, -2, 0, RODADA), ef(189, -3, 0, RODADA)]


def raio_de_dor(n):
    """tres salvaguardas, com -5, -4 e -3: cada falha da 1 de dano por nivel e segura ate a seguinte; a primeira que passa encerra. Quem falha fica 1 segundo imune ao feitico de quem passou"""
    def rolar(k):
        falhou = [ef(206, res=DOR_PASSOU, dur=1), ef(12, n, MAGICO, 0), ef(45, 0, 0, RODADA * (2 if k == 5 else 1))]
        if k > 3:
            falhou.append(ef(326, 0, 0, Depois(RODADA * (2 if k == 5 else 1)), rolar(k - 1)))
        return [ef(326, 0, 0, 0, falhou, salva=(FEITICO, -k)), ef(326, 0, 0, 0, DOR_PASSOU)]
    return [ef(324, 0, "GENERAL=UNDEAD", 0, "*"), ef(324, 144, "RACE=GOLEM", 0, "*"), ef(326, 0, 0, 0, rolar(5), mr=1)]


dado("OHILMATER", "Raio de Dor", [9], raio_de_dor, INIMIGO, 60, 1, True, "SPPR512", 5)

# ==== P341 (30/12/2026): com os poderes de uso por dia na conta (equipe_de_seis.py), a classe guerreiro fazia falta em toda equipe do topo e o Anao defensor nos niveis 20 e 30.
# O que o jogo original dava acima do livro desceu ao livro (postura, furia do barbaro pela C5, furia do Louco Furioso); o que o livro da a paladino, patrulheiro e ladrao e o jogo nao tinha entrou.
for paladino in ("PALADIN", "CAVALIER", "INQUISITOR", "UNDEAD_HUNTER", "BLACKGUARD", "PL_HELM", "PL_ILMATER", "PL_MYSTRA"):
    dado(paladino, "Destruição Divina", [2, 2, 3, 5, 5, 5, 7, 9, 9, 11, 13, 15, 17, 17, 19], lambda n: [ef(321, res="*", dur=0), golpe([ef(12, 0, SAGRADO, 0, dado=(faixa(n, (1, 2), (9, 3), (17, 4)), 8))])], icone="CDIPLSE", vel=0)
for patrulheiro in ("RANGER", "FERALAN", "STALKER", "BEASTMASTER"):
    dado(patrulheiro, "Marca do Caçador", [1, 1, 5, 9, 13, 17], lambda n: [ef(321, res="*", dur=0), *[ef(o, 0, 0, HORA if n > 1 else TURNO, Golpe([ef(12, 0, PERFURA, 0, dado=(1, 6))], False)) for o in (248, 249)]], icone="SPWI420", vel=0)
for ladrao in ("THIEF", "ASSASIN", "BOUNTY_HUNTER", "SWASHBUCKLER", "SHADOWDANCER"):
    sempre(ladrao, "Esquiva instintiva", {5: [ef(o, 15) for o in (86, 87, 88, 89)]})

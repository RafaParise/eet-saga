#!/usr/bin/env python3
"""tatica_legado.py - o piloto do Legado de Bhaal para a provar_chefes_armas.py (P375/P115, univo-core, 30/12/2026)

O de antes (cinco de frente e um que cura) perdeu 12 de 12 no Legado com a arma mais forte: cada golpe tira uns 50 de quem tem 60 a 90, e curar nao alcanca. O que segura ali nao depende do tamanho do golpe.
Tirado do jogo do Rafael (TATICA-DO-RAFAEL.md): invocado entre a equipe e o inimigo, refeito quando cai; quem fica visivel com Imagem de Espelho; quem apanha se afasta.
Equipe, igual para toda arma: clerigo (protagonista, atras), tres que batem com a arma medida, dois magos na frente. Uma acao por rodada, dentro das vagas que a mxsplwiz.2da e a mxsplprs.2da dao ao nivel.
  mago    refaz Pele de Pedra e Imagem de Espelho assim que acabam, Protecao contra Armas Magicas com o inimigo perto, invocado quando ha menos de quatro, e por fim dano
  bate    espera quatro segundos os da frente; abaixo de metade da vida com o inimigo colado, corre e bebe; depois volta
  clerigo esqueletos antes e durante, cura quem esta abaixo de 60%
"""
GENTE = (2, 12, 6, 1, 1)
BATEM = 3
QUANTOS_BICHOS = 4  # o motor aceita uns cinco invocados
# circulo: ((magia, quando), ...), repartidas em roda ate acabarem as vagas. quando: espelho, pele, arma, bicho, dano, antes, ajuda
PLANO = {
    1: (("SPWI112", "dano"),),
    2: (("SPWI212", "espelho"),),
    3: (("SPWI309", "bicho"), ("SPWI309", "bicho"), ("SPWI312", "abre")),
    4: (("SPWI408", "pele"),),
    5: (("SPWI501", "bicho"),),
    6: (("SPWI611", "arma"), ("SPWI611", "arma"), ("SPWI613", "ajuda")),
    7: (("SPWI716", "bicho"),),
    8: (("SPWI808", "manto"),),
    9: (("SPWI907", "manto"),),
}
ORDEM = ("pele", "espelho", "manto", "arma", "abre", "bicho", "ajuda", "dano")
FALTA = {  # condicao para gastar
    "pele": ["CheckStat(Myself,0,STONESKINS)"],
    "espelho": ["!StateCheck(Myself,STATE_MIRRORIMAGE)"],
    "manto": ["Range(NearestEnemyOf(Myself),12)", '!GlobalTimerNotExpired("UVESCUDO","LOCALS")'],
    "arma": ["Range(NearestEnemyOf(Myself),12)", '!GlobalTimerNotExpired("UVESCUDO","LOCALS")'],
    "abre": ["See(NearestEnemyOf(Myself))"],
    "bicho": [f"NumCreatureLT([ALLY],{QUANTOS_BICHOS})"],
    "dano": ["See(NearestEnemyOf(Myself))"],
}
ESCUDO_S = 24  # Protecao contra Armas Magicas e os mantos: quatro rodadas
# na frente: os magos entre o inimigo (leste) e quem bate
LUGARES = lambda meio, atras: [atras, (meio[0] - 90, meio[1] - 60), (meio[0] - 90, meio[1]), (meio[0] - 90, meio[1] + 60), (meio[0] + 40, meio[1] - 40), (meio[0] + 40, meio[1] + 40)]  # noqa: E731


def magias_do_mago(vagas):
    """[(magia, quando, quantas)] pelas vagas {circulo: n}, na ORDEM; dos circulos altos primeiro"""
    soma = {}
    for c in sorted(PLANO, reverse=True):
        for i in range(int(vagas.get(str(c), 0))):
            k = PLANO[c][i % len(PLANO[c])]
            soma[k] = soma.get(k, 0) + 1
    return sorted(((m, q, n) for (m, q), n in soma.items()), key=lambda x: ORDEM.index(x[1]))


def _bloco(cond, acoes):
    return "IF\n" + "".join(f"  {c}\n" for c in cond) + "THEN\n  RESPONSE #100\n" + "".join(f"    {a}\n" for a in acoes) + "END\n"


VEZ = '!GlobalTimerNotExpired("UVREZA","LOCALS")'
GASTA = 'SetGlobalTimer("UVREZA","LOCALS",ONE_ROUND)'


def roteiro_mago(magias, primeiro=(), bebe="", quem_bate=(2, 3, 4)):
    """uma magia por rodada; o que protege vem antes do que fere. Fica na frente: sem magia a lancar, bate com o cajado"""
    v = []
    for m, quando, n in magias:
        conta = [f'GlobalLT("UV{m}","LOCALS",{n})', VEZ]
        gasta = [GASTA, f'IncrementGlobal("UV{m}","LOCALS",1)']
        if quando == "ajuda":
            v += [_bloco([*conta, "See(NearestEnemyOf(Myself))", f'Global("UVAJUDA{p}","LOCALS",0)', f"!StateCheck(Player{p},STATE_REALLY_DEAD)"], [*gasta, f'SetGlobal("UVAJUDA{p}","LOCALS",1)', f'ForceSpellRES("{m}",Player{p})']) for p in quem_bate]
        elif quando == "dano":
            v += [_bloco([*conta, f"See({q})"], [*gasta, f'ForceSpellRES("{m}",{q})']) for q in (*(f'"{x}"' for x in primeiro), "NearestEnemyOf(Myself)")]
        else:
            alvo = "NearestEnemyOf(Myself)" if quando == "abre" else "Myself"
            v.append(_bloco([*conta, *FALTA[quando]], [*gasta, *(['SetGlobalTimer("UVESCUDO","LOCALS",%d)' % ESCUDO_S] if quando in ("arma", "manto") else []), f'ForceSpellRES("{m}",{alvo})']))
    return bebe + "".join(v) + _bloco(["See(NearestEnemyOf(Myself))"], ["AttackReevaluate(NearestEnemyOf(Myself),30)"])


def recua(pocoes, cura=50, perto=8):
    """ferido e com o inimigo colado: corre dois segundos, e a pocao sai longe dele. Uma corrida por rodada e meia, senao so corria"""
    return "".join(_bloco([f"HPPercentLT(Myself,{cura})", f'HasItem("{p}",Myself)', f"Range(NearestEnemyOf(Myself),{perto})", '!GlobalTimerNotExpired("UVCORRE","LOCALS")'],
                          ['SetGlobalTimer("UVCORRE","LOCALS",9)', "RunAwayFrom(NearestEnemyOf(Myself),30)"]) for p in pocoes)


def espera():
    """os da frente chegam antes: marca a hora em que viu o inimigo e segura quatro segundos"""
    return (_bloco(["See(NearestEnemyOf(Myself))", 'Global("UVVIU","LOCALS",0)'], ['SetGlobal("UVVIU","LOCALS",1)', 'SetGlobalTimer("UVESPERA","LOCALS",4)'])
            + _bloco(['Global("UVVIU","LOCALS",1)', 'GlobalTimerNotExpired("UVESPERA","LOCALS")'], ["SmallWait(5)"]))


def esqueletos_na_luta(magia, quantos):
    """do clerigo, no comeco do roteiro dele"""
    return _bloco([f'GlobalLT("UV{magia}","LOCALS",{quantos})', VEZ, "See(NearestEnemyOf(Myself))", f"NumCreatureLT([ALLY],{QUANTOS_BICHOS})"],
                  [GASTA, f'IncrementGlobal("UV{magia}","LOCALS",1)', f'ForceSpellRES("{magia}",Myself)']) if quantos > 0 else ""

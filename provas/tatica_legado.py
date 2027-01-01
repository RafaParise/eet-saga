#!/usr/bin/env python3
"""tatica_legado.py - o piloto do Legado de Bhaal para a provar_chefes_armas.py (P375/P115, univo-core, 30/12/2026)

O de antes (cinco de frente e um que cura) perdeu 12 de 12 no Legado com a arma mais forte: cada golpe tira uns 50 de quem tem 60 a 90, e curar nao alcanca. O que segura ali nao depende do tamanho do golpe.
Tirado do jogo do Rafael (TATICA-DO-RAFAEL.md): invocado entre a equipe e o inimigo, refeito quando cai; quem fica visivel com Imagem de Espelho; quem apanha se afasta.
Equipe, igual para toda arma: clerigo (protagonista, atras), tres que batem com a arma medida, dois magos na frente. Uma acao por rodada, dentro das vagas que a mxsplwiz.2da e a mxsplprs.2da dao ao nivel.
  mago    refaz Pele de Pedra e Imagem de Espelho assim que acabam, Protecao contra Armas Magicas com o inimigo perto, invocado quando ha menos de quatro, e por fim dano
  bate    espera quatro segundos os da frente; abaixo de metade da vida com o inimigo colado, corre e bebe; depois volta
  clerigo esqueletos antes e durante, cura quem esta abaixo de 60%
A 1a rodada (30/12, 23h: nenhuma vitoria em cinco) mostrou, e aqui se consertou: Manto Melhorado gasto com o Matador, cuja arma conta como +5 (a Protecao contra Armas Magicas vem antes); rodada perdida invocando com o limite cheio (descanso de duas rodadas entre invocacoes);
equipe e chefe sem se ver ate o fim do tempo (reencontro).
A 2a (30/12, 23h40: so os gemeos venceram) mostrou: cinco esqueletos e os dois magos, com um cajado que nem o fere, enchiam a roda em volta do Belhifet, e os tres que batem ficaram em fila 16 s sem um golpe (agora tres invocados, e o mago nao bate);
e a protecao contra o medo, dissipada aos 6 s, nao voltava (coragem). Magos a frente ou atras (--magos-atras, o jeito do Rafael: so o invocado apanha) e opcao, para medir.
"""
GENTE = (2, 12, 6, 1, 1)
BATEM = 3
QUANTOS_BICHOS = 4  # 31/12: 3 e 4 deram o mesmo, tres lutas cada (gemeos 2 em 3, Balthazar 0 em 3); fica o das filas ja medidas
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
    9: (("SPWI907", "imune"),),
}
COM_TEIA = {**PLANO, 2: (("SPWI215", "trava"), ("SPWI212", "espelho"), ("SPWI212", "espelho"))}  # --teia: raio de 256 pontos, medido em 31/12
COM_BRECHA = {5: (("SPWI513", "brecha"), ("SPWI501", "bicho"))}  # contra o chefe mago (31/12): o Irenicus lutou o tempo todo sob Protecao contra Armas Magicas, com Escudo de Feitico, e o piloto nao levava Brecha nenhuma
COM_LIMPA = {3: (("SPWI326", "limpa"), ("SPWI309", "bicho"))}  # --limpa: Remover Magia, que e de area e nao precisa enxergar o alvo (FONTES-SEMAJ.md, 4 e 8); 39% por vez do mago 11 contra o 12, e leva todas as protecoes juntas
COM_EPICA = {9: (("SPWI923", "astro"), ("SPWI907", "imune"), ("SPWI907", "imune"))}  # mago de nivel 18 em diante: o Planetario, um de cada vez (o jogo so aceita um)
GUARDA_S = 0  # DESLIGADA: com 8, em 3 lutas (p115-guarda), a Brecha saiu em 1, o Semaj seguiu em 0 e as lutas duraram 44 a 58 s, contra 84 sem ela. 31/12: a Visao leva de 4 a 8 s para sair, e o mago gastava a vez num Projetil Magico 2 s antes; depois vinha o Caos do Semaj. Enquanto ela sai, quem tem Brecha guarda a vez
GUARDA = '!GlobalTimerNotExpired("UVGUARDA","GLOBAL")'
FORA_DA_TEIA = 10  # quem bate so ataca a esta distancia ou menos
ORDEM = ("trava", "limpa", "pele", "espelho", "imune", "arma", "manto", "brecha", "astro", "abre", "bicho", "ajuda", "dano")
FALTA = {  # condicao para gastar
    "trava": ["See(NearestEnemyOf(Myself))", "!Range(NearestEnemyOf(Myself),18)", '!GlobalTimerNotExpired("UVTEIA","GLOBAL")'],  # longe, senao prende a equipe; um mago de cada vez. NAO mandar para um ponto fixo longe dos magos: em 31/12 (Sarevok, 3 lutas) ela deixou de segurar o Tazok, e os dois magos morreram entre 10 e 32 s, contra 22 a 90
    "pele": ["CheckStat(Myself,0,STONESKINS)"],
    "espelho": ["!StateCheck(Myself,STATE_MIRRORIMAGE)"],
    "imune": ["Range(NearestEnemyOf(Myself),12)", '!GlobalTimerNotExpired("UVESCUDO","LOCALS")'],
    "manto": ["Range(NearestEnemyOf(Myself),12)", '!GlobalTimerNotExpired("UVESCUDO","LOCALS")'],
    "arma": ["Range(NearestEnemyOf(Myself),12)", '!GlobalTimerNotExpired("UVESCUDO","LOCALS")'],
    "abre": ["See(NearestEnemyOf(Myself))"],
    "bicho": [f"NumCreatureLT([ALLY],{QUANTOS_BICHOS})", '!GlobalTimerNotExpired("UVBICHO","LOCALS")'],
    "astro": ["See(NearestEnemyOf(Myself))", '!GlobalTimerNotExpired("UVASTRO","GLOBAL")'],
    "dano": ["See(NearestEnemyOf(Myself))"],
}
ESCUDO_S = 24  # Protecao contra Armas Magicas e os mantos: quatro rodadas
BICHO_S = 12  # o motor nao diz que o limite de invocados encheu: "Voce nao pode invocar mais criaturas" gastava uma rodada atras da outra
NO_PONTO = ("SPWI309", "SPWI501")  # as que miram um lugar; a Espada de Mordenkainen so nasce ao lado de quem lanca
PAPEIS = ("Clerigo", "Guerreiro", "Patrulheiro", "Paladino", "Mago 1", "Mago 2")
SEM_VER = 20  # segundos
# na frente: os magos entre o inimigo (leste) e quem bate
LUGARES = lambda meio, atras: [atras, (meio[0] - 90, meio[1] - 60), (meio[0] - 90, meio[1]), (meio[0] - 90, meio[1] + 60), (meio[0] + 40, meio[1] - 40), (meio[0] + 40, meio[1] + 40)]  # noqa: E731
ATRAS_TODOS = lambda meio, atras: [*LUGARES(meio, atras)[:4], (atras[0] - 60, atras[1]), (atras[0] + 60, atras[1])]  # noqa: E731


def com_invocados(n):
    """muda o teto de invocados da rodada (--invocados), para medir quantos cabem em volta do chefe"""
    global QUANTOS_BICHOS
    QUANTOS_BICHOS = n
    FALTA["bicho"][0] = f"NumCreatureLT([ALLY],{n})"


def magias_do_mago(vagas, plano=PLANO):
    """[(magia, quando, quantas)] pelas vagas {circulo: n}, na ORDEM; dos circulos altos primeiro"""
    soma = {}
    for c in sorted(plano, reverse=True):
        for i in range(int(vagas.get(str(c), 0))):
            k = plano[c][i % len(plano[c])]
            soma[k] = soma.get(k, 0) + 1
    return sorted(((m, q, n) for (m, q), n in soma.items()), key=lambda x: ORDEM.index(x[1]))


def _bloco(cond, acoes):
    return "IF\n" + "".join(f"  {c}\n" for c in cond) + "THEN\n  RESPONSE #100\n" + "".join(f"    {a}\n" for a in acoes) + "END\n"


VEZ = '!GlobalTimerNotExpired("UVREZA","LOCALS")'
GASTA = 'SetGlobalTimer("UVREZA","LOCALS",ONE_ROUND)'


def roteiro_mago(magias, primeiro=(), bebe="", quem_bate=(2, 3, 4), atras=None, limpa=()):
    """uma magia por rodada; o que protege vem antes do que fere. Nao bate: o cajado nao fere chefe nenhum e toma o lugar de quem fere. Com atras = (x, y), o invocado nasce naquele ponto antes da luta e junto do inimigo durante ela"""
    v = []
    tem_brecha = any(q == "brecha" for _, q, _ in magias)
    for m, quando, n in magias:
        conta = [f'GlobalLT("UV{m}","LOCALS",{n})', VEZ, *([GUARDA] if tem_brecha and quando in ("abre", "bicho", "ajuda", "dano") else [])]
        gasta = [GASTA, f'IncrementGlobal("UV{m}","LOCALS",1)']
        if quando == "ajuda":
            v += [_bloco([*conta, "See(NearestEnemyOf(Myself))", f'Global("UVAJUDA{p}","LOCALS",0)', f"!StateCheck(Player{p},STATE_REALLY_DEAD)"], [*gasta, f'SetGlobal("UVAJUDA{p}","LOCALS",1)', f'ForceSpellRES("{m}",Player{p})']) for p in quem_bate]
        elif quando == "limpa":  # sem See: ele esta invisivel. Um mago de cada vez, e so com alguma protecao de pe
            v += [_bloco([*conta, "See(NearestEnemyOf(Myself))", f'Exists("{x}")', f'!StateCheck("{x}",STATE_REALLY_DEAD)', "OR(3)", f'  StateCheck("{x}",STATE_IMPROVEDINVISIBILITY)',
                          f'  CheckSpellState("{x}",PROTECTION_FROM_MAGICAL_WEAPONS)', f'  CheckStatGT("{x}",0,STONESKINS)', '!GlobalTimerNotExpired("UVLIMPA","GLOBAL")'],
                         [*gasta, 'SetGlobalTimer("UVLIMPA","GLOBAL",3)', 'IncrementGlobal("UVLIMPOU","GLOBAL",1)', f'ForceSpellRES("{m}","{x}")']) for x in limpa]
        elif quando == "brecha":  # um mago de cada vez, e so com a protecao de pe; a primeira pode cair no Escudo de Feitico
            v += [_bloco([*conta, f'See("{x}")', "OR(2)", f'  CheckSpellState("{x}",PROTECTION_FROM_MAGICAL_WEAPONS)', f'  CheckStatGT("{x}",0,STONESKINS)', '!GlobalTimerNotExpired("UVBRECHA","GLOBAL")'],
                         [*gasta, 'SetGlobalTimer("UVBRECHA","GLOBAL",3)', f'ForceSpellRES("{m}","{x}")']) for x in primeiro]
        elif quando == "dano":
            v += [_bloco([*conta, f"See({q})"], [*gasta, f'ForceSpellRES("{m}",{q})']) for q in (*(f'"{x}"' for x in primeiro), "NearestEnemyOf(Myself)")]
        elif quando == "bicho":
            gasta = [*gasta, f'SetGlobalTimer("UVBICHO","LOCALS",{BICHO_S})']
            if atras and m in NO_PONTO:
                v.append(_bloco([*conta, *FALTA[quando], "See(NearestEnemyOf(Myself))"], [*gasta, f'ForceSpellRES("{m}",NearestEnemyOf(Myself))']))
                v.append(_bloco([*conta, *FALTA[quando], "!See(NearestEnemyOf(Myself))"], [*gasta, f'ForceSpellPointRES("{m}",[{atras[0]}.{atras[1]}])']))
            else:
                v.append(_bloco([*conta, *FALTA[quando]], [*gasta, f'ForceSpellRES("{m}",Myself)']))
        else:
            alvo = "NearestEnemyOf(Myself)" if quando in ("abre", "trava") else "Myself"
            v.append(_bloco([*conta, *FALTA[quando]], [*gasta, *(['SetGlobalTimer("UVESCUDO","LOCALS",%d)' % ESCUDO_S] if quando in ("arma", "manto", "imune") else ['SetGlobalTimer("UVTEIA","GLOBAL",12)'] if quando == "trava" else ['SetGlobalTimer("UVASTRO","GLOBAL",140)'] if quando == "astro" else []), f'ForceSpellRES("{m}",{alvo})']))
    return bebe + "".join(v)


def recua(pocoes, cura=50, perto=8):
    """ferido e com o inimigo colado: corre dois segundos, e a pocao sai longe dele. Uma corrida por rodada e meia, senao so corria"""
    return "".join(_bloco([f"HPPercentLT(Myself,{cura})", f'HasItem("{p}",Myself)', f"Range(NearestEnemyOf(Myself),{perto})", '!GlobalTimerNotExpired("UVCORRE","LOCALS")'],
                          ['SetGlobalTimer("UVCORRE","LOCALS",9)', "RunAwayFrom(NearestEnemyOf(Myself),30)"]) for p in pocoes)


def afasta(perto=9, passos=20, cada=5):
    """de quem atira (o jeito do Rafael, TATICA-DO-RAFAEL.md): com o inimigo colado, anda um pouco e volta a atirar; a bota de velocidade ganha do passo dele. No maximo uma corrida a cada CADA segundos, senao so corria"""
    return _bloco([f"Range(NearestEnemyOf(Myself),{perto})", '!GlobalTimerNotExpired("UVCORRE","LOCALS")'], [f'SetGlobalTimer("UVCORRE","LOCALS",{cada})', f"RunAwayFrom(NearestEnemyOf(Myself),{passos})"])


def epico(vigor, furacao, maior, alvos=(), classe=""):
    """de quem bate: Vigor (40% a menos de todo golpe, 90 s) com o inimigo a vista, e o Furacao so colado no alvo, porque dura uma rodada. alvos = os nomes internos, na ordem; classe = so quem e dela (cada um tem as do seu nivel)"""
    perto = ["OR(%d)" % (len(alvos) or 1), *(f'  Range("{q}",5)' for q in alvos)] if alvos else ["Range(NearestEnemyOf(Myself),5)"]
    dela = [f"Class(Myself,{classe})"] if classe else []
    return "".join(_bloco([*dela, f'GlobalLT("UV{m}","LOCALS",{n})', f'!GlobalTimerNotExpired("UVT{t}","LOCALS")', *cond], [f'SetGlobalTimer("UVT{t}","LOCALS",{s})', f'IncrementGlobal("UV{m}","LOCALS",1)', f'ForceSpellRES("{m}",Myself)'])
                   for m, n, t, s, cond in (("SPCL907", vigor, "VIGOR", 90, ["See(NearestEnemyOf(Myself))"]), ("SPCL901", maior, "FURACAO", 7, perto), ("SPCL900", furacao, "FURACAO", 7, perto)) if n)


def espera():
    """os da frente chegam antes: marca a hora em que viu o inimigo e segura quatro segundos"""
    return (_bloco(["See(NearestEnemyOf(Myself))", 'Global("UVVIU","LOCALS",0)'], ['SetGlobal("UVVIU","LOCALS",1)', 'SetGlobalTimer("UVESPERA","LOCALS",4)'])
            + _bloco(['Global("UVVIU","LOCALS",1)', 'GlobalTimerNotExpired("UVESPERA","LOCALS")'], ["SmallWait(5)"]))


# --espalha (01/01/2027): o Abi-Dalzim pega 256 pontos em volta do alvo e matou 4 dos 6 de uma vez, em 4 das 6 lutas do Legado. Cada grupo fica a mais disso do centro, onde ficam os invocados
ESPALHADOS = lambda meio: [(meio[0] + x, meio[1] + y) for x, y in ((-260, 200), (-240, -30), (-240, 30), (-280, 0), (50, -326), (-10, 314))]  # noqa: E731  na ordem dos PAPEIS
LONGE = 'GlobalTimerNotExpired("UVLONGE","GLOBAL")'


def fora_do_raio():
    """de quem bate: enquanto corre o tempo do feitico, espera longe; quem cola nele apanha"""
    return _bloco([LONGE, "!Range(NearestEnemyOf(Myself),6)"], ["SmallWait(5)"])


def segura(meio):
    """de quem bate, com a Teia no chao: ninguem perto, fica no lugar em vez de entrar nela"""
    return _bloco(["See(NearestEnemyOf(Myself))", f"!Range(NearestEnemyOf(Myself),{FORA_DA_TEIA})"], [f"MoveToPoint([{meio[0] - 90}.{meio[1]}])"])


def esqueletos_na_luta(magia, quantos):
    """do clerigo, no comeco do roteiro dele"""
    return _bloco([f'GlobalLT("UV{magia}","LOCALS",{quantos})', VEZ, "See(NearestEnemyOf(Myself))", f"NumCreatureLT([ALLY],{QUANTOS_BICHOS})"],
                  [GASTA, f'IncrementGlobal("UV{magia}","LOCALS",1)', f'ForceSpellRES("{magia}",Myself)']) if quantos > 0 else ""


def coragem(quantas, gente=6, magia="SPPR108"):
    """do clerigo, antes da cura: Remover o Medo de novo em quem entrou em panico, porque a primeira se dissipa"""
    return "".join(_bloco([f'GlobalLT("UVCORAGEM","LOCALS",{quantas})', VEZ, f"StateCheck(Player{p},STATE_PANIC)", f"!StateCheck(Player{p},STATE_REALLY_DEAD)"],
                          [GASTA, 'IncrementGlobal("UVCORAGEM","LOCALS",1)', f'ForceSpellRES("{magia}",Player{p})']) for p in range(1, gente + 1)) if quantas > 0 else ""


def some(vezes, magia="SPPR109"):
    """do clerigo, o protagonista: Santuario, refeito quando cai, e distancia quando o inimigo cola. A cura e de toque e o levava ate o chefe: em 31/12, das 19 derrotas do Legado, 10 foram ele morto com gente da equipe de pe (as 5 do Balthazar, todas)"""
    return (_bloco([f'GlobalLT("UVSANTO","LOCALS",{vezes})', VEZ, "CheckStat(Myself,0,SANCTUARY)", "See(NearestEnemyOf(Myself))"], [GASTA, 'IncrementGlobal("UVSANTO","LOCALS",1)', f'ForceSpellRES("{magia}",Myself)'])
            + _bloco(["CheckStat(Myself,0,SANCTUARY)", "HPPercentLT(Myself,70)", "Range(NearestEnemyOf(Myself),8)", '!GlobalTimerNotExpired("UVCORRE","LOCALS")'],
                     ['SetGlobalTimer("UVCORRE","LOCALS",9)', "RunAwayFrom(NearestEnemyOf(Myself),30)"])) if vezes > 0 else ""


def fe(vezes, magia="SPPR111", dura=138):
    """do clerigo, em si: tira 25% de todo dano; de novo quando acaba, se ainda houver"""
    return _bloco([f'GlobalLT("UVFE","LOCALS",{vezes})', VEZ, '!GlobalTimerNotExpired("UVFEDURA","LOCALS")'],
                  [GASTA, 'IncrementGlobal("UVFE","LOCALS",1)', f'SetGlobalTimer("UVFEDURA","LOCALS",{dura})', f'ForceSpellRES("{magia}",Myself)']) if vezes > 0 else ""


def longe(quem, passos=22):
    """do protagonista, antes de tudo: sai do raio em que o chefe troca de alvo por ele. O roteiro do Balthazar (balthft.bcs, lido em 31/12) manda atacar o Player1 a 20 passos ou menos, e a ficha dele ve o invisivel (efeito 193): o Santuario nao o segura"""
    return "".join(_bloco([f'Range("{q}",{passos})', f'!StateCheck("{q}",STATE_REALLY_DEAD)', '!GlobalTimerNotExpired("UVCORRE","LOCALS")'], ['SetGlobalTimer("UVCORRE","LOCALS",3)', f'RunAwayFrom("{q}",30)']) for q in quem)


def revela(alvos, vezes, magia="SPPR505", depois=0):
    """do clerigo, antes de tudo: Visao da Verdade quando um dos alvos some. Alvo invisivel tira 4 de toda jogada: contra a CA -12 do Belhifet o paladino precisava de 21 no d20 (31/12: 31 jogadas em 31 com o -4, zero de dano).
    depois = segundos a esperar desde o primeiro inimigo visto: o mago que nasce invisivel gastava a vaga na largada, e a dissipacao dele levava a magia (Semaj, 31/12, aos 8 s)"""
    if vezes <= 0:
        return ""
    marca = _bloco(["See(NearestEnemyOf(Myself))", 'Global("UVREVIU","LOCALS",0)'], ['SetGlobal("UVREVIU","LOCALS",1)', f'SetGlobalTimer("UVREVELAR","LOCALS",{depois})', "Continue()"]) if depois else ""
    espera = ['Global("UVREVIU","LOCALS",1)', '!GlobalTimerNotExpired("UVREVELAR","LOCALS")'] if depois else []
    return marca + "".join(_bloco([f'GlobalLT("UVREVELA","LOCALS",{vezes})', VEZ, *espera, f'Exists("{q}")', "OR(2)", f'  StateCheck("{q}",STATE_INVISIBLE)', f'  StateCheck("{q}",STATE_IMPROVEDINVISIBILITY)'],
                                  [GASTA, 'IncrementGlobal("UVREVELA","LOCALS",1)', 'SetGlobal("UVREVELOU","GLOBAL",1)', f'SetGlobalTimer("UVGUARDA","GLOBAL",{GUARDA_S})', f'ForceSpellRES("{magia}",Myself)']) for q in alvos)


def reencontro(meio, puxa=(), para=(0, 0)):
    """ninguem a vista por SEM_VER segundos depois de ja ter visto: volta ao meio de uma vez, porque andando a muralha segura (Balthazar, 30/12: 550 s sem contato). puxa = nomes internos que o clerigo traz junto"""
    return (_bloco(["See(NearestEnemyOf(Myself))", '!GlobalTimerNotExpired("UVVISTO","LOCALS")'], [f'SetGlobalTimer("UVVISTO","LOCALS",{SEM_VER})', "Continue()"])
            + _bloco(["!See(NearestEnemyOf(Myself))", 'GlobalTimerExpired("UVVISTO","LOCALS")'],
                     [f'SetGlobalTimer("UVVISTO","LOCALS",{SEM_VER})', *(f'ActionOverride("{q}",JumpToPoint([{para[0]}.{para[1]}]))' for q in puxa), f"JumpToPoint([{meio[0]}.{meio[1]}])"]))


def persegue(quem):
    """de quem bate: chefe que se teletransporta sai da vista, e a volta ao meio deixava os tres parados. Belhifet do Vale, 31/12: ele some a cada 20 s, e dos 22 aos 60 s (numa luta, aos 100) ninguem deu um golpe, com os tres vivos. So depois de ter visto inimigo uma vez"""
    if not quem:
        return ""
    return (_bloco(["See(NearestEnemyOf(Myself))", 'Global("UVACHOU","LOCALS",0)'], ['SetGlobal("UVACHOU","LOCALS",1)', "Continue()"])
            + "".join(_bloco(["ActionListEmpty()", "!See(NearestEnemyOf(Myself))", 'Global("UVACHOU","LOCALS",1)', f'!Dead("{q}")'], [f'MoveToObject("{q}")']) for q in quem))


def varas(alvos, bicho="WAND10", prende="WAND04", vezes=2):
    """do mago: a de Invocacao quando falta gente na frente, e a de Paralisacao em cada um de alvos que ainda se mexe, ate tantas vezes"""
    return (_bloco([VEZ, f'HasItem("{bicho}",Myself)', "See(NearestEnemyOf(Myself))", *FALTA["bicho"]], [GASTA, f'SetGlobalTimer("UVBICHO","LOCALS",{BICHO_S})', f'UseItem("{bicho}",NearestEnemyOf(Myself))'])
            + "".join(_bloco([VEZ, f'HasItem("{prende}",Myself)', f'See("{q}")', f'!StateCheck("{q}",STATE_HELPLESS)', f'GlobalLT("UVVARA{i}","LOCALS",{vezes})'],
                             [GASTA, f'IncrementGlobal("UVVARA{i}","LOCALS",1)', f'UseItem("{prende}","{q}")']) for i, q in enumerate(alvos)))


def batiza(gam, nomes=PAPEIS):
    """o papel de cada um no lugar do nome: com os seis iguais o diario nao dizia quem fez o que"""
    b = bytearray(gam)
    o, n = int.from_bytes(b[0x20:0x24], "little"), int.from_bytes(b[0x24:0x28], "little")
    for i, x in zip(range(n), nomes):
        b[o + 352 * i + 0xC0:o + 352 * i + 0xE0] = x.encode().ljust(32, b"\0")
    return bytes(b)

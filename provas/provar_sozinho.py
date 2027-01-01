#!/usr/bin/env python3
"""provar_sozinho.py - P324, numa COPIA: monge, ladrao, mestre das feras e adivinhador vencem SOZINHOS, na dificuldade maxima, uma luta do comeco, do meio e do fim de cada jogo?

Duas etapas:
  fichas  cada classe sobe pela tela do jogo (provar_progressao.py) ate a experiencia de cada luta: niveis, vida, poderes e magias sao os do motor, nunca escritos aqui
  lutas   a pessoa veste so o que se alcanca ate aquele jogo (armas_de_mao.alcance), memoriza magias da lista MAGIAS que a classe pode aprender, bebe, se prepara, luta.
          O guerreiro puro e o CONTROLE: a luta que ele tambem perde nao diz nada contra a classe
Experiencia: quem viaja sozinho recebe a da equipe inteira, ate o teto de cada jogo.
  Desde 31/12 os numeros partem do save do Rafael (214 mil ao sair das Black Pits) e da metade do que cada jogo tem (experiencia_por_jogo.py), na ordem BG1, Vale, Dragonspear, BG2, Vale 2, Trono. E o MINIMO: e a parte de cada um numa equipe de seis; sozinho ganha mais. Placares de antes = gente abaixo do real.
Dificuldade: Legado de Bhaal, a unica em que o Rafael joga (30/12, 21h: "Legado de Bhaal e Heart of Winter, eu so jogo nessa dificuldade"); --insano volta a de antes. A luta so conta se o jogo disser em qual estava.
Piloto: gasta o que a ficha TEM (HaveSpellRES), primeiro o que protege, antes da luta; ataca com a arma; o BDDEFAI do proprio jogo cobre o resto. Um jogador de verdade faz melhor: vencer prova que da; perder pede olhar a luta.
NAO VE: armadilha, fuga, descanso no meio, luta em que o lugar ajuda.
Uso: python3 provar_sozinho.py COPIA DESTINO [--classes MONK,THIEF] [--lutas bg1-comeco] [--vezes 1] [--juntos 2] [--consumiveis] [--insano] [--so-fichas | --so-comparar | --listar]      fichas ~6 min uma vez; luta ate ~6 min, duas por vez
Saida 0 = cada classe venceu toda luta que o controle venceu; 1 = perdeu alguma que ele venceu; 2 = falta prova
"""
import argparse
import json
import re
import shutil
import struct
import sys
from pathlib import Path

import arma_que_fere as fere
import armas_de_mao as mao
import provar_chefes_armas as pca
import tatica_legado as tl
from armas_de_longe import SemLuth

CONTROLE = "FIGHTER"
CLASSES = ("MONK", "THIEF", "BEASTMASTER", "DIVINER", CONTROLE)
DA_CLASSE = {"MONK": "monge", "THIEF": "ladrao", "BEASTMASTER": "patrulheiro", "DIVINER": "mago", "FIGHTER": "guerreiro", "RANGER": "patrulheiro", "PALADIN": "paladino", "CLERIC": "clerigo", "MAGE": "mago"}
# forca, forca extra, inteligencia, sabedoria, destreza, constituicao, carisma
ATRIBUTOS = {"MONK": (18, 0, 10, 18, 18, 16, 10), "THIEF": (18, 0, 16, 10, 18, 16, 10), "BEASTMASTER": (18, 75, 10, 16, 18, 18, 17), "DIVINER": (10, 0, 18, 16, 18, 16, 10), "FIGHTER": (18, 75, 10, 10, 18, 18, 10)}
SARE = pca.CHEFES["sarevok"]
# quem luta = o chefe e quem a area de verdade poe ao lado dele (ate 600 passos, ate quatro; lido nas .are em 30/12). O Mulahey grita por ajuda, e a area nao tem ninguem perto; a Ashatiel e duelo no proprio jogo
# luta: (jogo do arsenal, experiencia de quem vem sozinho, quem luta, {globais}, quem tem de morrer)
LUTAS = {
    "bg1-comeco": ("BG1", 214000, ("mulahe",), {}, "Mulahey"),
    "bg1-meio": ("BG1", 300000, ("davaeo", "dw#davho", "dw#davho"), {}, "Davaeorn"),
    "bg1-fim": ("BG1", 387000, SARE[3], SARE[4], "Sarevok"),
    "sod-comeco": ("Dragonspear", 1500000, ("bdkorlas",), {}, "BDKORLAS"),
    "sod-meio": ("Dragonspear", 1650000, ("bdashati",), {}, "BDASHATI"),
    "sod-fim": ("Dragonspear", 1800000, ("bdbelhif",), {}, "BDBELHIF"),
    "bg2-comeco": ("BG2", 1800000, ("duecla01",), {}, "DuegarClanChief"),
    "bg2-meio": ("BG2", 2400000, ("c6bodhi",), {}, "c6bodhi"),
    "bg2-fim": ("BG2", 2950000, ("hellslay",), {}, None),
    "tob-comeco": ("Trono de Bhaal", 4450000, ("illasera",), {}, "illasera"),
    "tob-meio": ("Trono de Bhaal", 5000000, ("yaga01",), {"YagaShuraHeart": 3}, "yaga01"),
    "tob-fim": ("Trono de Bhaal", 8000000, ("balth",), {}, "balth"),
    "iwd1-comeco": ("Icewind Dale 1", 387000, ("tanarri",), {}, "Yxunomei"),
    "iwd1-meio": ("Icewind Dale 1", 950000, ("malavon", "umberhlk", "umberhlk", "umberhlk"), {}, None),
    "iwd1-fim": ("Icewind Dale 1", 1500000, ("belhif",), {}, None),
    "iwd2-comeco": ("Icewind Dale 2", 2950000, ("20orcchf", "20orcach", "20orcach", "20orcwar", "20orcshm"), {}, None),
    "iwd2-meio": ("Icewind Dale 2", 3700000, ("41sheri", "41priesf", "41priesf", "41barwar", "41barwar"), {}, None),
    "iwd2-fim": ("Icewind Dale 2", 4450000, ("63isarn2", "63madan2"), {"SH_Teleported_To_6303": 2}, None),
}
VENCE = {"bg2-fim": "DEFEATEDJON", "iwd1-fim": "IWDEET_IWD1_COMPLETE", "iwd2-fim": "UVFIM", "bg2-meio": "UVFIM"}  # quem cai de outro jeito que nao a morte
QUASE = {"iwd2-fim": (pca.FIM["gemeos"], 25), "bg2-meio": (("c6bodhi",), 10)}  # quem, e abaixo de quantos % acaba. A Bodhi no Insano se cura INTEIRA abaixo de 10 de vida ate a conversa da fuga acontecer, e aqui nao ha conversa
# item de vida minima que o proprio jogo tira antes da luta: a conversa do duelo (BDASHATI.dlg, estado 1) e o roteiro YAGA01 (coracao achado e cena da AR5203). Com ele, cinco lutas acabaram em TEMPO com ela no piso de vida (30/12)
TIRA = {"bdashati": ("MINHP1",), "yaga01": ("SUREHP1", "INVULNER")}
# a Sherincal so abre a luta (tira a propria invulnerabilidade, IDRINVUL) depois de conversar, e volta sempre a um ponto da area dela, que neste mapa nao existe (41SHERIN.bcs). 31/12: 540 s invisivel, e o guerreiro inteiro em TEMPO
# o Malavon se desliga quando fica sem o que fazer (IWHIDEML.bcs) e so volta com os golens e o simulacro mortos; a historia o devolve com a marca FirstIwIHidden, que o impede de sumir de novo. 01/01: o adivinho matou os tres monstros e ficou em TEMPO ao lado dele, invisivel e com 260 de 260
JA_FALOU = {"iwd1-meio": ('ActionOverride("UVALVO13",SetGlobal("FirstIwIHidden","LOCALS",1))',),
            "iwd2-meio": ('ActionOverride("UVALVO16",SetNumTimesTalkedTo(1))', 'ActionOverride("UVALVO16",SetGlobal("INITIALIZED_41SHERIN","LOCALS",1))')}
GOLPE_DE = {"sod-meio": 1}  # como bate quem decide a luta (1 esmaga). A Ashatiel usa maca, e quem vai ao duelo sabe disso
XPS = tuple(sorted({v[1] for v in LUTAS.values()}))
GUARDA = 4  # o jogo so fica com as quatro ultimas gravacoes rapidas (30/12: dez degraus numa partida so deixaram quatro saves)
DIFICULDADE, LEGADO, TETO_LEGADO, DIZ_DIFICULDADE, marca_legado = pca.DIFICULDADE, pca.LEGADO, pca.TETO_LEGADO, pca.DIZ_DIFICULDADE, pca.marca_legado
# por circulo, na ordem de uso: primeiro as que protegem. Fora: Cadeia de Contingencia (abre janela) e Projetar Imagem (tira o comando da pessoa). O jogo diz quais a classe aprende; a que nao existe ou e de escola proibida sai da lista
MAGIAS = {1: ("SPWI114", "SPWI112"), 2: ("SPWI212", "SPWI201", "SPWI217"), 3: ("SPWI305", "SPWI304", "SPWI313"), 4: ("SPWI408", "SPWI405", "SPWI412"), 5: ("SPWI522", "SPWI503", "SPWI513"),
          6: ("SPWI611", "SPWI615", "SPWI608"), 7: ("SPWI714", "SPWI712"), 8: ("SPWI812", "SPWI803"), 9: ("SPWI909", "SPWI912")}
# do mestre das feras: os animais que ele chama e o que o protege; so entra a que a ficha dele ja conhece
DE_SACERDOTE = {1: ("SPPR111", "SPRA304"), 2: ("SPPR202", "SPRA305"), 3: ("SPRA306",), 4: ("SPPR402", "SPPR406"), 5: ("SPPR506", "SPPR501")}
ARMADILHAS = ("SPCL412", "SPCL910", "SPCL911", "SPCL912")  # so se armam sem inimigo a vista: todas antes da luta
PONTOS = (0x45, 0x68, 0x65), (0x69, 0x64, 0x67, 0x6A)  # esconder, mover em silencio, armar armadilhas; depois achar, ver ilusao, abrir, bolso
# --consumiveis: o que as lojas do BG1 ja vendem a qualquer classe. Imune ao fogo (pergaminho 50% + pocao 50%), a bomba (6d6 em 16 passos) queima o grupo colado sem ferir quem a joga
FARTURA = ("POTN24", "SCRL06", "POTN02")  # defesa, protecao contra fogo, resistencia ao fogo
FARTURA_GUERREIRO = ("POTN11", *FARTURA[1:])  # a invulnerabilidade, que so guerreiro bebe
BOMBA = ("POTN26", {"comeco": 3, "meio": 8, "fim": 15})
ATRAS_DELE = 50  # pontos do mapa entre o ladrao e o alvo, ao norte ou ao sul dele: a distancia em que medir_regras_golpe.py apunhalou (55), menos folga
SOME = ("POTN10", 5)  # pocao de invisibilidade, a venda desde o comeco do BG1
CURAM = ("SPCL815", "UVMO02", "UVFI01")
DURA_POUCO = ("SPCL811", "SPCL820", "SPCL900", "SPCL901", "SPCL907", "SPCL908", "SPWI909", "UVMO05", "UVFI04", "UVFI06", "UVFI07")  # uma rodada ou duas: com o inimigo a vista
# contra o inimigo. A marca de hostil do jogo nao serve para isto: o Projetil Magico nao a tem, e a Invocacao de Animal tem (30/12)
CONTRA = ("SPWI112", "SPWI217", "SPWI304", "SPWI313", "SPWI412", "SPWI503", "SPWI513", "SPWI615", "SPWI608", "SPWI714", "SPWI712", "SPWI812", "SPWI912")
EXPLODE = ("SPWI304", "SPWI313", "SPWI712")  # pega quem lanca (.pro sem a marca "so inimigos", raio de 16 passos): so com o inimigo longe. Em 30/12 o adivinhador morreu no Davaeorn de 50 de dano das proprias duas
LONGE = "!Range(NearestEnemyOf(Myself),18)"
FOGO, IMUNE = ("SPWI304", "SPWI712"), "CheckStatGT(Myself,99,RESISTFIRE)"  # sozinho e imune (pergaminho + pocao), queima a roda colada nele. 01/01: morreu cercado no Vale 2 com seis destas prontas
FERE = ("SPWI112", "SPWI217", "SPWI304", "SPWI313", "SPWI503", "SPWI712", "SPWI812")  # as que se repetem nas vagas que sobram. 01/01: meio a meio com as de defesa, 6 de 18 vagas batiam, e o Mulahey ficou com 21 de vida
MALDICAO = "SPWI412"  # Maldicao Maior: piora o salvamento do chefe. Com --baixa-rm vem logo depois da resistencia, para o dano entrar inteiro
BAIXA, SOBRA = "SPWI514", 15  # --baixa-rm: tira a Resistencia a Magia do chefe antes do ataque, ate sobrar pouco. 01/01: o Malavon tem 86 e mais 10 de um item, e o adivinho, que nunca levava esta, teve 8 ou 9 feiticos barrados em 10 ou 11 (0 de 3)
ACABOU = {"SPWI408": "CheckStat(Myself,0,STONESKINS)", "SPWI212": "!StateCheck(Myself,STATE_MIRRORIMAGE)"}  # o jogo diz quando acabou: refaz na hora, sem esperar os dois minutos
# poder do livro que abre uma lista (2190): o roteiro nao clica, entao gasta o poder e lanca a escolha, como o motor faz depois do clique. (escolha, uso, a vontade)
DE_MENU = {"UVMO04": ("UVMO04A", "uma", True), "UVMO06": ("UVMO06B", "luta", False),  # rajada ligada; o Golpe Estonteante
           "UVTH02": ("UVTH02A", "uma", False), "UVTH04": ("UVTH04A", "uma", True), "UVTH05": ("UVTH05D", "luta", False), "UVTH06": ("UVTH06C", "uma", True),  # Destreza; abrir a guarda; atordoar; matar
           "UVBM01": ("UVBM01A", "uma", False), "UVBM07": ("UVBM07C", "uma", False), "UVBM08": ("UVBM08B", "uma", False),  # urso; mata e campo (a BG2600 e ao ar livre); subterraneo
           "UVDV05": ("UVDV05A", "uma", False), "UVFI03": ("UVFI03A", "uma", False)}  # Inteligencia; Forca
NO_CHAO = ("UVBM01A",)  # chama um companheiro: o jogador clica no chao. Em si mesmo o da leva 18 vinha e o do chao nao (31/12): so o chao prova o que o jogador tem
DO_LIVRO = ("UVBM10",)  # Marca do Cacador: em si, uma hora. Fora: Sorte do adivinho e Pressagio (uma rodada, e a rodada ja foi gasta em usa-los), Voo nas sombras e Passo abundante (mudam de lugar)
ESCOLA_PROIBIDA = {"DIVINER": 2}  # conjuracao: a oposta da adivinhacao (campo da escola na SPL: 1 abjuracao, 2 conjuracao...)
CAPA, ANEL2, AMULETO, BOTAS, MOCHILA = 17, 5, 6, 8, 21
VAGA = {1: (AMULETO,), 2: (pca.CORPO,), 3: (pca.CINTO,), 4: (BOTAS,), 6: (pca.LUVAS,), 7: (pca.ELMO,), 10: (pca.NO_ANEL, ANEL2), 12: (pca.ESCUDO,), 32: (CAPA,)}
SO_GUERREIRO = ("POTN09",)
RODADA = 6
# preco de cada peca comprada no proprio jogo da luta (30/12: sem isto o guerreiro enfrentava o Mulahey com a armadura do Sarevok)
TETO_DE_PRECO = {"comeco": 2000, "meio": 8000, "fim": 10 ** 9}


def res(b):
    return b.split(b"\0")[0].decode("latin1").upper()


def tabelas_da_ficha(f):
    """(conhecidas [12 bytes], vagas [[circulo, base, cheias, tipo, [memorizada de 12 bytes]]])"""
    ok, nk, om, nm, oq, _ = struct.unpack_from("<6I", f, 0x2A0)
    vagas = []
    for i in range(nm):
        c, base, cheias, tipo, ini, n = struct.unpack_from("<HHHHII", f, om + 16 * i)
        vagas.append([c, base, cheias, tipo, [bytes(f[oq + 12 * (ini + k):oq + 12 * (ini + k) + 12]) for k in range(n)]])
    return [bytes(f[ok + 12 * i:ok + 12 * i + 12]) for i in range(nk)], vagas


def na_memoria(nomes):
    """as magias do circulo na ordem das vagas: uma de cada, e o que sobra repete so as que ferem (sem nenhuma, repete todas)"""
    fere_ = [n for n in nomes if n in FERE]
    return [*nomes, *fere_ * 9] if fere_ else list(nomes)


def com_magias(f, livro, reza={}):
    """a ficha com as vagas cheias, repetindo as do circulo na ordem: `livro` de mago ({circulo: [magia]}, que passa a conhecer) e `reza` de sacerdote (so as que ja conhece). O resto fica"""
    f = bytearray(f)
    sabe, vagas = tabelas_da_ficha(f)
    conhece = {res(k[:8]) for k in sabe}
    for v in vagas:
        nomes = livro.get(v[0] + 1, ()) if v[3] == 1 else [n for n in reza.get(v[0] + 1, ()) if n in conhece]
        if v[3] < 2 and nomes and max(v[1], v[2]):
            v[4] = [struct.pack("<8sI", nomes[i % len(nomes)].encode(), 1) for i in range(max(v[1], v[2]))]
            sabe += [struct.pack("<8sHH", n.encode(), v[0], 1) for n in dict.fromkeys(nomes) if n not in conhece]
            conhece |= set(nomes)
    memo, info = b"", b""
    for c, base, cheias, tipo, quais in vagas:
        info += struct.pack("<HHHHII", c, base, cheias, tipo, len(memo) // 12, len(quais))
        memo += b"".join(quais)
    k = b"".join(sabe)
    struct.pack_into("<6I", f, 0x2A0, len(f), len(sabe), len(f) + len(k), len(vagas), len(f) + len(k) + len(info), len(memo) // 12)
    return bytes(f) + k + info + memo


def com_itens(f, itens, efeitos=()):
    """a ficha de verdade vestida: itens [(lugar, item, quantos)]; os efeitos que ela ja tem (o kit mora neles) ficam, e os novos entram no fim"""
    f = bytearray(f)
    oe, ne = struct.unpack_from("<II", f, 0x2C4)
    tam = 264 if f[0x33] else 48
    if efeitos and tam != 264:
        raise ValueError("ficha com efeito curto")
    struct.pack_into("<II", f, 0x2C4, len(f), ne + len(efeitos))
    f += f[oe:oe + tam * ne] + b"".join(efeitos)
    vagas, = struct.unpack_from("<I", f, 0x2B8)
    struct.pack_into("<38h", f, vagas, *[-1] * 38)
    struct.pack_into("<HH", f, vagas + 76, 0, 0)
    struct.pack_into("<II", f, 0x2BC, len(f), len(itens))
    for i, (lugar, item, n) in enumerate(itens):
        f += struct.pack("<8sHHHHI", item.upper().encode(), 0, n, 0, 0, 1)
        struct.pack_into("<h", f, vagas + 2 * lugar, i)
    return bytes(f)


def partes(d, contra=0):
    """(10 menos a CA que o item fixa, bonus de CA mais metade do bonus nos testes). contra = o tipo do golpe de quem se enfrenta (1 esmaga, 2 projetil, 4 fura, 8 corta): conta tambem o que so vale contra ele"""
    o, = struct.unpack_from("<I", d, 0x6A)
    ini, n = struct.unpack_from("<HH", d, 0x6E)
    base, soma = 0, 0.0
    for p in range(o + 48 * ini, o + 48 * (ini + n), 48):
        op, = struct.unpack_from("<H", d, p)
        p1, p2 = struct.unpack_from("<ii", d, p + 4)
        if op == 0 and p2 == 16:
            base = max(base, 10 - p1)
        elif op == 0 and (p2 == 0 or p2 & contra):
            soma += p1
        elif op == 325 and p2 == 0 or op in (33, 34, 35, 36, 37) and p2 == 0:
            soma += p1 / 2 if op == 325 else p1 / 10
    return base, soma


def protege(d, contra=0):
    """quanto o item, sozinho, protege quem o veste"""
    return sum(partes(d, contra))


CLASSE_IDS = {"FIGHTER": (2, 203), "MONK": (20,), "THIEF": (4, 205), "BEASTMASTER": (12, 209), "RANGER": (12, 209), "PALADIN": (6, 207), "CLERIC": (3, 204), "DIVINER": (1, 202), "MAGE": (1, 202)}  # CLASS.IDS: a classe e o grupo dela


def pode(d, classe, mascara=0x4000):
    """a trava do item deixa esta classe (e este kit) usar. Conta tambem o efeito 319 (so o dono usa: a armadura da Caelar, a bota do Rasaad) e, no mago, o 145 (a armadura que cala a magia)"""
    if struct.unpack_from("<I", d, 0x1E)[0] & fere.CLASSES[DA_CLASSE[classe]] or (d[0x29] << 24 | d[0x2B] << 16 | d[0x2D] << 8 | d[0x2F]) & mascara:
        return False
    efeitos, (primeiro, quantos) = struct.unpack_from("<I", d, 0x6A)[0], struct.unpack_from("<HH", d, 0x6E)
    for o in range(efeitos + 48 * primeiro, efeitos + 48 * (primeiro + quantos), 48):
        op, so_ele, valor, tabela = struct.unpack_from("<H", d, o)[0], d[o + 3], *struct.unpack_from("<iI", d, o + 4)
        if op == 145 and tabela == 0 and DA_CLASSE[classe] == "mago":
            return False
        if op == 319:  # tabela 4 raca (1 humano), 5 classe, 9 kit; 10 e 11 sao uma pessoa pelo nome, nunca o heroi
            sou = {4: valor == 1, 5: valor in CLASSE_IDS[classe], 9: valor == mascara}.get(tabela, False)
            if sou != bool(so_ele):
                return False
    return True


def maldito(d):
    return bool(struct.unpack_from("<I", d, 0x18)[0] & 0x10) or not struct.unpack_from("<I", d, 0x18)[0] & 0x4


def a_venda(l, lojas, teto):
    """{item} que alguma destas lojas vende por ate `teto` (preco da ficha do item)"""
    out = set()
    for n in lojas:
        d = l.ler(n, "sto") or b""
        if len(d) >= 0x3C:
            o, q = struct.unpack_from("<II", d, 0x34)
            out |= {res(d[z:z + 8]).lower() for z in range(o, o + 28 * q, 28)}
    return {n for n in out if len(i := l.ler(n, "itm") or b"") >= 0x72 and struct.unpack_from("<I", i, 0x34)[0] <= teto}


def ao_alcance(l, alc, jogo, etapa):
    """o que quem chega a esta luta pode ter: tudo o que se alcanca nos jogos de antes; do proprio jogo, so o que as lojas dele vendem ate o teto da etapa"""
    antes = [j for j in fere.CAMINHO[jogo] if j != jogo]
    return set().union(a_venda(l, alc[jogo]["sto"], TETO_DE_PRECO[etapa]), *(alc[j]["itm"] for j in antes)) - pca.NAO_CAI


def dano(d):
    """media do golpe de perto mais o encanto (que tambem acerta mais); arma que gasta carga ao bater nao conta"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    if not n or d[o] != 1 or struct.unpack_from("<H", d, o + 0x22)[0]:
        return 0
    return d[o + 0x18] * (d[o + 0x16] + 1) / 2 + struct.unpack_from("<h", d, o + 0x1A)[0] + 2 * struct.unpack_from("<I", d, 0x60)[0]


def guarda_roupa(nomes, ler, classe, mascara, sozinhos, serve, nota=dano, contra=0, natural=0):
    """[(lugar, item)] o conjunto que mais protege, com uma so das pecas que nao se somam, e a arma (o monge luta de punho). natural = 10 menos a CA de quem esta sem roupa (so a do monge muda).
    01/01/2027: ia lugar por lugar, e a capa que nao se soma tirava do monge o anel +2, com outra capa quase igual sobrando.
    Tambem de 01/01: CA fixa nao soma com CA fixa; a bracadeira de CA 3 tomava o lugar da luva +1 de quem ja tinha placa (ou a pele do monge)"""
    por, arma = {}, None
    for n in sorted(nomes):
        d = ler(n, "itm")
        if len(d) < 0x72 or d[:3] != b"ITM" or not pode(d, classe, mascara) or maldito(d):
            continue
        cat, = struct.unpack_from("<H", d, 0x1C)
        if d[0x31] in fere.PERICIAS and serve(d) and (x := nota(d)) > (arma or (0,))[0]:
            arma = (x, n, bool(struct.unpack_from("<I", d, 0x18)[0] & 2))
        elif cat in VAGA and sum(x := partes(d, contra)) > 0:
            por.setdefault(cat, []).append((n, *x))
    if classe == "MONK":
        arma = None
    if arma is None or arma[2]:
        por.pop(12, None)

    def monta(unica, dona):
        """a roupa em que so `unica` (ou nenhuma) e das que nao se somam e `dona` (ou a pele) da a CA fixa, e quanto ela protege: das CAs fixas vale so a melhor"""
        out, base, soma = [], natural, 0.0
        for cat, lista in por.items():
            livres = sorted((z for z in lista if z[0] == unica or z[0] not in sozinhos), key=lambda z: (z[0] in (unica, dona), z[2], z[1], z[0]), reverse=True)
            for lugar, (n, fixa, mais) in zip(VAGA[cat], livres):
                out.append((lugar, n))
                base, soma = max(base, fixa), soma + mais
        return base + soma, out
    unicas = [None, *(z[0] for v in por.values() for z in v if z[0] in sozinhos)]
    donas = [None]  # por categoria, so quem ninguem bate nas duas contas; a unica ja entra por ela mesma
    for v in por.values():
        mais = -1.0
        for n, fixa, m in sorted((z for z in v if z[1] > natural and z[0] not in sozinhos), key=lambda z: (-z[1], -z[2], z[0])):
            if m > mais:
                donas.append(n)
                mais = m
    out = max((monta(u, q) for u in unicas for q in donas), key=lambda z: z[0])[1]
    return out + ([(pca.ARMA1, arma[1])] if arma else [])


def resistencia(l, cre):
    """a Resistencia a Magia da ficha: a do campo mais a dos itens (efeito 166 que soma)"""
    ini, n = struct.unpack_from("<II", cre, 0x2BC)
    total = cre[0x5D]
    for i in range(n):
        it = l.ler(res(cre[ini + 20 * i:ini + 20 * i + 8]).lower(), "itm") or b""
        if len(it) >= 0x72:
            efs, um, quantos = struct.unpack_from("<IHH", it, 0x6A)
            total += sum(v for op, v, modo in ((struct.unpack_from("<H", it, efs + 48 * k)[0], *struct.unpack_from("<iI", it, efs + 48 * k + 4)) for k in range(um, um + quantos)) if op == 166 and modo == 0)
    return total


def quantas_baixas(rm, spl, nivel):
    """quantas vezes lancar a BAIXA para sobrar no maximo SOBRA, pelo que ela tira neste nivel de conjurador"""
    hab, n, efs = struct.unpack_from("<IHI", spl, 0x64)
    o = max((hab + 40 * i for i in range(n) if i == 0 or struct.unpack_from("<H", spl, hab + 40 * i + 0x10)[0] <= nivel), key=lambda o: struct.unpack_from("<H", spl, o + 0x10)[0])
    tira = -struct.unpack_from("<i", spl, efs + 48 * struct.unpack_from("<H", spl, o + 0x20)[0] + 4)[0]
    return max(0, -((SOBRA - rm) // tira))


def uso_da(nome):
    """como o piloto usa a magia: 'uma' (vale o dia: uma vez so), 'antes' (armadilha), 'eu' (protege ou chama, vale a luta toda), 'luta' (em si, dura pouco), 'ele' (contra o inimigo), 'baixa' (so no chefe, antes das de ataque), 'cura'; None = nao usa"""
    if nome in DE_MENU:
        return DE_MENU[nome][1]
    for uso, quais in (("antes", ARMADILHAS), ("cura", CURAM), ("luta", DURA_POUCO), ("baixa", (BAIXA,)), ("ele", CONTRA)):
        if nome in quais:
            return uso
    return "eu" if nome in DO_LIVRO or any(nome in ms for d in (MAGIAS, DE_SACERDOTE) for ms in d.values()) else None


def lanca(nome, alvo, chao=None):
    """as acoes que usam o poder: o de lista gasta a si mesmo (menos o que e a vontade) e lanca a escolha; a que chama companheiro vai no ponto `chao`"""
    if nome not in DE_MENU:
        return [f'SpellRES("{nome}",{alvo})']
    filho, _, livre = DE_MENU[nome]
    return ([] if livre else [f'RemoveSpellRES("{nome}")']) + [f'ForceSpellPointRES("{filho}",[{chao[0]}.{chao[1]}])' if chao and filho in NO_CHAO else f'ForceSpellRES("{filho}",{alvo})']


def bloco(cond, acao):
    return "IF\n" + "".join(f"  {c}\n" for c in cond) + "THEN\n  RESPONSE #100\n" + "".join(f"    {a}\n" for a in acao) + "END\n"


def sem_corte(roteiro):
    """cada UseItem vai ate o fim: sem isto, o bloco seguinte (poder, ataque) cancela o gole e a rodada do relogio ja foi gasta. 01/01/2027: o guerreiro ficou 46 s abaixo de metade da vida no Belhifet, com 15 pocoes, e nao bebeu"""
    return re.sub(r"^( *)(UseItem\(.*\))$", r"\1SetInterrupt(FALSE)\n\1\2\n\1SetInterrupt(TRUE)", roteiro, flags=re.M)


def piloto(magias, cura, antes, perto=True, fim=((), 25), some=None, bomba=None, alvos=(), procura=(), so=False, chao=None, mira=(), costas=False, metade=50):
    """o roteiro da pessoa. mira = nomes internos em quem a magia de ataque vai primeiro, enquanto estiverem a vista; so sem eles ela vai em quem esta mais perto. alvos = nomes internos a bater primeiro, na ordem (na equipe); sem eles, o mais perto. procura = nomes internos de quem seguir quando some da vista. magias = [(nome, uso)] na ordem, uso de uso_da(); `perto` = ataca com a arma entre uma magia e outra; senao, so quando a magia de ataque acaba. metade = abaixo de quantos % da vida ele bebe. so = ninguem do lado dele: com a imunidade, o fogo vai tambem de perto"""
    espera = ['!GlobalTimerNotExpired("UVREZA","LOCALS")']
    marca = 'SetGlobalTimer("UVREZA","LOCALS",ONE_ROUND)'
    viu, _, anda = tl.persegue(procura).partition("END\n")
    out = (viu + "END\n" if viu else "") + pca.acabou(*fim)  # a marca vem primeiro: qualquer magia para o roteiro antes dela
    out += bloco([f"HPPercentLT(Myself,{metade})", f'HasItem("{cura}",Myself)', '!GlobalTimerNotExpired("UVBEBE","LOCALS")'], ['SetGlobalTimer("UVBEBE","LOCALS",ONE_ROUND)', f'UseItem("{cura}",Myself)'])
    for p in antes:
        livre = ["!StateCheck(Myself,STATE_HASTED)"] if p == "POTN14" else ["!See(NearestEnemyOf(Myself))", *espera]
        out += bloco([*livre, f'HasItem("{p}",Myself)', '!GlobalTimerNotExpired("UVBEBE","LOCALS")'], [*([] if p == "POTN14" else [marca]), 'SetGlobalTimer("UVBEBE","LOCALS",ONE_ROUND)', f'UseItem("{p}",Myself)'])
    de = lambda *usos: [(i, m) for i, (m, uso) in enumerate(magias) if uso in usos]  # noqa: E731
    eu, ele, vejo = "Myself", "NearestEnemyOf(Myself)", "See(NearestEnemyOf(Myself))"
    for i, m in de("cura"):
        out += bloco([f'HaveSpellRES("{m}")', "HPPercentLT(Myself,50)", *espera], [marca, f'SpellRES("{m}",{eu})'])
    for i, m in de("uma"):
        out += bloco([f'HaveSpellRES("{m}")', f'Global("UVU{i}","LOCALS",0)', *espera], [marca, f'SetGlobal("UVU{i}","LOCALS",1)', *lanca(m, eu, chao)])
    for i, m in de("eu"):  # vale uns dois minutos: so se repete depois disso
        out += bloco([f'HaveSpellRES("{m}")', ACABOU.get(m, f'!GlobalTimerNotExpired("UVM{i}","LOCALS")'), *espera], [marca, f'SetGlobalTimer("UVM{i}","LOCALS",120)', f'SpellRES("{m}",{eu})'])
    for i, m in de("antes"):
        out += bloco([f'HaveSpellRES("{m}")', "!" + vejo, *espera], [marca, f'SpellRES("{m}",{eu})'])
    if some:  # o ladrao: some antes da luta, depois das armadilhas; no meio dela, a pocao, para bater de novo pelas costas
        visivel = "!StateCheck(Myself,STATE_INVISIBLE)"
        out += bloco(["!" + vejo, visivel, '!GlobalTimerNotExpired("UVESCONDE","LOCALS")', *espera], ['SetGlobalTimer("UVESCONDE","LOCALS",ONE_ROUND)', "Hide()"])
        out += bloco([vejo, visivel, *([f'!HasItem("{bomba}",Myself)'] if bomba else []), f'HasItem("{some}",Myself)', '!GlobalTimerNotExpired("UVSOME","LOCALS")'], ['SetGlobalTimer("UVSOME","LOCALS",TWO_ROUNDS)', f'UseItem("{some}",Myself)'])
        if costas:  # antes do poder e do ataque comum. 01/01/2027: de 56 golpes certeiros e escondidos, em todas as lutas do ladrao, so 4 foram apunhalada: ele chegava pelo lado. O chefe nasce olhando para o sul; depois do golpe ele se vira para o ladrao, e as costas passam a ser o outro lado: norte, sul, norte. A acao BackStab do jogo nao serve: com ela o ladrao ficou 43 s parado, sem um golpe (Ashatiel, 2 de 2)
            for lado, y in enumerate((-ATRAS_DELE, ATRAS_DELE)):
                out += bloco([vejo, "StateCheck(Myself,STATE_INVISIBLE)", f'Global("UVLADO","LOCALS",{lado})', '!GlobalTimerNotExpired("UVCOSTAS","LOCALS")'],
                             ['SetGlobalTimer("UVCOSTAS","LOCALS",ONE_ROUND)', f'SetGlobal("UVLADO","LOCALS",{1 - lado})', "SetInterrupt(FALSE)", f"MoveToObjectOffset({ele},[0.{y}])", f"AttackOneRound({ele})", "SetInterrupt(TRUE)"])
    for i, m in de("luta"):
        out += bloco([f'HaveSpellRES("{m}")', vejo, *espera], [marca, *lanca(m, eu)])
    for q in mira:
        for i, m in de("baixa"):
            out += bloco([f'HaveSpellRES("{m}")', f'See("{q}")', f'CheckStatGT("{q}",{SOBRA},RESISTMAGIC)', *espera], [marca, f'SpellRES("{m}","{q}")'])
        longe = f'!Range("{q}",18)'  # a explosao e em cima dele: a distancia que conta e a dele, e nao a de quem esta colado
        for i, m in sorted(de("ele"), key=lambda z: (not (z[1] == MALDICAO and de("baixa")), z[1] not in EXPLODE)):
            out += bloco([f'HaveSpellRES("{m}")', f'See("{q}")', *(["OR(2)", longe, IMUNE] if so and m in FOGO else [longe] if m in EXPLODE else []), *espera], [marca, f'SpellRES("{m}","{q}")'])
    for i, m in sorted(de("ele"), key=lambda z: z[1] not in EXPLODE):
        out += bloco([f'HaveSpellRES("{m}")', vejo, *(["OR(2)", LONGE, IMUNE] if so and m in FOGO else [LONGE] if m in EXPLODE else []), *espera], [marca, f'SpellRES("{m}",{ele})'])
    if bomba:  # quem esta escondido bate primeiro
        out += bloco([vejo, "!StateCheck(Myself,STATE_INVISIBLE)", f'HasItem("{bomba}",Myself)', *espera], [marca, f'UseItem("{bomba}",{ele})'])
    acabaram = [] if perto else [z for _, m in de("ele") for z in (("OR(2)", f'!HaveSpellRES("{m}")', LONGE[1:], *(("OR(2)", f'!HaveSpellRES("{m}")', "!" + IMUNE) if so and m in FOGO else ())) if m in EXPLODE else (f'!HaveSpellRES("{m}")',))]  # o mago so ataca com a arma quando a magia de ataque acaba (30/12: ele se escudou ate o tempo estourar)
    acabaram += [] if perto else [z for q in mira for _, m in de("ele") if m in EXPLODE for z in ("OR(3)", f'!HaveSpellRES("{m}")', f'!See("{q}")', f'Range("{q}",18)')]
    if perto or acabaram:
        for q in alvos:
            out += bloco([f'See("{q}")', f'!CheckSpellState("{q}",PROTECTION_FROM_MAGICAL_WEAPONS)', *acabaram], [f'AttackReevaluate("{q}",30)'])
        out += bloco([vejo, *acabaram], ["AttackReevaluate(NearestEnemyOf(Myself),30)"])
    return out + anda


def da_area(l, ficha):
    """(nome interno, [5 roteiros: classe, raca, geral, padrao...]) que a area da a esta ficha; None se nenhuma a poe com roteiro. A area em que ela espera escondida (IWHIDE*) so serve se nao houver outra"""
    escondida = None
    for a in sorted(l.nomes("are")):
        d = l.ler(a, "are") or b""
        if len(d) < 0x5A or ficha.upper().encode() not in d.upper():
            continue
        o, = struct.unpack_from("<I", d, 0x54)
        for z in range(o, o + 272 * struct.unpack_from("<H", d, 0x58)[0], 272):
            if res(d[z + 0x80:z + 0x88]) == ficha.upper():
                rot = [bytes(d[z + k:z + k + 8]) for k in (0x78, 0x60, 0x58, 0x50, 0x68)]  # especifico, classe, raca, geral, padrao
                if all(res(r) in ("", "NONE") or res(r).startswith("IWHIDE") for r in rot):
                    continue  # so o de espera nao ataca: o Torak apanhou 351 e devolveu zero (31/12)
                if not any(res(r).startswith("IWHIDE") for r in rot):
                    return bytes(d[z:z + 32]), rot
                escondida = escondida or (bytes(d[z:z + 32]), rot)
    return escondida


def com_conversa(fases, acoes, E):
    """as mesmas fases, com `acoes` logo depois de o inimigo nascer (a fase antes da luta)"""
    i = next(k for k, (_, x) in enumerate(fases) if x.startswith("uvLog('luta')")) - 1
    return [(ms, " ".join([x, *map(E, acoes)]) if k == i and acoes else x) for k, (ms, x) in enumerate(fases)]


def com_pontos(cre):
    """a mesma soma de pontos do ladrao, posta onde quem joga sozinho poe: 100 em cada uma das tres que servem a luta, e o que sobrar nas outras. A subida pela tela enche a primeira da lista (30/12: 225 em bater carteira, zero em esconder-se e em armar)"""
    b = bytearray(cre)
    soma = sum(b[c] for g in PONTOS for c in g)
    for g in PONTOS:
        for c in g:
            b[c] = 0
        dar = min(soma, 100 * len(g))
        for i, c in enumerate(g):
            b[c] = dar // len(g) + (i < dar % len(g))
        soma -= dar
    for c in (c for g in PONTOS for c in g):  # acima de 100 ainda ajuda a armar e a se esconder
        mais = min(soma, 155)
        b[c], soma = b[c] + mais, soma - mais
    return bytes(b)


def sem_item(cre, fora):
    """a ficha sem estes itens: tira a entrada, acerta os lugares do corpo e o endereco das secoes que vem depois"""
    b = bytearray(cre)
    lugares, o, n = struct.unpack_from("<III", b, 0x2B8)
    for i in reversed(range(n)):
        if res(b[o + 20 * i:o + 20 * i + 8]) not in fora:
            continue
        for k in range(38):
            v, = struct.unpack_from("<H", b, lugares + 2 * k)
            if v != 0xFFFF and v >= i:
                struct.pack_into("<H", b, lugares + 2 * k, 0xFFFF if v == i else v - 1)
        del b[o + 20 * i:o + 20 * i + 20]
        n -= 1
        struct.pack_into("<I", b, 0x2C0, n)
        for c in (0x2A0, 0x2A8, 0x2B0, 0x2B8, 0x2C4):
            if (v := struct.unpack_from("<I", b, c)[0]) > o + 20 * i:
                struct.pack_into("<I", b, c, v - 20)
        lugares, = struct.unpack_from("<I", b, 0x2B8)
    return bytes(b)


def nomes_de(crs):
    """os nomes internos das fichas, na ordem; 'none' e vazio nao sao nome"""
    return [n for b in crs if (n := b[0x280:0x2A0].split(b"\0")[0].decode("latin1")) and n.upper() != "NONE"]


def inimigo(l, nome, interno):
    """a ficha hostil, com os roteiros da area se a dela vier sem nenhum, e sem conversa que pare a luta"""
    b = bytearray(sem_item(pca.do_chefe(l.ler(nome, "cre"), nome), TIRA.get(nome, ())))
    sem = all(res(b[o:o + 8]) in ("", "NONE") for o in range(0x248, 0x270, 8))
    if sem and (x := da_area(l, nome)):
        b[0x248:0x270] = b"".join(x[1])
    b[0x2CC:0x2D4] = bytes(8)
    if interno:
        b[0x280:0x2A0] = interno.encode().ljust(32, b"\0")
    return bytes(b)


def ler_luta(log, legado=True):
    """como a pca.ler, e so vale se o proprio jogo disse que esta na dificuldade pedida"""
    return pca.ler(log) if pca.na_dificuldade(log, legado) else None


def julgar(tudo, classes, controle=CONTROLE):
    """tudo[(classe, luta)] = ['venceu' | 'perdeu' | None]. (saida, [linha]): so conta contra a classe a luta que o controle venceu"""
    s, linhas = 0, []
    for luta in dict.fromkeys(x for _, x in tudo):
        dele = tudo.get((controle, luta), [])
        for c in classes:
            r = tudo.get((c, luta), [])
            if c == controle:
                continue
            v = r.count("venceu")
            if None in r or not r or not dele or None in dele:
                fala, s = "SEM PROVA", max(s, 2)
            elif v:
                fala = "venceu"
            elif "venceu" in dele:
                fala, s = "PERDEU a luta que o guerreiro vence", max(s, 1)
            else:
                fala, s = "perdeu, e o guerreiro tambem", max(s, 2)
            linhas.append(f"{luta:<12} {c:<12} {fala} ({v} de {len(r)}; o guerreiro, {dele.count('venceu')} de {len(dele)})")
    return s, linhas


def degraus():
    """as experiencias repartidas em partidas que cabem nas gravacoes que o jogo guarda"""
    return [XPS[i:i + GUARDA] for i in range(0, len(XPS), GUARDA)]


def conta_para_o_nivel(xp, raca, tabela=None):
    """a experiencia que o motor usa para o nivel: a raca do livro soma ou tira (humano, 110% desde a leva 18), e a ficha guarda o numero sem a conta"""
    if raca != 1:
        sys.exit(f"SEM PROVA: a ficha da subida e da raca {raca}, e so sei a conta do humano")
    tabela = tabela or json.loads((Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/docs/racas-tracos.json").read_text(encoding="utf-8"))
    return xp * tabela["tracos"]["Humano"].get("experiência", [100])[0] // 100


def subir(copia, destino, classes):
    """{(classe, experiencia): ficha} pela tela do jogo; guarda em destino/fichas e so refaz o que faltar"""
    import provar_progressao as pp
    import provar_risco as r
    guarda = destino / "fichas"
    arq = lambda c, x: guarda / f"{c}-{x}.cre"  # noqa: E731
    faltam = [c for c in classes if not all(arq(c, x).is_file() for x in XPS)]
    if faltam:
        x = pp.a.Auditoria(copia)
        grupo = [next(q for q in pp.casos(x) if q[0] == c) for c in faltam]
        base = pp.v.gam_de(r.equipe_padrao()).read_bytes()
        reg, molde = next(q for q in pp.v.criados(base) if q[1][0x273] == 2)
        onde = destino / "base-fichas"
        shutil.rmtree(onde, ignore_errors=True)
        shutil.copytree(Path.home() / ".cache/eet-prova-volta/base", onde)
        gam = pp.v.gam_de(onde)
        nuas = [bytearray(pp.ficha(molde, c)) for c in grupo]
        for n, c in zip(nuas, grupo):
            n[0x238:0x23F] = bytes(ATRIBUTOS[c[0]])
        gam.write_bytes(pp.v.montar(gam.read_bytes(), [(reg, bytes(n)) for n in nuas]))
        cenas, passos = {}, {}
        for n, parte in enumerate(degraus()):
            pp.NIVEIS, pp.xp_da = parte, lambda _, __, q, parte=parte: parte[q]
            cenas[f"subida{n}"] = pp.fases(x, grupo)
            passos[f"subida{n}"] = "log:UVREF.fim " * 6 + f"foto:fim saves:save,{len(parte)}"
            shutil.rmtree(destino / f"subida{n}", ignore_errors=True)
        pp.p.rodar(copia, destino, cenas, passos, base=dict.fromkeys(cenas, onde), ganchos=pp.GANCHOS, extra=pp.d.GASTA + pp.t.AJUDA + pp.pc.AJUDA, prazo=600)
        saves = []
        for n, parte in enumerate(degraus()):
            estes = sorted((destino / f"subida{n}/save").glob("000000001-*"), key=lambda q: struct.unpack_from("<I", pp.v.gam_de(q).read_bytes(), 8)[0])
            if len(estes) != len(parte):
                sys.exit(f"SEM PROVA: a subida{n} deixou {len(estes)} de {len(parte)} saves (ver {destino}/subida{n}/fim.png)")
            saves += estes
        guarda.mkdir(parents=True, exist_ok=True)
        for q, s in zip(XPS, saves):
            fs = {pp.v.c.txt(f[0x280:0x2A0]): f for _, f in pp.v.criados(pp.v.gam_de(s).read_bytes())}
            for i, c in enumerate(grupo):
                f = fs[f"{pp.v.MARCA}{i}"]
                if f[0x234] != (certo := pp.nivel_de(x, c[3][0], conta_para_o_nivel(q, f[0x272]))):
                    sys.exit(f"SEM PROVA: {c[0]} com {q} de experiencia ficou no nivel {f[0x234]}, a tabela da {certo}")
                arq(c[0], q).write_bytes(f)
    return {(c, x): arq(c, x).read_bytes() for c in classes for x in XPS}


def travas(l):
    """(o que cada kit nao usa, itens que protegem e nao se somam)"""
    kits = [z.split() for z in l.ler("kitlist", "2da").decode("latin1").splitlines()[2:] if z.split()]
    col = kits[0].index("UNUSABLE") + 1
    return ({z[1]: int(z[col], 0) for z in kits[1:] if len(z) > col and re.fullmatch(r"0x[0-9A-Fa-f]+|\d+", z[col])},
            {z.split()[0].lower() for z in l.ler("itemexcl", "2da").decode("latin-1").splitlines()[3:] if z.split()})


def montar_pessoa(c, f, tem, ler, alvo, momento, mascara, sozinhos, efeito, consumiveis=False, etapa="fim", nota=dano, fora=(), bebidas=None, contra=0, baixas=0):
    """(ficha com as magias, roupa, magias do piloto, pocoes de antes, cura, bomba, itens rapidos, efeitos) da classe c. fora = magias que nao entram; bebidas = as pocoes, no lugar das da luta sozinho (na equipe todos bebem o mesmo); baixas = quantas vagas do circulo 5 levam a BAIXA"""
    kit = mascara.get(c, 0x4000)
    roupa = guarda_roupa(tem, ler, c, kit, sozinhos, lambda b: pca.fere_o_chefe(fere.ler_arma(b), alvo), nota, contra, max(0, 10 - struct.unpack_from("<h", f, 0x48)[0]) if c == "MONK" else 0)
    livro = {z: na_memoria([m for m in ms if m not in fora and (s := ler(m.lower(), "spl")) and s[0x25] != ESCOLA_PROIBIDA.get(c, -1)]) for z, ms in MAGIAS.items()} if c == "DIVINER" else {}
    if livro and baixas:
        livro[5] = [BAIXA] * baixas + [m for m in livro[5] if m in FERE]  # a vaga que sobrar fere
    f = com_magias(f, livro, DE_SACERDOTE if c == "BEASTMASTER" else {})
    if c == "THIEF":
        f = com_pontos(f)
    magias = []
    for v in sorted(tabelas_da_ficha(f)[1], key=lambda v: -v[0]):
        for q in dict.fromkeys(res(m[:8]) for m in v[4]):
            if q not in dict(magias) and q not in fora and (z := uso_da(q)):
                magias.append((q, z))
    cura, _ = pca.POCAO[momento]
    forte = c in ("BEASTMASTER", CONTROLE)
    antes = bebidas if bebidas is not None else ("POTN14", *(SO_GUERREIRO if forte else ()), *((FARTURA_GUERREIRO if forte else FARTURA) if consumiveis else ()))
    antes = tuple(q for q in antes if pode(ler(q.lower(), "itm"), c, kit))  # o monge nao usa o oleo de velocidade
    bomba = (BOMBA[0], BOMBA[1][etapa]) if consumiveis else None
    arma = next((n for q, n in roupa if q == pca.ARMA1), None)
    efs = [efeito(233, {"FIGHTER": 5, "BEASTMASTER": 2}.get(c, 1), ler(arma, "itm")[0x31])] if arma else []
    rapidos = [(pca.RAPIDO, cura, 15), *((pca.RAPIDO + 1 + k, *q) for k, q in enumerate([*((q, 3 if q == "POTN14" else 1) for q in antes), *([SOME] if c == "THIEF" else []), *([bomba] if bomba else [])]))]
    return f, roupa, magias, antes, cura, bomba, rapidos, efs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--classes", default=",".join(CLASSES))
    ap.add_argument("--lutas", default=",".join(LUTAS))
    ap.add_argument("--vezes", type=int, default=1)
    ap.add_argument("--juntos", type=int, default=2)
    ap.add_argument("--consumiveis", action="store_true", help="outra medida: com a protecao e as bombas de fogo que as lojas vendem (use outro DESTINO)")
    ap.add_argument("--dif-do-save", type=int, help="o GAMEDIFFICULTY gravado no save da prova (os saves dele no Legado trazem 7)")
    ap.add_argument("--mira-chefe", action="store_true", help="a magia de ataque vai primeiro no chefe, e nao em quem esta mais perto (use outro DESTINO)")
    ap.add_argument("--gole-cortado", action="store_true", help="controle: o piloto de antes de 01/01/2027, em que outro bloco do roteiro podia cancelar a pocao")
    ap.add_argument("--pelas-costas", action="store_true", help="o ladrao escondido vai para as costas do alvo antes de bater (em prova: use outro DESTINO)")
    ap.add_argument("--bebe-com", type=int, default=50, metavar="N", help="bebe a pocao de cura abaixo de N%% da vida (em prova: use outro DESTINO)")
    ap.add_argument("--baixa-rm", action="store_true", help="com --mira-chefe: o adivinho leva e lanca primeiro o feitico que baixa a Resistencia a Magia do chefe, as vezes que a ficha dele pedir (use outro DESTINO)")
    ap.add_argument("--insano", action="store_true", help="dificuldade 5 da tela de opcoes, sem o Legado de Bhaal")
    ap.add_argument("--so-fichas", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--listar", action="store_true", help="mostra a roupa e as magias, sem lutar")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    classes, lutas = a.classes.split(","), a.lutas.split(",")
    if ruins := [c for c in classes if c not in CLASSES] + [x for x in lutas if x not in LUTAS]:
        ap.error(f"nao conheco {ruins}")
    if a.baixa_rm and not a.mira_chefe:
        ap.error("--baixa-rm pede --mira-chefe")
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if not a.insano:
        pca.TETO = TETO_LEGADO
    casos = [(c, x, k) for x in lutas for c in classes for k in range(a.vezes)]
    pasta = lambda c, x, k: f"{x}-{c.lower()}-{k}"  # noqa: E731
    if not a.so_comparar:
        import provar_talentos_dados as d
        import provar_poderes_lancados as t
        from equipe_padrao import efeito
        a.destino.mkdir(parents=True, exist_ok=True)
        fichas = subir(a.copia, a.destino, classes)
        if a.so_fichas:
            print(*(f"{c} {x}: nivel {f[0x234]}, vida {struct.unpack_from('<H', f, 0x26)[0]}, {sum(len(v[4]) for v in tabelas_da_ficha(f)[1])} memorizadas" for (c, x), f in fichas.items()), sep="\n")
            return 0
        l = SemLuth(a.copia)
        ler = lambda n, x: l.ler(n, x) or b""  # noqa: E731
        alc = mao.alcance(l)
        mascara, sozinhos = travas(l)
        postos, cenas, bases = {"eebelkil.bcs": d.compilar(a.copia, pca.cena_vazia)}, {}, {}
        chao = pca.alcanca_a_pe(ler("bg2600sr", "bmp"), pca.MEIO)
        for x in lutas:
            i = list(LUTAS).index(x)
            jogo, xp, quem, globais, morre = LUTAS[x]
            momento = pca.CHEFES["sarevok"][1] if jogo == "BG1" else {"Dragonspear": 10, "Icewind Dale 1": 10, "BG2": 20, "Icewind Dale 2": 20}.get(jogo, 30)
            tem = ao_alcance(l, alc, jogo, x.split("-")[1])
            alvo = next(iter(fere.inimigos(l, [quem[0]], {}).values()), {"imune": (), "res": {}})
            for j, n in enumerate(quem):
                postos[f"uvso{i:02d}{j}.cre"] = inimigo(l, n, None if morre or x in VENCE else f"UVALVO{i}" if j == 0 else f"UVGUARDA{j}")
            if fora := [z for z in pca.lugares_dos_chefes(len(quem)) if (z[0] // 16, z[1] // 12) not in chao]:
                sys.exit(f"nao se alcanca {fora}: lugar ruim na prova")
            vence = VENCE.get(x) or f"SPRITE_IS_DEAD{morre or f'UVALVO{i}'}"
            rm = resistencia(l, postos[f"uvso{i:02d}0.cre"]) if a.baixa_rm else 0
            for c in classes:
                f, roupa, magias, antes, cura, bomba, rapidos, efs = montar_pessoa(c, fichas[c, xp], tem, ler, {**alvo, "res": {}} if x == "bg1-fim" else alvo, momento, mascara, sozinhos, efeito, a.consumiveis, x.split("-")[1], contra=GOLPE_DE.get(x, 0), baixas=quantas_baixas(rm, ler(BAIXA.lower(), "spl"), fichas[c, xp][0x234]) if rm else 0)
                f = bytearray(com_itens(f, [*((q, n, 0) for q, n in roupa), *rapidos], efs))
                f[0x248:0x270] = f"UVS{i:02d}{CLASSES.index(c)}".encode().ljust(8, b"\0") + b"None\0\0\0\0" * 3 + b"BDDEFAI\0"
                if a.listar:
                    print(f"{x} {c} nivel {f[0x234]}: {' '.join(n for _, n in roupa)} | {' '.join(f'{q}:{z}' for q, z in magias)} | sem uso: {' '.join(dict.fromkeys(q for v in tabelas_da_ficha(f)[1] for q in (res(m[:8]) for m in v[4]) if not uso_da(q)))}", flush=True)
                    continue
                postos[f"uvs{i:02d}{CLASSES.index(c)}.bcs"] = d.compilar(a.copia, lambda: pca.pergunta_dificuldade() + (str if a.gole_cortado else sem_corte)(piloto(magias, cura, antes, c != "DIVINER", QUASE.get(x, ((), 25)), SOME[0] if c == "THIEF" else None, bomba and bomba[0], procura=nomes_de(postos[f"uvso{i:02d}{j}.cre"] for j in range(len(quem))), so=True, chao=pca.palco()[1], mira=nomes_de([postos[f"uvso{i:02d}0.cre"]]) if a.mira_chefe else (), costas=a.pelas_costas, metade=a.bebe_com)))
                todas = [res(m[:8]) for v in tabelas_da_ficha(f)[1] for m in v[4]]
                prepara = min(114 if a.consumiveis else 96, RODADA * (sum(1 if z in ("eu", "uma") else todas.count(q) for q, z in magias if z in ("eu", "uma", "antes")) + len(antes)) + 4)
                for k in range(a.vezes):
                    nome = pasta(c, x, k)
                    fs, bases[nome] = pca.fases(d.E, [f"uvso{i:02d}{j}" for j in range(len(quem))], globais, (vence,), (), 2 + max(0, prepara - 16) // RODADA + 1), a.destino / f"base-{nome}"
                    fs = com_conversa(fs, JA_FALOU.get(x, ()), d.E)
                    cenas[nome] = [(fs[0][0], DIZ_DIFICULDADE + fs[0][1]), *fs[1:]]
                    t.por_base(d, bases[nome])
                    gam = d.v.gam_de(bases[nome])
                    g = bytearray(d.v.montar(marca_legado(gam.read_bytes(), not a.insano, a.dif_do_save), []))
                    struct.pack_into("<II", g, struct.unpack_from("<I", g, 0x20)[0] + 4, len(g), len(f))
                    gam.write_bytes(bytes(g) + bytes(f))
        if a.listar:
            return 0
        passos = "log:UVREF.salvo0[.] " * 4 + "saves:s0,0 log:UVREF.luta espera:6 foto:luta " + "log:UVREF.(VENCEU|TEMPO|DERROTA) " * (pca.TETO // 45 + 3) + "foto:fim log:UVREF.fim saves:s1,0"
        for nome, ditas in d.p.rodar(a.copia, a.destino, cenas, dict.fromkeys(cenas, passos), base=bases, juntos=a.juntos, extra=pca.LUA, ini=DIFICULDADE if a.insano else LEGADO,
                                     ganchos={"name 'WORLD_DEATH'": "uvCapitulo()", "name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, prazo=pca.TETO + 420, postos={a.copia / "override" / n: b for n, b in postos.items()}).items():
            print(*(f"   {nome}: {y}" for y in ditas if y.startswith(("ERRO", "nao", "VENCEU", "TEMPO", "DERROTA"))), sep="\n", flush=True)
    tudo = {}
    for c, x, k in casos:
        f = a.destino / pasta(c, x, k) / "jogo.log"
        tudo.setdefault((c, x), []).append(ler_luta(f.read_text(encoding="utf-8", errors="replace"), not a.insano) if f.is_file() else None)
    s, linhas = julgar(tudo, classes)
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))

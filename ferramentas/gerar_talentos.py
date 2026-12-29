#!/usr/bin/env python3
"""gerar_talentos.py - P89: as magias que dao os talentos do Icewind Dale 2 a uma pessoa da saga (univo-core, 25/12/2026).

gerar_talentos.py listar | roteiro | montar DESTINO --jogo JOGO | conferir JOGO
Uma magia por talento e grau, UVQnng (nn = numero do talento na FEATS.2DA, g = grau). Ela tira todos os graus do mesmo talento (321), poe os efeitos permanentes e grava a escolha na PESSOA:
variavel UVQnn = grau, por dois efeitos 187 em .eff (177). O 187 curto, dentro da magia, nao guarda o nome da variavel. Visto em jogo: a escolha grava, carrega, exporta e importa (provar_escolha.py, 12 de 12).
O que depende da hora (arma na mao, vida, inimigo perto, atributo) vem do roteiro da campanha: ele renova uma magia curta a cada rodada enquanto a condicao vale. Dois caminhos sem roteiro cairam em jogo (25/12):
o efeito 183 nao reconhece arco (com flecha na aljava, a arma em uso para o motor e a flecha: CGameSprite::HasItemTypeEquiped) e o 232 fez sumir da ficha a escolha gravada pela mesma magia.
O destino de cada talento mora em docs/talentos-iwd2.json e o requisito e o texto originais em docs/TALENTOS-IWD2.md. Aqui, so o que a magia faz.
Conversao da casa (magias_novas.py): Fortitude = morte, Reflexos = sopro, Vontade = feiticos; resistencia X/- = 5% por ponto; bonus de ataque +N = TAC0 20 - N; rodada = 6 s.
Saida 0 = certo; 1 = falta ou difere.
"""
import argparse
import json
import re
import shutil
import struct
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DECISOES = RAIZ / "docs/talentos-iwd2.json"
SPL, EFF = 0x3EE, 0x3F8
RODADA = 6
MORTE, SOPRO, FEITICO, VARINHA, POLIMORFIA = 33, 36, 37, 34, 35  # efeitos que melhoram cada salvamento
SALVA_FEITICO, SALVA_MORTE = 1, 4  # bits do salvamento num efeito
CORTE = 0x100 << 16  # tipo de dano
MORTO_VIVO, ELEMENTAL, GOLEM = 1, 9, 27  # linhas da SPLPROT.2DA do jogo
FOGO, FRIO, RAIO, ACIDO = 1, 2, 3, 4  # tipos do efeito 332, lidos no executavel (CGameEffectDamage::ApplyEffect); outra ordem que a do dano
RACA, CLASSE = 4, 5  # tabela IDS dos efeitos 178 e 179
MATA_DEMONIO = (121, 146, 177, 178, 190)  # RACE.IDS: DEMONIC, DRAGON, CHIMERA, HALF_DRAGON, TANARI
DIVINOS = (3, 8, 11, 14, 15, 16, 17, 18, 204, 208)  # CLASS.IDS: clerigos e druidas, com as multiclasses
ADAGA, ESPADA_CURTA = 16, 19  # tipos de item


def ef(op, p1=0, p2=0, rec="", tempo=9, dura=0, alvo=2, especial=0, dado=(0, 0), salva=0, prob=(100, 0), poder=0):
    """um efeito de 48 bytes; sem tempo dito, permanente, que e o que viaja na exportacao"""
    return struct.pack("<HBBiiBBIBB8sIIIii", op, alvo, poder, p1, p2, tempo, 2, dura, *prob, rec.encode(), *dado, salva, 0, especial)


def por(op, p1=0, p2=0, dura=0, **k):
    return ef(op, p1, p2, tempo=0, dura=dura, **k)


def agora(op, p1=0, p2=0, **k):
    return ef(op, p1, p2, tempo=1, **k)


def magia(efeitos, icone="", lugar=0, alvo=5):
    """magia muda, de uma forma so, para quem a recebe; com icone e lugar 4 (poderes) vira um botao"""
    b = bytearray(0x9A)
    b[:8] = b"SPL V1  "
    for o in (0x08, 0x0C, 0x50, 0x54):
        struct.pack_into("<i", b, o, -1)
    struct.pack_into("<H", b, 0x1C, 4)  # inata
    struct.pack_into("<I", b, 0x34, 1)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x9A)
    struct.pack_into("<BBH", b, 0x72, 1, 4, 0)
    b[0x72 + 0x0C] = alvo  # 5: quem lanca, na hora; 7: quem lanca, sem mira, para o que abre lista
    if icone:
        struct.pack_into("<I", b, 0x18, 0x2004000)  # as marcas do Kai: nao falha nem e magia de verdade
        b[0x3A:0x42] = b[0x76:0x7E] = icone.encode().ljust(8, b"\0")
        b[0x74] = lugar
    struct.pack_into("<HHH", b, 0x72 + 0x0E, 1, 1, 0)
    struct.pack_into("<H", b, 0x72 + 0x1E, len(efeitos))
    struct.pack_into("<H", b, 0x72 + 0x26, 1)
    return bytes(b) + b"".join(efeitos)


def por_nivel(b, formas):
    """a mesma magia com uma forma por nivel: [(nivel minimo, efeitos)]"""
    corpo, cab, i = b"", b"", 0
    for nivel, efs in formas:
        h = bytearray(b[0x72:0x9A])
        struct.pack_into("<H", h, 0x10, nivel)
        struct.pack_into("<HH", h, 0x1E, len(efs), i)
        cab, corpo, i = cab + bytes(h), corpo + b"".join(efs), i + len(efs)
    topo = bytearray(b[:0x72])
    struct.pack_into("<IHI", topo, 0x64, 0x72, len(formas), 0x72 + len(cab))
    return bytes(topo) + cab + corpo


def eff_var(nome, valor, fica):
    """o .eff do efeito 187, com o nome da variavel em 0xA8. fica: permanente, com o campo especial em 1, para recriar a variavel em quem entra noutro jogo"""
    b = bytearray(272)
    b[:16] = b"EFF V2.0" * 2
    struct.pack_into("<IIIiiIIHH", b, 0x10, 187, 2, 0, valor, 0, 9 if fica else 1, 0, 100, 0)
    struct.pack_into("<i", b, 0x48, int(fica))
    b[0xA8:0xC8] = nome.encode().ljust(32, b"\0")
    return bytes(b)


def eff_proprio(op, p1, p2=0):
    """o .eff que o 183 poe em quem segura aquele tipo de arma"""
    b = bytearray(272)
    b[:16] = b"EFF V2.0" * 2
    struct.pack_into("<IIIiiIIHH", b, 0x10, op, 1, 0, p1, p2, 9, 0, 100, 0)
    return bytes(b)


def elemento(resiste, tipo):
    """5 pontos de resistencia (25%) nos efeitos dados e 20% a mais no dano daquele tipo"""
    return [ef(op, 25) for op in resiste] + [ef(332, 20, tipo)]


def eff_golpe(op, p1=0, p2=0, dura=0, rec="", salva=0, tempo=0):
    """o .eff que um golpe acertado (248) poe no alvo"""
    b = bytearray(272)
    b[:16] = b"EFF V2.0" * 2
    struct.pack_into("<IIIiiIIHH8sIIIi", b, 0x10, op, 2, 0, p1, p2, tempo, dura, 100, 0, rec.encode(), 0, 0, salva, 0)
    return bytes(b)


def poupa(rec, *linhas):
    return [ef(324, 0, z, rec, tempo=0) for z in linhas]  # pergunta feita na hora: com tempo 1 a imunidade ficava na ficha para sempre


def contra(tabela, quais, quanto):
    return [ef(op, z, tabela, especial=quanto) for z in quais for op in (178, 179)]


def golpe(op, eu):
    """o que o 340 (punhalada) e o 341 (critico) chamam"""
    return [ef(op, rec=eu)]


# numero: (nome, graus, requisito, texto, efeitos(grau), {extra: efeitos}). Requisito: atributo, raca, classe, nivel, tac0, magia (circulo), so_nivel_1
TALENTOS = {
    0: ("Égide do Gelo", 1, {"magia": 4}, "+25% de resistência a frio. Todo dano de frio que a pessoa causa aumenta 20%.", lambda g: elemento((28, 85), FRIO)),
    1: ("Ambidestria", 1, {"atributo": {"DEX": 15}}, "Com uma arma em cada mão, tira até 4 pontos da penalidade da mão secundária.", lambda g: []),
    2: ("Água Mortal", 1, {"magia": 4}, "+25% de resistência a ácido. Todo dano de ácido que a pessoa causa aumenta 20%.", lambda g: elemento((27,), ACIDO)),
    5: ("Golpe Arterial", 1, {"classe": "THIEF", "tac0": 16}, "A punhalada abre um ferimento que sangra: 1 ponto de dano por rodada, durante 5 rodadas. Mortos-vivos, golens e elementais não sangram.",
        lambda g: golpe(340, "UVQ05X"), {"UVQ05X": [*poupa("UVQ05X", MORTO_VIVO, ELEMENTAL, GOLEM), ef(321, rec="UVQ05X", tempo=1), *(ef(12, 1, CORTE, tempo=4, dura=RODADA * n) for n in range(1, 6))]}),
    7: ("Cabeça-Dura", 1, {"raca": ["HUMAN", "DWARF"]}, "+1 no salvamento contra feitiços.", lambda g: [ef(FEITICO, 1)]),
    11: ("Golpe Incapacitante", 1, {"classe": "THIEF", "nivel": 10}, "A punhalada tira 1 ponto de Força do alvo durante 10 rodadas.",
         lambda g: golpe(340, "UVQ11X"), {"UVQ11X": [por(44, -1, dura=RODADA * 10)]}),
    12: ("Passo Ligeiro", 1, {}, "A pessoa anda 15% mais rápido.", lambda g: [ef(126, 115, 2)]),
    13: ("Desviar Flechas", 1, {"atributo": {"DEX": 13}}, "+1 na classe de armadura contra projéteis.", lambda g: [ef(0, 1, 2)]),
    14: ("Golpe Sujo", 1, {"atributo": {"DEX": 13}, "tac0": 18},
         "O acerto crítico cega (metade das vezes) ou deixa lento (a outra metade) por 5 rodadas; um salvamento contra morte evita. Mortos-vivos, golens e elementais são imunes.",
         lambda g: golpe(341, "UVQ14X"), {"UVQ14X": [*poupa("UVQ14X", MORTO_VIVO, ELEMENTAL, GOLEM), por(74, dura=RODADA * 5, salva=SALVA_MORTE, prob=(49, 0)), por(142, 0, 8, dura=RODADA * 5, salva=SALVA_MORTE, prob=(49, 0)),
                                                     por(40, dura=RODADA * 5, salva=SALVA_MORTE, prob=(99, 50)), por(142, 0, 41, dura=RODADA * 5, salva=SALVA_MORTE, prob=(99, 50))]}),
    15: ("Disciplina", 1, {}, "+1 no salvamento contra feitiços.", lambda g: [ef(FEITICO, 1)]),
    16: ("Esquiva", 1, {"atributo": {"DEX": 13}}, "+1 na classe de armadura.", lambda g: [ef(0, 1, 0)]),
    17: ("Envenenar Arma", 1, {"classe": "THIEF", "pericia": {"alquimia": 8}}, "Uma vez por dia: por uma rodada, cada alvo atingido faz um salvamento contra morte ou perde 1d6 de Constituição; uma rodada depois, outro salvamento ou perde mais 1d6. A perda dura 10 rodadas.",
         lambda g: [ef(171, rec="UVQ17P")]),
    19: ("Especialização em Combate", 1, {"atributo": {"INT": 13}}, "Um poder que troca acerto por defesa: de -1 a -5 no acerto e o mesmo tanto a mais na classe de armadura, até o bônus de ataque da pessoa.", lambda g: []),
    20: ("Fúria Extra", 3, {"classe": "BARBARIAN"}, "Uma Fúria Bárbara a mais por dia. Pode ser escolhido até três vezes.", lambda g: [ef(171, rec="SPCL152")]),
    21: ("Forma Selvagem Extra", 3, {"classe": "DRUID", "nivel": 5}, "Mais uma mudança de forma por dia, à escolha entre as formas que o druida já alcançou. Pode ser escolhido até três vezes.", lambda g: [ef(171, rec="UVQ21P")]),
    22: ("Castigo Extra", 3, {"classe": "PALADIN", "nivel": 2}, "Destruir o Mal uma vez a mais por dia. Pode ser escolhido até três vezes.", lambda g: [ef(171, rec="CDIPLSE")]),
    24: ("Matador de Demônios", 1, {"classe": "PALADIN", "nivel": 8}, "+2 no acerto e no dano contra demônios, dragões, meio-dragões e quimeras.", lambda g: contra(RACA, MATA_DEMONIO, 2)),
    26: ("Grande Fortitude", 1, {}, "+2 no salvamento contra morte.", lambda g: [ef(MORTE, 2)]),
    27: ("Cortar Tendão", 1, {"classe": "THIEF", "nivel": 3}, "A punhalada corta pela metade o movimento do alvo durante 10 rodadas.",
         lambda g: golpe(340, "UVQ27X"), {"UVQ27X": [ef(321, rec="UVQ27X", tempo=1), por(126, 50, 2, dura=RODADA * 10)]}),
    28: ("Ruína dos Hereges", 1, {"magia_divina": 1, "tac0": 16}, "+1 no acerto e no dano contra clérigos e druidas.", lambda g: contra(CLASSE, DIVINOS, 1)),
    29: ("Inspiração Heroica", 1, {"classe": ["BARBARIAN", "BARD", "PALADIN"]}, "Abaixo de metade da vida: +1 no acerto, no dano e em todos os salvamentos.", lambda g: []),
    30: ("Crítico Aprimorado", 1, {"tac0": 12}, "A margem de acerto crítico aumenta em 1.", lambda g: [ef(301, 1)]),
    32: ("Iniciativa Aprimorada", 1, {}, "Armas e magias 1 ponto mais rápidas.", lambda g: [ef(190, 1), ef(189, 1)]),
    33: ("Expulsão Aprimorada", 1, {"classe": ["CLERIC", "PALADIN"], "nivel": {"PALADIN": 3}}, "Expulsa mortos-vivos como se tivesse 2 níveis a mais.", lambda g: [ef(323, 2)]),
    34: ("Vontade de Ferro", 1, {}, "+2 no salvamento contra feitiços.", lambda g: [ef(FEITICO, 2)]),
    35: ("Reflexos Rápidos", 1, {}, "+2 no salvamento contra sopro.", lambda g: [ef(SOPRO, 2)]),
    36: ("Canção Prolongada", 1, {"classe": "BARD"}, "Os efeitos da canção duram 2 rodadas a mais depois que o bardo para de cantar.", lambda g: []),
    37: ("Sorte dos Heróis", 1, {"raca": ["HUMAN"]}, "+1 em todos os salvamentos.", lambda g: [ef(op, 1) for op in (MORTE, VARINHA, POLIMORFIA, SOPRO, FEITICO)]),
    45: ("Ataques Maximizados", 1, {"especialista": 2, "pericia": {"concentracao": 4}}, "Uma vez por dia: todo golpe causa o dano máximo por 10 segundos.", lambda g: [ef(171, rec="UVQ45P")]),
    47: ("Ataque Poderoso", 1, {"atributo": {"STR": 13}}, "Um poder que troca acerto por dano no corpo a corpo: de -1 a -5 no acerto e o mesmo tanto a mais no dano, até o bônus de ataque da pessoa.", lambda g: []),
    48: ("Tiro Preciso", 1, {}, "Atirar com um inimigo encostado custa 4 pontos de acerto em vez de 8.", lambda g: []),
    49: ("Tiro Rápido", 1, {"atributo": {"DEX": 13}}, "Com arma de longe na mão: 1 ataque a mais por rodada e -2 no acerto.", lambda g: []),
    50: ("Resistir a Veneno", 1, {"raca": ["DWARF", "HALFORC"], "so_nivel_1": True}, "+20% de resistência a dano de veneno.", lambda g: [ef(173, 20)]),
    51: ("Herdeiro das Tempestades", 1, {"magia": 4}, "+25% de resistência a eletricidade. Todo dano elétrico que a pessoa causa aumenta 20%.", lambda g: elemento((29,), RAIO)),
    58: ("Mente Escorregadia", 1, {"classe": "THIEF", "nivel": 10}, "Encantada ou dominada, a pessoa faz mais um salvamento contra feitiços uma rodada depois; se passar, livra-se.", lambda g: []),
    59: ("Sangue de Serpente", 1, {"raca": ["HUMAN"], "so_nivel_1": True}, "+1 no salvamento contra sopro e +10% de resistência a dano de veneno.", lambda g: [ef(SOPRO, 1), ef(173, 10)]),
    65: ("Espírito da Chama", 1, {"magia": 4}, "+25% de resistência a fogo. Todo dano de fogo que a pessoa causa aumenta 20%.", lambda g: elemento((30, 84), FOGO)),
    67: ("Golpe Atordoante", 1, {"atributo": {"DEX": 13, "WIS": 13}, "tac0": 12}, "Uma vez por dia a cada 4 níveis: por uma rodada, quem é atingido por um golpe desarmado faz um salvamento contra morte ou fica atordoado por uma rodada.", lambda g: []),
    68: ("Conjuração Silenciosa", 1, {"magia": 1}, "A pessoa lança magias mesmo silenciada.", lambda g: [ef(101, 0, 38), ef(169, 0, 34)]),
    69: ("Dureza", 5, {}, "+3 pontos de vida. Pode ser escolhido até cinco vezes.", lambda g: []),  # a vida vem do roteiro_dureza: na base, o jogo a refaz do zero quando a pessoa entra num jogo novo (visto em jogo, 26/12)
    70: ("Combate com Duas Armas", 1, {}, "Com uma arma em cada mão, tira até 2 pontos da penalidade de cada mão.", lambda g: []),
    71: ("Acuidade com Arma", 1, {"tac0": 19, "proficiencia": ["ADAGA", "ESPADA_CURTA"]}, "Com adaga ou espada curta, a Destreza vale no acerto no lugar da Força, quando for melhor.", lambda g: []),
    72: ("Forma Selvagem: Besouro Broca", 1, {"classe": "DRUID", "nivel": 5}, "O druida pode virar um besouro broca uma vez por dia. Quem já tem a forma ganha um uso a mais.", lambda g: [ef(171, rec="CDIDRBB")]),
    73: ("Forma Selvagem: Pantera", 1, {"classe": "DRUID", "nivel": 5}, "O druida pode virar uma pantera uma vez por dia: classe de armadura 6, 2 ataques de 2d6 e, em 1 golpe de cada 10, mais 2d8 das patas de trás.", lambda g: [ef(171, rec="UVQ73P")]),
    74: ("Forma Selvagem: Monte Trepidante", 1, {"classe": "DRUID", "nivel": 8}, "O druida pode virar um monte trepidante uma vez por dia: classe de armadura 0, 2 ataques de 2d8, imune a fogo. Metade dos golpes prende o alvo por 7 segundos e o esmaga (1d4, três vezes; um salvamento contra morte evita o dano).", lambda g: [ef(171, rec="UVQ74P")]),
}
EFFS = {"UVQ71M": eff_proprio(54, 1), "UVQ17E": eff_golpe(146, 1, 1, rec="UVQ17X", tempo=1),
        "UVQ67E": eff_golpe(45, dura=RODADA, salva=SALVA_MORTE), "UVQ67I": eff_golpe(142, 0, 55, dura=RODADA, salva=SALVA_MORTE)}
CONST = [por(10, -n, dura=RODADA * 10, salva=SALVA_MORTE, prob=(faixa[1], faixa[0])) for n, faixa in enumerate(((0, 16), (17, 33), (34, 49), (50, 66), (67, 83), (84, 99)), 1)]  # 1d6: um sorteio so, seis faixas
DANO_MAX = 10  # segundos
# poder usado na hora: (nome, texto, icone do jogo, efeitos). Nome e texto entram pelo tp2
PODERES = {
    "UVQ17P": ("Envenenar Arma", 17, "SPCL423", [por(248, rec="UVQ17E", dura=RODADA), por(249, rec="UVQ17E", dura=RODADA), por(142, 0, 95, dura=RODADA)]),
    "UVQ45P": ("Ataques Maximizados", 45, "SPCL144", [por(250, 20, dura=DANO_MAX), por(142, 0, 81, dura=DANO_MAX)]),
    "UVQ67P": ("Golpe Atordoante", 67, "SPCL811B", [por(248, 0, 4, rec="UVQ67E", dura=RODADA), por(248, 0, 4, rec="UVQ67I", dura=RODADA), por(142, 0, 142, dura=RODADA)]),
}
AJUDA = {
    "UVQ17X": [*CONST, ef(146, 1, 1, rec="UVQ17Y", tempo=4, dura=RODADA), ef(206, rec="UVQ17X", tempo=0, dura=RODADA + 1)],  # cada alvo, uma vez por uso; a imunidade vai no FIM: na frente, barrava a propria magia (visto em jogo)
    "UVQ17Y": CONST,
    # segunda chance: quem FALHA no salvamento fica um segundo imune a magia que o livraria
    "UVQ58X": [ef(206, rec="UVQ58L", tempo=0, dura=1, salva=SALVA_FEITICO), agora(146, 1, 1, rec="UVQ58L")],
    "UVQ58L": [agora(337, -1, 5), agora(337, -1, 241)],
}
# Forma Selvagem Extra: as formas do druida e o nivel em que a classe as da (CLABDR01)
FORMAS_DRUIDA = [(5, "CDIDRWW"), (7, "CDIDRBB"), (9, "CDIDRPB"), (11, "CDIDRFE"), (13, "CDIDREE"), (15, "CDIDRWE")]
# modos: talento -> (nome, icone, desenho no retrato, efeitos do ponto n)
MODOS = {19: ("Especialização", "SPCL907B", 85, lambda n: [ef(54, -n), ef(0, n)]), 47: ("Ataque Poderoso", "SPCL906B", 148, lambda n: [ef(284, -n), ef(285, n)])}
PONTOS = 5
# golpe do monte trepidante (00CWSHM2): em 51 de 100, prende por 7 s e esmaga, 1d4 agora, aos 3 e aos 7 s; um salvamento contra morte evita o esmagamento
PRENDE = [por(154, 0, 0, dura=7, prob=(50, 0)), por(142, 0, 144, dura=7, prob=(50, 0)), *(ef(12, 0, 0, tempo=1 if s == 0 else 4, dura=s, dado=(1, 4), salva=SALVA_MORTE, prob=(50, 0)) for s in (0, 3, 7))]
# da pantera (00CWPAN2): em 11 de 100, as patas de tras, 2d8 de corte
ARRANHA = [ef(12, 0, CORTE, tempo=1, dado=(2, 8), prob=(10, 0))]
CURTA = RODADA + 1  # a magia do roteiro dura um segundo a mais que a volta dele
ESCUDO = 12  # tipo de item
DUAS = f"HasItemSlot({{q}},SLOT_SHIELD)\n  !HasItemCategory({{q}},{ESCUDO},1)"  # mao do escudo ocupada, e nao por escudo. O WeaponCanDamage olha a arma de quem pergunta, nao a da pessoa (visto em jogo)
ESTRELAS = "ProficiencyGT({q},PROFICIENCY2WEAPON,%d)"  # STYLBONU.2DA: 4 e 8 com nenhuma, 2 e 6 com uma, 0 e 4 com duas, 0 e 2 com tres


def ligado(n, sim=True):
    """a pessoa tem o talento n"""
    return f'NextTriggerObject({{q}})\n  {"" if sim else "!"}Global("UVQ{n:02d}","LOCALS",1)'


def degraus():
    """Acuidade: um ponto para cada k com bonus da Destreza >= k e da Forca < k (DEXMOD, coluna MISSILE; STRMOD e STRMODEX, coluna TO_HIT). A soma da a diferenca, e nunca negativa"""
    des = {-2: 3, -1: 4, 0: 5, 1: 15, 2: 16, 3: 18, 4: 20, 5: 23}  # Destreza acima de
    forca = {-2: 4, -1: 6, 0: 8, 1: 17, 2: 19, 3: 19, 4: 21, 5: 23}  # Forca abaixo de
    resto = {2: 51, 3: 100}  # e, com 18, percentual abaixo de
    for i, k in enumerate(des):
        g = [f"CheckStatGT({{q}},{des[k]},DEX)", f"CheckStatLT({{q}},{forca[k]},STR)"]
        if k in resto:
            g += ["OR(2)", "  CheckStatLT({q},18,STR)", f"  CheckStatLT({{q}},{resto[k]},STREXTRA)"]
        yield "ABCDEFGH"[i], g


# magia curta: (talento, condicoes, efeitos). {q} = a pessoa
ROTEIRO = {
    "UVQ29X": (29, ["HPPercentLT({q},50)"], [por(op, 1, dura=CURTA) for op in (54, 73, MORTE, VARINHA, POLIMORFIA, SOPRO, FEITICO)]),
    "UVQ48X": (48, ["IsWeaponRanged({q})", "NextTriggerObject({q})\n  Range(NearestEnemyOf(Myself),4)"], [por(167, 4, dura=CURTA)]),
    "UVQ49X": (49, ["IsWeaponRanged({q})"], [por(1, 1, dura=CURTA), por(167, -2, dura=CURTA)]),
    "UVQ01A": (1, [DUAS, "!" + ESTRELAS % 2], [por(305, 4, dura=CURTA)]),
    "UVQ01B": (1, [DUAS, ESTRELAS % 2], [por(305, 2, dura=CURTA)]),
    "UVQ70A": (70, [DUAS, "!" + ESTRELAS % 1], [por(305, 2, dura=CURTA), por(306, 2, dura=CURTA)]),
    "UVQ70B": (70, [DUAS, ESTRELAS % 1, ligado(1, False)], [por(305, 2, dura=CURTA)]),  # com duas estrelas, a Ambidestria sozinha ja zera a pena
    **{f"UVQ71{z}": (71, gat, [ef(183, 0, tipo, "UVQ71M", tempo=0, dura=CURTA) for tipo in (ADAGA, ESPADA_CURTA)]) for z, gat in degraus()},
}


def modos():
    """{magia: (nome, talento, icone, efeitos, alvo)} e {lista: 2DA}. UVQnnPk abre a lista ate k pontos e se devolve; UVQnnMk poe o modo; M0 desliga"""
    out, listas = {}, {}
    for n, (rotulo, icone, desenho, faz) in MODOS.items():
        base = f"UVQ{n:02d}"
        tira = [ef(321, rec=f"{base}M{z}", tempo=1) for z in range(PONTOS + 1)]
        for k in range(PONTOS + 1):
            out[f"{base}M{k}"] = (f"{rotulo}: {k}" if k else f"{rotulo}: desligar", n, icone, [*tira, *([*faz(k), ef(142, 0, desenho)] if k else [])], 5)
        for k in range(1, PONTOS + 1):
            eu = f"{base}P{k}"
            out[eu] = (rotulo, n, icone, [agora(172, rec=eu, alvo=1), agora(171, rec=eu, alvo=1), agora(214, rec=eu, alvo=1)], 7)
            listas[eu] = "2DA V1.0\n****\n    ResRef Type\n" + "".join(f"P{z} {base}M{z} 3\n" for z in range(k + 1))
    return out, listas


def forma_extra():
    """(magia, {lista: 2DA}): um poder que abre a lista das formas ja alcancadas; a forma da magia sai do nivel"""
    listas = {f"UVQ21L{k}": "2DA V1.0\n****\n    ResRef Type\n" + "".join(f"P{i} {m} 3\n" for i, (_, m) in enumerate(FORMAS_DRUIDA[:k])) for k in range(1, len(FORMAS_DRUIDA) + 1)}
    b = por_nivel(magia([], "CDIA482B", 4, 7), [(1 if k == 1 else FORMAS_DRUIDA[k - 1][0], [agora(214, rec=f"UVQ21L{k}", alvo=1)]) for k in range(1, len(FORMAS_DRUIDA) + 1)])
    return b, listas


def formas_novas(k, iwd2):
    """pantera e monte trepidante: a magia, a arma e a criatura do Besouro Broca da saga com os numeros da ficha do Icewind Dale 2 (DruidBP, DruidSM, 00CWPAN2, 00CWSHM2).
    CA 20 - N; resistencia 20/- = 100%. O TAC0 continua o do druida: a metamorfose do motor nao o troca (visto em jogo, como nas outras formas da saga)"""
    spl, itm, cre = k.pega("CDIDRBB", SPL), k.pega("UVFBB", 0x3ED), k.pega("CDIA480", 0x3F1)
    out = {}
    for n, ficha, magia2, ca, fogo, dado, tipo, golpe in ((73, "druidbp", "spin245", 6, 0, 6, 3, ARRANHA), (74, "druidsm", "spin246", 0, 100, 8, 2, PRENDE)):
        x = iwd2.conteudo(ficha, 0x3F1)
        assert 20 - struct.unpack_from("<h", x, 0x46)[0] == ca and 20 - x[0x52] == 14, ficha
        c = bytearray(cre)
        c[0x28:0x2C], c[0x24:0x28] = x[0x28:0x2C], x[0x24:0x28]
        struct.pack_into("<hh", c, 0x46, ca, ca)
        c[0x52], c[0x53], c[0x59], c[0x5E], c[0x238], c[0x239] = 14, x[0x53], fogo, fogo, x[0x266], 0
        i = bytearray(itm.replace(b"cdia480\0", f"UVQ{n}C\0\0".encode()).replace(b"CDIA480\0", f"UVQ{n}C\0\0".encode()))
        h, o = struct.unpack_from("<I", i, 0x64)[0], struct.unpack_from("<I", i, 0x6A)[0]
        i[h + 4:h + 12] = f"UVQ{n}B".encode().ljust(8, b"\0")  # o icone do ataque
        i[h + 0x16:h + 0x18], i[h + 0x18:h + 0x1A] = bytes([dado, 0]), bytes([2, 0])
        struct.pack_into("<h", i, h + 0x1A, 0)
        struct.pack_into("<H", i, h + 0x1C, tipo)
        q = (len(i) - o) // 48
        struct.pack_into("<HH", i, h + 0x1E, len(golpe), q)
        icone = f"UVQ{n}B"
        s = bytearray(spl)
        s[0x3A:0x42] = s[0x76:0x7E] = icone.encode().ljust(8, b"\0")
        for z in range(struct.unpack_from("<I", s, 0x6A)[0], len(s), 48):
            if struct.unpack_from("<H", s, z)[0] == 111:
                s[z + 20:z + 28] = f"UVQ{n}I".encode().ljust(8, b"\0")
        y = iwd2.conteudo(magia2, SPL)
        desenho = y[0x3A:0x42].split(b"\0")[0].decode().lower()
        out |= {f"UVQ{n}C.cre": bytes(c), f"UVQ{n}I.itm": bytes(i) + b"".join(golpe), f"UVQ{n}P.spl": bytes(s), f"{icone}.bam": iwd2.conteudo(desenho, 0x3E8)}
    return out


MAIS_CANCAO = 2 * RODADA
SEM_TROCA = {"SPCL751A"}  # a do Bufao atinge inimigos, que tem salvamento a cada rodada: a versao longa nao tira a anterior, senao curaria quem ja falhou


def efeitos_de(b):
    """[(inicio, operacao, recurso)] de um arquivo de magia"""
    o, = struct.unpack_from("<I", b, 0x6A)
    return [(z, struct.unpack_from("<H", b, z)[0], b[z + 20:z + 28].split(b"\0")[0].decode("latin1").upper()) for z in range(o, len(b) - 47, 48)]


def alongada(b, velha, nova):
    """a cancao com os efeitos que duram estendidos em 2 rodadas; ela tira a rodada anterior dela mesma, para nao somar"""
    b = bytearray(b)
    tira_se = False
    for z, op, rec in efeitos_de(b):
        tempo, dura = b[z + 12], struct.unpack_from("<I", b, z + 14)[0]
        if rec == velha:
            b[z + 20:z + 28] = nova.encode().ljust(8, b"\0")
            tira_se |= op == 321
        if tempo in (0, 10) and dura > (1 if tempo == 0 else 15):  # os de ate 1 s sao perguntas de imunidade
            struct.pack_into("<I", b, z + 14, dura + MAIS_CANCAO * (15 if tempo == 10 else 1))
    if tira_se or velha in SEM_TROCA:
        return bytes(b)
    h, n, o = struct.unpack_from("<IHI", b, 0x64)
    corpo, (de, i) = bytes(b[o:]), struct.unpack_from("<HH", b, 0x6E)
    novo = corpo[48 * de:48 * (de + i)]  # os efeitos de quem lanca vem antes, sem mudar
    struct.pack_into("<H", b, 0x6E, 0)
    for f in range(n):
        q, de = struct.unpack_from("<HH", b, h + 40 * f + 0x1E)
        novo += ef(321, rec=nova, tempo=1) + corpo[48 * de:48 * (de + q)]
        struct.pack_into("<HH", b, h + 40 * f + 0x1E, q + 1, i)
        i += q + 1
    return bytes(b[:o]) + novo


def cancoes(saga):
    """({cancao: [magias que a escolhem]}) do jogo inteiro, em ordem fixa"""
    out = {}
    saga.pega("UVFBB", 0x3ED)  # abre a lista de arquivos
    for n in sorted(x.split(".")[0] for x in saga.ov if x.endswith(".SPL")):
        if n.startswith("UVQ"):
            continue
        for _, op, rec in efeitos_de(saga.pega(n, SPL)):
            if op == 251 and f"{rec}.SPL" in saga.ov and n not in out.setdefault(rec, []):
                out[rec].append(n)
    return dict(sorted((k, z) for k, z in out.items()))


def das_cancoes(saga):
    """{arquivo: bytes} e {magia que escolhe: efeitos a acrescentar nela}. A escolha grava na pessoa QUAL cancao (UVQCAN) e zera a troca feita (UVQCAX); o roteiro poe a versao longa"""
    out, remendo = {"UVQCX0.eff": eff_var("UVQCAX", 0, False)}, {}
    lista = cancoes(saga)
    assert len(lista) <= 26
    todas = [f"UVQ36{'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i]}" for i in range(len(lista))]
    for i, (cancao, quem) in enumerate(lista.items(), 1):
        eu, longa = todas[i - 1], f"UVQCL{i}"
        out |= {f"{longa}.spl": alongada(saga.pega(cancao, SPL), cancao, longa), f"UVQCN{i}.eff": eff_var("UVQCAN", i, False), f"UVQCX{i}.eff": eff_var("UVQCAX", i, False)}
        out[f"{eu}.spl"] = magia([*(ef(321, rec=z, tempo=1) for z in todas), ef(251, rec=longa), agora(177, 0, 2, rec=f"UVQCX{i}")])
        for q in quem:
            remendo[q] = [agora(177, 0, 2, rec=f"UVQCN{i}"), agora(177, 0, 2, rec="UVQCX0")]
    return out, remendo


def roteiro_cancoes(saga, pessoas=tuple(f"Player{i}" for i in range(1, 7)), na_equipe=True):
    out = ""
    for i, q in enumerate(pessoas, 1):
        nome_ = q if na_equipe else f'"{q}"'
        for n in range(1, len(cancoes(saga)) + 1):
            r = f'"UVQ36T{i}","GLOBAL"'
            quem = f"NextTriggerObject({nome_})\n  "
            out += bloco([*([f"InParty({nome_})"] if na_equipe else []), f"!GlobalTimerNotExpired({r})", ligado(36).replace("{q}", nome_), f'{quem}Global("UVQCAN","LOCALS",{n})', f'{quem}!Global("UVQCAX","LOCALS",{n})'],
                         [f"SetGlobalTimer({r},1)", f'ActionOverride({nome_},ApplySpellRES("UVQ36{"ABCDEFGHIJKLMNOPQRSTUVWXYZ"[n - 1]}",Myself))'])
    return out


def melhoras():
    """{magia: (talento, variavel, valor, condicoes, efeitos)}: o que cresce com a pessoa, dado uma vez so. Modos: o teto e o bonus de ataque (TAC0 20 - k). Golpe Atordoante: um uso a cada 4 niveis"""
    out = {}
    for n in MODOS:
        for k in range(1, PONTOS + 1):
            out[f"UVQ{n:02d}U{k}"] = (n, f"UVQ{n:02d}U", k, [f"CheckStatLT({{q}},{21 - k},THAC0)"], [*([agora(172, rec=f"UVQ{n:02d}P{k - 1}")] if k > 1 else []), ef(171, rec=f"UVQ{n:02d}P{k}")])
    for k in range(1, 11):
        out[f"UVQ67U{'0123456789A'[k]}"] = (67, "UVQ67U", k, [f"LevelGT({{q}},{4 * k - 1})"], [ef(171, rec="UVQ67P")])
    return out


def mente(i, nome_):
    """Mente Escorregadia: uma chance por encanto, uma rodada depois de ele pegar. 1 = espera, 2 = ja tentou"""
    v, r = f'"UVQ58E{i}","GLOBAL"', f'"UVQ58T{i}","GLOBAL"'
    preso = f"StateCheck({nome_},STATE_CHARMED)"
    tem = ligado(58).replace("{q}", nome_)
    for gat, faz in (([f"Global({v},0)", tem, preso], [f"SetGlobal({v},1)", f"SetGlobalTimer({r},{RODADA})"]),
                     ([f"Global({v},1)", f"!GlobalTimerNotExpired({r})", preso], [f"SetGlobal({v},2)", f'ActionOverride({nome_},ApplySpellRES("UVQ58X",Myself))']),
                     ([f"GlobalGT({v},0)", f"!{preso}"], [f"SetGlobal({v},0)"])):
        yield gat, faz


def bloco(gatilhos, acoes):
    return "IF\n" + "".join(f"  {x}\n" for x in gatilhos) + "THEN\n  RESPONSE #100\n" + "".join(f"    {x}\n" for x in [*acoes, "Continue()"]) + "END\n\n"


def espelho():
    """leva a escolha gravada em cada pessoa para globais que a tela le: UVQE<vaga do retrato><talento> = grau. Uma vaga por segundo, para nao pesar"""
    out = bloco(['!GlobalTimerNotExpired("UVQGIRO","GLOBAL")'], ['SetGlobalTimer("UVQGIRO","GLOBAL",1)', 'IncrementGlobal("UVQVEZ","GLOBAL",1)'])
    out += bloco(['GlobalGT("UVQVEZ","GLOBAL",6)'], ['SetGlobal("UVQVEZ","GLOBAL",1)'])
    for i in range(1, 7):
        for n in sorted(TALENTOS):
            for grau in range(TALENTOS[n][1] + 1):
                la = f'"UVQE{i}{n:02d}","GLOBAL",{grau}'
                out += bloco([f'Global("UVQVEZ","GLOBAL",{i})', f"!Global({la})", f'NextTriggerObject(PartySlot{i})\n  Global("UVQ{n:02d}","LOCALS",{grau})'], [f"SetGlobal({la})"])
        # pedido novo: espera a vez de outra vaga e so entao, lida esta, da o pedido por entregue
        p = f'"UVQP{i}","GLOBAL"'
        out += bloco([f'Global("UVQVEZ","GLOBAL",{i % 6 + 1})', f"Global({p},1)"], [f"SetGlobal({p},2)"]) + bloco([f'Global("UVQVEZ","GLOBAL",{i})', f"Global({p},2)"], [f"SetGlobal({p},0)"])
    return out


def roteiro(pessoas=tuple(f"Player{i}" for i in range(1, 7)), na_equipe=True):
    """os blocos para o roteiro da campanha: um por pessoa e magia curta, uma vez por rodada"""
    out = ""
    for i, q in enumerate(pessoas, 1):
        nome_ = q if na_equipe else f'"{q}"'
        equipe = [f"InParty({nome_})"] if na_equipe else []
        for m, (n, gat, _) in ROTEIRO.items():
            relogio = f'"{m}{i}","GLOBAL"'
            gats = [*equipe, f"!GlobalTimerNotExpired({relogio})", ligado(n), *gat]
            out += bloco([x.replace("{q}", nome_) for x in gats], [f"SetGlobalTimer({relogio},{RODADA})", f'ActionOverride({nome_},ApplySpellRES("{m}",Myself))'])
        for m, (n, var, k, gat, _) in melhoras().items():
            relogio = f'"{var}{i}","GLOBAL"'  # um degrau por vez, na ordem
            gats = [*equipe, f"!GlobalTimerNotExpired({relogio})", ligado(n), f'NextTriggerObject({{q}})\n  Global("{var}","LOCALS",{k - 1})', *gat]
            out += bloco([x.replace("{q}", nome_) for x in gats], [f"SetGlobalTimer({relogio},1)", f'ActionOverride({nome_},ApplySpellRES("{m}",Myself))'])
        for gat, faz in mente(i, nome_):
            out += bloco([*equipe, *gat], faz)
    return out


# entram na saga e ainda nao tem magia: numero -> o que falta
FALTA = {}
FORA = {6, 8, 9, 31, 60, 61, 62, 63, 64, 66}  # decidido com prova ou pelo Rafael (DESENHO-TALENTOS.md do univo-core); no JSON ainda dizem "provar"


SEMPRE = 100_000_000  # segundos: 13 mil dias de jogo. Com prazo, a vida (18) fica como efeito; permanente (1, 4, 7 e 9) entra na base
NOME_ESTADO = "UVQ_DUREZA"


def estado_dureza(saga=None):
    """o estado de feitico que diz 'os pontos da Dureza estao na ficha': o que o 1360 ja registrou na SPLSTATE.IDS, ou o primeiro livre (o 1250 usa os ultimos)"""
    if saga is None:
        return 1
    linhas = [x.split() for x in saga.pega("SPLSTATE", 0x3F0).decode("latin1").splitlines()]
    postos = {x[1].upper(): int(x[0], 0) for x in linhas if len(x) > 1 and re.fullmatch(r"\d+|0x[0-9a-fA-F]+", x[0])}
    if NOME_ESTADO in postos:
        return postos[NOME_ESTADO]
    usados = {*postos.values(), *(p2 for n in saga.ov if n.endswith((".SPL", ".ITM")) for p2 in estados_postos(saga.ov[n].read_bytes()))}
    return next(n for n in range(1, 255) if n not in usados)


def estados_postos(b):
    """os estados que um feitico ou item poe (efeito 328), registrados ou nao"""
    if len(b) < 0x72 or b[:4] not in (b"SPL ", b"ITM "):
        return []
    o, = struct.unpack_from("<I", b, 0x6A)
    return [struct.unpack_from("<i", b, z + 8)[0] for z in range(o, len(b) - 47, 48) if struct.unpack_from("<H", b, z)[0] == 328]


def dureza(estado):
    """UVQ69V<grau>: 3 pontos por grau e o estado, com o mesmo prazo. A morte tira os dois; importar refaz a base e nao os toca"""
    todas = [f"UVQ69V{z}" for z in range(1, TALENTOS[69][1] + 1)]
    return {f"{m}.spl": magia([*(ef(321, rec=z, tempo=1) for z in todas), por(18, 3 * k, dura=SEMPRE), por(328, 0, estado, dura=SEMPRE, especial=1), agora(177, 0, 2, rec=f"{m}A")]) for k, m in enumerate(todas, 1)} \
        | {f"{m}A.eff": eff_var("UVQ69V", k, False) for k, m in enumerate(todas, 1)}


def roteiro_dureza(estado, pessoas=tuple(f"Player{i}" for i in range(1, 7)), na_equipe=True):
    """repoe a vida da Dureza em quem tem o talento e perdeu o efeito (entrou num jogo novo, morreu e voltou) e troca o grau quando ele sobe"""
    out = ""
    for i, q in enumerate(pessoas, 1):
        nome_ = q if na_equipe else f'"{q}"'
        for k in range(1, TALENTOS[69][1] + 1):
            r = f'"UVQ69T{i}","GLOBAL"'
            tem = [*([f"InParty({nome_})"] if na_equipe else []), f"!GlobalTimerNotExpired({r})", f'NextTriggerObject({nome_})\n  Global("UVQ69","LOCALS",{k})', f"!StateCheck({nome_},STATE_REALLY_DEAD)"]
            out += bloco([*tem, "OR(2)", f"!CheckSpellState({nome_},{estado})", f'NextTriggerObject({nome_})\n  !Global("UVQ69V","LOCALS",{k})'],
                         [f"SetGlobalTimer({r},{RODADA})", f'ActionOverride({nome_},ApplySpellRES("UVQ69V{k}",Myself))'])
    return out


def nome(n, grau):
    return f"UVQ{n:02d}{grau}"


def arquivos(saga=None, iwd2=None):
    """{nome.ext: bytes}. As formas novas so saem com os dois jogos abertos"""
    out = {f"{n}.eff": b for n, b in EFFS.items()}
    out |= {f"{m}.spl": magia([ef(321, rec=m, tempo=1), *efs]) for m, (_, _, efs) in ROTEIRO.items()}
    out |= {f"{m}.spl": magia(efs) for m, efs in AJUDA.items()}
    out |= {f"{m}.spl": magia(efs, icone, 4) for m, (_, _, icone, efs) in PODERES.items()}
    ms, listas = modos()
    out |= {f"{m}.spl": magia(efs, icone, 4, alvo) for m, (_, _, icone, efs, alvo) in ms.items()} | {f"{m}.2da": b.encode() for m, b in listas.items()}
    for m, (_, var, k, _, efs) in melhoras().items():
        antes = [z for z, (_, v, q, _, _) in melhoras().items() if v == var and q < k]
        out[f"{m}A.eff"], out[f"{m}F.eff"] = eff_var(var, k, False), eff_var(var, k, True)
        out[f"{m}.spl"] = magia([*(ef(321, rec=z, tempo=1) for z in antes), *efs, agora(177, 0, 2, rec=f"{m}A"), ef(177, 0, 2, rec=f"{m}F")])
    for n, (_, graus, _, _, faz, *extra) in TALENTOS.items():
        var = f"UVQ{n:02d}"
        for g in range(1, graus + 1):
            eu = nome(n, g)
            out[f"{eu}A.eff"], out[f"{eu}F.eff"] = eff_var(var, g, False), eff_var(var, g, True)
            tira = [ef(321, rec=nome(n, z), tempo=1) for z in range(1, graus + 1)]
            out[f"{eu}.spl"] = magia([*tira, *faz(g), agora(177, 0, 2, rec=f"{eu}A"), ef(177, 0, 2, rec=f"{eu}F")])
        for x, efs in (extra[0] if extra else {}).items():
            out[f"{x}.spl"] = magia(efs)
    out |= dureza(estado_dureza(saga))
    out["UVQ21P.spl"], listas = forma_extra()
    out |= {f"{m}.2da": b.encode() for m, b in listas.items()}
    return out | ({**formas_novas(saga, iwd2), **das_cancoes(saga)[0]} if saga else {})


def textos():
    """{magia: (nome, texto)} dos poderes que aparecem na tela, para o tp2"""
    return {m: (rotulo, TALENTOS[n][3]) for m, (rotulo, n, *_) in {**PODERES, **modos()[0], **{"UVQ21P": (TALENTOS[21][0], 21), "UVQ73P": (TALENTOS[73][0], 73), "UVQ74P": (TALENTOS[74][0], 74)}}.items()}


# FEATCLAS.2DA do Icewind Dale 2: em que niveis a classe da um talento a mais (1 e pares; 1 e multiplos de 5; de 10 a 28, de 3 em 3), lidos do jogo comprado
EXTRA = {"FIGHTER": [1, *range(2, 31, 2)], "MAGE": [1, *range(5, 31, 5)], "THIEF": [*range(10, 29, 3)]}


# o que a tela precisa para julgar requisito, das tabelas da saga: numero da classe -> niveis por ponto de TAC0 (THAC0.2DA) e o nivel em que ela lanca o 1o e o 4o circulo (MXSPL*.2DA)
CLASSES = {"MAGE": 1, "FIGHTER": 2, "CLERIC": 3, "THIEF": 4, "BARD": 5, "PALADIN": 6, "DRUID": 11, "RANGER": 12, "SORCERER": 19, "MONK": 20, "SHAMAN": 21}
CIRCULOS = {1: {1: 1, 4: 7}, 3: {1: 1, 4: 7}, 11: {1: 1, 4: 7}, 5: {1: 2, 4: 10}, 19: {1: 1, 4: 8}, 6: {1: 9, 4: 15}, 12: {1: 8, 4: 17}, 21: {1: 1, 4: 8}}
DIVINAS = [3, 6, 11, 12, 21]
RACAS = {"HUMAN": 1, "ELF": 2, "HALF_ELF": 3, "DWARF": 4, "HALFLING": 5, "GNOME": 6, "HALFORC": 7}
TAC0 = {1: 3, 19: 3, 4: 2, 5: 2, 3: 1.5, 11: 1.5, 21: 1.5, 2: 1, 6: 1, 12: 1, 20: 1}  # niveis para melhorar 1 ponto
TETO_TAC0 = {1: 13, 19: 13, 4: 10, 5: 10, 3: 6, 11: 6, 21: 6, 2: 0, 6: 0, 12: 0, 20: 0}


def tac0(classe, nivel):
    return max(TETO_TAC0[classe], 20 - int((nivel - 1) / TAC0[classe]))


def lua_texto(v):
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {lua_texto(x)}" if isinstance(k, str) else f"[{k}] = {lua_texto(x)}" for k, x in v.items()) + " }"
    if isinstance(v, (list, tuple)):
        return "{ " + ", ".join(map(lua_texto, v)) + " }"
    return "true" if v is True else str(v) if isinstance(v, int) else json.dumps(v, ensure_ascii=False)


def dados_lua():
    """M_UVTALD.lua: os talentos em ordem alfabetica, com requisito e texto, e os niveis que dao um a mais"""
    import unicodedata  # noqa: PLC0415
    ordem = sorted(TALENTOS, key=lambda n: unicodedata.normalize("NFD", TALENTOS[n][0]).encode("ascii", "ignore").lower())
    linhas = [f"  {{ n = {n}, nome = {lua_texto(TALENTOS[n][0])}, graus = {TALENTOS[n][1]}, req = {lua_texto(TALENTOS[n][2])}, texto = {lua_texto(TALENTOS[n][3])} }}," for n in ordem]
    return "-- gerado por ferramentas/gerar_talentos.py\nuvTal = {\n" + "\n".join(linhas) + f"\n}}\nuvTalExtra = {lua_texto({CLASSES[c]: n for c, n in EXTRA.items()})}\nuvTalClasse = {lua_texto(CLASSES)}\nuvTalRaca = {lua_texto(RACAS)}\n" \
        + f"uvTalCirculo = {lua_texto(CIRCULOS)}\nuvTalDivina = {lua_texto({c: True for c in DIVINAS})}\nuvTalTac0 = {lua_texto({c: [tac0(c, n) for n in range(1, 41)] for c in TAC0})}\n"


def sem_destino():
    """talentos que o documento manda entrar e que nao estao nem feitos, nem na falta, nem fora"""
    d = json.loads(DECISOES.read_text(encoding="utf-8"))["talentos"]
    return sorted(int(n) for n, (destino, _) in d.items() if destino in ("sim", "provar") and int(n) not in {*TALENTOS, *FALTA, *FORA})


def abrir(jogo):
    from chave_jogo import K  # noqa: PLC0415
    from magias_iwd2 import JogoIwd2  # noqa: PLC0415
    return K(jogo), JogoIwd2(RAIZ / "Icewind Dale 2")


def montar(destino, jogo=None):
    destino.mkdir(parents=True, exist_ok=True)
    todos = arquivos(*(abrir(jogo) if jogo else ()))
    for n, b in todos.items():
        (destino / n).write_bytes(b)
    return len(todos)


def fala(t):
    assert "~" not in t and "%" not in t
    return f"~{t}~"


def mod(jogo):
    """o que o componente 1360 le: univo_eet/talentos na pasta do jogo (arquivos, nomes e cancoes, roteiro e a tabela da tela)"""
    pasta = jogo / "univo_eet" / "talentos"
    shutil.rmtree(pasta, ignore_errors=True)
    import gerar_pericias as gp  # noqa: PLC0415  ela usa as pecas daqui
    n = montar(pasta / "arquivos", jogo)
    import conversas_pericia  # noqa: PLC0415
    conversas, _, sobra = conversas_pericia.tudo(jogo)
    if sobra:
        raise SystemExit(f"conversa do Icewind Dale 2 sem par, ver conversas_pericia.py: {sobra[:3]}")
    (pasta / "pericias").mkdir()
    for onde, quais in (("pericias", gp.arquivos()), ("arquivos", conversas)):  # as pericias vao num .bif: soltas, a instalacao levava 100 s em vez de 33
        for x, b in quais.items():
            (pasta / onde / x).write_bytes(b)
            n += 1
    saga = abrir(jogo)[0]
    nomes = "".join(f"COPY_EXISTING ~{m}.spl~ ~override~ SAY 0x08 {fala(a)} SAY 0x50 {fala(b)}\n" for m, (a, b) in textos().items())
    cancao = {q: efs[0][20:28].split(b"\0")[0].decode() for q, efs in das_cancoes(saga)[1].items()}
    nomes += "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_cancao BEGIN " + " ".join(f"~{q}~ => ~{e}~" for q, e in cancao.items()) + " END\n"
    nomes += f"APPEND ~splstate.ids~ ~{estado_dureza(saga)} {NOME_ESTADO}~ UNLESS ~{NOME_ESTADO}~\n"
    (pasta / "nomes.tpa").write_text(nomes, encoding="utf-8")
    (pasta / "roteiro.baf").write_text(espelho() + gp.espelho() + roteiro() + roteiro_dureza(estado_dureza(saga)) + roteiro_cancoes(saga), encoding="utf-8")
    (pasta / "m_uvtald.lua").write_text(dados_lua() + gp.dados_lua(), encoding="utf-8")
    return n


def sem_nome(b):
    """a magia sem os numeros do nome e do texto, que o instalador da"""
    return b[:8] + b[0x10:0x50] + b[0x58:]


def conferir(jogo, com_formas=True):
    tem = {f.name.lower(): f for f in (jogo / "override").iterdir()}
    falhas, com_nome = [], textos()
    import gerar_pericias as gp  # noqa: PLC0415
    if com_formas:
        k = abrir(jogo)[0]
        for n, b in gp.arquivos().items():
            nome_, ext = n.split(".")
            try:
                x = tem[n.lower()].read_bytes() if n.lower() in tem else k.ler(nome_, {"spl": SPL, "eff": EFF}[ext])
            except KeyError:
                x = None
            if x != b:
                falhas.append(f"{n}: {'falta' if x is None else 'difere do gerador'}")
    todos = arquivos(*(abrir(jogo) if com_formas else ()))
    for n, b in todos.items():
        if n.lower() not in tem:
            falhas.append(f"{n}: falta")
            continue
        x, m = tem[n.lower()].read_bytes(), n.split(".")[0]
        if n.endswith(".spl") and m in com_nome:
            if min(struct.unpack_from("<i", x, o)[0] for o in (0x08, 0x50)) <= 0:
                falhas.append(f"{n}: sem nome ou sem texto")
            x, b = sem_nome(x), sem_nome(b)
        if x != b:
            falhas.append(f"{n}: difere do gerador")
    return falhas


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("listar", "roteiro", "montar", "mod", "conferir"))
    p.add_argument("onde", type=Path, nargs="?")
    p.add_argument("--jogo", type=Path)
    a = p.parse_args(argv)
    if a.acao == "listar":
        for n, (rotulo, graus, req, texto, *_) in sorted(TALENTOS.items()):
            print(f"{n:2} {rotulo}{f' (até {graus} vezes)' if graus > 1 else ''}: {texto} Requisito: {json.dumps(req, ensure_ascii=False) if req else 'nenhum'}")
        print(f"{len(TALENTOS)} feitos; faltam {len(FALTA)}:", "; ".join(f"{n} ({z})" for n, z in sorted(FALTA.items())))
        return int(bool(sem_destino()))
    if a.acao == "roteiro":
        print(espelho() + roteiro() + (roteiro_cancoes(abrir(a.jogo)[0]) if a.jogo else ""), end="")
        return 0
    if a.onde is None:
        p.error("falta a pasta")
    if a.acao == "montar":
        print(f"{montar(a.onde, a.jogo)} arquivos em {a.onde}" + ("" if a.jogo else "; SEM a pantera e o monte trepidante: falta --jogo"))
        return 0
    if a.acao == "mod":
        print(f"{mod(a.onde)} arquivos em {a.onde}/univo_eet/talentos")
        return 0
    falhas = conferir(a.onde)
    print("\n".join(falhas) or f"{len(TALENTOS)} talentos iguais ao gerador")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""gerar_talentos.py - P89: as magias que dao os talentos do Icewind Dale 2 a uma pessoa da saga (univo-core, 25/12/2026).

gerar_talentos.py listar | roteiro | montar DESTINO | conferir JOGO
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
import struct
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DECISOES = RAIZ / "docs/talentos-iwd2.json"
SPL, EFF = 0x3EE, 0x3F8
RODADA = 6
MORTE, SOPRO, FEITICO, VARINHA, POLIMORFIA = 33, 36, 37, 34, 35  # efeitos que melhoram cada salvamento
SALVA_MORTE = 4  # bit do salvamento contra morte num efeito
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


def magia(efeitos):
    """magia muda, sem icone nem animacao, de uma forma so, para quem a recebe"""
    b = bytearray(0x9A)
    b[:8] = b"SPL V1  "
    for o in (0x08, 0x0C, 0x50, 0x54):
        struct.pack_into("<i", b, o, -1)
    struct.pack_into("<H", b, 0x1C, 4)  # inata
    struct.pack_into("<I", b, 0x34, 1)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x9A)
    struct.pack_into("<BBH", b, 0x72, 1, 4, 0)
    b[0x72 + 0x0C] = 5  # alvo: quem lanca
    struct.pack_into("<HHH", b, 0x72 + 0x0E, 1, 1, 0)
    struct.pack_into("<H", b, 0x72 + 0x1E, len(efeitos))
    struct.pack_into("<H", b, 0x72 + 0x26, 1)
    return bytes(b) + b"".join(efeitos)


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
    37: ("Sorte dos Heróis", 1, {"raca": ["HUMAN"]}, "+1 em todos os salvamentos.", lambda g: [ef(op, 1) for op in (MORTE, VARINHA, POLIMORFIA, SOPRO, FEITICO)]),
    48: ("Tiro Preciso", 1, {}, "Atirar com um inimigo encostado custa 4 pontos de acerto em vez de 8.", lambda g: []),
    49: ("Tiro Rápido", 1, {"atributo": {"DEX": 13}}, "Com arma de longe na mão: 1 ataque a mais por rodada e -2 no acerto.", lambda g: []),
    50: ("Resistir a Veneno", 1, {"raca": ["DWARF", "HALFORC"], "so_nivel_1": True}, "+20% de resistência a dano de veneno.", lambda g: [ef(173, 20)]),
    51: ("Herdeiro das Tempestades", 1, {"magia": 4}, "+25% de resistência a eletricidade. Todo dano elétrico que a pessoa causa aumenta 20%.", lambda g: elemento((29,), RAIO)),
    59: ("Sangue de Serpente", 1, {"raca": ["HUMAN"], "so_nivel_1": True}, "+1 no salvamento contra sopro e +10% de resistência a dano de veneno.", lambda g: [ef(SOPRO, 1), ef(173, 10)]),
    65: ("Espírito da Chama", 1, {"magia": 4}, "+25% de resistência a fogo. Todo dano de fogo que a pessoa causa aumenta 20%.", lambda g: elemento((30, 84), FOGO)),
    69: ("Dureza", 5, {}, "+3 pontos de vida. Pode ser escolhido até cinco vezes.", lambda g: [ef(18, 3)]),  # a vida entra na ficha de base e o 321 nao a tira: cada grau da so os seus 3
    70: ("Combate com Duas Armas", 1, {}, "Com uma arma em cada mão, tira até 2 pontos da penalidade de cada mão.", lambda g: []),
    71: ("Acuidade com Arma", 1, {"tac0": 19, "proficiencia": ["ADAGA", "ESPADA_CURTA"]}, "Com adaga ou espada curta, a Destreza vale no acerto no lugar da Força, quando for melhor.", lambda g: []),
}
EFFS = {"UVQ71M": eff_proprio(54, 1)}
CURTA = RODADA + 1  # a magia do roteiro dura um segundo a mais que a volta dele
DUAS = "WeaponCanDamage({q},OFFHAND)"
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
    "UVQ48X": (48, ["IsWeaponRanged({q})", "Range(NearestEnemyOf({q}),4)"], [por(167, 4, dura=CURTA)]),
    "UVQ49X": (49, ["IsWeaponRanged({q})"], [por(1, 1, dura=CURTA), por(167, -2, dura=CURTA)]),
    "UVQ01A": (1, [DUAS, "!" + ESTRELAS % 2], [por(305, 4, dura=CURTA)]),
    "UVQ01B": (1, [DUAS, ESTRELAS % 2], [por(305, 2, dura=CURTA)]),
    "UVQ70A": (70, [DUAS, "!" + ESTRELAS % 1], [por(305, 2, dura=CURTA), por(306, 2, dura=CURTA)]),
    "UVQ70B": (70, [DUAS, ESTRELAS % 1, ligado(1, False)], [por(305, 2, dura=CURTA)]),  # com duas estrelas, a Ambidestria sozinha ja zera a pena
    **{f"UVQ71{z}": (71, gat, [ef(183, 0, tipo, "UVQ71M", tempo=0, dura=CURTA) for tipo in (ADAGA, ESPADA_CURTA)]) for z, gat in degraus()},
}


def roteiro(pessoas=tuple(f"Player{i}" for i in range(1, 7)), na_equipe=True):
    """os blocos para o roteiro da campanha: um por pessoa e magia curta, uma vez por rodada"""
    out = ""
    for i, q in enumerate(pessoas, 1):
        nome_ = q if na_equipe else f'"{q}"'
        for m, (n, gat, _) in ROTEIRO.items():
            relogio = f'"{m}{i}","GLOBAL"'
            linhas = [*([f"InParty({nome_})"] if na_equipe else []), f"!GlobalTimerNotExpired({relogio})", ligado(n), *gat]
            out += "IF\n" + "".join(f"  {x}\n" for x in linhas).replace("{q}", nome_)
            out += f'THEN\n  RESPONSE #100\n    SetGlobalTimer({relogio},{RODADA})\n    ActionOverride({nome_},ApplySpellRES("{m}",Myself))\n    Continue()\nEND\n\n'
    return out


# entram na saga e ainda nao tem magia: numero -> o que falta
FALTA = {
    17: "veneno na arma, 1 por dia", 19: "modo que liga e desliga", 20: "uso a mais por dia", 21: "uso a mais por dia", 22: "uso a mais por dia", 36: "uma cancao mais longa para cada kit de bardo",
    45: "1 por dia", 47: "modo que liga e desliga", 58: "o original da UMA segunda chance; o efeito repetido daria varias",
    67: "soco que atordoa", 68: "Vocalizacao permanente", 72: "forma nova", 73: "forma nova", 74: "forma nova",
}
FORA = {6, 8, 9, 31, 60, 61, 62, 63, 64, 66}  # decidido com prova ou pelo Rafael (DESENHO-TALENTOS.md do univo-core); no JSON ainda dizem "provar"


def nome(n, grau):
    return f"UVQ{n:02d}{grau}"


def arquivos():
    """{nome.ext: bytes}"""
    out = {f"{n}.eff": b for n, b in EFFS.items()}
    out |= {f"{m}.spl": magia([ef(321, rec=m, tempo=1), *efs]) for m, (_, _, efs) in ROTEIRO.items()}
    for n, (_, graus, _, _, faz, *extra) in TALENTOS.items():
        var = f"UVQ{n:02d}"
        for g in range(1, graus + 1):
            eu = nome(n, g)
            out[f"{eu}A.eff"], out[f"{eu}F.eff"] = eff_var(var, g, False), eff_var(var, g, True)
            tira = [ef(321, rec=nome(n, z), tempo=1) for z in range(1, graus + 1)]
            out[f"{eu}.spl"] = magia([*tira, *faz(g), agora(177, 0, 2, rec=f"{eu}A"), ef(177, 0, 2, rec=f"{eu}F")])
        for x, efs in (extra[0] if extra else {}).items():
            out[f"{x}.spl"] = magia(efs)
    return out


def sem_destino():
    """talentos que o documento manda entrar e que nao estao nem feitos, nem na falta, nem fora"""
    d = json.loads(DECISOES.read_text(encoding="utf-8"))["talentos"]
    return sorted(int(n) for n, (destino, _) in d.items() if destino in ("sim", "provar") and int(n) not in {*TALENTOS, *FALTA, *FORA})


def montar(destino):
    destino.mkdir(parents=True, exist_ok=True)
    for n, b in arquivos().items():
        (destino / n).write_bytes(b)
    return len(arquivos())


def conferir(jogo):
    tem = {f.name.lower(): f for f in (jogo / "override").iterdir()}
    return [f"{n}: {'falta' if n.lower() not in tem else 'difere do gerador'}" for n, b in arquivos().items() if n.lower() not in tem or tem[n.lower()].read_bytes() != b]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("listar", "roteiro", "montar", "conferir"))
    p.add_argument("onde", type=Path, nargs="?")
    a = p.parse_args(argv)
    if a.acao == "listar":
        for n, (rotulo, graus, req, texto, *_) in sorted(TALENTOS.items()):
            print(f"{n:2} {rotulo}{f' (até {graus} vezes)' if graus > 1 else ''}: {texto} Requisito: {json.dumps(req, ensure_ascii=False) if req else 'nenhum'}")
        print(f"{len(TALENTOS)} feitos; faltam {len(FALTA)}:", "; ".join(f"{n} ({z})" for n, z in sorted(FALTA.items())))
        return int(bool(sem_destino()))
    if a.acao == "roteiro":
        print(roteiro(), end="")
        return 0
    if a.onde is None:
        p.error("falta a pasta")
    if a.acao == "montar":
        print(f"{montar(a.onde)} arquivos em {a.onde}")
        return 0
    falhas = conferir(a.onde)
    print("\n".join(falhas) or f"{len(TALENTOS)} talentos iguais ao gerador")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())

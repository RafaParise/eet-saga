#!/usr/bin/env python3
"""gerar_racas.py - P111, P112 e P318: as doze racas do Complete Book of Humanoids na criacao de personagem (componente 2 do univo_aparencia).

gerar_racas.py montar JOGO | instalar JOGO [--aplicar] | tirar JOGO [--aplicar] | conferir JOGO     sem --aplicar so diz o que faria
Os numeros saem de docs/racas-jogaveis.json, nenhum fica escrito aqui. O motor so conhece sete racas na criacao: as novas entram na MESMA lista como humano (sem ajuste nem dual),
e, quando a pessoa chega ao jogo, a fila da janela de aparencia entrega a raca verdadeira, os atributos, a vida, a classe de armadura e os poderes (m_uvraca.lua). Vale para a equipe inteira.
"""
import argparse
import collections
import json
import re
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_racas  # noqa: E402
import gerar_aparencias as g  # noqa: E402
import iwd2_ui  # noqa: E402
import poderes_racas as pr  # noqa: E402
from chave_jogo import K  # noqa: E402

DADOS = Path(__file__).resolve().parent.parent / "docs" / "racas-jogaveis.json"
SPL, IDS, DOISDA, BCS, EFF, PRO = 0x3EE, 0x3F0, 0x3F4, 0x3EF, 0x3F8, 0x3FD
# raca: (sigla das magias, numero em RACE.IDS, nome em RACETEXT, corpo em gerar_aparencias.RACAS, cor de pele rgb). O texto mora em docs/fichas-racas.json
RACAS = {
    "orc": ("ORC", 143, "ORC", (104, 128, 60)),
    "goblin": ("GOB", 161, "GOBLIN", (120, 140, 70)),
    "hobgoblin": ("HOB", 111, "HOBGOBLIN", (150, 90, 60)),
    "kobold": ("KOB", 112, "KOBOLD", (125, 75, 45)),
    "gnoll": ("GNO", 110, "GNOLL", (130, 125, 85)),
    "bugbear": ("BUG", 165, "BUGBEAR", (150, 110, 60)),
    "meio-ogro": ("MOG", 188, "HALF_OGRE", (165, 130, 90)),
    "ogro": ("OGR", 113, "OGRE", (165, 140, 70)),
    "ogro mago": ("OGM", 192, "OGRE_MAGE", (80, 110, 160)),
    "pixie": ("PIX", 120, "FAIRY", (232, 186, 150)),
    "homem-lagarto": ("LAG", 162, "LIZARDMAN", (72, 112, 48)),
    "minotauro": ("MIN", 171, "MINOTAUR", (124, 84, 54)),
}
SEM_ROTULO = {"Atributos", "Limites de atributo", "Infravisão", "Tamanho grande", "Jeito para ladrão"}  # a regra ja diz o que e
ROTULO = {"ogro mago": "Ogro mago", "meio-ogro": "Meio-ogro"}
CLASSES = {"guerreiro": 2, "patrulheiro": 12, "clerigo": 3, "ladrao": 4, "xama": 21, "mago": 1, "guerreiro/mago": 7, "guerreiro/clerigo": 8, "guerreiro/ladrao": 9, "guerreiro/mago/ladrao": 10, "mago/ladrao": 13, "clerigo/ladrao": 15}
ACENTO = {"clerigo": "clérigo", "ladrao": "ladrão", "xama": "xamã"}
SEM_MOTOR = {"guerreiro/xama", "xama/ladrao"}  # multiclasse que o jogo nao tem
COM_LADRAO = {4, 9, 10, 13, 15}
ATRIBUTO = (44, 15, 10, 19, 49, 6)  # efeito de cada um, na ordem do livro e da tela: FOR DES CON INT SAB CAR
LADRAO = (92, 90, 91, 59, 275)  # bolsos, fechaduras, armadilhas, furtividade, esconder; ouvir, escalar e ler o jogo nao tem
NOME_LADRAO = ("furtar bolsos", "abrir fechaduras", "achar armadilhas", "mover-se em silêncio", "esconder-se")
ANAO, GNOMO = 4, 6
SOL = ("orc", "goblin", "kobold")
TEXTOS = ("RACETEXT", "BGRACTXT", "SODRACE")  # cada campanha le a sua (coluna RACETEXT de CAMPAIGN.2DA)
CAMPANHAS = ("baldur", "baldur25", "bdbaldur")
# poderes do ogro mago: nivel -> [(magia nova, magia do jogo, a vontade)]; o voo e a metamorfose em bipede o motor nao tem
PODERES = {1: [("UVOGAS", "BDGASFOR", False)], 2: [("UVOINV", "SPWI206", True), ("UVOENC", "SPWI104", False)], 3: [("UVOSON", "SPWI116", False)], 4: [("UVOESC", "SPWI228", True)], 5: [("UVOCON", "SPWI503", False)]}


# P318: {raca: [(magia nova, magia do jogo, a vontade)]} que a pessoa ja nasce sabendo, uma vez por dia; a pixie e invisivel por natureza no livro, e aqui uma vez por dia (P341)
NATOS = {"ogro mago": PODERES[1], "pixie": [("UVPINV", "SPWI206", False), ("UVPTEN", "SPPR209", False), ("UVPCON", "SPWI401", False), ("UVPDIS", "SPWI302", False)]}
# ataque natural: raca -> (sigla de 6 letras: S saca, R recolhe, a arma tem o mesmo nome do S; ataques, dados, faces, dano 2 = esmaga 3 = corta; icone; nome, nome de recolher, texto)
NATURAL = {"homem-lagarto": ("UVLGAR", 3, 1, 4, 3, "SPIN155B", "Garras e cauda", "Recolher as garras",
                             "O homem-lagarto larga a arma da mão e luta com as garras e a cauda: três ataques por rodada, cada um com 1d4 de dano cortante. O bônus de Força vale. Fica assim até recolher as garras."),
           "minotauro": ("UVTCAB", 1, 2, 6, 2, "UVTCABB", "Cabeçada", "Parar de usar os chifres",
                         "O minotauro abaixa a cabeça e luta com os chifres: um ataque por rodada, com 2d6 de dano de esmagamento. O bônus de Força vale. Fica assim até a pessoa mandar parar.")}


def natos(nome):
    """os poderes prontos na ficha de quem acaba de nascer, em ordem"""
    return sorted([m for m, _, _ in NATOS.get(nome, ())] + ([NATURAL[nome][0] + "S"] if nome in NATURAL else []) + pr.ao_nascer(nome))


def natos_ate(nome, nivel):
    """os poderes prontos na ficha de quem chegou a este nivel: o ogro mago ganha um por nivel ate o 5, e os botoes de raca um uso no 9 e no 17"""
    sobe = [m for n, ps in PODERES.items() if 1 < n <= nivel for m, _, _ in ps] if nome == "ogro mago" else []
    base = list(natos(nome))
    for x in pr.ao_nascer(nome):
        base.remove(x)
    return sorted(base + sobe + pr.ate(nome, nivel))


def dados():
    return json.loads(DADOS.read_text(encoding="utf-8"))["racas"]


def efeito(op, p1=0, p2=0, timing=9, dur=0, res=b"", especial=0):
    return struct.pack("<HBBiiBBIBB8sIIiii", op, 2, 1, p1, p2, timing, 2, dur, 100, 0, res, 0, 0, 0, 0, especial)


def magia(efeitos):
    """magia muda, sem icone, que so carrega efeitos para quem a recebe"""
    b = bytearray(g.magia(0, 0)[:0x9A])
    struct.pack_into("<H", b, 0x72 + 0x1E, len(efeitos))
    return bytes(b) + b"".join(efeitos)


def grande(r):
    return any("criatura grande" in x for x in r["outros"])


def da_raca(nome, r):
    """os efeitos fixos da raca (fora os atributos, que dependem da rolagem)"""
    out = [efeito(72, RACAS[nome][1], 2, timing=1)]
    if r["vida_nivel_1"]:
        out.append(efeito(18, r["vida_nivel_1"]))
    if r["ca"] < 10:
        out.append(efeito(0, r["ca"], 16))
    if any("infravisao" in x for x in r["outros"]):
        out.append(efeito(63))
    if nome in ("ogro", "meio-ogro"):
        out += [efeito(178, GNOMO, 4, especial=-4), efeito(178, ANAO, 4, especial=-4 if nome == "ogro" else -2)]
    if nome == "ogro mago":
        out.append(efeito(104, 50, 2))
    if nome == "pixie":
        out.append(efeito(104, 50, 2))
    if nome == "minotauro":
        out += [efeito(101, 0, 213), efeito(23, 3)]
    out += [efeito(171, res=m.encode()) for m in natos(nome)]
    if nome == "orc":
        out.append(efeito(326, 0, 0, timing=1, res=pr.ORC.encode()))
    if grande(r):  # SRD 3.5, Size Modifiers: -1 no ataque e na armadura; o componente 2540 poe o mesmo nos jogos ja montados. O dano contra grandes e o 2110, pela raca
        out += [efeito(278, -1), efeito(0, -1)]
    if nome == "kobold":  # SRD 3.5, Monsters, Kobold: "+1 natural armor bonus". Sem isso perdia em tudo para o meio-elfo do bosque (juiz_racas.py). O 2460 poe o mesmo nos jogos ja montados
        out.append(efeito(0, 1))
    return out


def do_ladrao(r):
    return [efeito(op, v) for op, v in zip(LADRAO, r["ladrao"]) if v]


def inata(b, nova, velha, vontade):
    """a magia do jogo em poder de nascenca; a vontade = ao usar, tira o que sobrou e devolve um"""
    b = bytearray(b)
    struct.pack_into("<H", b, 0x1C, 4)
    struct.pack_into("<I", b, 0x1E, 0)
    struct.pack_into("<I", b, 0x34, 1)
    ho, hn, fo = struct.unpack_from("<IHI", b, 0x64)
    habs, efs = [bytearray(b[ho + 40 * i:ho + 40 * i + 40]) for i in range(hn)], []
    globais = struct.unpack_from("<HH", b, 0x6E)
    glob = [bytes(b[fo + 48 * (globais[0] + i):fo + 48 * (globais[0] + i) + 48]) for i in range(globais[1])]
    for h in habs:
        n, p = struct.unpack_from("<HH", h, 0x1E)
        meus = [bytearray(b[fo + 48 * (p + i):fo + 48 * (p + i) + 48]) for i in range(n)]
        for e in meus:
            if e[0x14:0x1C].split(b"\0")[0].upper() == velha.encode():
                e[0x14:0x1C] = nova.encode().ljust(8, b"\0")
            if nova == "UVOCON" and struct.unpack_from("<H", e)[0] == 12:  # 8d8 do livro
                struct.pack_into("<i", e, 4, 0)
                struct.pack_into("<II", e, 0x1C, 8, 8)
        if vontade:
            meus = [bytearray(efeito(172, res=nova.encode(), timing=1)), bytearray(efeito(171, res=nova.encode(), timing=1))] + meus
            for e in meus[:2]:
                e[2] = 1  # quem lanca
        h[2] = 4
        struct.pack_into("<HH", h, 0x1E, len(meus), len(glob) + len(efs))
        efs += meus
    struct.pack_into("<IHIHH", b, 0x64, 0x72, hn, 0x72 + 40 * hn, 0, len(glob))
    return bytes(b[:0x72]) + b"".join(map(bytes, habs)) + b"".join(glob) + b"".join(map(bytes, efs))


GASOSA = ("Forma Gasosa\n\nTipo: poder especial\nAlcance: Pessoal\nDuração: 3 rodadas\nTempo de Lançamento: 1\nÁrea de Efeito: O próprio personagem\nJogada de Salvamento: Nenhuma\n\n"
          "O corpo vira névoa. Enquanto dura, armas cortantes, perfurantes, de esmagamento e projéteis não ferem o personagem, nem ácido, frio, veneno ou dano mágico. Fogo e eletricidade ferem normalmente.")


def da_nevoa(b):
    """a forma gasosa do livro (como a pocao) nao cura: a do Dragonspear, de onde ela e copiada, devolve 13 pontos de vida por segundo (234 no nivel 1; 30/12/2026). O efeito 98 vira o de icone repetido, que nao faz nada"""
    b = bytearray(b)
    fo, = struct.unpack_from("<I", b, 0x6A)
    icone = next(bytes(b[o:o + 48]) for o in range(fo, len(b), 48) if struct.unpack_from("<H", b, o)[0] == 142)
    cura = [o for o in range(fo, len(b), 48) if struct.unpack_from("<H", b, o)[0] == 98]
    assert cura, "a Forma Gasosa do jogo mudou: nao tem mais a cura"
    for o in cura:
        b[o:o + 48] = icone
    return bytes(b)


def da_pixie(nova, b):
    """a confusao sai pelo toque, numa pessoa so; o dissipar vale como o de um mago de 8o nivel"""
    b = bytearray(b)
    ho, hn, fo = struct.unpack_from("<IHI", b, 0x64)
    if nova == "UVPCON":  # so a habilidade do nivel mais baixo: alvo criatura, alcance de toque, sem projetil de area
        n, p = struct.unpack_from("<HH", b, ho + 0x1E)
        cp, cn = struct.unpack_from("<HH", b, 0x6E)  # efeitos de quem conjura (o brilho da escola, posto por outro componente): ficam, na frente
        assert hn > 1
        b = b[:ho + 40] + b[fo + 48 * cp:fo + 48 * (cp + cn)] + b[fo + 48 * p:fo + 48 * (p + n)]
        struct.pack_into("<HIHH", b, 0x68, 1, ho + 40, 0, cn)
        struct.pack_into("<H", b, ho + 0x20, cn)
        b[ho + 0xC] = 1
        struct.pack_into("<H", b, ho + 0xE, 1)
        struct.pack_into("<H", b, ho + 0x26, 1)
    if nova == "UVPDIS":
        certos = 0
        for o in range(fo, len(b), 48):
            if struct.unpack_from("<H", b, o)[0] == 58:
                alto = struct.unpack_from("<i", b, o + 8)[0] & ~0xFFFF
                struct.pack_into("<ii", b, o + 4, 8, alto | 2)
                certos += 1
        assert certos, "Dissipar Magia sem o efeito 58"
    return bytes(b)


def do_natural(nome):
    """{nome do arquivo: bytes}: saca (entrega a arma e o botao de recolher), recolhe (tira a arma e devolve o botao de sacar) e a arma"""
    cod, ataques, dados_, faces, dano, icone, *_ = NATURAL[nome]
    def botao(eu, outro, op):
        b = bytearray(magia([efeito(172, res=eu.encode(), timing=1), efeito(op, 1 if op == 111 else 0, res=(cod + "S").encode(), timing=4 if op == 111 else 1), efeito(171, res=outro.encode(), timing=1)]))
        for i in range(3):
            b[0x9A + 48 * i + 2] = 1  # quem lanca
        b[0x3A:0x42] = b[0x76:0x7E] = icone.lower().encode().ljust(8, b"\0")
        struct.pack_into("<H", b, 0x72 + 0x26, 1)
        return bytes(b)
    i = bytearray(0x72)
    i[:8] = b"ITM V1  "
    struct.pack_into("<iiIH", i, 8, -1, -1, 0, 0)
    struct.pack_into("<IH", i, 0x18, 0x010000E8, 28)
    i[0x22:0x24] = b"H6"
    struct.pack_into("<ii", i, 0x50, -1, -1)
    struct.pack_into("<IHIHH", i, 0x64, 0x72, 1, 0x72 + 56, 0, 1)
    h = bytearray(56)
    h[0], h[2], h[4:12], h[0xC] = 1, 1, b"ISHAPE05", 1
    struct.pack_into("<HHHHHHhHHHHHIHHH", h, 0xE, 1, 0, 3, 0, faces, dados_, 0, dano, 0, 1, 0, 1, 1, 1, 0x32, 0x32)
    fixo = efeito(1, ataques, 1, timing=2)
    if nome == "minotauro":  # os chifres empurram quem a Cabecada acerta (P374)
        struct.pack_into("<HH", h, 0x1E, 1, 1)
        fixo += pr.ef(326, dur=0, res=pr.EMPURRA)
    return {f"{cod}S.spl": botao(cod + "S", cod + "R", 111), f"{cod}R.spl": botao(cod + "R", cod + "S", 112), f"{cod}S.itm": bytes(i + h + fixo)}


def icone_da_cabeca(nome="minotauro figura", pele_=(190, 130, 70)):
    """botao de poder: a cabeca da raca sobre o fundo escuro dos icones do jogo; aceso e apertado"""
    import cabecas
    import gerar_corpos as c
    d = cabecas.desenho(nome, 0, 8.2, camera=.16)
    cx, cy = (15 - (min(v) + max(v)) // 2 for v in zip(*d))
    quadros = []
    for fundo in (0, 1):
        m = np.full((30, 30), 2, np.uint8)
        m[0, :] = m[:, 0] = 200 if not fundo else 201
        m[-1, :] = m[:, -1] = 201 if not fundo else 200
        for (x, y), v in d.items():
            if 1 <= cy + y < 29 and 1 <= cx + x < 29:
                m[cy + y, cx + x] = v
        quadros.append((m, 0, 0))
    pal = bytearray(1024)
    pal[0:4] = bytes((0, 255, 0, 0))
    pal[8:12] = bytes((14, 18, 26, 0))
    pal[800:804], pal[804:808] = bytes((70, 120, 160, 0)), bytes((24, 40, 58, 0))
    for parte, cor in ((cabecas.METAL, (235, 225, 200)), (cabecas.PELE, pele_), (cabecas.CABELO, tuple(int(x * .6) for x in pele_))):
        for k in range(12):
            r, gr, b = (int(z * (1.12 - k * .078)) for z in cor)
            pal[4 * (4 + 12 * parte + k):4 * (4 + 12 * parte + k) + 4] = bytes((min(255, b), min(255, gr), min(255, r), 0))
    return g.aperta(c.grava_bam(quadros, [[0], [1]], bytes(pal)))


def bonito(c):
    return "/".join(ACENTO.get(x, x) for x in c.split("/"))


def fontes(nome, ficha):
    """os livros de onde sai o que a criacao mostra; o poder novo (P374) vem da 5a edicao ou do Baldur's Gate 3"""
    v = ["The Complete Book of Humanoids"] + (["Player's Option: Skills & Powers"] if nome in ("pixie", *NATURAL) else [])
    v += sorted({"Baldur's Gate 3" if p["edicao"] == "BG3" else "Monsters of the Multiverse" for p in ficha["poderes"] if p["hoje"] == "sim"})
    return " e ".join([", ".join(v[:-1]), v[-1]]) if len(v) > 1 else v[0]


def descricao(nome, r):
    """o texto da criacao: a historia e so o que o jogo ja tem, tudo de docs/fichas-racas.json (P374). Poder proposto nao aparece"""
    ficha = fichas_racas.carregar()[0]["racas"][nome]
    t = [ROTULO.get(nome, nome.capitalize()).upper() + ": " + ficha["texto"], "", "Características:"]
    for p in fichas_racas.tudo(nome, ficha, r)[0]:
        rotulo = "" if p["nome"] in SEM_ROTULO else p["nome"] + ": "
        t.append("- " + rotulo + (p["regra"][0].lower() + p["regra"][1:] if rotulo else p["regra"]))
    t += ["- Classes: " + ", ".join(bonito(c) for c in [*r["niveis"], *(m for m in r["multi"] if m not in SEM_MOTOR)]) + ".", "", "Fonte: " + fontes(nome, ficha) + "."]
    return "\n".join(t)


def pele(graus, cor):
    return min(range(256), key=lambda n: sum((a - b) ** 2 for a, b in zip(graus[n][5], cor)))


def lua(racas, graus):
    """a tabela que o m_uvraca.lua le; %uv_nX% e %uv_dX% o WeiDU troca pelos numeros dos textos"""
    nomes, um = [x[0] for x in g.RACAS], lambda v: "{ " + ", ".join(map(str, v)) + " }"
    out = "-- gerado por ferramentas/gerar_racas.py\nuvRacasNovas = {\n"
    for nome, (sigla, num, _, cor) in RACAS.items():
        r = racas[nome]
        ids = sorted(CLASSES[c] for c in [*r["niveis"], *r["multi"]] if c not in SEM_MOTOR)
        out += (f"  {{ corpo = {nomes.index(nome)}, raca = {num}, nome = %uv_n{sigla}%, desc = %uv_d{sigla}%, magia = 'UVR{sigla}', ladrao = {repr('UVT' + sigla) if r['ladrao'] and do_ladrao(r) else 'nil'}, pele = {pele(graus, cor)},\n"
                f"    ajuste = {um(r['ajuste'])}, min = {um(r['min'])}, max = {um(r['max'])}, classes = {{ {', '.join(f'[{i}] = true' for i in ids)} }}{', leal = true' if nome == 'ogro mago' else ''} }},\n")
    return out + "}\n"


def roteiro(estado):
    """o que depende da hora ou do nivel: um bloco por pessoa da equipe"""
    out = ""
    for p in range(1, 7):
        quem = f"Player{p}"
        out += (f"IF\n  AreaType(OUTDOOR)\n  TimeOfDay(DAY)\n  InParty({quem})\n  OR(3)\n" + "".join(f"    Race({quem},{RACAS[n][2]})\n" for n in SOL)
                + f"  !CheckSpellState({quem},UV_SOL)\nTHEN\n  RESPONSE #100\n    ActionOverride({quem},ApplySpellRES(\"UVRSOL\",Myself))\n    Continue()\nEND\n\n")
        for n in range(2, 6):
            out += (f"IF\n  InParty({quem})\n  Race({quem},OGRE_MAGE)\n  LevelGT({quem},{n - 1})\n  !CheckSpellState({quem},UV_OGRO{n})\nTHEN\n  RESPONSE #100\n"
                    f"    ActionOverride({quem},ApplySpellRES(\"UVOGM{n}\",Myself))\n    Continue()\nEND\n\n")
        out += pr.roteiro(RACAS, quem)
    return out


def magias(f, racas, estado):
    out = {}
    for nome, r in racas.items():
        out[f"UVR{RACAS[nome][0]}"] = magia(da_raca(nome, r))
        if r["ladrao"] and do_ladrao(r):
            out[f"UVT{RACAS[nome][0]}"] = magia(do_ladrao(r))
    for i, op in enumerate(ATRIBUTO):
        for v in range(2, 21):
            out[f"UVN{i + 1}{v:02d}"] = magia([efeito(op, v, 1, timing=1)])
    out["UVRSOL"] = magia([efeito(278, -1, 0, timing=0, dur=12), efeito(328, 0, estado["UV_SOL"], timing=0, dur=12, especial=1)])
    for n, ps in PODERES.items():
        for nova, velha, vontade in ps:
            out[nova] = inata(f.k.pega(velha, SPL), nova, velha, vontade)
    out["UVOGAS"] = da_nevoa(out["UVOGAS"])
    for nova, velha, vontade in NATOS["pixie"]:
        out[nova] = da_pixie(nova, inata(f.k.pega(velha, SPL), nova, velha, vontade))
    out["UVRPPIX"] = inata(f.k.pega(pr.FADA, SPL), "UVRPPIX", pr.FADA, False)
    out |= pr.dos_niveis(RACAS, estado, magia)
    for n, ps in PODERES.items():
        if n > 1:
            out[f"UVOGM{n}"] = magia([efeito(328, 0, estado[f"UV_OGRO{n}"], especial=1)] + ([efeito(98, 6, 3)] if n == 3 else []) + [efeito(171, res=m.encode()) for m, _, _ in ps])
    return out


def estados(k):
    usados = {int(x.split()[0], 0) for x in k.pega("SPLSTATE", IDS).decode("latin1").splitlines() if re.match(r"\s*\d", x)}
    livres = (n for n in range(254, 0, -1) if n not in usados)
    return {n: next(livres) for n in ("UV_SOL", "UV_OGRO2", "UV_OGRO3", "UV_OGRO4", "UV_OGRO5")}


def matam(k):
    """[ARQUIVO.EXT] de todo feitico e arma do jogo com morte instantanea direta; cada .bif e lido uma vez so"""
    tipos, por_bif = {SPL: "SPL", 0x3ED: "ITM"}, {}
    k.pega("RACE", IDS)  # enche k.ov
    out = [n for n, p in k.ov.items() if n.endswith((".SPL", ".ITM")) and pr.com_morte_direta(p.read_bytes())]
    for (n, t), onde in k.r.items():
        if t in tipos and f"{n}.{tipos[t]}" not in k.ov:
            por_bif.setdefault(onde >> 20, {})[onde & 0x3FFF] = f"{n}.{tipos[t]}"
    for i, nomes in por_bif.items():
        q = k.j
        for parte in k.bif[i].split("/"):
            q = q / parte if (q / parte).exists() else next(x for x in q.iterdir() if x.name.lower() == parte.lower())
        with open(q, "rb") as arq:
            quantos, _, o = struct.unpack_from("<III", arq.read(20), 8)
            arq.seek(o)
            tabela = arq.read(16 * quantos)
            for loc, de, tam, _ in (struct.unpack_from("<IIIH", tabela, 16 * z) for z in range(quantos)):
                if (n := nomes.get(loc & 0x3FFF)):
                    arq.seek(de)
                    if pr.com_morte_direta(arq.read(tam)):
                        out.append(n)
    return sorted(out)


def montar(jogo, mod=g.MOD):
    f = g.Fonte(jogo)
    racas, d = dados(), mod / "dados/raca"
    assert set(racas) == set(RACAS)
    ids = {int(x.split()[0], 0): x.split()[1].upper() for x in f.k.pega("RACE", IDS).decode("latin1").splitlines() if re.match(r"\s*\d", x)}
    novos = {num: n for _, num, n, _ in RACAS.values() if num not in ids}
    assert all(ids.get(num, n) == n for _, num, n, _ in RACAS.values()), "numero de raca ja usado por outra"
    estado, casa = estados(f.k), g.da_casa(jogo, "spl") | g.da_casa(jogo, "itm")
    shutil.rmtree(d, ignore_errors=True)
    (d / "spl").mkdir(parents=True)
    for p in g.FONTE.iterdir():
        shutil.copy2(p, mod)
    for n, b in magias(f, racas, estado).items():
        assert n in casa or not f.tem(n, SPL), f"{n} ja existe no jogo"
        (d / "spl" / f"{n}.spl").write_bytes(b)
    (d / "natural").mkdir()
    for nome in NATURAL:
        for n, b in do_natural(nome).items():
            assert n[:-4].upper() in casa or not f.tem(n[:-4], SPL if n.endswith("spl") else 0x3ED), f"{n} ja existe no jogo"
            (d / "natural" / n).write_bytes(b)
    (d / "poder").mkdir()
    for n, b in pr.arquivos(estado).items():
        tipo = SPL if n.endswith("spl") else EFF
        assert n[:-4] in g.da_casa(jogo, n[-3:]) or (n[:-4], tipo) not in f.k.r and n.upper() not in f.k.ov, f"{n} ja existe no jogo"
        (d / "poder" / n).write_bytes(b)
    for n, campos in pr.PROJETEIS.items():
        (d / "poder" / f"{n}.pro").write_bytes(pr.projetil(f.k.pega("INVIS10", PRO), campos))
    for nome, b in pr.BOTOES.items():
        if b.cabeca:
            (d / "poder" / f"{b.arq}B.bam").write_bytes(icone_da_cabeca(b.cabeca, RACAS[nome][3]))
    (d / "natural" / "UVTCABB.bam").write_bytes(icone_da_cabeca())
    (d / "M_UVRACD.lua").write_text(lua(racas, g.degrades(f)), encoding="utf-8")
    (d / "roteiro.baf").write_text(roteiro(estado))
    t = "// gerado por ferramentas/gerar_racas.py\n"
    for nome, (sigla, num, chave, _) in RACAS.items():
        t += f"OUTER_SET uv_n{sigla} = RESOLVE_STR_REF(~{ROTULO.get(nome, nome.capitalize())}~)\nOUTER_SET uv_d{sigla} = RESOLVE_STR_REF(~{descricao(nome, racas[nome])}~)\n"
    t += "COPY ~univo_aparencia/dados/raca/natural/UVTCABB.bam~ ~override~\n"
    t += f"OUTER_SET uv_gasosa = RESOLVE_STR_REF(~{GASOSA}~)  // gravado no .tp2, depois da copia dos feiticos\n"
    for cod, *_, saca, recolhe, texto in NATURAL.values():
        t += f"OUTER_SET uv_t = RESOLVE_STR_REF(~{texto}~)\n"
        for arq, rotulo in ((f"{cod}S.spl", saca), (f"{cod}R.spl", recolhe), (f"{cod}S.itm", saca)):
            t += f"OUTER_SET uv_s = RESOLVE_STR_REF(~{rotulo}~)\nCOPY ~univo_aparencia/dados/raca/natural/{arq}~ ~override~\n  WRITE_LONG 0x08 uv_s\n  WRITE_LONG 0x0C uv_s\n  WRITE_LONG 0x50 uv_t\n  WRITE_LONG 0x54 uv_t\n"
    t += pr.tpa("univo_aparencia/dados/raca/poder", estado, matam(f.k))
    for num, n in novos.items():
        t += f"APPEND ~race.ids~ ~{num} {n}~\n"
    for n, e in estado.items():
        t += f"APPEND ~splstate.ids~ ~{e} {n}~\n"
    for tab in TEXTOS:
        linhas = f.k.pega(tab, DOISDA).decode("latin1").upper()
        for sigla, num, chave in (x[:3] for x in RACAS.values() if not re.search(rf"^{x[2]}\s", linhas, re.M)):
            t += f"APPEND ~{tab.lower()}.2da~ ~{chave} {num} %uv_n{sigla}% -1 %uv_n{sigla}% -1~\n"
    (d / "racas.tpa").write_text(t, encoding="utf-8")
    return racas


def instalado(jogo):
    return bool(re.search(r"^~UNIVO_APARENCIA/\S+ #\d+ #2 ", (Path(jogo) / "WeiDU.log").read_text(errors="replace"), re.M | re.I))


def soma(arquivos, troca=None):
    """os efeitos de varios feiticos juntos, sem a ordem; troca = {nome de antes: nome que ficou}"""
    out = collections.Counter()
    for b in arquivos:
        o = struct.unpack_from("<I", b, 0x6A)[0]
        for i in range(o, len(b) - 47, 48):
            rec = b[i + 20:i + 28].split(b"\0")[0].decode("latin1").lower()
            fixo = b[i:i + 3] + b"\0" + b[i + 4:i + 20] if b[i:i + 2] == b"\xab\0" else b[i:i + 20]  # o nivel de poder de quem DA um poder (171) nao faz nada, e o 2870 o zera
            out[fixo, (troca or {}).get(rec, rec), b[i + 28:i + 48]] += 1
    return out


def conferir(jogo):
    from enxuga import trocados
    from enxuga_pacotes import partes  # o 2870 tira os tracos do arquivo da raca e poe um feitico por traco (P390): vale a soma
    k, tracos, troca = K(jogo), partes(jogo), trocados(jogo)
    k.pega("ANIMATE", IDS)
    falhas, racas = [] if instalado(jogo) else ["componente 2 do univo_aparencia fora do WeiDU.log"], dados()
    for nome, r in racas.items():
        n = f"UVR{RACAS[nome][0]}.SPL"
        nomes = [n, *(f"{x.upper()}.SPL" for x in tracos.get(n[:-4].lower(), ()))]
        if not all(x in k.ov for x in nomes) or soma(k.ov[x].read_bytes() for x in nomes) != soma([magia(da_raca(nome, r))], troca):
            falhas.append(f"{nome}: {n} falta ou difere do livro")
    for nome in NATURAL:
        for n, b in do_natural(nome).items():
            tem = bytearray(k.ov[n.upper()].read_bytes()) if n.upper() in k.ov else b""
            if len(tem) != len(b) or bytes(tem[0x10:0x50] + tem[0x58:]) != b[0x10:0x50] + b[0x58:] or struct.unpack_from("<i", tem, 8)[0] < 1:
                falhas.append(f"{nome}: {n} falta, difere ou esta sem nome")
    for n, b in pr.arquivos(dict.fromkeys(pr.ESTADOS, 0)).items():
        tem = k.ov[n.upper()].read_bytes() if n.upper() in k.ov else b""
        if len(tem) != len(b) or n.endswith("spl") and n[:-4] in {x.arq for x in pr.BOTOES.values()} and struct.unpack_from("<i", tem, 8)[0] < 1:
            falhas.append(f"poder {n}: falta, difere ou esta sem nome")
        elif n[:-4] in pr.COM_PROJETIL and struct.unpack_from("<H", tem, 0x98)[0] < 2:
            falhas.append(f"poder {n}: sem o projetil de area")
    falhas += [f"falta {n}" for n in ("M_UVRACA.LUA", "M_UVRACD.LUA", "UVRSOL.SPL", "UVOCON.SPL", "UVN620.SPL", "UVPINV.SPL", "UVPTEN.SPL", "UVPCON.SPL", "UVPDIS.SPL", "UVTCABB.BAM") if n not in k.ov]
    falhas += [f"{n}: nome com mais de 8 letras, o motor nao le" for n in k.ov if n.startswith("M_UV") and len(n.split(".")[0]) > 8]
    if "M_UVRACD.LUA" in k.ov and "%" in k.ov["M_UVRACD.LUA"].read_text(encoding="utf-8"):
        falhas.append("textos das racas sem numero")
    ids, textos = k.pega("RACE", IDS).decode("latin1"), {t: k.pega(t, DOISDA).decode("latin1").upper() for t in TEXTOS}
    falhas += [f"{nome} fora de RACE.IDS ou de {" ".join(TEXTOS)}" for nome, (_, num, chave, _) in RACAS.items() if not re.search(rf"^{num}\s+{chave}\b", ids, re.M) or not all(re.search(rf"^{chave}\s+{num}\s", t, re.M) for t in textos.values())]
    camp = [x.split() for x in k.pega("CAMPAIGN", DOISDA).decode("latin1").splitlines()[2:] if x.split()]
    falhas += [f"campanha {x[0]} usa outra tabela de raca: {x[1 + camp[0].index('RACETEXT')]}" for x in camp[1:] if x[1 + camp[0].index("RACETEXT")] not in (*TEXTOS, "*")]
    if k.ov["UI.MENU"].read_text(encoding="utf-8", errors="replace").count("uvRacaInfo(chargen.information)") != 1:
        falhas.append("a criacao nao chama uvRacaInfo")
    falhas += [f"{c}.bcs sem os blocos das racas" for c in CAMPANHAS if k.ov[f"{c.upper()}.BCS"].read_bytes().count(b"UVRSOL") != 6]
    for marca in [*(f"UVRPN{n}\"" for n in pr.NIVEIS), pr.ORC]:
        falhas += [f"{c}.bcs: {marca} fora dos seis da equipe" for c in CAMPANHAS if k.ov[f"{c.upper()}.BCS"].read_bytes().count(marca.encode()) != 6]
    return falhas


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("montar", "instalar", "tirar", "conferir"))
    p.add_argument("jogo", type=Path)
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", action="store_true")
    a = p.parse_args(argv)
    jogo = a.jogo.resolve()
    if a.acao == "montar":
        montar(jogo)
        return 0
    if a.acao == "conferir":
        falhas = conferir(jogo)
        print("\n".join(falhas) or f"{len(RACAS)} racas novas na criacao, iguais ao livro")
        return int(bool(falhas))
    if jogo == iwd2_ui.FINAL.resolve() and not a.final:
        print("RECUSADO: a versao final so muda com o Rafael (--final)")
        return 2
    tem = instalado(jogo)
    if not a.aplicar:
        print(f"simulacao: {a.acao} em {jogo} (instalado agora: {'sim' if tem else 'nao'})")
        return 0
    if tem:
        g.weidu(jogo, "--force-uninstall", "2")
        if instalado(jogo):
            print("nao desinstalou")
            return 1
    if a.acao == "tirar":
        return 0
    if not g.instalado(jogo):
        print("falta o componente 0: gerar_aparencias.py instalar")
        return 1
    montar(jogo, jogo / "univo_aparencia")
    saida = g.weidu(jogo, "--force-install", "2")
    falhas = conferir(jogo)
    print("\n".join(falhas + saida.splitlines()[-25:]) if falhas else f"{len(RACAS)} racas novas: instaladas e conferidas")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())

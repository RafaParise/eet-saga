#!/usr/bin/env python3
"""encontros_montar.py - bandos sorteados, coerentes e à altura da equipe nos pontos de surgimento (P239 e P240; univo-core, 26/12/2026)

O motor já sabe sortear: um ponto pode citar GRUPOS do spawngrp.2da, e cada vez sai um deles (docs/ENCONTROS-FORMULA.md da EET). Aqui:
  bandos   colunas novas RDU... no spawngrp.2da (o motor só reconhece grupo cujo nome começa com RD; outro nome ele procura como ficha e não sai ninguém): kobolds com xamã, bandidos com clériga e maga, matilha... 8 criaturas, soldado primeiro,
           conjurador mais atrás: com o bit 0x80 o bando para onde a verba acaba, e equipe fraca não encontra a maga
  pontos   a lista vira os bandos das espécies que já moram ali, mais os das vizinhas da mesma área ao ar livre, com peso menor (bit 0x20)
  base     534 = 400 x 8/6, mais o que falta para seis de nível 1 terem verba 32: os 2 convidados não entram na conta do motor
  Difficulty 1 nos bandos: a conta do 0x80 começa nele e ainda soma cada membro (com a soma dos membros ali, o nível 1 recebia UM inimigo)
  descanso quem interrompe o sono: os mesmos bandos nas estradas; nas outras listas (Icewind Dale), o máximo sobe conforme a experiência do bicho e o
           bit 0x40 mistura as criaturas da própria lista. A mais barata vai na frente e todas têm peso: sem isso o motor sorteia para sempre
  preço    mais inimigos, experiência perto da original (Rafael, 26/12): quem nasce nos encontros mudados é CÓPIA (UVX*) com a experiência menor; a ficha
           original, que a história também usa, não muda
Ficam intactos: pontos e descansos com grupo do próprio BG2, com criatura única, de missão ou sem poder na ficha. Bicho grande sem bando só ganha base e máximo.
Uso: python3 encontros_montar.py medir JOGO [--lista]      experiência esperada por ponto, antes e depois, e pontos que mudam
     python3 encontros_montar.py montar JOGO PASTA         escreve em PASTA (vazia) as áreas, as fichas UVENC* e o spawngrp.2da
     python3 encontros_montar.py conferir JOGO             0 = o jogo já tem os bandos em todos os pontos que deviam mudar; 1 = falta
"""
import argparse
import collections
import math
import re
import struct
import sys
from pathlib import Path

import encontros as e

BASE, LIGA = 534, 0x20 | 0x80  # 0x20 = pesos valem; 0x80 = o bando para quando a verba acaba
BANDOS = {
    "RDUKOBOL": "kobold_c kobold_d uvencks kobold_e kobola_c kobold kobwit01 kobola_d",
    "RDUKOBCO": "kobold_d kobcomm kobsha01 kobold_e kobola_c kobcomm kobwit01 kobcomm",
    "RDUGIBBE": "gibber gibber gibber gibber2 gibber gibber gibber gibber2",
    "RDUXVART": "xvart xvart_a xvart_b xvart xvart_c bearbl xvart_a xvart_b",
    "RDUTASLO": "tasloi tasloi tasloi tasloi spidhu tasloi tasloi tasloi",
    "RDUHOBGO": "hobgob_a hobgob_b hobgob_c hobsha01 hobgob_d hobgob_e hobwiz01 hobgob_a",
    "RDUGNOLL": "gnoll gnoll_b gnoll_a gnoll_d gnoll flind gnoll_e gnoll_a",
    "RDUBANDI": "bandit bandit bandit uvencbc bandit bandit uvencbm bandit",
    "RDUGARRA": "bandit ironelit bandit uvencbc bandit ironelit uvencbm bandit",
    "RDUOGRO": "ogregr ogregr ogre ogregr ogreberz ogregr ogre ogreberz",
    "RDULOBO": "wolf wolf wolfdi wolf worg wolf wolfdi worg",
    "RDULOBIN": "wolf wolf wolf wolfwi wolf wolfwi wolfdi wolfwi",
    "RDUCAO": "dogwi dogwi dogwi dogwa dogwi dogwa dogwi dogwi",
    "RDUURSO": "bearbl bearbl bearbr bearbl bearca",
    "RDUARANH": "spidhu spidhu spidhu spidgi spidhu spidhu spidgi spidph",
    "RDUESQUE": "skelet_a skelet_b skelet_c skelet_a skelet_b uvencem skelet_c skelet_a",
    "RDUCARNI": "ghoul ghoul ghoul ghast ghoul ghoul ghast ghast",
    "RDUZUMBI": "zombie_a zombie_b zombie_c zombie_d zombie_a zombie_b zombie_c zombie_d",
}
DE = {  # espécie do ponto -> bando
    "RDUKOBOL": "kobold kobold_a kobold_b kobold_c kobold_d kobold_e kobola_a kobola_b kobola_c kobola_d kobola_e koboldax kobolda",
    "RDUKOBCO": "kobcomm", "RDUGIBBE": "gibber gibber2", "RDUXVART": "xvart xvart_a xvart_b xvart_c", "RDUTASLO": "tasloi",
    "RDUHOBGO": "hobgob hobgob_a hobgob_b hobgob_c hobgob_d hobgob_e hobgoa_a hobgoa_b hobgoa_c hobgoa_d hobgoa_e hobelite",
    "RDUGNOLL": "gnoll gnoll_a gnoll_b gnoll_c gnoll_d gnoll_e flind", "RDUBANDI": "bandit", "RDUGARRA": "ironelit", "RDUOGRO": "ogre ogregr ogreberz",
    "RDULOBO": "wolf wolfdi worg", "RDULOBIN": "wolfwi", "RDUCAO": "dogwi dogwa dogwil01", "RDUURSO": "bearbl bearbr bearca", "RDUARANH": "spidhu spidgi",
    "RDUESQUE": "skelet_a skelet_b skelet_c skelets", "RDUCARNI": "ghoul ghast", "RDUZUMBI": "zombie zombie_a zombie_b zombie_c zombie_d zombie_e",
}
BANDO_DE = {c: b for b, cs in DE.items() for c in cs.split()}
ESTRADA = ("RDUBANDI", "RDUGIBBE", "RDUHOBGO", "RDUKOBOL", "RDUXVART")  # quem anda em qualquer estrada; só onde já há um destes
DESC_BASE, MISTURA = 5, 0x20 | 0x40  # no descanso a verba é dificuldade x soma dos níveis, sem dividir por 100
DESC_MAX = ((1500, 5), (4000, 4))  # experiência do bicho até -> máximo
PRECOS = (0.12, 0.16, 0.22, 0.3, 0.4, 0.54, 0.73, 1.0)  # parte da experiência que fica: cada área usa a que a deixa mais perto da original (a média geral escondia +75% na bg2800)
S_DA = {"ar": (42, 72), "bd": (42,), "id": (18, 42), "iw": (42, 72)}  # com que soma de níveis se chega ali; as outras, 6, 18 e 30
SOLTO = ((14, 6), (28, 4), (60, 3))  # bicho sem bando: poder até -> máximo
FICHAS = {  # nome: (quem luta: magias e roteiro; de quem é o corpo e a voz; nível, vida, experiência, poder)
    "uvencbc": ("hobsha01", "acolyte", 3, 16, 20, 6), "uvencbm": ("hobwiz01", "presapp", 3, 11, 20, 6), "uvencem": ("bdskgr07", None, 3, 14, 20, 6),
    "uvencks": ("kobsha01", None, 3, 16, 10, 16),  # o xamã custa 16 para o feiticeiro, que tem Dormir, não caber na verba do nível 1
}
BOLSO = 7  # moedas do bandido comum (a auditoria da EET pegou as duas sem nenhuma)
ARMAS = {"uvencbm": (b"BLUN04", b"DAGG01")}  # o hobgoblin de quem ela tem as magias usa maça; mago não
CORPO = ((0x28, 0x44), (0xA4, 0x234), (0x271, 0x273), (0x275, 0x276))  # figura, cores e retratos; vozes; tipo e raça; sexo
ROTEIROS = (0x248, 0x250, 0x258, 0x260, 0x268)
AR_LIVRE, CIDADE, MASMORRA = 1, 8, 32
S_VER = (6, 18, 42, 72)
DESCANSO = "(descanso)"


def ficha(luta, corpo, nivel, vida, xp, forca):
    """Cópia de um conjurador que já tem roteiro, mais fraca: só magias até o 2º círculo, sem variável de morte."""
    if not any(e.s8(luta[z:]) not in ("", "none") for z in ROTEIROS):
        raise SystemExit("conjurador sem roteiro: ficaria parado")
    d = bytearray(luta)
    for a, b in CORPO if corpo else ():
        d[a:b] = corpo[a:b]
    if corpo:
        d[8:16] = corpo[8:16]
    struct.pack_into("<II", d, 0x14, xp, forca)
    struct.pack_into("<HH", d, 0x24, vida, vida)
    d[0x234] = nivel
    d[0x280:0x2A0] = bytes(32)
    o, q = struct.unpack_from("<II", d, 0x2A8)
    for z in range(o, o + 16 * q, 16):
        circulo, _, _, tipo = struct.unpack_from("<4H", d, z)
        if tipo in (0, 1) and circulo >= 2:
            struct.pack_into("<HH", d, z + 2, 0, 0)
            struct.pack_into("<I", d, z + 12, 0)
    return bytes(d)


def equipar(nome, d):
    """moedas de quem tem corpo de gente, e a arma que a classe usa no lugar da que veio da ficha copiada"""
    b = bytearray(d)
    if FICHAS[nome][1]:
        struct.pack_into("<I", b, 0x1C, BOLSO)
    if nome in ARMAS:
        o, q = struct.unpack_from("<II", b, 0x2BC)
        for z in range(o, o + 20 * q, 20):
            if b[z:z + 8].split(b"\0")[0].upper() == ARMAS[nome][0]:
                b[z:z + 8] = ARMAS[nome][1].ljust(8, b"\0")
    return bytes(b)


class Fonte:
    def __init__(self, leitor):
        self.l, self.cre = leitor, {n.lower() for n in leitor.nomes("cre")}
        self.novas = {n: equipar(n, ficha(leitor.ler(m, "cre"), c and leitor.ler(c, "cre"), *r)) for n, (m, c, *r) in FICHAS.items() if {m, c or m} <= self.cre}
        self.velhos = e.grupos(leitor)
        self.memo, self.copias, self._falas = {}, {}, None
        self.prefixo = "uvx"  # emboscadas_montar.py usa uvz: as duas pastas vão ao mesmo jogo
        self.inteiros = {b: x for b, t in BANDOS.items() if (x := [c for c in t.split() if c in self.cre or c in self.novas])}
        self.bandos = {}  # os que vão ao spawngrp.2da: um por bando e preço em uso (RDUKOBO3)

    def falas(self):
        """{bando: frase do descanso}, colhida das listas do próprio jogo ("o rosnar de kobolds..."); bando sem frase sua usa a comum a vários."""
        if self._falas is None:
            q, geral = collections.defaultdict(collections.Counter), collections.defaultdict(set)
            for n in sorted(self.l.nomes("are")):
                d = self.l.ler(n, "are")
                z = struct.unpack_from("<I", d, 0xC0)[0] if len(d) >= 0x11C else 0
                for i in range(min(10, struct.unpack_from("<H", d, z + 0x98)[0]) if z and z + 0xB8 <= len(d) else 0):
                    s, = struct.unpack_from("<i", d, z + 0x20 + 4 * i)
                    if s > 0 and (b := BANDO_DE.get(e.s8(d[z + 0x48 + 8 * i:]))):
                        q[b][s] += 1
                        geral[s].add(b)
            comum = max(geral, key=lambda s: (len(geral[s]), -s), default=-1)
            q["RDUGARRA"] = q["RDUGARRA"] or q["RDUBANDI"]
            self._falas = {b: min(q[b], key=lambda s: (len(geral[s]), -q[b][s], s), default=comum) for b in BANDOS}
        return self._falas

    def barata(self, c, preco):
        """O nome da cópia de c com esta parte da experiência (a mesma cópia para o mesmo par)."""
        if c in FICHAS:  # já nasce com pouca, e é a ela que a .tph dá o nome
            return c
        if (c, preco) not in self.copias:
            d = bytearray(self.novas.get(c) or self.l.ler(c, "cre"))
            xp, = struct.unpack_from("<I", d, 0x14)
            struct.pack_into("<I", d, 0x14, round(xp * preco) or min(xp, 1))
            nome = self.copias[c, preco] = f"{self.prefixo}{len(self.copias):03d}"
            self.novas[nome] = bytes(d)
        return self.copias[c, preco]

    def vende(self, nome, preco):
        """O nome que o encontro vai citar: o bando ou o bicho com este preço."""
        b = nome.upper()
        if b not in self.inteiros:
            return self.barata(nome, preco)
        novo = b[:7] + str(PRECOS.index(preco))
        if novo not in self.bandos:
            self.bandos[novo] = [self.barata(c, preco) for c in self.inteiros[b]]
        return novo.lower()

    def pe(self, c):
        """(poder, experiência) de uma ficha."""
        if c not in self.memo:
            d = self.novas.get(c) or (self.l.ler(c, "cre") if c in self.cre else b"")
            self.memo[c] = (e.poder(d), struct.unpack_from("<I", d, 0x14)[0]) if d else (0, 0)
        return self.memo[c]

    def sai(self, nome, base, mx, soma, descanso=False):
        """(criaturas, experiência) que saem se o sorteio der este nome."""
        verba = base * soma if descanso else base * soma // 100
        b = nome.upper()
        if b in self.bandos:
            conta, n, xp = 1, 0, 0  # o Difficulty; quem faz a conta chegar à verba ainda nasce, e ali para
            for c in self.bandos[b]:
                p, x = self.pe(c)
                conta, n, xp = conta + p, n + 1, xp + x
                if conta >= verba:
                    break
            return n, xp
        if nome in self.velhos:
            p, cr = self.velhos[nome]
            vezes = max(1, min(verba // p if p else 1, -(-mx // max(1, len(cr)))))
            return vezes * len(cr), vezes * sum(self.pe(c)[1] for c in cr)
        p, x = self.pe(nome)
        n = min(mx, max(1, verba // p)) if p else mx
        return n, n * x


def ja_mudada(c):
    """é cópia nossa: o encontro já foi mudado. Sem isto o conferir refazia a conta sobre a experiência já baixada e pedia 5 onde o certo é 4 (ID8001 e ID8006, candidata, 26/12)"""
    return re.fullmatch(r"uv[xz]\d{3}", c) is not None


def mudar(fonte, criaturas, base, mx, tipo, da_area):
    """(nomes, pesos, base, máximo, bandos?) novos do ponto, ou None para deixar como está. da_area = Counter dos bandos da área."""
    if not criaturas or any(c in fonte.velhos or ja_mudada(c) for c in criaturas):
        return None
    meus = collections.Counter(BANDO_DE.get(c) for c in criaturas)
    if None in meus or not set(meus) <= set(fonte.inteiros):
        ps = [fonte.pe(c)[0] for c in criaturas]
        if None in meus and len(meus) > 1 or not all(ps):
            return None
        teto = next((m for p, m in SOLTO if max(ps) <= p), 0)
        return (criaturas, None, max(base, BASE), teto, False) if teto > mx else None
    pesos = {b: 30 * q for b, q in meus.items()}
    if tipo & AR_LIVRE and not tipo & (CIDADE | MASMORRA):
        vizinhos = [b for b, _ in da_area.most_common() if b not in pesos]
        if set(da_area) & set(ESTRADA):
            vizinhos += [b for b in ESTRADA if b not in pesos and b not in vizinhos]
        for b in vizinhos[:10 - len(pesos)]:
            if b in fonte.inteiros:
                pesos[b] = 10
    return [b.lower() for b in pesos], [min(255, p) for p in pesos.values()], BASE, min(len(fonte.inteiros[b]) for b in pesos), True  # o máximo só é conferido entre um bando e outro: o menor deles garante UM por vez


def mudar_descanso(fonte, r, tipo, da_area):
    """(nomes, pesos, dificuldade, máximo, bits do modo) novos do descanso, ou None para deixar como está."""
    cr, dif, mx = r[:3]
    if any(c in fonte.velhos or ja_mudada(c) for c in cr) or not all(fonte.pe(c)[0] for c in cr):
        return None
    if all(c in BANDO_DE for c in cr) and (novo := mudar(fonte, cr, 0, 0, tipo, da_area)):
        return novo[0], novo[1], DESC_BASE, novo[3], LIGA
    teto = next((m for x, m in DESC_MAX if max(fonte.pe(c)[1] for c in cr) <= x), 0)
    varios = len(set(cr)) > 1
    if teto <= mx and not varios:
        return None
    cr = sorted(cr, key=lambda c: fonte.pe(c)[0])
    return cr, [10] * len(cr), dif, max(mx, teto), MISTURA if varios else 0


def area(fonte, d, precos=(1.0, 1.0)):
    """(bytes novos, [(ponto, antes, depois)]) de uma área; precos = o dos pontos e o do descanso."""
    b, feitos = bytearray(d), []
    o, _ = struct.unpack_from("<II", d, 0x60)
    tipo, = struct.unpack_from("<H", d, 0x48)
    ps = list(e.pontos(d))
    vivos = [bool(liga and mx and cr) for _, cr, _, mx, liga in ps]
    da_area = collections.Counter(BANDO_DE[c] for (_, cr, *_), v in zip(ps, vivos) if v for c in cr if c in BANDO_DE)
    for i, (nome, cr, base, mx, _) in enumerate(ps):
        novo = mudar(fonte, cr, base, mx, tipo, da_area) if vivos[i] else None
        if not novo:
            continue
        nomes, pesos, nb, nm, bando = novo
        nomes = [fonte.vende(n, precos[0]) for n in nomes]
        z = o + 200 * i
        for j in range(10):
            b[z + 0x24 + 8 * j:z + 0x2C + 8 * j] = (nomes[j].upper().encode() if j < len(nomes) else b"").ljust(8, b"\0")
        if bando:
            b[z + 0x98:z + 0xA2] = bytes(pesos).ljust(10, b"\0")
            struct.pack_into("<H", b, z + 0x74, len(nomes))
            struct.pack_into("<H", b, z + 0x7A, struct.unpack_from("<H", b, z + 0x7A)[0] | LIGA)
        struct.pack_into("<H", b, z + 0x76, nb)
        struct.pack_into("<H", b, z + 0x84, nm)
        feitos.append((nome, (cr, [1] * len(cr), base, mx), (nomes, pesos or [1] * len(nomes), nb, nm)))
    r = e.descanso(d)
    if r and r[3] and (r[4] or r[5]) and (novo := mudar_descanso(fonte, r, tipo, da_area + collections.Counter(BANDO_DE[c] for c in r[0] if c in BANDO_DE))):
        z, = struct.unpack_from("<I", d, 0xC0)
        modo, = struct.unpack_from("<H", d, z + 0xAC)
        if not modo & (LIGA | MISTURA):  # já mexido, ou o Siege of Dragonspear com o sorteio próprio dele
            quem, pesos, dif, nm, liga = novo
            nomes = [fonte.vende(n, precos[1]) for n in quem]
            velhas = {c: struct.unpack_from("<i", d, z + 0x20 + 4 * j)[0] for j, c in reversed(list(enumerate(r[0])))}
            for j, n in enumerate(quem):  # a frase é por posição: anda junto com quem a criatura é
                struct.pack_into("<i", b, z + 0x20 + 4 * j, fonte.falas()[n.upper()] if n.upper() in fonte.inteiros else velhas[n])
            for j in range(10):
                b[z + 0x48 + 8 * j:z + 0x50 + 8 * j] = (nomes[j].upper().encode() if j < len(nomes) else b"").ljust(8, b"\0")
            struct.pack_into("<HH", b, z + 0x98, len(nomes), dif)
            struct.pack_into("<H", b, z + 0xA4, nm)
            struct.pack_into("<H", b, z + 0xAC, modo | liga)
            b[z + 0xAE:z + 0xB8] = bytes(pesos).ljust(10, b"\0")
            feitos.append((DESCANSO, (r[0], [1] * len(r[0]), r[1], r[2]), (nomes, pesos, dif, nm)))
    return bytes(b), feitos


def esperado(fonte, ponto, soma, descanso=False):
    """(criaturas, experiência) médias de um ponto."""
    nomes, pesos, base, mx = ponto
    r = [fonte.sai(n, base, mx, soma, descanso) for n in nomes]
    t = sum(pesos)
    return tuple(sum(p * x[k] for p, x in zip(pesos, r)) / t for k in (0, 1))


def tabela(fonte):
    """O spawngrp.2da com as colunas novas; as antigas ficam como estão."""
    ls = [x.split() for x in fonte.l.ler("spawngrp", "2da").decode("latin1").splitlines()] if fonte.velhos else [["2DA", "V1.0"], ["0"], [], ["Difficulty"]]
    ls = [x for i, x in enumerate(ls) if x or i < 3]
    cab, corpo = ls[2], ls[3:]
    if {b[:7] for b in BANDOS} & {c.upper()[:7] for c in cab}:
        raise SystemExit("spawngrp.2da já tem os bandos: monte a partir do jogo sem eles")
    maior = max(len(v) for v in fonte.bandos.values())
    linhas = {x[0].lower(): x for x in corpo}
    for i in range(1, maior + 1):
        if str(i) not in linhas:
            corpo.append([str(i)] + ["*"] * len(cab))
    for x in corpo:
        x += ["*"] * (len(cab) + 1 - len(x))
        for v in fonte.bandos.values():
            i = int(x[0]) - 1 if x[0].isdigit() else -1
            x.append("1" if i < 0 else v[i] if i < len(v) else "*")
    larg = 11
    saida = [" ".join(ls[0]), " ".join(ls[1]), " " * larg + "".join(c.ljust(larg) for c in cab + list(fonte.bandos))]
    return ("\r\n".join(saida + ["".join(c.ljust(larg) for c in x) for x in corpo]) + "\r\n").encode("latin1")


def preco_certo(fonte, feitos, somas, descanso):
    """O preço da lista que deixa a experiência destes encontros mais perto da original, na média das somas de níveis."""
    do = [f for f in feitos if (f[0] == DESCANSO) == descanso]
    if not do:
        return 1.0
    fixo = sum(sum(esperado(fonte, f[1], s, descanso)[1] for f in do) / max(1, sum(esperado(fonte, f[2], s, descanso)[1] for f in do)) for s in somas) / len(somas)
    return min(PRECOS, key=lambda p: abs(math.log(p / min(1.0, max(PRECOS[0], fixo)))))


def calcular(leitor):
    fonte, areas = Fonte(leitor), {}
    ensaio = Fonte(leitor)  # a volta com a experiência inteira, só para medir
    for n in sorted(leitor.nomes("are")):
        d = leitor.ler(n, "are")
        if len(d) < 0x11C or not (feitos := area(ensaio, d)[1]):
            continue
        somas = S_DA.get(n[:2].lower(), (6, 18, 30))
        areas[n.lower()] = area(fonte, d, tuple(preco_certo(ensaio, feitos, somas, x) for x in (False, True)))
    return fonte, areas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("acao", choices=("medir", "montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--lista", action="store_true")
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print(f"{a.jogo}: não é pasta de jogo")
        return 2
    import lojas_itens
    fonte, areas = calcular(lojas_itens.Leitor(a.jogo))
    if a.acao == "conferir":
        faltam = {n: len(f) for n, (_, f) in areas.items()}
        tem = any(g.startswith("rdu") for g in fonte.velhos)
        print(f"bandos no spawngrp: {'sim' if tem else 'não'}; pontos por mudar: {sum(faltam.values())} em {len(faltam)} áreas")
        return 0 if tem and not faltam else 1
    if a.acao == "montar":
        if not a.pasta:
            ap.error("montar pede a PASTA")
        if a.pasta.exists() and any(a.pasta.iterdir()):
            print(f"{a.pasta}: não está vazia")
            return 2
        tab = tabela(fonte)
        a.pasta.mkdir(parents=True, exist_ok=True)
        (a.pasta / "spawngrp.2da").write_bytes(tab)
        for n, d in fonte.novas.items():
            (a.pasta / f"{n}.cre").write_bytes(d)
        for n, (d, _) in areas.items():
            (a.pasta / f"{n}.are").write_bytes(d)
        print(f"{len(areas)} áreas, {len(fonte.novas)} fichas e o spawngrp.2da em {a.pasta}")
        return 0
    pts = [(n, *p) for n, (_, f) in areas.items() for p in f]
    if a.lista:
        for n, nome, antes, depois in pts:
            print(f"{n} [{nome}] {' '.join(antes[0])} base {antes[2]} máx {antes[3]} -> {' '.join(f'{x}:{p}' for x, p in zip(depois[0], depois[1]))} base {depois[2]} máx {depois[3]}")
    print(f"bandos {len(fonte.bandos)}, fichas novas {len(fonte.novas)}, {len(areas)} áreas")
    for que in ("pontos", "descansos"):
        do = [p for p in pts if (p[1] == DESCANSO) == (que == "descansos")]
        print(f"{len(do)} {que} mudam")
        for s in S_VER:
            x = [(esperado(fonte, p[2], s, que == "descansos"), esperado(fonte, p[3], s, que == "descansos")) for p in do]
            (an, ax), (dn, dx) = ([sum(y[k][j] for y in x) / max(1, len(x)) for j in (0, 1)] for k in (0, 1))
            print(f"  soma dos níveis {s}: {an:.1f} -> {dn:.1f} criaturas; {ax:.0f} -> {dx:.0f} de experiência")
    fora = []
    for n, (_, f) in areas.items():
        for descanso in (False, True):
            do = [x for x in f if (x[0] == DESCANSO) == descanso]
            for s in S_DA.get(n[:2], (6, 18, 30)) if do else ():
                a1, d1 = (sum(esperado(fonte, x[k], s, descanso)[1] for x in do) for k in (1, 2))
                fora.append((d1 / max(1, a1), n, "descanso" if descanso else "pontos", s))
    fora.sort()
    print(f"por área e nível, a experiência fica entre {fora[0][0]:.2f} e {fora[-1][0]:.2f} da original; metade entre {fora[len(fora) // 4][0]:.2f} e {fora[3 * len(fora) // 4][0]:.2f}; mais altas: {[(x[1], x[2], x[3], round(x[0], 2)) for x in fora[-4:]]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

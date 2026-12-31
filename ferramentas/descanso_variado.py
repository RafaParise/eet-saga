#!/usr/bin/env python3
"""descanso_variado.py - quem interrompe o sono, e quem nasce nos pontos que ainda soltavam um ou dois, é sorteado entre os moradores comuns do lugar, com mago ou clérigo quando há (P239 e P240, componente 2570; 30/12/2026)

O 1660 (univo-core) já pôs bandos nos pontos e nas estradas, mas não acrescentou ninguém às outras listas do descanso: 149 de 266 repetiam sempre a mesma criatura, ou soltavam até duas (leva 15).
A fonte é o próprio jogo: entra na lista quem já mora naquela área, ou na área ao lado do mesmo tipo (ligada por uma saída), e:
  é inimigo, não tem conversa, aparece mais de uma vez na saga, não está morto nem parado, e nenhum roteiro dele mexe na história (variável global, diário, cena, item dado)
  combina com quem já vinha: morto-vivo com morto-vivo, fera com fera, gente com gente e fera (COMBINA)
  não é mais forte: nível até 2 acima e vida até 1,6 vez a do mais forte da lista (o conjurador, nível até 3 acima)
  nem fraco demais: metade do nível e da vida do mais forte, pelo menos (gibberling no lugar de múmia deixaria a noite mais fácil); do conjurador só se cobra o nível
Quem entra é CÓPIA (UVY*): sem variável de morte (não conta em missão), sem largar item caro, e com a experiência que a verba gasta com ele daria na lista original.
Os originais ficam com metade do sorteio ou mais, e quem entra nunca gasta menos verba que o mais barato deles (senão o original, que já não cabia na verba, sumiria do sorteio).
A chance não muda. Dificuldade e máximo só mudam onde a conta do original dava sempre UMA criatura: continua uma, mas sorteada entre todas. A ficha original e quem está posto no mapa não mudam.
Pontos de surgimento: entram os que o encontros.py chama de pobres (até 2 criaturas, ou sempre a mesma). Mesma régua, e mais gente: o máximo sobe pelo poder do bicho (SOLTO, a tabela do 1660) e a verba acompanha
a equipe (base 534). Como vem mais gente, os originais também viram cópia com a experiência acertada. Ponto com criatura da história, ou com grupo do próprio jogo, fica intacto.
Uso: python3 descanso_variado.py medir JOGO [--md ARQUIVO]    os 100% dos descansos e dos pontos: o que muda, ou o motivo de ficar
     python3 descanso_variado.py montar JOGO PASTA            escreve em PASTA (vazia) as áreas e as fichas; quem instala é o 2570
     python3 descanso_variado.py conferir JOGO                0 = nada mais a mudar e toda lista com o motivo; 1 = falta
"""
import argparse
import collections
import math
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lojas_itens  # noqa: E402

MISTURA = 0x20 | 0x40  # pesos valem; cada criatura é sorteada de novo (docs/ENCONTROS-FORMULA.md, Descanso)
SOLTO, BASE = ((14, 6), (28, 4), (60, 3)), 534  # poder até -> máximo; base que põe a verba à altura de seis pessoas e dois convidados (encontros_montar.py)
PODER_NIVEL = 4  # ficha com poder 0 (o motor soltaria sempre o máximo, até contra uma pessoa só): a cópia ganha 4 por nível, a proporção do troll (nível 7, 28)
COMUNS, PESO_ORIGINAL, PESO_NOVO = 3, 60, 10
NIVEL, NIVEL_MAGO, VIDA, PISO = 2, 3, 1.6, 0.5
SOMAS = {"ar": (42, 72), "bd": (42,), "id": (18, 42), "iw": (42, 72)}  # soma dos níveis de seis pessoas quando a saga chega ali (a mesma tabela do encontros_montar.py); nas outras, 6, 18 e 30
FATORES = (0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.25, 1.5, 2, 3, 4, 6, 8, 12)  # acerto da experiência das cópias, área por área
CARO = 100  # peças de ouro: daí para cima a cópia não larga o item (dormir não vira fábrica de item)
AMBIENTE = 1 | 8 | 32  # ao ar livre, cidade, masmorra
MAGOS, CLERIGOS = {1, 7, 10, 13, 14, 17, 19}, {3, 8, 11, 14, 15, 16, 18, 21}
TIPO = {1: "gente", 2: "fera", 4: "morto", 5: "gente"}  # general.ids; o resto é "monstro"
COMBINA = {"gente": {"gente", "fera"}, "fera": {"fera"}, "morto": {"morto"}, "monstro": {"monstro", "fera"}}
CONJURA = {"gente": {"gente"}, "fera": set(), "morto": {"morto", "gente"}, "monstro": {"monstro"}}  # mago de mortos anda com eles; fera não segue mago
HISTORIA = ("startcutscene", "escapearea", "createcreature", "addjournal", "giveitem(", "actionoverride", "changeenemyally", "startdialog", "dialog", "startstore", "textscreen", "destroyself",
            "incrementchapter", "addxp", "givepartygold", "changealignment", "reputationinc", "moveglobal", "polymorph")
FORA_DO_AR = 0xFC0  # estados de morto (state.ids)
DELA = "criatura da história, neutra ou com conversa: intacta"
GRUPO, MISTO, SO_ELE, FEITO = ("um grupo só, sempre a mesma espécie", "grupo do jogo, já misturado", "ninguém comum que combine mora ali nem ao lado", "já mudado")
SEM_CONJURADOR = {"fera": "fera não anda com conjurador", None: "nenhum conjurador comum que combine mora ali nem ao lado"}


def s8(b):
    return b[:8].split(b"\0")[0].decode("latin1").strip().lower()


def bloco(d):
    """(posição, criaturas) do descanso ligado de uma área, ou None"""
    z = struct.unpack_from("<I", d, 0xC0)[0] if len(d) >= 0x11C else 0
    if not z or z + 0xB8 > len(d):
        return None
    k, = struct.unpack_from("<H", d, z + 0x98)
    mx, liga, dia, noite = struct.unpack_from("<4H", d, z + 0xA4)
    cr = [c for j in range(min(k, 10)) if (c := s8(d[z + 0x48 + 8 * j:]))]
    return (z, cr) if cr and mx and liga and (dia or noite) else None


DESCANSO = {"lista": 0x48, "n": 0x98, "dif": 0x9A, "max": 0xA4, "modo": 0xAC, "pesos": 0xAE, "frases": 0x20, "div": 1}
PONTO = {"lista": 0x24, "n": 0x74, "dif": 0x76, "max": 0x84, "modo": 0x7A, "pesos": 0x98, "frases": None, "div": 100}


def pobres(d):
    """[(posição, criaturas)] dos pontos ligados que soltam até 2, ou sempre a mesma criatura"""
    o, q = struct.unpack_from("<II", d, 0x60)
    for z in range(o, o + 200 * q, 200):
        cr = [c for j in range(min(10, struct.unpack_from("<H", d, z + 0x74)[0])) if (c := s8(d[z + 0x24 + 8 * j:]))]
        mx, liga = struct.unpack_from("<HH", d, z + 0x84)
        if cr and mx and liga and (mx <= 2 or len(set(cr)) == 1):
            yield z, cr


def moradores(d):
    o, q = struct.unpack_from("<IH", d, 0x54)
    return [s8(d[z + 0x80:]) for z in range(o, o + 272 * q, 272)]


def pontos(d):
    """quem nasce nos pontos de surgimento da área"""
    o, q = struct.unpack_from("<II", d, 0x60)
    return [c for z in range(o, o + 200 * q, 200) for j in range(min(10, struct.unpack_from("<H", d, z + 0x74)[0])) if (c := s8(d[z + 0x24 + 8 * j:]))]


def saidas(d):
    """as áreas para onde se anda daqui (regiões de viagem)"""
    q, o = struct.unpack_from("<HI", d, 0x5A)
    return {s8(d[z + 0x38:]) for z in range(o, o + 196 * q, 196) if struct.unpack_from("<H", d, z + 0x20)[0] == 2} - {""}


def itens(d):
    """posições dos itens de uma ficha"""
    o, q = struct.unpack_from("<II", d, 0x2BC)
    return range(o, o + 20 * q, 20)


class Saga:
    def __init__(self, leitor, velhas=()):
        self.l = leitor
        self.fichas, self.roteiros = ({n.lower() for n in leitor.nomes(x)} for x in ("cre", "bcs"))
        self.itens = {n.lower() for n in leitor.nomes("itm")}
        self.are = {n.lower(): d for n in leitor.nomes("are") if len(d := leitor.ler(n, "are")) >= 0x11C}
        self.are.update({n: d for n, d in dict(velhas).items() if n in self.are})  # antes da vizinhança, que sai delas
        self.grupos = self._grupos()
        acoes = leitor.ler("action", "ids").decode("latin1")
        self.cria = self._acoes(acoes, "createcreature")
        self.mora = {n: collections.Counter(moradores(d)) for n, d in self.are.items()}
        for n, d in self.are.items():  # também mora ali quem nasce nos pontos e quem o roteiro da área cria; cada lista conta uma vez
            self.mora[n].update({x for c in pontos(d) for x in self.grupos.get(c, [c])} | self.criados(s8(d[0x94:])))
        self.vezes = sum(self.mora.values(), collections.Counter())
        self.vai = {n: saidas(d) & set(self.are) for n, d in self.are.items()}
        for n, para in list(self.vai.items()):
            for p in para:
                self.vai[p] = self.vai[p] | {n}
        self.historia, self.relogio = self._acoes(acoes, HISTORIA), self._acoes(acoes, "setglobaltimer")  # relógio de tática (o olho do observador) não é história
        self.frase, self.geral = self._frases()
        self._f, self._r, self.novas = {}, {}, {}

    @staticmethod
    def _acoes(ids, nomes):
        return {int(m[1], 0) for m in re.finditer(r"^\s*(0x[0-9a-fA-F]+|\d+)\s+(\w+\()", ids, re.M) if m[2].lower().startswith(nomes)}

    def criados(self, r):
        """as fichas que o roteiro r cria"""
        t = self.l.ler(r, "bcs").decode("latin1") if r in self.roteiros else ""
        return {c for n, corpo in re.findall(r"AC\n(\d+)OB(.*?)AC\n", t, re.S) if int(n) in self.cria for x in re.findall(r'"([^"]{1,8})"', corpo) if (c := x.lower()) in self.fichas}

    def _grupos(self):
        if "spawngrp" not in {n.lower() for n in self.l.nomes("2da")}:
            return {}
        nomes, *ls = [x.split() for x in self.l.ler("spawngrp", "2da").decode("latin1").splitlines()[2:] if x.strip()]
        return {n.lower(): [x[i + 1].lower() for x in ls if x[0].isdigit() and len(x) > i + 1 and x[i + 1] != "*"] for i, n in enumerate(nomes)}

    def _frases(self):
        """a frase que cada criatura já tem em alguma lista, e a que serve a mais criaturas diferentes"""
        frase, de = {}, collections.defaultdict(set)
        for d in self.are.values():
            if b := bloco(d):
                for j, c in enumerate(b[1]):
                    s, = struct.unpack_from("<i", d, b[0] + 0x20 + 4 * j)
                    if s > 0:
                        frase.setdefault(c, s)
                        de[s].add(c)
        return frase, max(de, key=lambda s: (len(de[s]), -s), default=-1)

    def ficha(self, c):
        if c not in self._f:
            d = self.novas.get(c) or (self.l.ler(c, "cre") if c in self.fichas else b"")
            self._f[c] = None if len(d) < 0x2D4 or d[:4] != b"CRE " else {
                "d": d, "xp": struct.unpack_from("<I", d, 0x14)[0], "poder": struct.unpack_from("<I", d, 0x18)[0], "vida": struct.unpack_from("<H", d, 0x26)[0],
                "nivel": max(d[0x234:0x237]), "tipo": TIPO.get(d[0x271], "monstro"), "conjura": d[0x273] in MAGOS | CLERIGOS}
        return self._f[c]

    def da_historia(self, r):
        """o roteiro faz alguma coisa que pertence à história?"""
        if r not in self._r:
            t = self.l.ler(r, "bcs").decode("latin1") if r in self.roteiros else ""
            atos = re.findall(r"AC\n(\d+)OB(.*?)AC\n", t, re.S)
            self._r[r] = any(int(n) in self.historia or '"GLOBAL' in corpo.upper() and int(n) not in self.relogio for n, corpo in atos)
        return self._r[r]

    def comum(self, c, vezes=2):
        f = self.ficha(c)
        if not f or re.fullmatch(r"uvy\d{3}", c) or self.vezes[c] < vezes or not f["xp"] or not f["vida"]:
            return False
        d = f["d"]
        if d[0x270] < 200 or s8(d[0x2CC:]) not in ("", "none") or struct.unpack_from("<I", d, 0x20)[0] & FORA_DO_AR:
            return False
        return not any(self.da_historia(s8(d[z:])) for z in (0x248, 0x250, 0x258, 0x260, 0x268))

    def perto(self, a):
        """[área, depois as ligadas a ela que são do mesmo tipo de lugar]"""
        amb = struct.unpack_from("<H", self.are[a], 0x48)[0] & AMBIENTE
        return [a] + sorted(p for p in self.vai[a] - {a} if struct.unpack_from("<H", self.are[p], 0x48)[0] & AMBIENTE == amb)

    def escolher(self, a, cr):
        """(comuns, conjurador ou None) que entram na lista cr da área a"""
        ref = [f for c in cr if (f := self.ficha(c))]
        nivel, vida = max(f["nivel"] for f in ref), max(f["vida"] for f in ref)
        poder = max(f["poder"] for f in ref)  # 0 em todos: o motor não conta, sai sempre o máximo
        tipos = {f["tipo"] for f in ref}
        combina, conjura = (set().union(*(t[x] for x in tipos)) for t in (COMBINA, CONJURA))
        nomes, comuns, mago = {f["d"][8:12] for f in ref}, [], None
        for p in self.perto(a):
            for c, _ in sorted(self.mora[p].items(), key=lambda x: (-x[1], x[0])):
                if c in cr or not self.comum(c):
                    continue
                f = self.ficha(c)
                if f["vida"] > VIDA * vida or f["poder"] > 2 * poder > 0 or not f["poder"] and poder or f["nivel"] < PISO * nivel:
                    continue
                if f["conjura"]:
                    if mago is None and f["tipo"] in conjura and f["nivel"] <= nivel + NIVEL_MAGO:
                        mago = c
                elif f["vida"] < PISO * vida:
                    continue
                elif len(comuns) < COMUNS and f["tipo"] in combina and f["nivel"] <= nivel + NIVEL and f["d"][8:12] not in nomes:  # nome igual = a mesma criatura para quem joga
                    comuns.append(c)
                    nomes.add(f["d"][8:12])
        if any(f["conjura"] for f in ref):
            mago = None  # já há quem lance magia
        return comuns[:9 - len(cr) + (mago is None)], mago

    def copia(self, c, xp, poder):
        """a cópia de c com esta experiência e este poder (a mesma cópia para os mesmos números)"""
        for n, de in self._de.items():
            if de == (c, xp, poder):
                return n
        d = bytearray(self.ficha(c)["d"])
        struct.pack_into("<II", d, 0x14, xp, poder)
        d[0x280:0x2A0] = bytes(32)
        for z in itens(d):
            i = s8(d[z:])
            t = self.l.ler(i, "itm") if i in self.itens else b""
            if len(t) >= 0x72 and (struct.unpack_from("<I", t, 0x34)[0] >= CARO or not struct.unpack_from("<I", t, 0x18)[0] & 4):
                struct.pack_into("<I", d, z + 16, struct.unpack_from("<I", d, z + 16)[0] | 8)
        n = f"uvy{len(self.novas):03d}"
        self.novas[n] = bytes(d)
        self._de[n] = (c, xp, poder)
        return n

    def mudar(self):
        """{área: dict(antes, depois, pesos, motivo, conjurador, d)} de todos os descansos; a chave do ponto é "área pN" (N = a ordem dele), e o "d" de cada um já traz os anteriores da mesma área"""
        self._de, saida, self.final = {}, {}, {}
        for a, d in sorted(self.are.items()):
            o, = struct.unpack_from("<I", d, 0x60)
            for chave, onde, b in [(a, DESCANSO, bloco(d))] + [(f"{a} p{(z - o) // 200 + 1}", PONTO, (z, cr)) for z, cr in pobres(d)]:
                if b:
                    x = saida[chave] = self.uma(a, self.final.get(a, d), *b, onde)
                    if x["depois"]:
                        self.final[a] = x["d"]
        return saida

    def uma(self, a, d, z, cr, onde=DESCANSO):
        r = {"antes": cr, "depois": None, "motivo": None, "conjurador": None, "maximo": struct.unpack_from("<H", d, z + onde["max"])[0]}
        if any(re.fullmatch(r"uvy\d{3}", c) for c in cr):
            return r | {"motivo": FEITO, "conjurador": self.quem_conjura(cr)}
        if any(c in self.grupos for c in cr):
            gente = {x for c in cr for x in self.grupos.get(c, [c])}
            return r | {"motivo": MISTO if len(gente) > 1 else GRUPO, "conjurador": self.quem_conjura(gente)}
        ref = [f for c in cr if (f := self.ficha(c))]
        if len(ref) < len(cr):
            return r | {"motivo": "a lista cita criatura que não existe"}
        teto = 0
        if onde is PONTO:
            if not all(self.comum(c, 1) for c in cr):
                return r | {"motivo": DELA, "conjurador": self.quem_conjura(cr)}
            maior = max(f["poder"] or PODER_NIVEL * f["nivel"] for f in ref)
            teto = next((m for p, m in SOLTO if maior <= p), 0)
        comuns, mago = self.escolher(a, cr)
        ja = self.quem_conjura(cr)
        cresce = teto > r["maximo"] or teto > 0 and struct.unpack_from("<H", d, z + onde["dif"])[0] < BASE  # máximo baixo, ou verba que nunca o alcança
        if not comuns and not mago and not cresce:
            varios = len({f["d"][8:12] for f in ref}) > 1
            return r | {"motivo": "já sorteia entre várias" if varios else SO_ELE, "conjurador": ja}
        dif, modo = (struct.unpack_from("<H", d, z + onde[x])[0] for x in ("dif", "modo"))
        velhos_pesos = d[z + onde["pesos"]:z + onde["pesos"] + len(cr)]
        pesos = list(velhos_pesos) if modo & 0x20 and any(velhos_pesos) else [1] * len(cr)
        velhos = [max(1, round(PESO_ORIGINAL * p / sum(pesos))) for p in pesos]
        somas = SOMAS.get(a[:2], (6, 18, 30))
        era = [conta(dif, r["maximo"], modo, pesos, [(f["poder"], f["xp"]) for f in ref], x, onde["div"]) for x in somas]
        entram = comuns + ([mago] if mago else [])
        seus = [f["poder"] or PODER_NIVEL * f["nivel"] if cresce else f["poder"] for f in ref]
        minimo = min(seus)
        media = sum(f["xp"] for f in ref) / len(ref)
        poderes = [max(minimo, self.ficha(c)["poder"] or cresce * PODER_NIVEL * self.ficha(c)["nivel"]) if minimo else 0 for c in entram]
        com = [(p, f["xp"]) for p, f in zip(seus, ref) if p]
        base = [media if not p else p * sum(x for _, x in com) / sum(p for p, _ in com) for p in poderes]
        maximo = r["maximo"]
        if cresce:
            maximo, dif = max(teto, maximo), max(dif, BASE)
        elif era[-1][0] <= 1 and minimo:
            maximo, dif = 1, max([dif] + [onde["div"] * p for p in poderes + seus])  # sempre foi um só: segue um, e todos cabem na verba

        def lista(k):
            xps = [max(1, min(self.ficha(c)["xp"], round(k * b))) for c, b in zip(entram, base)]
            fala = [struct.unpack_from("<i", d, z + onde["frases"] + 4 * i)[0] if onde["frases"] else 0 for i in range(len(cr))]
            x = [(q, c, max(1, min(f["xp"], round(k * f["xp"]))) if cresce else f["xp"], p, s, cresce) for q, c, f, p, s in zip(seus, cr, ref, velhos, fala)]
            x += [(p, c, q, PESO_NOVO, self.frase.get(c, self.geral), True) for c, p, q in zip(entram, poderes, xps)]
            return sorted(x, key=lambda y: y[0])  # a mais barata na frente, e no empate a original: senão o motor pode sortear para sempre (sorteio_sem_fim.py)

        def erro(k):
            x = lista(k)
            fica = [conta(dif, maximo, modo | MISTURA, [y[3] for y in x], [(y[0], y[2]) for y in x], n, onde["div"]) for n in somas]
            return sum(abs(math.log(max(1, f[1]) / max(1, e[1]))) for f, e in zip(fica, era))
        final = lista(min(FATORES, key=lambda k: (erro(k), abs(math.log(k)))))
        nomes = [self.copia(c, q, p) if copia else c for p, c, q, _, _, copia in final]
        n = bytearray(d)
        for j in range(10):
            c, p, frase = (nomes[j], final[j][3], final[j][4]) if j < len(final) else ("", 0, -1)
            if onde["frases"]:
                struct.pack_into("<i", n, z + onde["frases"] + 4 * j, frase)
            n[z + onde["lista"] + 8 * j:z + onde["lista"] + 8 + 8 * j] = c.upper().encode().ljust(8, b"\0")
            n[z + onde["pesos"] + j] = p
        for x, y in (("n", len(final)), ("dif", dif), ("max", maximo), ("modo", modo | MISTURA)):
            struct.pack_into("<H", n, z + onde[x], y)
        fica = [conta(dif, maximo, modo | MISTURA, [y[3] for y in final], [(y[0], y[2]) for y in final], x, onde["div"]) for x in somas]
        return r | {"depois": nomes, "pesos": [x[3] for x in final], "novos": comuns, "conjurador": mago or ja, "mago": mago, "d": bytes(n), "novo_maximo": maximo, "conta": list(zip(somas, era, fica))}

    def quem_conjura(self, cr):
        return next((c for c in cr if (f := self.ficha(c)) and f["conjura"]), None)

    def sem_mago(self, r):
        tipos = {f["tipo"] for c in r["antes"] for x in self.grupos.get(c, [c]) if (f := self.ficha(x))}
        return SEM_CONJURADOR["fera" if tipos == {"fera"} else None]


def conta(dif, mx, modo, pesos, fs, soma, div=1):
    """(criaturas, experiência) médias, pela conta do motor (docs/ENCONTROS-FORMULA.md): verba = dificuldade x soma dos níveis, e nos pontos de surgimento (div 100) um centésimo disso; fs = [(poder, experiência)] da lista"""
    t, total = sum(pesos), dif * soma // div
    if not modo & 0x40:
        r = [(q := min(mx, max(1, total // p)) if p else mx, q * (x if p <= total else fs[0][1])) for p, x in fs]
        return tuple(sum(w * v[k] for w, v in zip(pesos, r)) / t for k in (0, 1))
    memo = {}

    def resta(verba, n):  # valor esperado do que ainda sai; quem não cabe encerra
        if n == mx:
            return 0.0, 0.0
        if (verba, n) not in memo:
            q = x = 0.0
            for w, (p, e) in zip(pesos, fs):
                if p <= verba:
                    a, b = resta(verba - p, n + 1)  # poder 0 não gasta verba: vai até o máximo
                    q, x = q + w / t * (1 + a), x + w / t * (e + b)
                elif n == 0:  # a primeira que não cabe dá lugar à primeira da lista, sozinha
                    q, x = q + w / t, x + w / t * fs[0][1]
            memo[verba, n] = q, x
        return memo[verba, n]
    return resta(min(total, mx * max(p for p, _ in fs)), 0)


def experiencia(s, d, soma):
    """(criaturas, experiência) médias do descanso da área d"""
    z, cr = bloco(d)
    dif, mx, modo = (struct.unpack_from("<H", d, z + o)[0] for o in (0x9A, 0xA4, 0xAC))
    return conta(dif, mx, modo, list(d[z + 0xAE:z + 0xAE + len(cr)]) if modo & 0x20 else [1] * len(cr), [(s.ficha(c)["poder"], s.ficha(c)["xp"]) for c in cr], soma)


def partes(r):
    return [(nome, {a: x for a, x in r.items() if (" " in a) == ponto}) for nome, ponto in (("descansos", False), ("pontos pobres", True))]


def documento(s, r):
    ls = ["# Quem interrompe o descanso e quem nasce nos pontos pobres, um por um (P239 e P240)", "",
          "Gerado por `ferramentas/descanso_variado.py medir JOGO --md`. Não editar à mão. Fonte de quem entra: os moradores do próprio lugar no jogo. É conta de papel, não partida.",
          "Os outros pontos de surgimento já têm os bandos do 1660 (ENCONTROS-FORMULA.md); as emboscadas de viagem, os do 1720.", ""]
    for nome, x in partes(r):
        muda = sum(bool(y["depois"]) for y in x.values())
        ls += [f"## {nome.capitalize()}: {len(x)}, mudam {muda}, {sum(bool(y['conjurador']) for y in x.values())} com mago ou clérigo; os outros têm o motivo", "",
               "| Onde | Máximo | Quem já vinha | Quem entra | Conjurador, ou o motivo |", "|---|---|---|---|---|"]
        for a, y in sorted(x.items()):
            entra = (", ".join(y["novos"] + [y["mago"]] * bool(y["mago"])) or "os mesmos, em mais gente") if y["depois"] else f"fica: {y['motivo']}"
            mx = y["maximo"] if y.get("novo_maximo", y["maximo"]) == y["maximo"] else f"{y['maximo']} -> {y['novo_maximo']}"
            ls.append(f"| {a} | {mx} | {', '.join(dict.fromkeys(y['antes']))} | {entra} | {y['conjurador'] or s.sem_mago(y)} |")
        ls.append("")
    return "\n".join(ls)


def antes_do_2620(jogo):
    """{área: bytes} como o WeiDU as guardou antes do 2620 (bandos_equilibrados.tph), que entra depois: a bicharada que ele troca vira vizinha de outro ponto, e a conta daqui mudaria de ideia (AR1200, 30/12/2026). O que ele fez, quem confere é o bandos_equilibrados.py"""
    return {x.stem.lower(): x.read_bytes() for x in (jogo / "univo_eet/backup/2620").glob("*") if x.suffix.lower() == ".are"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("acao", choices=("medir", "montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print(f"{a.jogo}: não é pasta de jogo")
        return 2
    velhas = antes_do_2620(a.jogo) if a.acao == "conferir" else {}
    if velhas:
        print(f"{len(velhas)} áreas julgadas como eram antes do 2620")
    s = Saga(lojas_itens.Leitor(a.jogo), velhas)
    r = s.mudar()
    muda = {n: x for n, x in r.items() if x["depois"]}
    if a.acao == "montar":
        if not a.pasta:
            ap.error("montar pede a PASTA")
        if a.pasta.exists() and any(a.pasta.iterdir()):
            print(f"{a.pasta}: não está vazia")
            return 2
        if not muda:
            print("nada a mudar: o 2570 já está neste jogo?")
            return 2
        a.pasta.mkdir(parents=True, exist_ok=True)
        for n, d in s.novas.items():
            (a.pasta / f"{n}.cre").write_bytes(d)
        for n, d in s.final.items():
            (a.pasta / f"{n}.are").write_bytes(d)
        print(f"{len(muda)} encontros em {len(s.final)} áreas, e {len(s.novas)} fichas, em {a.pasta}")
        return 0
    for nome, x in partes(r):
        m = {n: y for n, y in x.items() if y["depois"]}
        print(f"{len(x)} {nome}; mudam {len(m)}; com conjurador {sum(bool(y['conjurador']) for y in x.values())} (entram agora {sum(bool(y['mago']) for y in m.values())})")
        for motivo, q in collections.Counter(y["motivo"] for y in x.values() if y["motivo"]).most_common():
            print(f"  fica {q}: {motivo}")
        contas = [(n, *c) for n, y in m.items() for c in y["conta"]]
        razao = sorted((round(f[1] / max(1, e[1]), 2), n, soma) for n, soma, e, f in contas)
        if razao:
            (q0, x0), (q1, x1) = ([sum(c[k][i] for c in contas) / len(contas) for i in (0, 1)] for k in (2, 3))
            print(f"  nos níveis em que se chega ali: {q0:.1f} -> {q1:.1f} criaturas; experiência {x0:.0f} -> {x1:.0f}; metade entre {razao[len(razao) // 4][0]} e {razao[3 * len(razao) // 4][0]} da original; as pontas: {razao[:3]} {razao[-3:]}")
    print(f"fichas novas {len(s.novas)}")
    if a.acao == "conferir":
        return 1 if muda else 0
    if a.md:
        a.md.write_text(documento(s, r), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

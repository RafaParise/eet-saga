#!/usr/bin/env python3
"""cor_e_figura.py - P147, parte de dados: o ícone, a figura do inventário e o boneco do mapa mostram o mesmo item, com as mesmas cores? (só lê)

Olha arma, escudo e elmo que se largam. A cor do boneco sai do efeito 7 do próprio item, por parte (metal, couro, armadura...); o arquivo do boneco só diz onde cada parte fica.
  SÓ NA FIGURA / SÓ NO MAPA  a parte que o item pinta aparece no inventário e não no boneco do mapa, ou o contrário
  NEM APARECE                o item pinta uma parte que o desenho dele não tem em lugar nenhum
  OUTRO LUGAR                a arma pinta o elmo, o elmo pinta o corpo etc.: vestir o item muda a cor de outra coisa
  ALTURA                     a parte pintada existe no boneco da maioria das alturas de corpo e falta nesta
  LETRAS                     o tipo do item usa um boneco que é de outro tipo (espada com boneco de machado), e nenhum jogo comprado faz isso
  COR                        as cores do ícone ficam longe das da figura, mais do que 95% dos itens daquela classe nos jogos comprados
  APAGADA                    parte que se vê no inventário e ficou sem tinta: ou o item tem ali o brilho que pulsa e nenhuma cor por baixo (o "escudos mágicos brilham" do
                             cdtweaks troca um pelo outro), ou o jogo comprado a pinta e nenhum comprado é igual ao item daqui. Sai da cor de quem veste
Conta à parte, sem acusar: TONS, os tons mais claros (ou os mais escuros) da parte pintada são de outra cor que os do ícone, acima dos 95% dos comprados;
serve também a quem tem menos da metade pintada. SEM TINTA, desenho com mais da metade em partes que o item não pinta. A cor delas é escolha do motor e este programa não a adivinha.

Uso: python3 cor_e_figura.py JOGO [--ferramentas PASTA] [--originais PASTA...] [--motivos JSON] [--json SAIDA] [--md SAIDA] [--folha PNG] [--conserto TPH]
  --originais  os jogos comprados: dão a régua da COR e das LETRAS; o que já é assim lá ganha motivo ("de fábrica" ou "arte original")
  --folha      os 40 piores da COR lado a lado (ícone, figura, boneco), para olho de gente; precisa do PIL. É arte do jogo: não sai do PC
  --conserto   remendo WeiDU que devolve a tinta do jogo comprado aos itens em que ela fica pelo menos 5 mais perto do ícone que está no jogo hoje
Saída 0 = nada sem motivo; 1 = há achado; 2 = não deu para ler. Só saem códigos e números, nenhum texto do jogo.
NÃO prova: forma do desenho, a cor que o motor dá ao que não tem tinta, nem brilho de efeito. Isso é foto em jogo.
"""
import argparse
import collections
import fnmatch
import hashlib
import io
import json
import math
import re
import struct
import sys
import zlib
from pathlib import Path

import cobertura_bonecos as cob
import gemeas

PARTES = ("metal", "cor menor", "cor maior", "pele", "couro", "armadura", "cabelo")
OITO = (1, 2, 1, 0, 4, 4, 1)  # as faixas misturadas de 8 tons, de 0x58 a 0x8F (a mesma tabela do gerar_aparencias.py)
LUGAR = {"arma": 1, "escudo": 2, "elmo": 3}
VISIVEL = 0.1  # fatia da figura abaixo da qual a parte sem tinta não conta
QUADROS = 4  # direções olhadas em cada boneco do mapa


def abre(b):
    return zlib.decompress(b[12:]) if b[:4] == b"BAMC" else b


def quadros(b, quais=None):
    """[(largura, altura, pontos)] e a paleta de um BAM V1; quais = quantos ciclos olhar (o primeiro quadro de cada) ou None para todos os quadros"""
    if b[:8] != b"BAM V1  ":
        raise ValueError("só BAM V1")
    nf, nc, rle = struct.unpack_from("<HBB", b, 8)
    of, op, ol = struct.unpack_from("<3I", b, 12)
    pal = [(b[op + 4 * i + 2], b[op + 4 * i + 1], b[op + 4 * i]) for i in range(256)]
    if quais is None:
        lista = range(nf)
    else:
        lista = [struct.unpack_from("<H", b, ol + 2 * p)[0] for n, p in (struct.unpack_from("<HH", b, of + 12 * nf + 4 * i) for i in range(min(nc, quais))) if n]
    out = []
    for q in lista:
        if q >= nf:
            continue
        w, h, _, _, o = struct.unpack_from("<HHhhI", b, of + 12 * q)
        n, p, px = w * h, o & 0x7FFFFFFF, bytearray()
        if o >> 31:
            px += b[p:p + n]
        else:
            while len(px) < n and p < len(b):
                if b[p] == rle and p + 1 < len(b):
                    px += bytes([rle]) * (b[p + 1] + 1)
                    p += 2
                else:
                    px.append(b[p])
                    p += 1
        out.append((w, h, bytes(px[:n])))
    return out, pal


def parte(i):
    """(parte, tom) de um ponto em cor falsa; None para o vazio e a sombra"""
    if i < 4:
        return None
    if i < 88:
        return divmod(i - 4, 12)
    return OITO[(i - 88) // 8] if i < 0x90 else 3 if 0xB0 <= i < 0xB8 else 4, 2 + i % 8


def pontos(b, quais):
    """Counter de (parte, tom) somado nos quadros olhados; as faixas puras decidem se a parte existe (as misturadas só colorem)"""
    c, puras = collections.Counter(), collections.Counter()
    qs = quadros(b, quais)[0]
    if quais is None and len(qs) > 1:
        # figura do inventário: duas peças, uma de cada lado da mão. A primeira é a principal, menos em S2, SL e F3, onde é a migalha do cabo: aí contam as duas
        cheio = [sum(1 for x in px if x > 1) for _, _, px in qs]
        qs = qs[:1] if cheio[0] >= max(cheio) else qs
    for _, _, px in qs:
        for i, n in collections.Counter(px).items():
            if p := parte(i):
                c[p] += n
                if i < 88:
                    puras[p[0]] += n
    return c, puras


def tem(puras, p):
    """a parte existe de verdade: 3 pontos ou mais e 2% do desenho"""
    return puras[p] >= 3 and puras[p] >= 0.02 * sum(puras.values())


def falta(puras, p):
    return not puras[p]


def tintas(b):
    """{lugar inteiro: cor} do efeito 7 que vale com o item vestido; 0xFF pinta tudo"""
    of, ini, n = struct.unpack_from("<IHH", b, 0x6A)
    out = {}
    for i in range(ini, ini + n):
        p = of + 48 * i
        if p + 48 <= len(b) and struct.unpack_from("<H", b, p)[0] == 7:
            cor, lugar = struct.unpack_from("<iI", b, p + 4)
            out[lugar & 0xFF] = cor & 0xFF
    return out


def lab(c):
    r, g, b = ((x / 255 / 12.92 if x <= 10 else ((x / 255 + 0.055) / 1.055) ** 2.4) for x in c)
    f = [t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505, 0.2126 * r + 0.7152 * g + 0.0722 * b, (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def resume(cores):
    """Counter de RGB -> [(lab, peso)] em casas de 16 tons; o quase preto é contorno e sai"""
    c = collections.defaultdict(lambda: [0, 0, 0, 0])
    for (r, g, b), n in cores.items():
        if max(r, g, b) >= 40:
            x = c[r >> 4, g >> 4, b >> 4]
            for i, v in enumerate((r * n, g * n, b * n, n)):
                x[i] += v
    tot = sum(x[3] for x in c.values())
    return [(lab((x[0] / x[3], x[1] / x[3], x[2] / x[3])), x[3] / tot) for x in c.values() if x[3] >= 0.01 * tot]


def distancia(a, b):
    """quanto cada cor de um lado anda até a mais parecida do outro, nos dois sentidos; o claro-escuro vale metade, porque o ícone tem luz própria"""
    def vai(x, y):
        s = sum(p for _, p in x)
        return sum(p * min(math.sqrt(((l - m) / 2) ** 2 + (u - v) ** 2 + (s_ - t) ** 2) for (m, v, t), _ in y) for (l, u, s_), p in x) / s
    return (vai(a, b) + vai(b, a)) / 2 if a and b else None


def tons(a, b):
    """(quanto, "claros" ou "escuros"): a cor média do quarto mais claro de um lado contra a do outro, e a do mais escuro; vale a pior.
    25/12/2026: a tinta 94 vai do vermelho ao creme; na média combinava com o ícone vermelho, e o escudo saía branco em jogo"""
    def ponta(x, sinal):
        falta, soma = 0.25 * sum(q for _, q in x), [0.0, 0.0, 0.0]
        total = falta
        for cor, q in sorted(x, key=lambda z: sinal * z[0][0]):
            q = min(q, falta)
            soma = [s + v * q for s, v in zip(soma, cor)]
            falta -= q
            if falta <= 1e-9:
                break
        return [s / total for s in soma]
    if not a or not b:
        return None
    return max((round(math.sqrt(((x[0] - y[0]) / 2) ** 2 + (x[1] - y[1]) ** 2 + (x[2] - y[2]) ** 2), 1), nome)
               for nome, s in (("claros", -1), ("escuros", 1)) for x, y in ((ponta(a, s), ponta(b, s)),))


def media(cores):
    n = sum(cores.values())
    return "#" + "".join(f"{round(sum(c[i] * q for c, q in cores.items()) / n):02x}" for i in range(3)) if n else "-"


def degrades(j):
    """a tabela de tintas do jogo: 12 tons por cor"""
    from PIL import Image
    p = j.k.ov.get("RANGES12.BMP")
    im = Image.open(io.BytesIO(p.read_bytes() if p else j.k.ler("RANGES12", 1))).convert("RGB")
    return [[im.getpixel((x, y)) for x in range(12)] for y in range(im.height)]


def classe(t):
    return "elmo" if t in cob.ELMO else "escudo" if t in cob.ESCUDO else "arma" if t in cob.ARMAS else None


class Arte:
    """os desenhos do jogo, lidos uma vez só, e a conta de cor entre ícone e figura"""

    def __init__(self, j, graus):
        self.j, self.graus, self.bams, self.memo, self.icones, self.distas = j, graus, j.nomes(cob.BAM), {}, {}, {}

    def desenho(self, n, quais):
        if n not in self.memo:
            try:
                self.memo[n] = pontos(abre(self.j.pega(n, cob.BAM)), quais) if n in self.bams else None
            except (ValueError, struct.error, zlib.error, KeyError, IndexError):
                self.memo[n] = None
        return self.memo[n]

    def icone(self, n):
        if n not in self.icones:
            self.icones[n] = None
            try:
                qs, pal = quadros(abre(self.j.pega(n, cob.BAM)))
                # a sombra: no ícone daqui é o índice 1; nos jogos comprados é o preto puro em outro índice, e contada virava "peça preta" (25/12/2026)
                px = collections.Counter(max(qs, key=lambda q: sum(1 for x in q[2] if x > 1))[2])
                sombra = () if px[1] and tuple(pal[1]) == (0, 0, 0) else {i for i, x in enumerate(pal) if tuple(x) == (0, 0, 0)}
                c = collections.Counter()
                for i, q in px.items():
                    if i > 1 and i not in sombra:
                        c[pal[i]] += q
                self.icones[n] = c
            except (ValueError, struct.error, zlib.error, KeyError, IndexError):
                pass
        return self.icones[n]

    def mede(self, ic, letras, minhas):
        """(quanto da figura tem tinta, distância, cor do ícone, cor da figura, tons); distância None = não dá para comparar"""
        chave = ic, letras, tuple(sorted(minhas.items()))
        if chave not in self.distas:
            fig, i = self.desenho(f"WPL{letras}INV", None), self.icone(ic)
            pintado = {k: v for k, v in fig[0].items() if k[0] in minhas} if fig else {}
            quanto = round(sum(pintado.values()) / max(1, sum(fig[0].values())), 2) if fig else 0
            r = quanto, None, None, None, None
            if quanto >= 0.2 and i:
                c = collections.Counter()
                for (q, tom), v in pintado.items():
                    c[self.graus[minhas[q] % len(self.graus)][tom]] += v
                ri, rc = resume(i), resume(c)
                d = distancia(ri, rc) if quanto >= 0.5 else None  # com menos da metade pintada, o que o motor pinta decide a impressão geral
                r = quanto, None if d is None else round(d, 1), media(i), media(c), tons(ri, rc)
            self.distas[chave] = r
        return self.distas[chave]


def das_partes(cor, cl):
    """{parte: cor} do que as tintas pintam no próprio desenho do item"""
    if 0xFF in cor:
        return {i: cor[0xFF] for i in range(7)}
    return {k & 15: v for k, v in cor.items() if k >> 4 == LUGAR[cl] and k & 15 < 7}


def levanta(j, graus, arte=None, grandes=None):
    """{item: ficha} com o que cada um mostra em cada lugar, e os achados que não dependem dos originais.
    `grandes` = {letras do boneco gigante: letras do comum}: parte que já falta no comum da mesma altura não é falta do ampliado"""
    arte = arte or Arte(j, graus)
    desenho = arte.desenho
    novas = sorted({(x[2], x[3], x[4]) for x in cob.corpos(j)[0] if x[1] == "novo"})
    fichas, achados = {}, []
    for n in sorted(j.nomes(cob.ITM)):
        b = j.pega(n, cob.ITM)
        p = cob.pedidos(b)
        if not p or not p[1] or not (cl := classe(p[0])):
            continue
        t, letras = p[:2]
        ic = b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()
        cor = tintas(b)
        minhas = das_partes(cor, cl)
        f = fichas[n] = {"tipo": cob.TIPOS[t], "classe": cl, "letras": letras, "ícone": ic, "tintas": sorted(cor.items()), "distância": None}
        fora = sorted({k >> 4 for k in cor if k != 0xFF and k >> 4 != LUGAR[cl]})
        if fora:
            achados.append(("OUTRO LUGAR", n, letras, " ".join({0: "corpo", 1: "arma", 2: "escudo", 3: "elmo"}.get(x, f"lugar {x:X}0") for x in fora)))
        fig, mapa = desenho(f"WPL{letras}INV", None), desenho(f"WQL{letras}G1", QUADROS)
        if not fig or not mapa:
            f["sem desenho"] = True  # quem acusa arquivo que falta é a cobertura_bonecos.py
            continue
        if 0xFF not in cor:
            pulsa = {onde & 0xFF for op, _, onde, _, _ in brilhos(b) if op == 9}
            por = collections.Counter()
            for (q, _), v in fig[0].items():
                por[q] += v
            f["sem tinta"] = {q: LUGAR[cl] << 4 | q in pulsa for q, v in sorted(por.items()) if q not in minhas and v >= VISIVEL * sum(por.values())}  # {parte: tem brilho ali?}
            for q in sorted(minhas):
                if tem(fig[1], q) and falta(mapa[1], q):
                    achados.append(("SÓ NA FIGURA", n, letras, PARTES[q]))
                elif tem(mapa[1], q) and falta(fig[1], q):
                    achados.append(("SÓ NO MAPA", n, letras, PARTES[q]))
                elif falta(mapa[1], q) and falta(fig[1], q):
                    achados.append(("NEM APARECE", n, letras, PARTES[q]))
        f["arte"] = [hashlib.sha1(abre(j.pega(x, cob.BAM))).hexdigest()[:12] for x in (f"WPL{letras}INV", f"WQL{letras}G1")]
        f["pintado"], f["distância"], f["cor do ícone"], f["cor da figura"], f["tons"] = arte.mede(ic, letras, minhas)
    # as alturas: a mesma parte tem de existir no boneco de todas
    for letras, cl in sorted({(f["letras"], f["classe"]) for f in fichas.values()}):
        usadas = {k & 15 for f in fichas.values() if f["letras"] == letras and f["classe"] == cl for k, _ in f["tintas"] if k >> 4 == LUGAR[cl] and k & 15 < 7}
        alturas = sorted({x[{"arma": 0, "escudo": 1, "elmo": 2}[cl]] for x in novas})
        d = {a: x for a in alturas if (x := desenho(f"{a}{letras}G1", QUADROS))}
        for q in sorted(usadas):
            com = [a for a in d if tem(d[a][1], q)]
            if len(com) * 2 > len(d):
                achados += [("ALTURA", a, letras, PARTES[q]) for a in d if falta(d[a][1], q)
                            and not (letras in (grandes or {}) and (x := desenho(f"{a}{grandes[letras]}G1", QUADROS)) and falta(x[1], q))]
    return fichas, achados


def regua(originais, valor=lambda f: f["distância"]):
    """{classe: distância que 95% dos itens comprados não passam}; precisa de 20 itens medidos"""
    d = collections.defaultdict(list)
    for fichas in originais.values():
        for f in fichas.values():
            if valor(f) is not None:
                d[f["classe"]].append(valor(f))
    return {c: sorted(v)[math.ceil(0.95 * len(v)) - 1] for c, v in d.items() if len(v) >= 20}


def dos_tons(f):
    return f["tons"][0] if f.get("tons") else None


def compara(fichas, originais, lim):
    """os achados que precisam dos jogos comprados: LETRAS, COR e APAGADA"""
    pares = {(f["tipo"], f["letras"]) for x in originais.values() for f in x.values()}
    la = collections.Counter(p for p in ((f["letras"], f["tipo"]) for x in originais.values() for f in x.values()))
    aqui = collections.Counter((f["letras"], f["tipo"]) for f in fichas.values())
    out = []
    for n, f in fichas.items():
        la_ = [x[n] for x in originais.values() if n in x and x[n]["letras"] == f["letras"]]
        for q, pulsa in f.get("sem tinta", {}).items():
            tinha = any(LUGAR[f["classe"]] << 4 | q in dict(o["tintas"]) for o in la_) and all(o["tintas"] != f["tintas"] for o in la_)
            if pulsa or tinha:
                out.append(("APAGADA", n, f["letras"], f"{PARTES[q]}, {'brilho sem cor' if pulsa else 'o comprado pinta'}"))
        por = {t: q for (l, t), q in (la if any(l == f["letras"] for l, _ in la) else aqui).items() if l == f["letras"]}
        dono = max(sorted(por), key=por.get)
        if originais and (f["tipo"], f["letras"]) not in pares and dono != f["tipo"]:
            out.append(("LETRAS", n, f["letras"], f"{f['tipo']} com boneco de {dono}"))
        if f["distância"] is not None and f["distância"] > lim.get(f["classe"], math.inf):
            out.append(("COR", n, f["letras"], f"{f['distância']} (régua {lim[f['classe']]}): ícone {f['cor do ícone']}, figura {f['cor da figura']}"))
    return out


def ampliadas(jogo):
    """{letras do boneco gigante: letras do comum} do componente 1200: a mesma arte, maior; {} se ele nao estiver la"""
    p = Path(jogo) / "univo_eet/lib/gigantes.tph"
    return {novas: velhas for velhas, novas in re.findall(r"STRING_EQUAL_CASE ~(\w\w)~ BEGIN\s+WRITE_ASCII 0x22 ~(\w\w)~", p.read_text(encoding="utf-8"))} if p.exists() else {}


def separa(achados, fichas, originais, achados_la, base=None, motivos=None, grandes=None):
    """(sem motivo, com motivo). Motivos: "de fábrica" = há lá um item com o mesmo ícone, letras e tintas (o nome pode ter mudado ao portar);
    "arte original" = figura e boneco são, byte a byte, os de lá, e então a parte que falta num deles já falta lá; a altura da raça nova responde pela de origem.
    "sem efeito" = NEM APARECE: a tinta não acha a parte em desenho nenhum, e figura e boneco saem iguais. `motivos` = {"TIPO ITEM": "por quê"}, com curingas"""
    base, grandes, aberto, motivo = base or {}, grandes or {}, [], []
    iguais, artes = collections.defaultdict(set), collections.defaultdict(set)
    for j, x in originais.items():
        for f in x.values():
            iguais[f["ícone"], f["letras"], tuple(f["tintas"])].add(j)
            artes[tuple(f.get("arte", ()))].add(j)
    for t, n, l, d in achados:
        mot = ""
        if t == "SÓ NA FIGURA" and l == "CB" and d == "cor maior":
            motivo.append((t, n, l, d, "a seta armada na besta, na cor da munição (P295): o ícone é da besta sozinha"))
            continue
        if t == "APAGADA":
            pass  # o BG:EE também apagou a cor de uns escudos e deixou o brilho: "de fábrica" esconderia o defeito. Só motivo escrito
        elif t == "ALTURA":
            de = [j for j, a in achados_la.items() if (t, base.get(n, n), l, d) in a]
            mot = de and "de fábrica"
        else:
            f = fichas[n]
            de = iguais.get((f["ícone"], f["letras"], tuple(f["tintas"])), ())
            mot = de and "de fábrica"
            if not de and t in ("SÓ NA FIGURA", "SÓ NO MAPA") and f.get("arte"):
                de = artes.get(tuple(f["arte"]), ())
                mot = de and "arte original"
            if not de and t == "COR":
                la = [f"{j}: {x[n]['distância']}, figura {x[n]['cor da figura']}" for j, x in originais.items() if n in x and x[n]["distância"] is not None]
                d += "; no comprado, " + ("; ".join(la) if la else "não existe com esse nome")
        if not mot and l in grandes and t in ("ALTURA", "SÓ NA FIGURA", "SÓ NO MAPA"):
            # o gigante e o boneco comum ampliado: o que falta nele tem de faltar igual no comum, la no comprado
            de = [j for j, a in achados_la.items() if any(x[0] == t and x[2:4] == (grandes[l], d) and (t != "ALTURA" or x[1] == base.get(n, n)) for x in a)]
            mot = de and f"boneco {grandes[l]} ampliado, igual ao de fábrica"
        mot = f"{mot}: {', '.join(sorted(de))}" if mot else ""
        if not mot:
            mot = next((m for k, m in (motivos or {}).items() if fnmatch.fnmatchcase(f"{t} {n}", k) or k == f"{t} {n} {l}"), "")
        mae = fichas.get(gemeas.original(n).upper())
        if not mot and t == "COR" and mae and mae is not fichas[n] and (mae["ícone"], mae["tintas"]) == (fichas[n]["ícone"], fichas[n]["tintas"]):
            # a bastarda de duas maos e a de uma: mesmo icone, mesmas tintas, outra figura. Se a de uma e de fabrica, a cor da irma tambem e
            de = iguais.get((mae["ícone"], mae["letras"], tuple(mae["tintas"])), ())
            mot = de and f"cor da {gemeas.original(n).upper()}, de fábrica: {', '.join(sorted(de))}" or ""
        if not mot and gemeas.original(n) != n:
            mot = next((m for k, m in (motivos or {}).items() if fnmatch.fnmatchcase(f"{t} {gemeas.original(n).upper()}", k)), "")
        if not mot and t == "NEM APARECE":
            mot = "sem efeito: nenhum dos dois desenhos tem a parte"
        (motivo if mot else aberto).append((t, n, l, d, mot))
    return aberto, motivo


def brilhos(b):
    """os efeitos 7, 8 e 9 (tinta, brilho fixo e brilho que pulsa) que valem com o item vestido, na ordem: (opcode, valor, lugar, alvo, duração)"""
    of, ini, n = struct.unpack_from("<IHH", b, 0x6A)
    ps = [of + 48 * i for i in range(ini, ini + n) if of + 48 * i + 48 <= len(b)]
    return [(op, *struct.unpack_from("<iI", b, p + 4), b[p + 2], b[p + 12]) for p in ps if (op := struct.unpack_from("<H", b, p)[0]) in (7, 8, 9)]


def conserta(j, arte, fichas, jogos, originais, ganho=5):
    """{item: (antes, depois, jogo, brilhos de lá)} de quem fica pelo menos `ganho` mais perto do ícone QUE ESTÁ NESTE JOGO com as tintas do comprado; mesmas letras só"""
    out = {}
    for n, f in fichas.items():
        for nome, x in originais.items():
            la = x.get(n)
            if not la or la["letras"] != f["letras"] or la["tintas"] == f["tintas"] or f["distância"] is None:
                continue
            d = arte.mede(f["ícone"], f["letras"], das_partes(dict(la["tintas"]), f["classe"]))[1]
            if d is not None and f["distância"] - d >= ganho and (n not in out or d < out[n][1]):
                out[n] = f["distância"], d, nome, brilhos(jogos[nome].pega(n, cob.ITM))
    return out


# a parte sem tinta no jogo comprado que o componente 1160 (cor própria em toda parte) preenche, com a cor que ele dá. Vai aqui também porque o remendo tira tudo antes de pôr:
# instalado depois do 1160, a parte voltava a sair da cor de quem veste (31/12: três dos 45)
FALTAM = {"BDSHLD01": [(7, 144, 0x24, 1, 2)], "SLNG04": [(7, 43, 0x10, 1, 2)], "SLNG06": [(7, 38, 0x10, 1, 2)]}


def tph(trocas):
    """o remendo WeiDU: tira tinta e brilho de quem veste o item (e das cópias UVJ dele) e põe os do jogo comprado; nada mais do item muda. Dá no mesmo antes ou depois dos componentes 1110, 1160 e 1970"""
    s = ["// Gerado por cor_e_figura.py; não editar à mão. Devolve a tinta original aos itens em que ela combina melhor com o ícone (P147).", ""]
    for n, (antes, depois, bs) in ((c, (z[0], z[1], [*z[3], *FALTAM.get(n, ())])) for n, z in sorted(trocas.items()) for c in gemeas.com_copias(n)):
        s += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{n}.itm~ THEN BEGIN // {antes} -> {depois}", f"  COPY_EXISTING ~{n}.itm~ ~override~"]
        s += [f"    LPF DELETE_EFFECT INT_VAR check_globals = 1 check_headers = 0 match_opcode = {op} END" for op in (7, 8, 9)]
        s += [f"    LPF ADD_ITEM_EQEFFECT INT_VAR insert_point = {i} opcode = {op} target = {alvo} timing = {dura} parameter1 = {v if v >= 0 else f'(0 - {-v})'} parameter2 = {lugar} END" for i, (op, v, lugar, alvo, dura) in enumerate(bs)]
        s += ["  BUT_ONLY", "END", ""]
    return "\n".join(s)


def relatorio(fichas, aberto, motivo, lim, lim_tons=None):
    ca, cm = (collections.Counter(x[0] for x in y) for y in (aberto, motivo))
    med = [f for f in fichas.values() if f["distância"] is not None]
    pouco = [f for f in fichas.values() if f.get("pintado", 1) < 0.5]
    s = [f"{len(fichas)} itens (arma, escudo e elmo); cor comparada em {len(med)}; {len(pouco)} SEM TINTA (a cor é do motor); {sum('sem desenho' in f for f in fichas.values())} sem figura ou boneco.",
         "Régua da COR: " + (", ".join(f"{c} {v}" for c, v in sorted(lim.items())) or "sem os jogos comprados, não há") + ".",
         "Régua dos TONS: " + (", ".join(f"{c} {v}" for c, v in sorted((lim_tons or {}).items())) or "sem os jogos comprados, não há") + ".", "",
         "| Achado | Sem motivo | Com motivo |", "|---|---|---|", *(f"| {t} | {ca[t]} | {cm[t]} |" for t in sorted(ca | cm)), ""]
    for t in sorted(ca):
        xs = [x for x in aberto if x[0] == t]
        s += [f"## {t}", ""]
        if t == "COR":
            xs.sort(key=lambda x: -fichas[x[1]]["distância"])
            s += [f"- {n} ({l}, {fichas[n]['ícone']}): {d}" for _, n, l, d, _ in xs]
        else:
            por = collections.defaultdict(list)
            for _, n, l, d, _ in xs:
                por[l, d].append(n)
            s += [f"- {l}, {d}: {len(ns)} — {' '.join(ns[:12])}{' ...' if len(ns) > 12 else ''}" for (l, d), ns in sorted(por.items(), key=lambda x: (-len(x[1]), x[0]))]
        s.append("")
    return "\n".join(s)


def folha(j, graus, fichas, piores, saida):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (4 * 300, 10 * 150), (90, 90, 90))
    d = ImageDraw.Draw(im)
    for k, n in enumerate(piores[:40]):
        f, x0, y0 = fichas[n], k % 4 * 300, k // 4 * 150
        d.text((x0 + 4, y0 + 2), f"{n} {f['letras']} {f['distância']}", fill=(255, 255, 255))
        pinta = {c & 15: v for c, v in f["tintas"] if c >> 4 == LUGAR[f["classe"]] or c == 0xFF}
        for c, nome in enumerate((f["ícone"], f"WPL{f['letras']}INV", f"WQL{f['letras']}G1")):
            qs, pal = quadros(abre(j.pega(nome, cob.BAM)))
            w, h, px = max(qs, key=lambda q: q[0] * q[1])
            q = Image.new("RGB", (w, h), (90, 90, 90))
            q.putdata([(90, 90, 90) if i < 2 else pal[i] if not c or not (p := parte(i)) or p[0] not in pinta else graus[pinta[p[0]] % len(graus)][p[1]] for i in px])
            e = min(2, 95 / w, 125 / h)
            im.paste(q.resize((max(1, int(w * e)), max(1, int(h * e))), Image.NEAREST), (x0 + 4 + 98 * c, y0 + 18))
    im.save(saida)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--ferramentas", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--originais", type=Path, nargs="+", default=[])
    ap.add_argument("--motivos", type=Path, help='{"COR ITEM": "por quê"}, com curingas')
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--folha", type=Path)
    ap.add_argument("--conserto", type=Path)
    o = ap.parse_args(argv)
    try:
        j = cob.Jogo(o.jogo, o.ferramentas)
        graus = degrades(j)
        arte = Arte(j, graus)
        grandes = ampliadas(o.jogo)
        fichas, achados = levanta(j, graus, arte, grandes)
        orig, achados_la, jogos = {}, {}, {}
        for p in o.originais:
            x = jogos[p.name] = cob.Jogo(p, o.ferramentas)
            orig[p.name], achados_la[p.name] = levanta(x, degrades(x))
    except (OSError, ImportError, ValueError, KeyError) as e:
        print(f"não deu para ler: {e!r}", file=sys.stderr)
        return 2
    if not fichas:
        print("nenhum item visível: a pasta é mesmo a do jogo?", file=sys.stderr)
        return 2
    lim = regua(orig)
    lim_tons = regua(orig, dos_tons)
    aberto, motivo = separa(achados + compara(fichas, orig, lim), fichas, orig, achados_la, cob.bases(o.ferramentas), json.loads(o.motivos.read_text(encoding="utf-8")) if o.motivos else {}, grandes)
    txt = relatorio(fichas, aberto, motivo, lim, lim_tons)
    longe = sorted((n for n, f in fichas.items() if (dos_tons(f) or 0) > lim_tons.get(f["classe"], math.inf)), key=lambda n: -dos_tons(fichas[n]))
    txt += f"\n## Tons claros ou escuros de outra cor (não reprova): {len(longe)} itens\n\n"
    txt += "".join(f"- {n} ({fichas[n]['letras']}, {fichas[n]['ícone']}): {fichas[n]['tons'][0]} nos {fichas[n]['tons'][1]}; ícone {fichas[n]['cor do ícone']}, figura {fichas[n]['cor da figura']}\n" for n in longe)
    trocas = conserta(j, arte, fichas, jogos, orig)
    txt += f"\n## Tinta do jogo comprado combina melhor com o ícone daqui: {len(trocas)} itens\n\n"
    txt += "\n".join(f"- {n} ({fichas[n]['letras']}): {a} para {d}, {q}" for n, (a, d, q, _) in sorted(trocas.items(), key=lambda x: x[1][1] - x[1][0]))
    print(txt)
    if o.conserto:
        o.conserto.write_text(tph(trocas), encoding="utf-8")
    if o.json:
        o.json.write_text(json.dumps({"itens": fichas, "aberto": aberto, "com motivo": motivo, "régua": lim}, ensure_ascii=False, indent=1), encoding="utf-8")
    if o.md:
        o.md.write_text("# Ícone, figura e boneco são o mesmo item? (P147, parte de dados)\n\nGerado por `cor_e_figura.py`; não editar à mão.\n\n" + txt + "\n", encoding="utf-8")
    if o.folha:
        folha(j, graus, fichas, [x[1] for x in sorted((x for x in aberto if x[0] == "COR"), key=lambda x: -fichas[x[1]]["distância"])], o.folha)
    return int(bool(aberto))


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""texto_e_desenho.py - P121: o ícone e a figura mostram a cor e o material que o texto dá ao PRÓPRIO item? (só lê)

Do texto só vale a frase em que uma parte da peça (lâmina, haste, escudo, couro, escamas...) leva a cor ou o material; dragão negro, mago vermelho e lua prateada
não descrevem o item. Frase repetida em 5 textos ou mais é do tipo, não da peça, e sai.
  PEÇA     a cor é do corpo do item: tem de aparecer no ícone e na figura vestida
  DETALHE  runa, joia, letra, pena, brilho, chama: ponto pequeno, vai para a lista de olhar e nunca reprova
Cada palavra tem uma faixa de cor e uma fatia mínima do desenho. O CONTROLE são os itens que não citam a palavra: se eles a "mostram" quase tanto quanto os que citam,
a medida não separa nada, e os achados daquela palavra viram DÚVIDA em vez de erro.
Achados: FIGURA (texto e ícone concordam, a figura não: troca de tinta, com sugestão), ÍCONE (texto e figura concordam), OS DOIS (nenhum mostra).
Motivo "de fábrica" = o jogo comprado, no item de mesmo código (ou de mesmo ícone, se foi portado com outro nome), também não mostra; "MOSTRAVA" = lá mostra e aqui não:
foi mudança nossa. Os percentuais dizem quanto do desenho tem a cor.
Armadura e capa: só o ícone é medido, porque a cor do corpo é a do personagem.
SEM_TINTA: peça que o texto diz de que cor é e que não tem tinta nenhuma (sai da cor de quem veste); o remendo acrescenta as tintas dela, conferidas na figura e no mapa.

Uso: python3 texto_e_desenho.py JOGO --fichas FICHAS.json [--ferramentas PASTA] [--originais PASTA...] [--remendo tinta_original.tph] [--motivos JSON] [--json SAIDA] [--md SAIDA] [--conserto SAIDA.tph]
Saída 0 = nenhum achado sem motivo; 1 = há; 2 = não deu para ler. Do texto comprado só sai o par de palavras (parte e cor), nunca a frase.
"""
import argparse
import collections
import json
import math
import re
import struct
import sys
from pathlib import Path

import cobertura_bonecos as cob
import cor_e_figura as cf
import gemeas

PALAVRAS = {
    "preto": r"pret[oa]s?|negr[oa]s?", "branco": r"branc[oa]s?", "vermelho": r"vermelh[oa]s?|rubr[oa]s?|carmesim|escarlates?", "azul": r"azu(?:l|is)|azulad[oa]s?",
    "verde": r"verdes?|esverdead[oa]s?", "dourado": r"dourad[oa]s?", "prateado": r"pratead[oa]s?", "roxo": r"rox[oa]s?|p[úu]rpuras?|violetas?",
    "cinza": r"cinzas?|cinzent[oa]s?", "marrom": r"marro(?:m|ns)", "amarelo": r"amarel[oa]s?"}
MATERIAIS = {"ouro": "dourado", "prata": "prateado", "bronze": "bronze", "cobre": "bronze", "gelo": "gelo", "osso": "osso", "marfim": "osso", "obsidiana": "preto", "ébano": "preto",
             "aço": "cinza", "ferro": "cinza", "madeira": "marrom", "carvalho": "marrom"}
PARTE = (r"l[âa]minas?|metal|metais|a[çc]o|ferro|adamantina|hastes?|cabe[çc]a|escudo|broquel|elmo|capacete|capuz|m[áa]scara|espada|montante|cimitarra|katana|adaga|navalha|arma|alabarda|ma[çc]a|clava|"
         r"mangual|machado|martelo|lan[çc]a|cajado|bord[ãa]o|cetro|arco|besta|funda|capa|manto|trajes?|vestes?|roupas?|armadura|cota|coura[çc]a|malha|couro|pele|escamas?|placas?|tecido|seda|madeira|"
         r"superf[íi]cie|esmalte|esmaltad[oa]s?|tingid[oa]s?|material")
MIUDO = r"runas?|j[óo]ias?|gemas?|letras?|marcas?|penas?|guarda|decora[çc][õo]es|linhas?|entalhes?|padr[õo]es|espinhos?|brilho|brilha|brilham|luz|aura|radia[çc][ãa]o|chamas?|fogo|l[íi]nguas?|n[úu]cleo"
COR = "|".join(PALAVRAS.values())
MAT = "|".join(MATERIAIS)
# entre a parte e a cor cabem: "de dragão", "de cor", "é", "em", "esmaltado", e um advérbio; nunca outro substantivo com dono
LIGA = r"(?:\s+de\s+drag[ãa]o)?(?:\s+(?:é|s[ãa]o|parece(?:\s+ser)?|de\s+cor|em|esmaltad[oa]|\w+mente|t[ãa]o|muito|cintilante|puro|pura))?"
DE_PECA = re.compile(rf"\b({PARTE}){LIGA}\s+({COR})\b", re.I)
DE_MIUDO = re.compile(rf"\b({MIUDO})(?:\s+(?:é|em|de|cor))*\s+({COR})\b", re.I)
DE_MATERIAL = re.compile(rf"\b(?:({PARTE})\s+(?:de|em)|((?:feit|forjad|esculpid|talhad|lavrad)[oa]s?)\s+(?:inteiramente\s+|totalmente\s+)?(?:de|em|do))\s+(?:puro\s+|pura\s+)?({MAT})\b(?!\s+(?:de|ou)\b)", re.I)
# nome de peça inteira só vale para a própria espécie: o escudo citado no texto de um mangual é o do inimigo
ESPECIE = {r"escudo|broquel": "escudo", r"elmo|capacete|capuz|m[áa]scara": "elmo", r"espada|montante|cimitarra|katana": "espada", r"adaga|navalha": "adaga espada", r"alabarda": "alabarda",
           r"ma[çc]a|clava": "maça estrela mangual", r"mangual": "mangual estrela", r"machado": "machado alabarda", r"martelo": "martelo", r"lan[çc]a": "lança alabarda", r"cajado|bord[ãa]o|cetro": "cajado maça",
           r"arco": "arco", r"besta": "besta", r"funda": "funda", r"capa|manto": "capa armadura", r"trajes?|vestes?|roupas?|armadura|cota|coura[çc]a|malha": "armadura capa"}
PERTO = 0.1  # diferença de fatia abaixo disto não é mudança: os dois lados estão em volta do mínimo
FATIA = {"preto": 0.45, "branco": 0.2, "prateado": 0.25, "cinza": 0.25, "marrom": 0.2, "osso": 0.2}  # as outras cores são vivas: bastam 12%
VIVA = 0.12
SEPARA = 0.2  # quanto os que citam têm de passar o controle

# item sem efeito 7: o código do irmão (mesmo ícone, mesmas letras, mesmo nome) de quem copiar, ou (cor do texto, {parte: tinta}); escolhidas em 24/12/2026 medindo figura, mapa e ícone
SEM_TINTA = {"SHARARM": "CHAN09", "MISC9P": ("preto", {0: 254, 1: 254, 2: 66, 4: 136, 5: 66}), "OHDMASK": ("prateado", {0: 79, 1: 72, 2: 72, 4: 182, 5: 63}),
             "BDSHLDCA": ("prateado", {0: 124, 2: 72, 4: 182, 5: 79})}  # metal azul: as safiras


def cores_de(rgb):
    """as palavras que servem para um ponto; uma cor pode servir a mais de uma"""
    l, a, b = cf.lab(rgb)
    c, h = math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360
    out = set()
    if l < 32 and c < 16:
        out.add("preto")
    if l > 68 and c < 18:
        out.add("branco")
    if c < 14 and 28 <= l <= 92:
        out |= {"cinza"} | ({"prateado"} if l >= 45 else set())
    if c >= 6 and 200 <= h < 290 and l >= 45:
        out.add("gelo")
    if 8 <= c < 40 and 60 <= h < 110 and l >= 55:
        out.add("osso")
    if c >= 9 and 35 <= h < 95 and 10 <= l < 58:
        out.add("marrom")
    if c >= 22:
        if h >= 345 or h < 48:
            out.add("vermelho")
        if 40 <= h < 85 and l >= 25:
            out.add("bronze")
        if 65 <= h < 105 and l >= 32:
            out |= {"dourado"} | ({"amarelo"} if l >= 45 else set())
    if c >= 12:
        if 105 <= h < 200:
            out.add("verde")
        if 215 <= h < 312:
            out.add("azul")
        if 300 <= h < 350:
            out.add("roxo")
    return out


def fatias(cores, memo={}):
    """Counter de RGB -> {palavra: fatia do desenho}"""
    tot, out = sum(cores.values()), collections.Counter()
    for rgb, n in cores.items():
        if rgb not in memo:
            memo[rgb] = cores_de(rgb)
        for p in memo[rgb]:
            out[p] += n
    return {p: n / tot for p, n in out.items()} if tot else {}


def mostra(fat, palavra):
    return fat.get(palavra, 0) >= FATIA.get(palavra, VIVA)


def familia(palavra):
    return next(k for k, r in PALAVRAS.items() if re.fullmatch(r, palavra, re.I))


def frases(t):
    return [s for s in re.split(r"[.!?;:\n]+", t) if s.strip()]


def chave(s):
    return re.sub(r"\W+", " ", s.lower()).strip()


def genericas(textos, quantas=5):
    """as frases que se repetem em vários textos diferentes: descrição do tipo"""
    c = collections.Counter(k for t in set(textos) for k in {chave(s) for s in frases(t)})
    return {k for k, n in c.items() if n >= quantas}


def e_dela(parte, tipo):
    """a parte citada pode ser deste tipo de item? parte de qualquer peça (lâmina, haste, couro) pode sempre; tipo vazio não filtra"""
    dono = next((d for r, d in ESPECIE.items() if re.fullmatch(r, parte or "", re.I)), "")
    return not dono or not tipo or any(d in tipo.lower() for d in dono.split())


def diz(nome, texto, fora=(), tipo=""):
    """({palavra: trecho} da peça, {palavra: trecho} dos detalhes)"""
    peca, miudo = {}, {}
    for s in [nome, *(s for s in frases(texto) if chave(s) not in fora)]:
        for m in (m for m in DE_PECA.finditer(s) if e_dela(m[1], tipo)):
            peca.setdefault(familia(m[2]), f"{m[1]} {m[2]}".lower())
        for m in (m for m in DE_MATERIAL.finditer(s) if e_dela(m[1], tipo)):
            peca.setdefault(MATERIAIS[m[3].lower()], f"{m[1] or m[2]} de {m[3]}".lower())
        for m in DE_MIUDO.finditer(s):
            miudo.setdefault(familia(m[2]), f"{m[1]} {m[2]}".lower())
    return peca, {k: v for k, v in miudo.items() if k not in peca}


class Jogo:
    """o que cada item de um jogo mostra, no ícone e na figura"""

    def __init__(self, j):
        self.j, self.itens = j, j.nomes(cob.ITM)
        self.arte, self.por_icone = cf.Arte(j, cf.degrades(j)), None

    def figura(self, letras, partes):
        """Counter de RGB do que as tintas pintam; None se menos de metade da figura tem tinta"""
        fig = self.arte.desenho(f"WPL{letras}INV", None)
        if not fig:
            return None
        c = collections.Counter()
        for (q, tom), v in fig[0].items():
            if q in partes:
                c[self.arte.graus[partes[q] % len(self.arte.graus)][tom]] += v
        return c if sum(c.values()) >= 0.5 * sum(fig[0].values()) else None

    def item(self, n):
        """{"ícone": fatias ou None, "figura": fatias ou None, "letras", "partes", "arte"}; None = o item não existe"""
        if n not in self.itens:
            return None
        b = self.j.pega(n, cob.ITM)
        ic = b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()
        cores = self.arte.icone(ic)
        r = {"arte": ic, "ícone": fatias(cores) if cores else None, "figura": None, "letras": "", "partes": {}}
        p = cob.pedidos(b)
        if p and p[1] and (cl := cf.classe(p[0])):
            r["letras"], r["partes"] = p[1], cf.das_partes(cf.tintas(b), cl)
            r["tudo"] = 0xFF in cf.tintas(b)  # uma tinta só para o item inteiro: não há parte para trocar
            c = self.figura(p[1], r["partes"])
            r["figura"] = fatias(c) if c else None
        return r


    def igual(self, n, v):
        """o item de mesmo código ou, para o que foi portado com outro nome, um de mesmo ícone (e de mesmas letras, se houver)"""
        if n in self.itens:
            return self.item(n)
        if self.por_icone is None:
            self.por_icone = collections.defaultdict(list)
            for x in sorted(self.itens):
                b = self.j.pega(x, cob.ITM)
                if len(b) >= 0x72:
                    self.por_icone[b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()].append(x)
        xs = [self.item(x) for x in self.por_icone.get(v["arte"], ())] if v["arte"] else []
        return next((x for x in xs if x["letras"] == v["letras"]), None)


def controle(vistos, ditos):
    """{palavra: (fatia dos que citam e mostram, idem dos que não citam, quantos citam)} pelo ícone"""
    out = {}
    for p in sorted({p for x in ditos.values() for p in x}):
        sim = [mostra(v["ícone"], p) for n, v in vistos.items() if v["ícone"] and p in ditos[n]]
        nao = [mostra(v["ícone"], p) for n, v in vistos.items() if v["ícone"] and p not in ditos[n]]
        if sim and nao:
            out[p] = round(sum(sim) / len(sim), 2), round(sum(nao) / len(nao), 2), len(sim)
    return out


def separa_bem(ctl, p):
    return p in ctl and ctl[p][0] - ctl[p][1] >= SEPARA


def julga(v, p):
    """qual desenho desmente o texto; "" = nenhum"""
    ic = None if v["ícone"] is None else mostra(v["ícone"], p)
    fig = None if v["figura"] is None else mostra(v["figura"], p)
    if ic is False and fig is False:
        return "OS DOIS"
    return "ÍCONE" if ic is False else "FIGURA" if fig is False else ""


def motivo(qual, p, v, la, remendo=False):
    """(tem motivo?, frase) pelo mesmo item nos jogos comprados; basta um que mostrava, com folga, para ser mudança nossa"""
    lados = {"ÍCONE": ("ícone",), "FIGURA": ("figura",), "OS DOIS": ("ícone", "figura")}[qual]
    aqui = {x: v[x].get(p, 0) for x in lados if v[x] is not None}
    ha = {(j, x): w[x].get(p, 0) for j, w in la.items() if w for x in aqui if w[x] is not None}
    num = "aqui " + ", ".join(f"{x} {q:.0%}" for x, q in aqui.items())
    if not ha:
        return False, f"não existe no comprado; {num}"
    bom = {k: q for k, q in ha.items() if q >= FATIA.get(p, VIVA) and q - aqui[k[1]] >= PERTO}
    if bom:
        frase = f"MOSTRAVA: {'; '.join(f'{j} ({x} {q:.0%})' for (j, x), q in sorted(bom.items()))}; {num}"
        return (True, "o tinta_original.tph resolve; " + frase) if remendo and {x for _, x in bom} == set(lados) == {"figura"} else (False, frase)
    return True, f"de fábrica: {', '.join(sorted({j for j, _ in ha}))}; {num}"


def sugere(jogo, v, p):
    """(parte, tinta velha, tinta nova, distância até o ícone) que faz a figura mostrar a cor do texto e fica mais perto do ícone; só troca UMA parte"""
    melhor = None
    for q in () if v.get("tudo") else sorted(v["partes"]):
        for t in range(len(jogo.arte.graus)):
            novas = {**v["partes"], q: t}
            c = jogo.figura(v["letras"], novas)
            if c and mostra(fatias(c), p):
                d = jogo.arte.mede(v["arte"], v["letras"], novas)[1]
                if d is not None and (melhor is None or d < melhor[3]):
                    melhor = q, v["partes"][q], t, d
    return melhor


def levanta(jogo, fichas, originais, remendados=()):
    """(achados, detalhes, controle, quantos itens falam da própria aparência)"""
    fora = genericas(f["texto"] for f in fichas)
    ditos, miudos, vistos = {}, {}, {}
    for f in fichas:
        if v := jogo.item(f["item"]):
            ditos[f["item"]], miudos[f["item"]] = diz(f["nome"], f["texto"], fora, f.get("tipo", ""))
            vistos[f["item"]] = v
    ctl = controle(vistos, ditos)
    achados, detalhes = [], []
    for n, v in sorted(vistos.items()):
        for p, trecho in sorted(ditos[n].items()):
            if qual := julga(v, p):
                tem, frase = motivo(qual, p, v, {nome: o.igual(n, v) for nome, o in originais.items()}, n in remendados)
                a = {"item": n, "onde": qual, "cor": p, "texto": trecho, "motivo": frase, "ícone": v["arte"], "letras": v["letras"],
                     "estado": "com motivo" if tem else "dúvida" if not separa_bem(ctl, p) else "aberto"}
                if qual == "FIGURA" and a["estado"] == "aberto" and (s := sugere(jogo, v, p)):
                    a["tinta"] = s
                achados.append(a)
        for p, trecho in sorted(miudos[n].items()):
            if v["ícone"] is not None and v["ícone"].get(p, 0) < 0.01:
                detalhes.append((n, p, trecho))
    return achados, detalhes, ctl, sum(1 for x in ditos.values() if x)


def sem_tinta(jogo, tabela=None):
    """({item: {lugar: tinta}}, [problemas]) da tabela SEM_TINTA; quem já tem tinta fica como está"""
    out, ruins = {}, []
    for n, regra in sorted((SEM_TINTA if tabela is None else tabela).items()):
        if n not in jogo.itens or cf.tintas(b := jogo.j.pega(n, cob.ITM)):
            continue
        if isinstance(regra, str):
            irmao = jogo.j.pega(regra, cob.ITM) if regra in jogo.itens else b""
            if not irmao or irmao[0x1C:0x1E] + irmao[0x22:0x24] != b[0x1C:0x1E] + b[0x22:0x24] or not cf.tintas(irmao):
                ruins.append(f"{n}: {regra} não serve de irmão (falta, é de outro tipo ou também não tem tinta)")
                continue
            out[n] = cf.tintas(irmao)
            continue
        palavra, partes = regra
        letras, lugar = b[0x22:0x24].decode("latin1"), cf.LUGAR[cf.classe(struct.unpack_from("<H", b, 0x1C)[0])] << 4
        for onde, x in (("figura", jogo.arte.desenho(f"WPL{letras}INV", None)), ("mapa", jogo.arte.desenho(f"WQL{letras}G1", cf.QUADROS))):
            if not x:
                ruins.append(f"{n}: sem desenho ({onde})")
                continue
            if sobra := [cf.PARTES[q] for q in range(7) if q not in (3, 6) and q not in partes and cf.tem(x[1], q)]:  # pele e cabelo são da pessoa
                ruins.append(f"{n}: {', '.join(sobra)} sem tinta ({onde})")
            c = collections.Counter()
            for (q, tom), v in x[0].items():
                if q in partes:
                    c[jogo.arte.graus[partes[q] % len(jogo.arte.graus)][tom]] += v
            if not mostra(fatias(c), palavra):
                ruins.append(f"{n}: não mostra {palavra} ({onde}, {fatias(c).get(palavra, 0):.0%})")
        out[n] = {lugar | q: t for q, t in partes.items()}
    return out, ruins


def tph(achados, classes, novas=()):
    """remendo WeiDU: muda a cor de UMA parte do item (e das cópias UVJ dele), no efeito que já existe, e só se ela ainda é a antiga: o componente 1110 pode ter posto outra depois (31/12: Z0SWDBRC, 250, voltava a 29 com a aparência instalada por último)"""
    s = ["// Gerado por texto_e_desenho.py; não editar à mão. Texto e ícone concordam, a figura não: troca a tinta de uma parte (P121).", ""]
    for a in achados:
        if "tinta" in a:
            q, velha, nova, _ = a["tinta"]
            lugar = cf.LUGAR[classes[a["item"]]] << 4 | q
            for n in gemeas.com_copias(a["item"]):
                s += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{n}.itm~ THEN BEGIN // {a['texto']}", f"  COPY_EXISTING ~{n}.itm~ ~override~",
                      f"    LPF ALTER_EFFECT INT_VAR silent = 1 check_globals = 1 check_headers = 0 match_opcode = 7 match_parameter1 = {velha} match_parameter2 = {lugar} parameter1 = {nova} END // era {velha}", "  BUT_ONLY", "END", ""]
    for n, cores in sorted(dict(novas).items()):  # tira antes de pôr: aplicar duas vezes não dobra o efeito
        s += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{n}.itm~ THEN BEGIN // não tinha tinta: saía da cor de quem veste", f"  COPY_EXISTING ~{n}.itm~ ~override~",
              "    LPF DELETE_EFFECT INT_VAR check_globals = 1 check_headers = 0 match_opcode = 7 END"]
        s += [f"    LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 probability1 = 100 parameter1 = {t} parameter2 = {lugar} END" for lugar, t in sorted(cores.items())]
        s += ["  BUT_ONLY", "END", ""]
    return "\n".join(s)


def com_motivos(achados, motivos):
    """o que gente olhou e explicou: {"ITEM cor ÍCONE": "por quê"}. Preso ao ícone: mudou o desenho, o motivo cai"""
    for a in achados:
        if a["estado"] != "com motivo" and (m := motivos.get(f"{a['item']} {a['cor']} {a['ícone']}")):
            a["estado"], a["motivo"] = "com motivo", f"{m}; {a['motivo']}"
            a.pop("tinta", None)
    return achados


def relatorio(achados, detalhes, ctl, falam, total):
    c = collections.Counter((a["estado"], a["onde"]) for a in achados)
    s = [f"{total} itens com ficha; {falam} dizem a cor ou o material da própria peça.", "", "| Onde | Aberto | Dúvida | Com motivo |", "|---|---|---|---|"]
    s += [f"| {o} | {c['aberto', o]} | {c['dúvida', o]} | {c['com motivo', o]} |" for o in ("FIGURA", "ÍCONE", "OS DOIS")]
    s += ["", "## A medida separa? (pelo ícone)", "", "| Cor | Citam | Dos que citam, mostram | Controle: não citam e mostram | Vale? |", "|---|---|---|---|---|"]
    s += [f"| {p} | {n} | {a:.0%} | {b:.0%} | {'sim' if separa_bem(ctl, p) else 'NÃO: vira dúvida'} |" for p, (a, b, n) in ctl.items()]
    for est, tit in (("aberto", "Aberto"), ("dúvida", "Dúvida (olho de gente)"), ("com motivo", "Com motivo")):
        s += ["", f"## {tit}", ""]
        for a in (a for a in achados if a["estado"] == est):
            t = f"; sugestão: {cf.PARTES[a['tinta'][0]]} da tinta {a['tinta'][1]} para {a['tinta'][2]} (fica a {a['tinta'][3]} do ícone)" if "tinta" in a else ""
            s.append(f"- {a['item']} ({a['ícone']}{', ' + a['letras'] if a['letras'] else ''}) {a['onde']}: \"{a['texto']}\" pede {a['cor']}; {a['motivo']}{t}")
    s += ["", f"## Detalhe que o ícone não mostra ({len(detalhes)}; não reprova)", ""] + [f"- {n}: \"{t}\"" for n, _, t in detalhes]
    return "\n".join(s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--fichas", type=Path, required=True)
    ap.add_argument("--ferramentas", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--originais", type=Path, nargs="+", default=[])
    ap.add_argument("--remendo", type=Path, help="o tinta_original.tph da cor_e_figura.py, que entra antes deste")
    ap.add_argument("--motivos", type=Path, help='{"cor": {"ITEM cor ÍCONE": "por quê"}}')
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--conserto", type=Path)
    o = ap.parse_args(argv)
    try:
        fichas = json.loads(o.fichas.read_text(encoding="utf-8"))
        jogo = Jogo(cob.Jogo(o.jogo, o.ferramentas))
        orig = {p.name: Jogo(cob.Jogo(p, o.ferramentas)) for p in o.originais}
        achados, detalhes, ctl, falam = levanta(jogo, fichas, orig, set(re.findall(r"COPY_EXISTING ~(\w[^~.]*)\.itm~", o.remendo.read_text(encoding="utf-8"))) if o.remendo else ())
        com_motivos(achados, json.loads(o.motivos.read_text(encoding="utf-8"))["cor"] if o.motivos else {})
    except (OSError, ImportError, ValueError, KeyError, struct.error) as e:
        print(f"não deu para ler: {e!r}", file=sys.stderr)
        return 2
    if not falam:
        print("nenhum texto fala da própria peça: as fichas são mesmo deste jogo?", file=sys.stderr)
        return 2
    txt = relatorio(achados, detalhes, ctl, falam, len(fichas))
    print(txt)
    if o.json:
        o.json.write_text(json.dumps({"achados": achados, "detalhes": detalhes, "controle": ctl}, ensure_ascii=False, indent=1), encoding="utf-8")
    if o.md:
        o.md.write_text("# O desenho mostra o que o texto diz? (P121, parte de dados)\n\nGerado por `texto_e_desenho.py`; não editar à mão.\n\n" + txt + "\n", encoding="utf-8")
    if o.conserto:
        classes = {a["item"]: cf.classe(struct.unpack_from("<H", jogo.j.pega(a["item"], cob.ITM), 0x1C)[0]) for a in achados if "tinta" in a}
        novas, ruins = sem_tinta(jogo)
        if ruins:
            print("a tabela SEM_TINTA não serve neste jogo:", *ruins, sep="\n", file=sys.stderr)
            return 2
        o.conserto.write_text(tph(achados, classes, novas), encoding="utf-8")
    return int(any(a["estado"] == "aberto" for a in achados))


if __name__ == "__main__":
    sys.exit(main())

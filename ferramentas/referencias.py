#!/usr/bin/env python3
"""referencias.py - P82 do EET: o que roteiro, conversa, area e mapa CITAM existe? E da para ir de um jogo ao outro? (so le o jogo)

Completa o defeitos.py (porta, criatura, item e estado de conversa), que nao olha as acoes dos roteiros e das conversas. Segue so o que a partida
alcanca: parte da area inicial de cada campanha e anda por portas, mapa-mundi, roteiros, conversas, criaturas, itens e magias. O que ninguem
alcanca e contado a parte: nao trava partida.
  TRAVA    cena, area de destino ou conversa que nao existe, resposta fora da tabela, fala sem saida
  PERDA    criatura, item, loja ou magia que nao existe; chave de porta ou bau que nao existe
  CHEGADA  ponto de chegada que nao existe na area de destino
  MISSAO   missao do diario sem texto ou que nada na partida comeca
  PASSAGEM caminho entre dois jogos que sumiu
Uso: python3 referencias.py [JOGO] [--conferir] [--json ARQ] [--caminhos] [--missoes]
  --conferir: saida 1 se sobrar achado sem linha em referencias-motivos.json ({"tipo:quem:alvo" ou "tipo:*:alvo": "motivo"})
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FERR = AQUI if (AQUI / "lojas_itens.py").exists() else Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(FERR))
from lojas_itens import Leitor, ler_sto, res  # noqa: E402
from eet_ptbr import ler_tlk  # noqa: E402
from matriz_mods import jogo_da_area  # noqa: E402
from origem_override import TIPOS  # noqa: E402

MOTIVOS = next((p for p in (AQUI / "referencias-motivos.json", AQUI.parent / "docs/referencias-motivos.json") if p.exists()), AQUI / "referencias-motivos.json")

# acao: [(posicao do texto na conversa, posicao no roteiro compilado, tipo de arquivo, classe)]
CENA, AREA, CONV = [(0, 0, "bcs", "TRAVA")], [(0, 0, "are", "TRAVA")], [(0, 0, "dlg", "TRAVA")]
CRIA, ITEM, LOJA, MAGIA = ([(0, 0, e, "PERDA")] for e in ("cre", "itm", "sto", "spl"))
ACOES = {120: CENA, 60: [(0, 0, "bcs", "PERDA")], 352: [(0, 0, "bcs", "PERDA")],
         **dict.fromkeys((91, 108, 110, 189, 197, 225, 277, 350, 351, 357), AREA), **dict.fromkeys((137, 138, 266, 293, 294, 334), CONV),
         **dict.fromkeys((7, 227, 228, 231, 232, 233, 238, 250, 252, 295, 323), CRIA), 246: [(2, 1, "cre", "PERDA")],
         **dict.fromkeys((82, 140), ITEM), 256: [(2, 1, "itm", "PERDA")], 278: ITEM, 356: [(1, 1, "itm", "PERDA")],
         150: LOJA, 363: [(0, 0, "sto", "PERDA"), (1, 1, "itm", "PERDA")],
         **dict.fromkeys((31, 95, 113, 114, 160, 181, 191, 192, 240, 279, 318, 319, 337), MAGIA)}
COM_ENTRADA = {350, 351}  # LeaveAreaLUAEntry: o 2o texto e o ponto de chegada
DIARIO = {"addjournalentry": False, "setquestdone": True}
RE_AC = re.compile(r'AC\n(\d+)OB\n.*?\n(-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) ?"([^"]*)" "([^"]*)" AC', re.S)
RE_FN = re.compile(r'\b([A-Za-z]\w+)\s*\(\s*"([^"]*)"(?:\s*,\s*"([^"]*)")?(?:\s*,\s*"([^"]*)")?')
RE_JOR = re.compile(r"\b(AddJournalEntry|SetQuestDone)\s*\(\s*(\d+)\s*(?:,\s*(\w+))?", re.I)
# efeito de item ou magia: numero -> tipo do arquivo citado
EFEITOS = {67: "cre", 82: "bcs", 111: "itm", 122: "itm", 135: "cre", 146: "spl", 148: "spl", 177: "eff", 283: "eff", 232: "spl", 272: "eff", 326: "spl", 331: "2da"}
RE_PONTO = re.compile(r"^\s*,\s*\[\s*(?!0\.0|-1)\d+\.\d+")
NADA = {"", "none", "null", "*", "0", "-1"}
# (sai de, chega em, por onde a historia passa): cada passagem tem de existir PELA CENA DELA, e nao por um atalho do mapa-mundi
PASSAGENS = [("BP", "BG1", ["uvbpbg1.bcs"]), ("BG1", "SoD", ["bg0125.are", "bdsodtrn.bcs"]), ("SoD", "BG2", ["bd6100.are", "k#telbgt.bcs"]), ("BG2", "ToB", ["cut100a.bcs"]),
             ("BG1", "IWD1", ["fciwdelm.dlg", "idshcut1.bcs"]), ("IWD1", "BG1", ["idtoeet.bcs", "idtoeet1.bcs"]),
             ("BG2", "IWD2", ["fciwdelm.dlg", "iwshcut1.bcs"]), ("IWD2", "BG2", ["iwtoeet.bcs", "iwtoeet1.bcs"])]
# onde a historia do Icewind Dale comeca de verdade: o inicio da campanha (ID0000, IW0000) e so a area de transito
PARTIDA = {"IWD1": "id1006", "IWD2": "iw1000"}


RE_SPELL = re.compile(r"\b\w*Spell\w*\s*\(", re.I)
GRUPO_SPL = {1: "sppr", 2: "spwi", 3: "spin", 4: "spcl"}


def nome_spl(n):
    """3918 -> spin918: a acao que chama a magia por numero ou por simbolo do spell.ids"""
    return GRUPO_SPL[n // 1000] + f"{n % 1000:03d}" if n // 1000 in GRUPO_SPL else ""


def acoes_de_magia(ids):
    """numeros das acoes cujo 1o parametro inteiro e a magia (I:Spell*Spell), do action.ids"""
    out = set()
    for num, _nome, par in re.findall(r"^\s*(\d+)\s+(\w+)\s*\(([^)]*)\)", ids, re.M):
        ints = re.findall(r"\bI:[^,]*", par, re.I)
        if ints and re.search(r"\*\s*Spell\s*$", ints[0], re.I):
            out.add(int(num))
    return out


def tabela_ids(t):
    """{nome da acao em minusculas: numero}, do action.ids"""
    out = {}
    for x in t.splitlines():
        m = re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s+(\w+)\s*\(", x)
        if m:
            out[m[2].lower()] = int(m[1], 0)
    return out


def acoes_bcs(t):
    """[(numero, 1o inteiro, 2o inteiro, tem ponto?, texto1, texto2)] do roteiro compilado"""
    return [(int(m[1]), int(m[2]), int(m[5]), int(m[3]) > 0 or int(m[4]) > 0, m[7].lower(), m[8].lower()) for m in RE_AC.finditer(t)]


def dlg(d):
    """(estados [(1a resposta, quantas, texto)], respostas [(bandeiras, texto, diario, gatilho, acao, conversa, estado)], qtd gatilhos, [acoes])"""
    if d[:8] != b"DLG V1.0" or len(d) < 0x30:
        return [], [], 0, []
    ns, os_, nt, ot, _og, _ng, _otr, ntr, oa, na = struct.unpack_from("<10I", d, 8)
    est = [(p, q, t) for t, p, q, _g in struct.iter_unpack("<iIIi", d[os_:os_ + 16 * ns])]
    resp = [(f, t, j, g, a, res(al), e) for f, t, j, g, a, al, e in struct.iter_unpack("<IiiII8sI", d[ot:ot + 32 * nt])]
    ac = [d[p:p + n].decode("latin-1") for p, n in struct.iter_unpack("<II", d[oa:oa + 8 * na])]
    return est, resp, ntr, ac


def area(d):
    """tudo o que a area cita: atores, roteiros, conversas, portas de saida, chaves, pontos de chegada, vizinhas e encontros"""
    o = lambda p: struct.unpack_from("<I", d, p)[0]  # noqa: E731
    h = lambda p: struct.unpack_from("<H", d, p)[0]  # noqa: E731
    r = lambda p: res(d[p:p + 8])  # noqa: E731
    x = {"cre": set(), "bcs": {r(0x94)}, "dlg": set(), "saidas": [], "chaves": set(), "pontos": set(), "lados": {r(p) for p in (0x18, 0x24, 0x30, 0x3C)}, "encontro": set()}
    for k in range(h(0x58)):
        p = o(0x54) + 0x110 * k
        x["cre"].add(r(p + 0x80))
        x["dlg"].add(r(p + 0x48))
        x["bcs"] |= {r(p + q) for q in (0x50, 0x58, 0x60, 0x68, 0x70, 0x78)}
    for k in range(h(0x5A)):
        p = o(0x5C) + 0xC4 * k
        if h(p + 0x20) == 2:
            x["saidas"].append((r(p + 0x38), d[p + 0x40:p + 0x60].split(b"\0")[0].decode("latin-1").lower(), bool(o(p + 0x60) & 0x900)))
        x["bcs"].add(r(p + 0x7C))
        x["dlg"].add(r(p + 0xBC))
    for k in range(o(0x64)):
        p = o(0x60) + 0xC8 * k
        x["encontro"] |= {r(p + 0x24 + 8 * i) for i in range(min(h(p + 0x74), 10))}
    for k in range(o(0x6C)):
        p = o(0x68) + 0x68 * k
        x["pontos"].add(d[p:p + 32].split(b"\0")[0].decode("latin-1").lower())
    for k in range(h(0x74)):
        p = o(0x70) + 0xC0 * k
        x["bcs"].add(r(p + 0x48))
        if o(p + 0x28) & 1:
            x["chaves"].add(r(p + 0x78))
    for k in range(o(0xA4)):
        p = o(0xA8) + 0xC8 * k
        x["bcs"].add(r(p + 0x80))
        x["dlg"].add(r(p + 0xC0))
        if o(p + 0x28) & 2:
            x["chaves"].add(r(p + 0x78))
    p = o(0xC0)
    if p and p + 0x9A <= len(d) and d[p:p + 4] != b"AREA":  # OH2000 e OH8400: sobra de editor no lugar da tabela de encontros (ja no original)
        x["encontro"] |= {r(p + 0x48 + 8 * i) for i in range(min(h(p + 0x98), 10))}
    return x


def efeitos(d):
    """{(tipo, nome)} que os efeitos de um .itm, .spl ou .eff citam"""
    out = set()
    if d[:4] == b"EFF " and len(d) >= 0x38:
        op = struct.unpack_from("<I", d, 0x10)[0]
        return {(EFEITOS[op], res(d[0x30:0x38]))} if op in EFEITOS else out
    if d[:4] not in (b"ITM ", b"SPL ") or len(d) < 0x72:
        return out
    o = struct.unpack_from("<I", d, 0x6A)[0]
    for p in range(o, len(d) - 0x2F, 0x30):
        op = struct.unpack_from("<H", d, p)[0]
        if op in EFEITOS:
            out.add((EFEITOS[op], res(d[p + 0x14:p + 0x1C])))
    return out


def mapa_mundi(d):
    """{area: [(destino, ponto de chegada, [encontros])]}; ligacao com destino fora da tabela vira ('?', ...)"""
    out = {}
    if d[:4] != b"WMAP":
        return out
    n, o = struct.unpack_from("<II", d, 8)
    for m in range(n):
        q, a, lk, _nl = struct.unpack_from("<IIII", d, o + 0xB8 * m + 0x20)
        nomes = [res(d[a + 0xF0 * k:a + 0xF0 * k + 8]) for k in range(q)]
        for k in range(q):
            v = out.setdefault(nomes[k], [])
            for lado in range(4):
                i, c = struct.unpack_from("<II", d, a + 0xF0 * k + 0x50 + 8 * lado)
                for j in range(i, i + c):
                    p = lk + 0xD8 * j
                    t, = struct.unpack_from("<I", d, p)
                    v.append((nomes[t] if t < q else "?", d[p + 4:p + 36].split(b"\0")[0].decode("latin-1").lower(), [res(d[p + 0x2C + 8 * e:p + 0x34 + 8 * e]) for e in range(5)]))
    return out


def moradores_gam(d):
    """[(area, ficha embutida, nome do arquivo)]: os recrutaveis que a partida ja nasce tendo fora da equipe"""
    if d[:8] not in (b"GAMEV2.0", b"GAMEV2.1"):
        return []
    o, n = struct.unpack_from("<II", d, 0x30)
    out = []
    for p in range(o, o + 0x160 * n, 0x160):
        c, q = struct.unpack_from("<II", d, p + 4)
        out.append((res(d[p + 0x18:p + 0x20]), d[c:c + q], res(d[p + 0xC:p + 0x14])))
    return out


class Exame:
    def __init__(self, l):
        self.l = l
        self.tem = {e: set(l.nomes(e)) for e in ("are", "cre", "itm", "dlg", "sto", "bcs", "spl", "eff")}
        ids = self.ler_ids("action")
        self.ids = tabela_ids(ids)
        self.com_texto = {x.lower() for x in re.findall(r"(\w+)\s*\(\s*S:", ids)}  # acoes em que o 1o parametro e texto
        self.lanca = acoes_de_magia(ids)
        self.magias = {x.lower(): int(n, 0) for n, x in re.findall(r"^\s*(0x[0-9a-fA-F]+|\d+)\s+(\S+)", self.ler_ids("spell"), re.M)}
        self.grupos = {y for x in l.ler("spawngrp", "2da").decode("latin-1").lower().splitlines()[2:3] for y in x.split()}  # encontro pode citar um grupo
        self.mapa = {}
        for m in l.nomes("wmp"):
            for a, v in mapa_mundi(l.ler(m, "wmp")).items():
                self.mapa.setdefault(a, []).extend(v)
        ingles = Path(l.jogo.pasta) / "lang/en_US/dialog.tlk" if hasattr(l.jogo, "pasta") else None
        self.en = ler_tlk(ingles) if ingles and ingles.exists() else []
        self.moradores = collections.defaultdict(list)
        for g in l.nomes("gam"):
            for a, ficha, nome in moradores_gam(l.ler(g, "gam")):
                if (ficha, nome) not in self.moradores[a]:
                    self.moradores[a].append((ficha, nome))
        self.campanhas = {}  # campanha -> area em que ela comeca (MoveToCampaign leva a equipe para la)
        for x in self.tabela("campaign"):
            a = next((y for z in self.tabela(x[13]) for y in z[1:] if y in self.tem["are"]), None) if len(x) > 13 else None
            if a:
                self.campanhas[x[0]] = a
        self.achados, self.diario, self.cache, self.areas = set(), collections.defaultdict(set), {}, {}

    def ler_ids(self, nome):
        p = self.l.over.get(f"{nome}.ids")
        return (p.read_bytes() if p else self.l.jogo.conteudo(nome, 0x3F0) or b"").decode("latin-1")

    def tabela(self, nome):
        return [x.split() for x in self.l.ler(nome, "2da").decode("latin-1").lower().splitlines()[3:] if x.split()]

    def existe(self, ext, nome):
        return nome in self.tem.get(ext, ())

    def texto(self, quem, tipo, i):
        """texto que falta em portugues; vazio tambem em ingles e assim no original"""
        if i >= len(self.l.tlk):
            self.achados.add(("TRAVA", f"{tipo} com texto inexistente", quem, str(i)))
        elif i >= 0 and not self.l.txt(i) and (i >= len(self.en) or self.en[i].strip()):
            self.achados.add(("TRAVA", f"{tipo} sem texto", quem, str(i)))

    def ver_area(self, a):
        if a not in self.areas:
            d = self.l.ler(a, "are")
            self.areas[a] = area(d) if d[:8] == b"AREAV1.0" else None
        return self.areas[a]

    def cita(self, quem, tipo, ext, alvo, classe, viz):
        """um nome citado: vira vizinho se existe, achado se nao"""
        if alvo in NADA:
            return
        if self.existe(ext, alvo):
            viz.add((ext, alvo))
        elif classe and "%" in alvo:
            self.achados.add(("PERDA", "nome de mod sem trocar", quem, "%...%"))
        elif classe:
            self.achados.add((classe, tipo, quem, alvo))

    def acao(self, quem, num, textos, na_conversa, viz, tem_ponto=False):
        for src, comp, ext, classe in ACOES.get(num, ()):
            k = src if na_conversa else comp
            if k < len(textos) and textos[k]:
                self.cita(quem, f"acao {num} {ext}", ext, textos[k].lower(), classe, viz)
        # com coordenada propria, o ponto que falta nao faz diferenca (os originais fazem isso em 30 cenas)
        if num == self.ids.get("movetocampaign") and textos and textos[0]:
            a = self.campanhas.get(textos[0].lower())
            if a:
                viz.add(("are", a))
            else:
                self.achados.add(("TRAVA", "campanha sem area inicial", quem, textos[0].lower()))
        if num in COM_ENTRADA and not tem_ponto and len(textos) > 1 and textos[1] and self.existe("are", textos[0].lower()):
            self.ponto(quem, textos[0].lower(), textos[1].lower())

    def ponto(self, quem, destino, ponto):
        x = self.ver_area(destino)
        if x and ponto not in NADA and ponto not in x["pontos"]:
            self.achados.add(("CHEGADA", "ponto de chegada", quem, f"{destino} {ponto}"))

    def vizinhos(self, no):
        if no not in self.cache:
            viz = set()
            getattr(self, "de_" + no[0], lambda *_: None)(no[1], f"{no[1]}.{no[0]}", viz)
            self.cache[no] = viz
        return self.cache[no]

    def de_are(self, n, quem, viz):
        x = self.ver_area(n)
        if not x:
            return
        for e in ("cre", "bcs", "dlg"):
            for y in x[e]:
                self.cita(quem, "", e, y, None, viz)  # ausencia destes: defeitos.py
        for y in x["encontro"] - self.grupos:
            self.cita(quem, "encontro de area", "cre", y, "PERDA", viz)
        for ficha, nome in self.moradores.get(n, ()):
            self.cita(quem, "", "cre", nome, None, viz)
            self.ficha(ficha, quem, viz)
        for y in x["chaves"]:
            self.cita(quem, "chave", "itm", y, "PERDA", viz)
        for y in x["lados"]:
            self.cita(quem, "area vizinha", "are", y, None, viz)
        for destino, ponto, desligada in x["saidas"]:
            self.cita(quem, "", "are", destino, None, viz)
            if not desligada and self.existe("are", destino):
                self.ponto(quem, destino, ponto)
        for destino, ponto, encontros in self.mapa.get(n, ()):
            if destino == "?":
                self.achados.add(("TRAVA", "ligacao do mapa", quem, "fora da tabela"))
                continue
            self.cita(quem, "", "are", destino, None, viz)
            if self.existe("are", destino):
                self.ponto(f"mapa-mundi {n}", destino, ponto)
            for y in encontros:
                self.cita(f"mapa-mundi {n}", "area de encontro", "are", y, "TRAVA", viz)

    def de_cre(self, _n, quem, viz):
        self.ficha(self.l.ler(_n, "cre"), quem, viz)

    def ficha(self, d, quem, viz):
        if d[:8] != b"CRE V1.0":
            return
        self.cita(quem, "", "dlg", res(d[0x2CC:0x2D4]), None, viz)
        for p in (0x248, 0x250, 0x258, 0x260, 0x268):
            self.cita(quem, "", "bcs", res(d[p:p + 8]), None, viz)
        o, q = struct.unpack_from("<II", d, 0x2BC)
        for k in range(q):
            self.cita(quem, "", "itm", res(d[o + 20 * k:o + 20 * k + 8]), None, viz)
        o, q = struct.unpack_from("<II", d, 0x2A0)
        for k in range(q):
            self.cita(quem, "", "spl", res(d[o + 12 * k:o + 12 * k + 8]), None, viz)
        if d[0x33]:
            o, q = struct.unpack_from("<II", d, 0x2C4)
            for k in range(q):
                op, = struct.unpack_from("<I", d, o + 0x108 * k + 8)
                if op in EFEITOS:
                    self.cita(quem, "", EFEITOS[op], res(d[o + 0x108 * k + 0x28:o + 0x108 * k + 0x30]), None, viz)

    def de_itm(self, n, quem, viz):
        for e, y in efeitos(self.l.ler(n, "itm")):
            self.cita(quem, "", e, y, None, viz)

    def de_spl(self, n, quem, viz):
        for e, y in efeitos(self.l.ler(n, "spl")):
            self.cita(quem, "", e, y, None, viz)

    def de_eff(self, n, quem, viz):
        for e, y in efeitos(self.l.ler(n, "eff")):
            self.cita(quem, "", e, y, None, viz)

    def de_sto(self, n, quem, viz):
        d = self.l.ler(n, "sto")
        if d[:8] == b"STORV1.0":
            for i, _q, _f in ler_sto(d)[2]:
                self.cita(quem, "", "itm", i, None, viz)

    def de_bcs(self, n, quem, viz):
        jor, feito = self.ids.get("addjournalentry"), self.ids.get("setquestdone")
        for num, i1, i2, tem_ponto, s1, s2 in acoes_bcs(self.l.ler(n, "bcs").decode("latin-1")):
            self.acao(quem, num, (s1, s2), False, viz, tem_ponto)
            if num in self.lanca:
                self.cita(quem, "", "spl", nome_spl(i1), None, viz)
            if num in (jor, feito):
                self.diario[i1].add((quem, num == feito or i2 == 2))

    def de_dlg(self, n, quem, viz):
        est, resp, gat, acoes = dlg(self.l.ler(n, "dlg"))
        for k, (p, q, t) in enumerate(est):
            if q == 0:
                self.achados.add(("TRAVA", "fala sem saida", quem, f"estado {k}"))
            if p + q > len(resp):
                self.achados.add(("TRAVA", "resposta fora da tabela", quem, f"estado {k}"))
            self.texto(quem, "fala", t)
        for f, t, j, g, a, alvo, _e in resp:
            if f & 2 and g >= gat or f & 4 and a >= len(acoes):
                self.achados.add(("TRAVA", "gatilho ou acao fora da tabela", quem, f"{g} {a}"))
            if f & 1:
                self.texto(quem, "resposta", t)
            if f & 0x10:
                self.texto(quem, "diario", j)
                self.diario[j].add((quem, bool(f & 0x100)))
            if not f & 8:
                self.cita(quem, "", "dlg", alvo, None, viz)
        for t in acoes:
            for m in RE_FN.finditer(t):
                nome = m[1].lower()
                num = self.ids.get(nome)
                if nome not in self.com_texto:
                    continue  # ForceSpell("jaheira", ...) e EscapeAreaObject("door01"): o texto e pessoa ou porta, nao arquivo
                self.acao(quem, num, [x or "" for x in m.groups()[1:]], True, viz, bool(RE_PONTO.match(t[m.end():m.end() + 40])))
            if RE_SPELL.search(t):  # ForceSpell(Myself,HARPASS_CHANGE): a magia que cria a pessoa que fecha a missao (01/01/2027, Montaron)
                for x in re.findall(r"[\w#!-]+", t):
                    self.cita(quem, "", "spl", nome_spl(self.magias.get(x.lower(), int(x) if re.fullmatch(r"[1-4]\d{3}", x) else 0)), None, viz)
            for m in RE_JOR.finditer(t):
                self.diario[int(m[2])].add((quem, DIARIO[m[1].lower()] or (m[3] or "").lower() in ("quest_done", "2")))

    def raizes(self):
        """{jogo: area inicial} de cada campanha e os nos que o motor chama sozinho"""
        ini, sempre = {}, set()
        for linha in self.tabela("campaign"):
            if len(linha) < 14:
                continue
            for x in self.tabela(linha[13]):
                for y in x[1:]:
                    if y in self.tem["are"] and jogo_da_area(y):
                        ini.setdefault(jogo_da_area(y), y)
            sempre |= {("bcs", s) for s in (linha[1], linha[21]) if s in self.tem["bcs"]}
            for tab in (linha[4], linha[11]):
                sempre |= {("dlg", y) for x in self.tabela(tab) for y in x[1:] if y in self.tem["dlg"]}
                sempre |= {("bcs", y) for x in self.tabela(tab) for y in x[1:] if y in self.tem["bcs"]}
        return ini, sempre

    def alcancar(self, partida, sem=frozenset()):
        """{no: de onde se chegou nele}, em largura: o caminho achado e o mais curto"""
        pai = {n: None for n in partida}
        fila = collections.deque(partida)
        while fila:
            n = fila.popleft()
            for v in sorted(self.vizinhos(n)):
                if v not in pai and v not in sem:
                    pai[v] = n
                    fila.append(v)
        return pai


def caminho(pai, no):
    out = []
    while no:
        out.append(f"{no[1]}.{no[0]}")
        no = pai[no]
    return out[::-1]


def de_nascenca(l, achado):
    """o mesmo arquivo, no .bif do jogo, ja cita a mesma coisa que falta? Entao saiu assim da loja, e nao foi a montagem"""
    _c, tipo, quem, alvo = achado
    n, _, e = quem.rpartition(".")
    d = (l.jogo.conteudo(n, TIPOS[e]) if e in TIPOS else None) or b""
    if not d:
        return False
    if alvo.startswith("estado "):
        est, resp, _g, _a = dlg(d)
        k = int(alvo.split()[1])
        return k < len(est) and (est[k][1] == 0 if tipo == "fala sem saida" else est[k][0] + est[k][1] > len(resp))
    if alvo.isdigit() and e == "dlg":
        est, resp, _g, _a = dlg(d)
        return int(alvo) in {x[2] for x in est} | {y for x in resp for y in x[1:3]}
    return all(x.encode("latin-1", "replace") in d.lower() for x in alvo.split())


def passagens(ex, ini, recrutas=frozenset()):
    """[(de, para, caminho ou None)]. As conversas dos recrutaveis ficam fora: por elas se "chega" a qualquer lugar, e nao e a historia"""
    out = []
    for de, para, vias in PASSAGENS:
        no, trilha = ("are", PARTIDA.get(de) or ini.get(de)), []
        for via in [tuple(reversed(v.rsplit(".", 1))) for v in vias] + [None]:
            pai = ex.alcancar([no], recrutas) if no and no[1] in ex.tem[no[0]] else {}
            no = via if via in pai else None if via else next((n for n in pai if n[0] == "are" and jogo_da_area(n[1]) == para), None)
            if not no:
                break
            trilha += caminho(pai, no)[1 if trilha else 0:]
        out.append((de, para, trilha if no else None))
    return out


def missoes(ex, texto):
    """(achados, {missao: (comeca, fecha)}) pelo diario do proprio jogo"""
    from missoes import diario
    m, _de = diario(texto)
    out, est = set(), {}
    for q, entradas in m.items():
        fontes = [f for e in entradas for f in ex.diario.get(e, ())]
        est[q] = (bool(fontes), any(fim for _q, fim in fontes))
        if not ex.l.txt(q):
            out.add(("MISSAO", "missao sem nome", "diario", str(q)))
        if not fontes:
            out.add(("MISSAO", "missao que nada comeca", "diario", str(q)))
        for e in entradas:
            if not ex.l.txt(e):
                out.add(("MISSAO", "linha do diario sem texto", "diario", str(e)))
    return out, est


def examinar(l):
    ex = Exame(l)
    ini, sempre = ex.raizes()
    pas = passagens(ex, ini, {n for n in sempre if n[0] == "dlg"})
    pai = ex.alcancar([("are", a) for a in ini.values()] + sorted(sempre))
    lua = l.over["bgee.lua"].read_text(encoding="utf-8", errors="replace") if "bgee.lua" in l.over else ""
    mis, est = missoes(ex, lua)
    ex.achados |= mis | {("PASSAGEM", "caminho entre jogos", de, para) for de, para, c in pas if not c}
    fora = sorted(a for a in ex.tem["are"] if jogo_da_area(a) and ("are", a) not in pai)
    return ex, ini, pas, pai, est, fora


def sem_motivo(achados, mot):
    return [x for x in sorted(achados) if not any(f"{x[1]}:{q}:{a}" in mot for q in (x[2], "*") for a in (x[3], "*"))]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?", default=Path.home() / "Jogos/EET-iwd/eet", help="sem nome: a versao final")
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--caminhos", action="store_true", help="mostra por onde se vai de um jogo ao outro")
    ap.add_argument("--missoes", action="store_true", help="mostra as missoes que comecam e nada fecha")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    ex, ini, pas, pai, est, fora = examinar(l)
    mot = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    nasc = {x for x in ex.achados if de_nascenca(l, x)}
    sem = sem_motivo(ex.achados - nasc, mot)
    n = collections.Counter(e for e, _ in pai)
    print("alcancado na partida:", ", ".join(f"{n[e]} de {len(ex.tem[e])} {e}" for e in ("are", "dlg", "bcs", "cre", "itm", "spl")))
    print("comecos:", ini)
    print("passagens:", ", ".join(f"{d}>{p} {'ok' if c else 'SEM CAMINHO'}" for d, p, c in pas))
    if a.caminhos:
        for d, p, c in pas:
            print(f"  {d}>{p}: {' > '.join(c or ['-'])}")
    abertas = [q for q, (com, fim) in est.items() if com and not fim]
    print(f"missoes: {len(est)}; comecam {sum(c for c, _ in est.values())}; comecam e nada fecha {len(abertas)}")
    if a.missoes:
        print("\n".join(f"  {q} {l.txt(q)}" for q in abertas))
    print(f"areas que a partida nao alcanca: {len(fora)}", " ".join(fora[:40]))
    print(f"{len(ex.achados)} achados; {len(nasc)} ja no jogo original, {len(ex.achados) - len(nasc) - len(sem)} com motivo escrito;", dict(collections.Counter(x[0] for x in sem)))
    por = collections.defaultdict(list)
    for c, t, q, alvo in sem:
        por[c, t, alvo].append(q)
    for (c, t, alvo), qs in sorted(por.items()):
        print(f"  {c} {t}: {alvo} <- {' '.join(qs[:5])}{f' (+{len(qs) - 5})' if len(qs) > 5 else ''}")
    if a.json:
        a.json.write_text(json.dumps({"achados": sem, "passagens": pas, "abertas": [(q, l.txt(q)) for q in abertas], "fora": fora}, ensure_ascii=False, indent=1), encoding="utf-8")
    return int(a.conferir and bool(sem))


if __name__ == "__main__":
    sys.exit(main())

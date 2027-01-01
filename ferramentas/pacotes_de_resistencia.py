#!/usr/bin/env python3
"""pacotes_de_resistencia.py - P390: 100% dos pacotes que dao resistencia, imunidade, salvaguarda ou traco permanente, um por linha, com os repetidos e os que misturam finalidades. So le o jogo.

Pacote = .spl, .eff ou .itm cujo papel e deixar ligado um traco em quem o recebe (raca, classe, kit, pericia, talento, criatura, item de criatura, roteiro).
Fica de fora, com a contagem e o motivo na tela e no documento: magia que se lanca e acaba, efeito que age uma vez, equipamento que se larga (julgado no P394), arma natural, e o que mora so no .bif comprado e ninguem usa.
Repetido = os mesmos efeitos (operacao, valores, recurso, alvo do filtro, chance e nivel), sem contar desenho, som, marca de estado, tirar a si mesmo e a forma de escrever "permanente" (tempo 1 e 9; 2 no item), e
seguindo a cadeia: o .spl ou .eff que outro aplica conta pelo que faz. .spl, .itm e .eff so se comparam entre si: um nao entra no lugar do outro.
Uso: python3 ferramentas/pacotes_de_resistencia.py JOGO [--md docs/PACOTES-DE-RESISTENCIA.md] [--json ARQ] [--motivos docs/pacotes-motivos.json]
     python3 ferramentas/pacotes_de_resistencia.py JOGO --origem-de INSTALACAO     refaz docs/pacotes-origem.json (qual mod criou cada um) de uma instalacao que ainda tem as copias do WeiDU
Saida 0 = nenhum grupo repetido sem motivo escrito, nenhum pacote sem nome, sem tipo ou com o nome de outro de efeito diferente; 1 = falta
"""
import argparse
import collections
import json
import pickle
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import feiticos_repetidos as fr  # noqa: E402
import guia_monstros as gm  # noqa: E402
import habilidades_originais as h  # noqa: E402
from lojas_itens import res  # noqa: E402
from origem_override import TIPOS  # noqa: E402

DOCS = Path(__file__).resolve().parents[1] / "docs"
MOTIVOS, ORIGEM = DOCS / "pacotes-motivos.json", DOCS / "pacotes-origem.json"
SEMPRE = {1, 2, 9}
MARCA = {172, 321, 328, 337}  # tirar a copia velha e marcar estado nao sao traco
LEVA = {146, 148, 326}  # aplica outro .spl
POR_EFF = {177, 272, 283, 248, 249}
# estado posto em alguem (sono, prisao, invisibilidade, veneno, nivel tirado): quem poe e uma cena ou um golpe, e nao um traco
IMPOSTO = {3, 5, 20, 24, 25, 38, 39, 40, 45, 74, 76, 78, 80, 109, 128, 154, 157, 158, 165, 175, 185, 211, 213, 216, 217, 241, 53, 271, 153, 64, 48, 57, 71, 209, 210, 236, 159, 119, 218, 72, 135}
UMA_VEZ = gm.INSTANTE - {171, 146, 148, 326} | {258, 260, 304, 214, 257, 252, 115, 150, 212, 70, 136, 151, 280, 56, 247}  # menu, sequenciador, armadilha: agem na hora
CURA = h.CURA | {4, 11, 26, 43, 46, 47, 48, 75, 162, 224, 230}  # tira um mal na hora: nao separa grupo, vai na coluna Cuidado
# efeito -> finalidade. O que nao esta aqui e "outro traco"
TIPO = {**dict.fromkeys((30, 84), "fogo"), **dict.fromkeys((28, 85), "frio"), 29: "eletricidade", 27: "ácido", 31: "dano mágico", 166: "magia", 173: "veneno", **dict.fromkeys((86, 87, 88, 89), "golpe"), **dict.fromkeys((33, 34, 35, 36, 37, 325, 346), "salvaguarda"),
        **dict.fromkeys((44, 15, 10, 19, 49, 6, 97), "atributo"), **dict.fromkeys((59, 90, 91, 92, 275, 276, 277, 21, 95), "perícia de ladrão e saber"), **dict.fromkeys((63, 193, 262, 268), "visão"), **dict.fromkeys((0, 219), "armadura"), 120: "imunidade a arma",
        **dict.fromkeys((54, 278, 167, 284, 285, 286, 73, 1, 178, 179, 301, 288, 289, 305, 306, 345, 344, 248, 249, 341, 332, 250, 190), "ataque"), **dict.fromkeys((102, 204, 205, 206, 318, 324, 83, 100, 199, 200, 201, 202, 203, 207, 223, 226, 227, 228, 259, 197, 198), "proteção contra magia"),
        **dict.fromkeys((18, 98, 208), "vida"), **dict.fromkeys((126, 176, 16, 317), "movimento"), 163: "livre movimento", 292: "imunidade a golpe pelas costas", 297: "imunidade a expulsão", 310: "imunidade à parada do tempo", 69: "indetecção", 171: "poder novo", 104: "experiência", 108: "reputação",
        **dict.fromkeys((23, 106), "moral"), **dict.fromkeys((42, 62, 189, 191, 188, 60, 145), "lançar magia"), 144: "botão de ação", 251: "canção", 367: "imunidade a perda de atributo", 93: "imunidade a fadiga", **dict.fromkeys((365, 300, 293, 268, 360, 294, 143), "funcionamento da criatura"), 340: "ataque", 361: "ataque", 323: "expulsar mortos-vivos", 222: "movimento", 99: "lançar magia"}
# efeito 101: a finalidade e o que ele barra; os estados irmaos contam como uma coisa so
BARRA = {**dict.fromkeys((109, 175, 185, 40, 154, 157, 158, 126, 176, 16), "imunidade a ficar preso"), **dict.fromkeys((5, 241), "imunidade a encanto"), **dict.fromkeys((39, 217), "imunidade a sono"), **dict.fromkeys((24, 23, 106, 264), "imunidade a medo"), **dict.fromkeys((128, 3, 76), "imunidade a confusão e loucura"),
         **dict.fromkeys((45, 210), "imunidade a atordoamento"), **dict.fromkeys((25,), "veneno"), 78: "imunidade a doença", 216: "imunidade a perda de nível", **dict.fromkeys((13, 55, 209, 238), "imunidade a morte instantânea"), **dict.fromkeys((134,), "imunidade a petrificação"), **dict.fromkeys((135, 151), "imunidade a mudança de forma"),
         **dict.fromkeys((211, 213), "imunidade a aprisionamento"), 74: "imunidade a cegueira", 80: "imunidade a surdez", **dict.fromkeys((6, 10, 15, 19, 44, 49), "imunidade a perda de atributo"), **dict.fromkeys((222, 235), "imunidade a empurrão e teleporte"), 17: "imunidade a cura", 38: "imunidade a silêncio", 93: "imunidade a fadiga"}
INTEIROS = {frozenset({"livre movimento", "imunidade a ficar preso"}): "Livre movimento", frozenset({"veneno"}): "", frozenset({"moral", "imunidade a medo"}): "Imunidade a medo"}
NAO_DEFENDE = {"armadura", "botão de ação", "lançar magia", "ataque", "outro traço", "poder novo", "movimento", "perícia de ladrão e saber", "atributo", "visão"}
CURTO = 95


def tipos_do(g, e, fundo=0):
    """as finalidades de um efeito; o que se repete ou dispara conta pelo que faz por dentro"""
    op = e["op"]
    if op in (272, 232) and fundo < 4:
        e2 = g.eff(e["rec"]) if op == 272 else None
        s = g.spl(e2["rec"] if e2 and e2["op"] in LEVA else e["rec"]) if op == 232 or e2 and e2["op"] in LEVA else None
        x = s[1]["globais"] + [y for *_, z in s[1]["niveis"] for y in z] if s else [e2] if e2 else []
        t = {k for y in x if y["op"] not in gm.CALADO and y["op"] not in h.VISUAL and y["op"] not in MARCA | {318, 324, 206} for k in (tipos_do(g, y, fundo + 1) if y["op"] not in LEVA else tipos_do(g, {**y, "op": 232}, fundo + 1))}
        return t or {"outro traço"}
    return {tipo_do(e)}


def tipo_do(e):
    op = e["op"]
    if op == 101:
        return BARRA.get(e["p2"], "outra imunidade")
    return TIPO.get(op, "outro traço")


class Pacotes(gm.Guia):
    def __init__(self, jogo):
        super().__init__(jogo)
        self.jogo = Path(jogo)

    def condicao(self, linha, valor=0, fundo=0):
        try:
            stat, v, rel = (0 if y == "*" else int(y, 0) for y in self.prot[linha][1:4])
        except (ValueError, IndexError):
            return super().condicao(linha, valor, fundo)
        if stat == 0x106:
            return "quem está em área do tipo " + str(valor if v in (-1, 0xFFFFFFFF) else v)
        if stat == 0x107:
            return f"quando é entre {v}h e {rel}h"
        return super().condicao(linha, valor, fundo)

    def frase(self, e, fundo=0, pai=""):
        op = e["op"]
        if op in (41, 225, 290, 253, 254):  # brilho, realce e titulo
            return ""
        if op == 340:
            x = self.oque(e["rec"], fundo + 1) if fundo < 3 and self.spl(e["rec"]) else ""
            return f"o golpe pelas costas também causa: {x or e['rec'].upper()}"
        if op == 323:
            return self.num(e, "nível de expulsar mortos-vivos")
        return {302: "usa qualquer item", 361: "no erro crítico: " + (self.nome_spl(e["rec"]) or e["rec"].upper()), 99: f"duração das magias de {('mago', 'sacerdote', 'canção')[e['p2'] % 3]} × {e['p1']}%", 294: "tempo entre as falas", 360: "fica no grupo com qualquer reputação", 264: "larga a arma quando entra em pânico"}.get(op) or super().frase(e, fundo, pai)

    # ---- o que um pacote deixa ligado
    def tracos(self, efs, eu="", fundo=0, porta=""):
        """efeitos permanentes que sao traco, por dentro da cadeia. porta = condicao de fora (326 com condicao, .eff com filtro)"""
        out = []
        for e in efs:
            op, r = e["op"], e["rec"]
            if op in gm.CALADO or op in IMPOSTO or op in h.VISUAL or op in MARCA or e["tempo"] not in SEMPRE or op in UMA_VEZ:
                continue
            if op in (206, 318, 324) and (r == eu or not self.spl(r) and not self.item(r)):
                continue
            if op in LEVA:
                s = self.spl(r)
                if s and r != eu and fundo < 5:
                    c = f"{porta}|{e['p2']},{e['p1']}" if op == 326 and e["p2"] else porta
                    out += self.tracos(s[1]["globais"] + (s[1]["niveis"][-1][2] if s[1]["niveis"] else []), r, fundo + 1, c)
                continue
            if op in (177, 283):
                e2 = self.eff(r)
                if e2 and fundo < 5:
                    c = f"{porta}|{e['p2']}:{e['p1']}" if e["p1"] else porta
                    out += self.tracos([{**e2, "tempo": e["tempo"], "prob": e["prob"]}], eu, fundo + 1, c)
                continue
            if self.vazio(e) or not self.frase(e):
                continue
            out.append({**e, "porta": porta})
        return out

    def resto(self, efs, eu="", fundo=0):
        """o que o pacote faz e nao e traco (troca a raca, deixa lento, ressuscita): nao entra no nome, mas quem difere aqui nao e copia"""
        out = set()
        for e in efs:
            op, r = e["op"], e["rec"]
            if op in LEVA and r != eu and fundo < 5 and (s := self.spl(r)):
                out |= set(self.resto(s[1]["globais"] + (s[1]["niveis"][-1][2] if s[1]["niveis"] else []), r, fundo + 1))
            elif op in (177, 283) and fundo < 5 and (e2 := self.eff(r)):
                out |= set(self.resto([e2], eu, fundo + 1))
            elif op in IMPOSTO | UMA_VEZ and op not in CURA | h.VISUAL | MARCA | LEVA:
                out.add(repr(self.assina({**e, "rec": "@eu" if r == eu else r})))
        return tuple(sorted(out))

    def diz_resto(self, efs):
        """em palavras, o que o resto() acha nos efeitos do proprio arquivo"""
        out = []
        for e in efs:
            if e["op"] in IMPOSTO | UMA_VEZ and e["op"] not in CURA | h.VISUAL | MARCA | LEVA:
                x = f"vira {self.nome_ids(e['p2'] + 2, e['p1'])}" if e["op"] == 72 else "muda o corpo (animação)" if e["op"] == 53 else self.frase(e) or f"efeito {e['op']}"
                out += [x] if x not in out else []
        return "; ".join(out)

    @staticmethod
    def vazio(e):
        """numero que nao soma nada (+0) nao e traco"""
        return e["op"] in gm.SOMA and not e["p1"] and e["p2"] == 0 and not e["dados"][0]

    def assina(self, e):
        r = e["rec"]
        if e["op"] in (272, 248, 249):  # vale o que o .eff faz, e nao o nome dele
            e2 = self.eff(r)
            r = ("eff", *self.assina(e2)) if e2 else r
            if e2 and e2["op"] in LEVA and (s := self.spl(e2["rec"])):
                r = ("spl", self.jeito(s[1]["globais"] + (s[1]["niveis"][-1][2] if s[1]["niveis"] else []), e2["rec"]))
        return e["op"], e["p1"], e["p2"], r, e["esp"], e["dados"], e["save"], e["bonus"], e["prob"], e.get("porta", ""), e["alvo"] if e["alvo"] in range(3, 9) else 0  # 3 a 8: o grupo, todos...

    def jeito(self, efs, eu):
        """assinatura de um .spl que se repete por .eff: ali o que conta e tudo o que muda a luta, com o prazo"""
        out = set()
        for e in efs:
            if e["op"] not in h.VISUAL and e["op"] not in MARCA:
                x = (e["op"], e["rec"]) if e["op"] in (272, 248, 249) else self.assina({**e, "rec": "@eu" if e["rec"] == eu else e["rec"]})
                out.add(repr((x, e["tempo"], e["dur"])))
        return tuple(sorted(out))

    def chave(self, formas):
        """a mesma para dois pacotes de mesmo efeito: imunidade conta uma vez, numero conta quantas vezes aparece"""
        out = []
        for nivel, efs in formas:
            c = collections.Counter(repr(self.assina(e)) for e in efs)
            out.append((nivel, tuple(sorted((k, 1 if k.startswith("(101,") or k.startswith("(292,") else q) for k, q in c.items()))))
        return tuple(out) if len({x[1] for x in out}) > 1 else (out[0][1],)

    # ---- quem e pacote
    def feitico(self, n):
        """(formas, motivo de nao ser): formas = [(nivel, tracos)]"""
        m = self.spl(n)[1]
        todos = m["globais"] + [e for *_, x in m["niveis"] for e in x]
        formas = [(nivel, self.tracos(m["globais"] + x, n)) for nivel, _, x in m["niveis"]] or [(1, self.tracos(m["globais"], n))]
        if not any(f for _, f in formas):
            defende = any(e["dur"] > 0 and tipo_do(e) not in NAO_DEFENDE for e in todos if e["op"] not in h.VISUAL and e["op"] not in MARCA and e["op"] not in gm.CALADO and e["op"] not in IMPOSTO | UMA_VEZ)
            return None, "magia que se lança e acaba (algum efeito dela tem prazo)" if defende else None
        if {tipo_do(e) for _, f in formas for e in f} == {"poder novo"}:
            return None, "só entrega um poder (o poder em si está no P315 e no P389)"
        prazo = [e for e in todos if e["tempo"] in (0, 3, 10) and e["dur"] > 0 and e["op"] not in gm.CALADO and e["op"] not in h.VISUAL and e["op"] not in MARCA and e["op"] not in UMA_VEZ]
        if prazo:
            return None, "magia que se lança e acaba (algum efeito dela tem prazo)"
        proprios = self.tracos([e for e in todos if e["op"] not in LEVA], n)
        if not proprios:
            return None, "porta: só entrega outro pacote, que tem a linha dele"
        tipo, circulo = struct.unpack_from("<H", self.spl(n)[0], 0x1C)[0], struct.unpack_from("<I", self.spl(n)[0], 0x34)[0]
        if re.fullmatch(r"(sp(wi|pr)|uvw|iw(wi|pr)|dws[pw])[1-9]\d\d\w?", n) and tipo in (1, 2) and circulo:
            return None, "magia do livro de mago ou sacerdote, com efeito permanente (não é traço de quem nasce ou treina)"
        if any(e["op"] in UMA_VEZ - {47, 48, 75, 77, 79, 81, 11, 46, 161, 162, 164, 68} | {53, 151, 135} for e in todos if e["op"] not in h.VISUAL and e["op"] not in MARCA):
            return None, "ação de uma vez (fere, mata, cura, teleporta, muda o corpo) com um traço junto"
        return formas, None

    def peca(self, n):
        it = self.item(n)
        t = self.tracos(it["veste"], n) if it else []
        if not t:
            return None, None
        if it["solta"]:
            return None, "equipamento que se larga ou vende (julgado no P394)"
        if it["golpes"]:
            return None, "arma natural: o papel dela é o golpe"
        if not {tipo_do(e) for e in t} - NAO_DEFENDE:
            return None, "armadura ou peça comum presa na criatura, sem resistência, imunidade nem salvaguarda"
        return [(1, t)], None

    def solto(self, n):
        e = self.eff(n)
        if not e or e["op"] in LEVA | POR_EFF:
            return None, None
        t = self.tracos([{**e, "tempo": 9}], n)
        return ([(1, t)], None) if t and tipo_do(t[0]) not in ("ataque", "poder novo", "lançar magia", "botão de ação", "outro traço", "movimento", "vida", "moral") else (None, None)

    # ---- palavras
    def diz(self, efs):
        """as frases do pacote, ja juntas, sem duracao"""
        return gm.compacta([self.diz1(e) for e in efs if self.diz1(e)])

    def diz1(self, e):
        x = self.frase(e)
        if x and e.get("porta"):
            p = [self.condicao(*map(int, y.split(","))) if "," in y else self.nome_ids(*map(int, y.split(":"))) for y in e["porta"].split("|") if y]
            x = f"{x} (em {' e '.join(p)})"
        return x


# ---- nome proposto
def finalidades(g, efs):
    return sorted({x for e in efs for x in tipos_do(g, e)})


def limpa(x):
    x = re.sub(r" \(positivo = melhor\)| \(números da PROJECTL\)", "", x)
    x = re.sub(r"resistência à magia ([+-]?\d+%)", r"Resistência à magia \1", x)
    return x[:1].upper() + x[1:]


def propoe(g, efs, dono):
    """nome em portugues feito do que o pacote faz; comprido demais, leva o de quem o usa e as finalidades"""
    f = frozenset(finalidades(g, efs))
    if {"livre movimento", "imunidade a ficar preso"} == f or f == {"livre movimento"}:
        return "Livre movimento" + ("" if len(f) > 1 else " (só a marca)")
    frases = g.diz(efs)
    nome = limpa("; ".join(frases)) if frases else ""
    if len(nome) <= CURTO:
        return nome
    return f"Traços de {dono}: {', '.join(sorted(f))}"


def donos(usa, n=3):
    c = collections.Counter(t for t, _ in usa)
    return ", ".join(f"{t} {q}" for t, q in sorted(c.items())) or "ninguém", ", ".join(k for _, k in sorted(usa)[:n])


# ---- quem usa
def usuarios(uso, n, ext):
    """quem usa o pacote, menos ele mesmo. Mesmo nome e outro tipo e outro arquivo: o bdamul11.itm usa o bdamul11.eff, que o 2870 apagou por parecer sem dono (01/01/2027)"""
    eu = ({"spl": "feitico", "itm": "item"}.get(ext), n)
    return {(t, k) for t, k in uso if (t, k) != eu and t != "barra"}


def uso_de_itens_e_eff(g):
    """({item: {(tipo, dono)}}, {eff: {(tipo, dono)}})"""
    itm, eff = collections.defaultdict(set), collections.defaultdict(set)
    def efeitos(efs, tipo, dono):
        for e in efs:
            if e["op"] in POR_EFF and e["rec"] in g.tem["eff"]:
                eff[e["rec"]].add((tipo, dono))
            if e["op"] in (111, 122, 143, 255) and e["rec"] in g.tem["itm"]:
                itm[e["rec"]].add((tipo, dono))
    for n in g.tem["spl"]:
        if s := g.spl(n):
            efeitos(s[1]["globais"] + [e for *_, x in s[1]["niveis"] for e in x], "feitico", n)
    for n in g.tem["itm"]:
        if i := g.item(n):
            efeitos(i["veste"] + [e for x in i["golpes"] for e in x["efs"]], "item", n)
    for n in g.tem["cre"]:
        d = g.l.ler(n, "cre")
        if d[:8] != b"CRE V1.0" or len(d) < 0x2D4:
            continue
        o, q = struct.unpack_from("<II", d, 0x2BC)
        for k in range(q):
            itm[res(d[o + 20 * k:o + 20 * k + 8])].add(("ficha", n))
        efeitos([x for x in fr.efeitos_ficha(d) if x["op"] in POR_EFF], "ficha", n)
    for ext, tipo in (("bcs", "roteiro"), ("dlg", "conversa")):
        for n in g.l.nomes(ext):
            for x in set(re.findall(rb'"([^"\s]{3,8})"', g.l.ler(n, ext))):
                if (x := x.decode("latin1").lower()) in g.tem["itm"]:
                    itm[x].add((tipo, n))
    return itm, eff


# ---- texto contra numero
TEXTO_TIPO = {"fogo mágico": 84, "frio mágico": 85, "fogo": 30, "frio": 28, "eletricidade": 29, "ácido": 27, "veneno": 173, "corte": 86, "cortante": 86, "contusão": 87, "esmagamento": 87, "concussão": 87, "perfuração": 88, "perfurante": 88, "projét": 89, "dano mágico": 31, "dano de magia": 31}
ATRIB = {"força": 44, "destreza": 15, "constituição": 10, "inteligência": 19, "sabedoria": 49, "carisma": 6}
SALV = {"magia": 37, "feitiço": 37, "morte": 33, "varinha": 34, "petrifica": 35, "polimorfi": 35, "sopro": 36}


PERICIA = {"achar armadilhas": 91, "esconder-se nas sombras": 275, "mover-se em silêncio": 59, "abrir trancas": 90, "abrir fechaduras": 90, "bater carteiras": 92, "detectar ilusão": 276, "detectar ilusões": 276, "armar armadilhas": 277}


def alegacoes(texto):
    """[(frase, {efeitos}, valor)] de cada linha de tabela do texto que diz um numero de resistencia, salvaguarda ou atributo"""
    out = []
    for x in texto.splitlines():
        y = x.strip(" -–•\t").lower()
        if len(y) > 90 or "1/2" in y or "metade" in y or "escolhe" in y or not (m := re.search(r"([+-]?\d+)\s*(%?)", y)):
            continue
        v = int(m[1])
        if "luz do dia" not in y and "melhora" not in y:
            out += [(x.strip(), {PERICIA[b]}, int(a)) for a, b in re.findall(rf"([+-]\d+)%? (?:bônus racial em |em |de |testes de )*({'|'.join(PERICIA)})", y)]
        if re.search(r"\d+/dia|nível|por rodada|rodadas|turno|máximo|até ", y):
            continue
        if re.search(r"resist[êe]ncia (à|a) magia", y):
            out.append((x.strip(), {166}, v))
        elif re.search(r"resist[êe]ncia", y):
            ops = {op for k, op in TEXTO_TIPO.items() if k in y}
            ops -= ({84} if "fogo mágico" not in y else set()) | ({85} if "frio mágico" not in y else set())
            out += [(x.strip(), {op}, v) for op in sorted(ops)]
        elif re.search(r"salvamento|salvaguarda", y) and "penal" not in y and "luz do dia" not in y:
            ops = {op for k, op in SALV.items() if k in y}
            out += [(x.strip(), {op, 325}, v) for op in sorted(ops)] or [(x.strip(), {325, 33}, v)]
        elif a := re.fullmatch(r"([+-]\d+)\s*(?:de |em |na |no )?(força|destreza|constituição|inteligência|sabedoria|carisma)\b.*|(força|destreza|constituição|inteligência|sabedoria|carisma)\s*:?\s*([+-]\d+).*", y):
            out.append((x.strip(), {ATRIB[a[2] or a[3]]}, int(a[1] or a[4])))
        elif re.search(r"recebe apenas \d+% da experiência", y):
            out.append((x.strip(), {104}, v))
        elif re.fullmatch(r"[+-]\d+ (na |de )?reputação.*", y):
            out.append((x.strip(), {108}, v))
    return out


def fundo_de(g, efs, nivel=0):
    """tudo o que o pacote soma, tambem por dentro do que se repete (o +5% por nivel do svirfneblin mora la)"""
    for e in efs:
        yield e
        if nivel < 4 and e["op"] in POR_EFF | LEVA:
            x = [e2] if e["op"] in POR_EFF and (e2 := g.eff(e["rec"])) else s[1]["globais"] + [y for *_, z in s[1]["niveis"] for y in z] if e["op"] in LEVA and (s := g.spl(e["rec"])) else []
            yield from fundo_de(g, x, nivel + 1)


def confere_texto(g, texto, efs):
    ruim = []
    for frase, ops, v in alegacoes(texto):
        tem = [e["p1"] for e in fundo_de(g, efs) if e["op"] in ops]
        if v not in tem and abs(v) not in [abs(t) for t in tem] and v != sum(tem):
            ruim.append((frase, v, sorted(set(tem))))
    return ruim


def subracas(g):
    """[(nome, texto, [pacotes])]: o texto da tela da criacao e o que o roteiro aplica a quem tem aquele numero em SUBRACE"""
    lua = g.l.over.get("m_zzsubr.lua")
    if not lua:
        return []
    t = lua.read_text(encoding="latin1")
    t = t[t.rfind("sbSubraceDataEx = {"):]
    textos = {int(c): (int(a), int(b)) for a, b, c in re.findall(r"\{(\d+), (\d+), (\d+)\}", t) if int(a)}
    da = collections.defaultdict(set)
    for r in ("baldur", "baldur25", "bdbaldur"):
        for bl in g.l.ler(r, "bcs").decode("latin1").split("CR\n"):
            for parte in re.split(r"(?=AC\r?\n30OB)", bl):
                m = re.search(r'OB\s*(\d+) 0 0 0 0"LOCALSSUBRACE"', parte)
                if m:
                    da[int(m[1])] |= {x.lower() for x in re.findall(r'"((?:SR|UVS)_\w+)"', parte, re.I) if x.lower() in g.tem["spl"]}
    return [(g.l.txt(a), g.l.txt(b), sorted(da[k])) for k, (a, b) in sorted(textos.items())]


# ---- medir
def guardado(g, faz):
    """quem usa cada feitico leva 1 minuto: fica guardado, e so vale se nenhum arquivo solto nem o leitor mudou de tamanho ou de data"""
    fs = [p.stat() for p in g.l.over.values()]
    marca = f"{g.jogo.resolve().name}-{len(fs)}-{sum(x.st_size for x in fs)}-{max(x.st_mtime_ns for x in fs)}-{Path(fr.__file__).stat().st_mtime_ns}"
    p = Path.home() / ".cache/eet-pacotes/usa.pkl"
    if p.exists():
        m, usa = pickle.loads(p.read_bytes())
        if m == marca:
            return usa
    usa = faz()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(pickle.dumps((marca, usa)))
    return usa


def medir(g, origem):
    b = fr.Base.__new__(fr.Base)
    b.l, b.pasta = g.l, g.jogo
    b.spl = {n: g.spl(n)[0] for n in g.tem["spl"] if g.spl(n)}
    b.eff = {n: e for n in g.tem["eff"] if (e := g.eff(n))}
    b.magia = {n: g.spl(n)[1] for n in b.spl}
    usa = guardado(g, lambda: dict(fr.quem_usa(b)))
    u_itm, u_eff = uso_de_itens_e_eff(g)
    bifs = {(n.lower(), t) for n, t in g.l.jogo.recursos}
    ps, fora, sem_uso = [], collections.defaultdict(list), "mora só no jogo comprado e ninguém usa"
    for ext, nomes, julga, uso in (("spl", b.spl, g.feitico, usa), ("itm", sorted(g.tem["itm"]), g.peca, u_itm), ("eff", sorted(b.eff), g.solto, u_eff)):
        for n in sorted(nomes):
            formas, porque = julga(n)
            if porque:
                fora[ext, porque].append(n)
            if not formas:
                continue
            quem = usuarios(uso.get(n, ()), n, ext)
            if not quem and f"{n}.{ext}" not in g.l.over:
                fora[ext, sem_uso].append(n)
                continue
            efs = max((f for _, f in formas), key=len)
            nome = {"spl": g.nome_spl, "itm": g.nome_itm, "eff": lambda _: ""}[ext](n)
            d = g.l.ler(n, ext)
            texto = g.l.txt(struct.unpack_from("<i", d, 0x50)[0]) + "\n" + (g.l.txt(struct.unpack_from("<i", d, 0x54)[0]) if ext == "itm" else "") if ext != "eff" else ""
            mod, bif = origem.get(f"{n}.{ext}"), (n, TIPOS[ext]) in bifs
            orig = ("jogo comprado" + (f", mudado por {mod}" if mod and f"{n}.{ext}" in g.l.over else "")) if bif else mod or ("univo_eet" if n.startswith("uv") else "FALTA ORIGEM")  # uv*: nome so nosso; a lista de origens nao anda a cada componente
            aspecto = (struct.unpack_from("<H", d, 0x1C)[0], bytes(d[0x22:0x24]).strip(b"\0 ").decode("latin1")) if ext == "itm" else tuple(sorted({r for *_, c, _ in g.spl(n)[1]["niveis"] if (r := gm.raio(g.l, g.ids["projectl"], c["proj"]))[0]})) if ext == "spl" else ()  # anel nao entra na vaga do amuleto, e o desenho no corpo e outro
            todos = g.spl(n)[1]["globais"] + [x for *_, y in g.spl(n)[1]["niveis"] for x in y] if ext == "spl" else g.item(n)["veste"] if ext == "itm" else []
            resto = g.resto(todos, n)
            ps.append({"resto": resto, "tirado_por": sorted(k for t, k in uso.get(n, ()) if t == "barra" and k != n), "codigo": n, "ext": ext, "nome": nome, "formas": formas, "chave": (g.chave(formas), aspecto, resto), "tipos": finalidades(g, efs), "valor": "; ".join(g.diz(efs)) + (f"; **além do traço:** {x}" if (x := g.diz_resto(todos)) else ""), "quem": sorted(quem), "tempo": sorted({e["tempo"] for e in efs}), "texto": texto,
                       "origem": orig, "na_hora": sorted({g.frase(e) for e in todos if e["op"] in UMA_VEZ and g.frase(e)}), "marcas": sorted({f"{e['op']}/{e['p1'] if e['op'] == 233 else ''}/{e['p2']}" for e in todos if e["op"] in (328, 282, 233)}),
                       "barra_a_si": ext == "spl" and ("barra", n) in usa.get(n, ())})
    nomear(g, ps)
    return ps, fora


def nomear(g, ps):
    """nome proposto, um por efeito: dois efeitos diferentes nunca ficam com o mesmo nome"""
    por = collections.defaultdict(list)
    for p in ps:
        por[p["ext"], p["chave"]].append(p)
    vistos = {}
    for (ext, _), v in sorted(por.items(), key=lambda t: t[1][0]["codigo"]):
        p = v[0]
        cresce = len({repr(f) for _, f in p["formas"]}) > 1
        efs = max((f for _, f in p["formas"]), key=len)
        dono = p["nome"] or next((k for t, k in p["quem"] if t in ("tabela", "roteiro", "ficha")), p["codigo"]).upper()
        nome = propoe(g, efs, dono) + (" (cresce com o nível)" if cresce else "")
        base = nome
        for sufixo in ("", f" [{dono}]", *(f" ({i})" for i in range(2, 99))):
            nome = base + sufixo
            if (ext, nome) not in vistos:
                break
        vistos[ext, nome] = True
        for q in v:
            q["proposto"] = nome


def grupos(ps):
    g = collections.defaultdict(list)
    for p in ps:
        g[p["ext"], p["chave"]].append(p)
    return [v for _, v in sorted(g.items(), key=lambda t: t[1][0]["codigo"]) if len(v) > 1]


def fica(v):
    """quem fica: o do jogo comprado, depois o mais usado, depois o de nome mais curto"""
    return min(v, key=lambda p: (not p["origem"].startswith("jogo comprado"), -len(p["quem"]), len(p["codigo"]), p["codigo"]))


def familia(p, m):
    """a familia de docs/pacotes-motivos.json em que o pacote cai, ou None"""
    for f in m.get("familias", []):
        if f.get("ext", "spl") == p["ext"] and re.search(f["padrao"], p["codigo"]) and (not f.get("barra_a_si") or p["barra_a_si"]) and (not f.get("so_numero") or soma(p)):
            return f
    return None


def decidido(nomes, m):
    """o motivo escrito do grupo; o que restou de um grupo ja decidido segue a decisao dele"""
    return next((q for k, q in m.get("grupos", {}).items() if nomes <= set(k.split(","))), None)


def dividido(v, m):
    """[(motivo, quem fica, pendentes)]: quem tem motivo fica; dos que sobram, so pode restar um. Familia marcada "junta" e proposta ainda por fazer"""
    fam = {p["codigo"]: familia(p, m) for p in v}
    inteiro = decidido({p["codigo"] for p in v}, m)
    if inteiro:
        return [inteiro], []
    livres = [p for p in v if (not fam[p["codigo"]] or fam[p["codigo"]].get("junta")) and (p["quem"] or not p["origem"].startswith("jogo comprado"))]  # sem uso e do .bif comprado: nao ha o que tirar
    dos_livres = decidido({p["codigo"] for p in livres}, m) if len(livres) > 1 else None
    if dos_livres:
        return sorted({f["motivo"] for f in fam.values() if f and not f.get("junta")} | {dos_livres}), []
    pend = [livres] if len(livres) > 1 else []
    return sorted({f["motivo"] for f in fam.values() if f and not f.get("junta")}), pend


def soma(p):
    """o pacote soma numero? Imunidade pura nao soma: ter duas vezes e o mesmo que ter uma"""
    return any(e["op"] not in (101, 292, 297, 310, 163, 206, 318, 324, 120, 102, 204, 205, 83, 100, 63, 193, 69, 20) for _, f in p["formas"] for e in f)


def mistura(g, p, m):
    """(e misto?, proposta) do pacote com mais de uma finalidade"""
    t = set(p["tipos"])
    if len(t) < 2:
        return None
    if len(separa(g, p, {})) < 2:
        return "fica junto: um efeito só, que dispara tudo junto"
    for x in m.get("inteiros", []):
        if (not x["tipos"] or t <= set(x["tipos"])) and x.get("ext", p["ext"]) == p["ext"]:
            return "fica junto: " + x["motivo"]
    for x in m.get("mistos", []):
        if re.search(x["padrao"], p["codigo"]) and x.get("ext", p["ext"]) == p["ext"]:
            return x["decisao"] + ": " + x["motivo"]
    return f"separar em {len(t)}: " + ", ".join(sorted(t))


def separa(g, p, atomos):
    """[(finalidade, nome do pacote so dela, codigo do que ja existe ou '')] de um pacote misto"""
    efs = max((f for _, f in p["formas"]), key=len)
    por = collections.defaultdict(list)
    for e in efs:
        por["proteção contra magia" if e["op"] in (206, 318, 324) else sorted(tipos_do(g, e))[0]].append(e)
    if "moral" in por and "imunidade a medo" in por:
        por["imunidade a medo"] += por.pop("moral")
    out = []
    for k, v in sorted(por.items()):
        ja = atomos.get((p["ext"], g.chave([(1, v)])))
        nome = limpa("; ".join(g.diz(v)))
        out.append((k, nome if len(nome) <= CURTO else f"{limpa(k)}: {len(v)} efeito{'s' * (len(v) > 1)}", ja or ""))
    return out


def quase(ps):
    """itens de criatura com quase a mesma lista de efeitos (4 em 5 iguais ou mais): copia que ganhou ou perdeu um efeito"""
    v = [(p, {repr(x) for f in p["chave"][0] for x in (f if isinstance(f, tuple) else (f,))}) for p in ps if p["ext"] == "itm"]
    v = [(p, x) for p, x in v if len(x) >= 5]
    out = []
    for i, (p, a) in enumerate(v):
        for q, b in v[i + 1:]:
            if a != b and p["chave"][1] == q["chave"][1] and len(a & b) / len(a | b) >= .8:
                out.append((len(a & b) / len(a | b), p, q, len(a - b), len(b - a)))
    return sorted(out, key=lambda t: (-t[0], t[1]["codigo"]))


# ---- documento
def lim(x, n):
    x = x.replace("|", "/").replace("\n", " ")
    return x if len(x) <= n else x[:n].rsplit(" ", 1)[0] + " ..."


DURA = {1: "permanente", 9: "permanente", 2: "enquanto vestido"}


def avisos(v):
    """o que os arquivos de um grupo repetido tem de diferente fora do traco: com aviso, o grupo fica (decisao de 31/12)"""
    sao, out = {p["codigo"] for p in v}, []
    if len({tuple(p["na_hora"]) for p in v}) > 1:
        out.append("na hora de aplicar, só alguns também fazem: " + ", ".join(sorted({x for p in v for x in p["na_hora"]} - set.intersection(*(set(p["na_hora"]) for p in v)))))
    if len({tuple(p["tempo"]) for p in v}) > 1:
        out.append("o permanente é gravado de dois jeitos (tempo): " + ", ".join(f"{p['codigo']} {'/'.join(map(str, p['tempo']))}" for p in v) + "; ver se alguém conta com tirar o efeito depois")
    out += [f"{p['codigo']} é tirado por {', '.join(x)}" for p in v if (x := [x for x in p["tirado_por"] if x not in sao][:4])]
    if len({tuple(p["marcas"]) for p in v}) > 1:
        out.append("marcas que os roteiros e outros poderes leem são diferentes (efeito/valor/marca): " + ", ".join(f"{p['codigo']} {' '.join(p['marcas']) or 'nenhuma'}" for p in v))
    return out


def documento(g, ps, fora, m, textos, estouro):
    gs, out = grupos(ps), []
    div = [(v, *dividido(v, m)) for v in gs]
    sem = [x for _, _, pend in div for x in pend]
    mis = [(p, x) for p in ps if (x := mistura(g, p, m))]
    c = collections.Counter(p["ext"] for p in ps)
    out += ["# Pacotes de resistência, imunidade e traço (P390)", "", "Gerado por `python3 ferramentas/pacotes_de_resistencia.py JOGO --md docs/PACOTES-DE-RESISTENCIA.md`; não editar à mão. Motivos: `docs/pacotes-motivos.json`; origem: `docs/pacotes-origem.json`.", "",
            f"**{len(ps)} pacotes**: {c['spl']} feitiços, {c['itm']} itens de criatura, {c['eff']} efeitos soltos (.eff). **{len(gs)} grupos repetidos**, {sum(not x for *_, x in div)} com motivo para ficar e **{len(sem)} a juntar** ({sum(len(v) - 1 for v in sem)} arquivos saem). "
            f"**{len(mis)} pacotes misturam finalidades**, {sum(x.startswith('separar') for _, x in mis)} a separar.", "",
            "## O que não é pacote, e por quê", "", "| Arquivo | Motivo | Quantos | Exemplos |", "|---|---|---|---|"]
    out += [f"| .{e} | {q} | {len(v)} | {' '.join(v[:4])} |" for (e, q), v in sorted(fora.items(), key=lambda t: -len(t[1]))]
    out += ["", "## Repetidos a juntar", "", "Mesmo efeito, arquivo ou nome diferente. *Fica* é o do jogo comprado, ou o mais usado. Só imunidade ou sem barrar a si mesmo: juntar não muda o que soma.", "", "| Fica | Saem | Nome proposto | Nomes de hoje | Quem usa os que saem | Cuidado |", "|---|---|---|---|---|---|"]
    for v in sem:
        q = fica(v)
        saem = [p for p in v if p is not q]
        proposta = next((f for p in v if (f := familia(p, m)) and f.get("junta")), None)
        cuidado = "; ".join(filter(None, [proposta["junta"] if proposta and proposta.get("junta") else "", *avisos(v)]))
        out.append(f"| `{q['codigo']}` | {lim(' '.join(p['codigo'] for p in saem), 400)} | {lim(q['proposto'], 200)} | {lim(' / '.join(sorted({p['nome'] or '(sem nome)' for p in v})), 120)} | {donos({x for p in saem for x in p['quem']})[0]} | {lim(cuidado, 200)} |")
    out += ["", "## Repetidos que ficam, e por quê", "", "| Pacotes | Nome proposto | Motivo |", "|---|---|---|"]
    out += [f"| {lim(' '.join(p['codigo'] for p in v), 300)} ({len(v)}) | {lim(v[0]['proposto'], 160)} | {'; '.join(q)} |" for v, q, _ in div if q]
    out += ["", "## Pacotes que misturam finalidades", "", "| Pacote | Nome na tela | Finalidades | Quem usa | Proposta |", "|---|---|---|---|---|"]
    out += [f"| `{p['codigo']}`.{p['ext']} | {lim(p['nome'] or '(sem nome)', 60)} | {', '.join(p['tipos'])} | {donos(p['quem'])[0]} | {x} |" for p, x in mis]
    atomos = {}
    for p in ps:
        if len(p["tipos"]) == 1 and not p["barra_a_si"] and not familia(p, m):  # o que e registro de tela ou de uma classe so nao se reaproveita
            atomos.setdefault((p["ext"], p["chave"][0]), p["codigo"])
    out += ["", "### Como fica cada um dos que se separam", "", "Um pacote por traço. *Já existe* = há um arquivo só com esse efeito; os outros são novos. Quem aplica o pacote inteiro hoje passa a aplicar os de baixo.", ""]
    for p, x in mis:
        if x.startswith("separar"):
            out.append(f"- `{p['codigo']}`: " + "; ".join(f"**{k}** = {lim(n, 160)}" + (f" (já existe: `{j}`)" if j else "") for k, n, j in separa(g, p, atomos)))
    qs = quase(ps)
    out += ["", "## Itens de criatura quase iguais", "", f"{len(qs)} pares, na mesma vaga e com o mesmo desenho, em que pelo menos 4 de cada 5 efeitos são os mesmos. Não contam como repetidos: o efeito difere. Juntar muda a criatura, e é decisão uma a uma.", "", "| Par | Iguais | Só no primeiro | Só no segundo |", "|---|---|---|---|"]
    out += [f"| `{p['codigo']}` ({len(p['quem'])} usos) e `{q['codigo']}` ({len(q['quem'])}) | {r:.0%} | {a} | {b} |" for r, p, q, a, b in qs]
    out += ["", "## Texto que diz um número e o arquivo dá outro", "", "| Onde | O texto diz | O arquivo dá |", "|---|---|---|"]
    out += [f"| {o} | {lim(f, 150)} | {', '.join(map(str, t)) or 'nada'} |" for o, f, _, t in textos] or ["| nenhum | | |"]
    out += ["", "## Fichas com resistência que não cabe no byte", "", "A faixa do campo é de 0 a 100 (IESDP, cre_v1, https://gibberlings3.github.io/iesdp/file_formats/ie_formats/cre_v1.htm), num byte só. Lido com sinal, 128 vira -128 e 150 vira -106: o monstro sofreria mais em vez de não sofrer. Visto no motor (31/12/2026, `CDerivedStats::Reload`): os onze campos entram por `movsbw`, com sinal. O conserto é o `consertos_guia.tph`.", "", "| Fichas | Campo | Está | Nos jogos comprados | Valor certo | Fonte |", "|---|---|---|---|---|---|", *estouro]
    out += ["", "## Todos os pacotes", "", "| Código | Nome na tela | Nome proposto | Tipo | Valor | Dura | Quem usa | Exemplos | Mod |", "|" + "---|" * 9]
    for p in sorted(ps, key=lambda p: (p["tipos"][0] if len(p["tipos"]) == 1 else "zz misto", p["proposto"], p["codigo"])):
        a, ex = donos(p["quem"])
        out.append(f"| `{p['codigo']}`.{p['ext']} | {lim(p['nome'] or '(sem nome)', 60)} | {lim(p['proposto'], 200)} | {', '.join(p['tipos'])} | {'igual ao nome' if p['valor'] and limpa(p['valor']) == p['proposto'] else lim(p['valor'], 700)} | {' e '.join(dict.fromkeys(DURA[t] for t in p['tempo']))} | {a} | {ex} | {p['origem']} |")
    return "\n".join(out) + "\n"


def tabela_do_estouro(g, dados):
    """linhas da tabela, so das fichas que ainda estao com o numero errado"""
    out = []
    for x in dados:
        erradas = [n for n in x["fichas"] if len(d := g.l.ler(n, "cre")) > 0x2D4 and struct.unpack_from("<b", d, x["lugar"])[0] == x["esta"]]
        if erradas:
            out.append(f"| {' '.join(erradas)} | {x['campo']} | {x['esta']} | {x['original']} | {x['certo']} | {x['fonte']} |")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--motivos", type=Path, default=MOTIVOS)
    ap.add_argument("--origem-de", type=Path)
    a = ap.parse_args(argv)
    m = json.loads(a.motivos.read_text(encoding="utf-8")) if a.motivos.exists() else {}
    g = Pacotes(a.jogo)
    ps, fora = medir(g, json.loads(ORIGEM.read_text(encoding="utf-8")) if ORIGEM.exists() else {})
    if a.origem_de:
        from rastro_mods import Historia
        hist = Historia(a.origem_de)
        novo = {k: hist.rotulo(t[0][0]).split(":")[0] for p in ps if (t := hist.toques.get(k := f"{p['codigo']}.{p['ext']}"))}
        if len(novo) < len(ps) // 2:
            print(f"{a.origem_de}: so {len(novo)} de {len(ps)} pacotes tem rastro ali; {ORIGEM.name} fica como esta")
            return 1
        ORIGEM.write_text(json.dumps(novo, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
        return 0
    textos = [(f"`{p['codigo']}`.{p['ext']} {p['nome']}", *x) for p in ps if p["texto"].strip() and not re.search(m.get("texto_de_outro", "^$"), p["codigo"]) for x in confere_texto(g, p["texto"], [e for _, f in p["formas"] for e in f])]
    for nome, texto, pacs in subracas(g):
        efs = [e for n in pacs for e in g.spl(n)[1]["globais"] + [x for *_, y in g.spl(n)[1]["niveis"] for x in y]]
        textos += [(f"sub-raça {nome} ({' '.join(pacs) or 'sem pacote no roteiro'})", *x) for x in confere_texto(g, texto, efs)]
    estouro = tabela_do_estouro(g, m.get("estouro", []))
    gs = grupos(ps)
    sem = [x for v in gs for x in dividido(v, m)[1]]
    mis = [x for p in ps if (x := mistura(g, p, m))]
    falta = {"grupos repetidos sem motivo": len(sem), "pacotes sem nome proposto": sum(not p["proposto"] for p in ps), "sem tipo": sum(not p["tipos"] for p in ps), "sem origem": sum(p["origem"] == "FALTA ORIGEM" for p in ps),
             "efeito sem traducao": len(g.falta)}
    print(f"{len(ps)} pacotes {dict(collections.Counter(p['ext'] for p in ps))}; {len(gs)} grupos repetidos, {len(sem)} sem motivo ({sum(len(v) - 1 for v in sem)} arquivos sairiam)")
    print(f"mistos: {len(mis)}, a separar {sum(x.startswith('separar') for x in mis)}; texto contra numero: {len(textos)}; fichas com numero que nao cabe: {len(estouro)} linhas")
    print("falta:", falta)
    if a.md:
        a.md.write_text(documento(g, ps, fora, m, textos, estouro), encoding="utf-8")
        print(a.md, a.md.stat().st_size // 1024, "KB")
    if a.json:
        a.json.write_text(json.dumps([{k: v for k, v in p.items() if k not in ("formas", "chave", "texto")} | {"grupo": repr(p["chave"])} for p in ps], ensure_ascii=False), encoding="utf-8")
    return int(any(falta.values()))


if __name__ == "__main__":
    sys.exit(main())

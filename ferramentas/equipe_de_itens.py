#!/usr/bin/env python3
"""equipe_de_itens.py - P341: alguma arma, tipo de arma, estilo de luta ou item de vestir e obrigatorio na equipe de 6 mais forte? (so le)

A conta e a do equipe_de_seis.py (forca = raiz de dano x vida, os mesmos cenarios), agora com cada um vestido. Em cada momento da saga (os do armas_de_longe.py) cada um pega o que se alcanca ate ali:
  arma     o dano por rodada que o armas_fora_da_curva.py mede contra os inimigos daquele jogo, dividido pela regua dele: a arma da regua vale 1, e e a que o equipe_de_seis supoe em todos
  estilo   os numeros de estilos_do_livro.py, com os pontos que o kit pode por; a segunda arma da um golpe a mais por rodada; o escudo soma a armadura dele
  vestir   armadura, escudo, elmo, amuleto, cinto, bota, luva, 2 aneis e manto, lidos pelo itens_dominados.py: CA, vida, acerto, dano, ataques, protecoes, resistencias, Forca, Destreza, Constituicao e magias por dia
Item de nome proprio existe uma vez. O generico (o "+N" de um item comum: "Espada Longa +1") e o comum existem quantas vezes aparecem em bau, criatura e loja. Das protecoes que o itemexcl.2da nao deixa somar, uma por pessoa.
Obrigatorio: a equipe que melhor se veste SEM ele fica abaixo de 95% da melhor, em todos os cenarios de um momento. Morto (so tipo de arma e estilo): com ele em alguem, nunca passa de 95%.
"sozinho": quanto da forca de quem o usa some sem ele, quando se joga so com um. Nao reprova: diz o que olhar.
Quem apanha: o golpe vai em quem a equipe puser na frente (tres quartos do dano), a magia em todos por igual (um quarto), e a equipe dura enquanto alguem de pe segura os golpes. O golpe acerta com a TAC0 e a Forca
que os inimigos daquele jogo tem na ficha (o terco mais forte, como no armas_de_longe); a resistencia a magia so vale na parte das magias deles que a respeitam, contada nos feiticos que eles levam (ataque).
LIMITES: imunidade, poder de apertar, dano so contra uma raca, defesa que a arma da e o que o item faz quando apanha ficam FORA da conta; quem atira nao apanha menos (o golpe vai em outro da equipe); preco nao entra;
a busca troca uma peca, uma pessoa ou um item entre duas pessoas por vez, de quatro ordens de partida, e depois desmancha e refaz pedacos da roupa (refinar): acha um topo bom, nao prova que e o maior. Vestir a mesma equipe em
outra ordem variava 10%; com o refino, menos de 1% (medido no nivel 16 da _prova-2610, tres sementes): o que ficar a menos de 1 ponto do limite nao esta decidido. E conta de papel: escolhe o que ver em partida.
Uso: python3 ferramentas/equipe_de_itens.py JOGO [--momentos 7,10,12,16,20,30] [--md ARQ]      so em copia sem o Luth; saida 0 = nada obrigatorio nem morto
     ... JOGO --momentos 7 --guardar ARQ      uma parte: so calcula. Depois, --juntar ARQ ARQ ... julga todas juntas (2 = falta momento)
"""
import argparse
import multiprocessing
import os
import pickle
import random
import re
import struct
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from operator import le
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import itens_dominados as dom  # noqa: E402

for _m in [m for m, x in sys.modules.items() if (AQUI / f"{m}.py").exists() and Path(x.__file__ or "").resolve().parent != AQUI]:  # o dom traz os do univo-core e os da pasta principal: ele fica com os dele, daqui em diante valem os desta pasta
    del sys.modules[_m]
sys.path.insert(0, str(AQUI))
import armas_de_longe as al  # noqa: E402
import armas_fora_da_curva as fc  # noqa: E402
import equipe_de_seis as e  # noqa: E402
import juiz_classes as jc  # noqa: E402
import medir_classes as mc  # noqa: E402
from arremesso_variantes import jogo_da_area  # noqa: E402
from balanco_armas import PERICIAS, o_que_larga, quem_entra  # noqa: E402
from estilos_do_livro import CERTO  # noqa: E402
from lojas_itens import ler_sto, res  # noqa: E402

FOLGA = e.FOLGA
VESTIR = ("armadura", "elmo", "amuleto", "cinto", "bota", "luva", "anel", "anel", "manto")
ESTILOS = {"duas maos": ("TWOHANDED", 111), "escudo": ("SWORDANDSHIELD", 112), "arma unica": ("SINGLEWEAPON", 113), "duas armas": ("TWOWEAPON", 114)}
PERTO = .98  # abaixo disto da melhor equipe, passar item de um para outro nao vira o jogo
CHEGA = .96  # o limite e 1 ponto, o erro da busca: quem ja passa disto nao e obrigatorio nem morto: a busca dele para ai
FINAIS = 3  # quantas das melhores equipes recebem o refino inteiro
TENTA = 12  # quantas trocas de pessoa, das mais promissoras, se vestem de verdade em cada volta
VOLTAS = 60  # quantas vezes o refino desmancha e refaz a equipe que decide alguma coisa; mais que isto ja nao mudava
PERTO_VOLTAS = 12  # o mesmo, para uma pessoa nova que quase ganha a vaga
FICHAS = 800  # quantas fichas medidas cada pessoa guarda
POUCOS = 14  # quantos candidatos por pessoa e lugar entram na busca: os que mais somam sozinhos
DUAS_MAOS, SEM_ESQUERDA = 2, 0x2000
GENERICO = re.compile(r"^(.*?)(?: \+\d+(?:, \+\d+ contra .*)?|,? CA \d+)$")
MUITOS = 99
CALA = {"MAGE": 0, "SORCERER": 0, "BARD": 0, "CLERIC": 1, "DRUID": 1, "SHAMAN": 1}  # efeito 145: 0 = magia arcana, 1 = divina
SALVAS = range(33, 38)
SOMA = "acerto", "dano", "armadura", "ataque", "fis", "rm", "prot", "vida"


def numeros(num):
    """o que os efeitos de vestir (itens_dominados.vazio()["num"]) somam na ficha; a CA e a media dos quatro tipos de golpe"""
    g = lambda op: num.get((op, 0), 0)  # noqa: E731
    s = {"acerto": g(54) + g(278), "dano": g(73) + g(285), "armadura": sum(num.get(f"CA {t}", 0) for t in dom.CA_TIPO.values()) / 4, "ataque": g(1),
         "fis": sum(num.get((op, b), 0) for op in range(86, 90) for b in (0, 1)) / 4, "rm": g(166) + num.get((166, 1), 0), "prot": sum(num.get((op, 0), 0) for op in SALVAS) / 5, "vida": g(18)}
    s["base"] = 10 - num.get("CA de base", 0)
    s["atributo"] = {a: (num.get((op, 0), 0), num.get((op, 1), 0)) for a, op in (("forca", 44), ("destreza", 15), ("constituicao", 10))}
    s["magias"] = [(k[2], n, k[1] == "dobra") for k, n in num.items() if isinstance(k, tuple) and k[0] in (42, 62) and len(k) == 3]
    return s


def estilo_de(nome, pontos):
    """(acerto, dano, CA, critico a mais, acerto da esquerda) do estilo com estes pontos; no jogo numero menor de acerto e de CA e melhor"""
    dd, _, ad, ae, base, _, _, crit = CERTO[f"{ESTILOS[nome][0]}-{pontos}"]
    return -ad, dd, -base, crit, -ae


def tabelas(j):
    """o que cada valor de atributo soma, ate 25"""
    f, c, d = j.tab("strmod"), j.tab("hpconbon"), j.tab("dexmod")
    return {"forca": {int(k): (int(v["TO_HIT"]), int(v["DAMAGE"])) for k, v in f.items()}, "vida": {t: {int(k): int(v[t]) for k, v in c.items()} for t in ("WARRIOR", "OTHER")},
            "destreza": {int(k): -int(v["AC"]) for k, v in d.items()}}


class Pessoa:
    """um kit num momento e cenario, com o que esta vestindo"""

    def __init__(self, b, tab, juntos, pontos=None, inimigo=(None, 1)):
        self.b, self.tab, self.juntos = b, tab, juntos
        self.tac0s, self.respeita = inimigo
        self.g = b["r"]["classe"] in e.GUERREIROS
        self.pontos = pontos or {}
        self.kit = b["r"]["kit"]
        self.mao, self.veste, self.ja = None, [None] * len(VESTIR), {}

    def itens(self):
        return [x for x in (*(self.mao["itens"] if self.mao else ()), *self.veste) if x]

    def medir(self):
        """a ficha com o que veste agora; a mesma roupa se pergunta centenas de vezes, entao guarda (os itens vivem ate o fim, o id nao se repete)"""
        k = (self.mao and (self.mao["estilo"], *(id(x) for x in self.mao["itens"])), *sorted(id(x) for x in self.veste if x))
        if k not in self.ja:
            if len(self.ja) >= FICHAS:  # sem teto, um cenario passava de 1,5 GB e tirava a vaga das partidas
                self.ja.clear()
            self.ja[k] = self.contar()
        return self.ja[k]

    def contar(self):
        b, r, tab = self.b, self.b["r"], self.tab
        at = {**dict.fromkeys((*SOMA, "solto"), 0), **b.get("ativo", {})}
        at["armadura"] -= b["mais"]  # sai a armadura suposta, entra a que se veste
        base, dia, vestidos = 10 if r["classe"] == "MONK" else e.ARMADURA.get(r["classe"], 10) if r["classe"] in ("MAGE", "SORCERER", "BARD") else 10, list(b["dia"]), self.itens()
        mais, fixo = {}, {}
        for x in vestidos:
            n = x["n"]
            for k in SOMA:
                at[k] += n[k]
            base = min(base, n["base"])
            for a, (soma, valor) in n["atributo"].items():
                mais[a] = mais.get(a, 0) + soma
                fixo[a] = max(fixo.get(a, 0), valor)
            for c, q, dobra in n["magias"]:
                tem = b["circulos"].get(c, 0)
                q = tem if dobra else q if tem else 0
                dia += [max(e.MAGIA[c], e.AREA[c] * self.juntos * (self.juntos > 1)) * e.METADE] * int(q)
        ac, da, con = e.ATRIBUTO["guerreiro" if self.g else "outros"]
        vale = lambda a, nasce: min(25, max(nasce + mais.get(a, 0), fixo.get(a, 0)))  # noqa: E731
        raca = {}
        if (f := vale("forca", 18 if self.g else 17)) > (18 if self.g else 17):
            raca["acerto"], raca["dano"] = max((ac, da), tab["forca"][f])
        if (d := vale("destreza", 18)) > 18:
            raca["destreza"] = tab["destreza"][d]
        if (c := vale("constituicao", 18 if self.g else 16)) > (18 if self.g else 16):
            raca["vida"] = max(con, tab["vida"]["WARRIOR" if self.g else "OTHER"][c])
        if self.mao and r["classe"] != "MONK":
            m = self.mao
            acerto, dano, ca, crit, esquerda = estilo_de(m["estilo"], self.pontos.get(m["estilo"], 0)) if m["estilo"] in ESTILOS else (0,) * 5
            por = r["dano"] + da
            chance = mc.acerto(r["thac0"] - ac, b["ca_alvo"])
            w = m["vale"] * (1 + crit * .05 / chance)
            at["acerto"] += acerto
            at["armadura"] += ca
            at["dano"] += dano + (w - 1) * por
            if m["outra"]:  # um golpe por rodada com a segunda arma, na chance dela
                at["ataque"] += m["outra"] / w * mc.acerto(r["thac0"] - ac - esquerda, b["ca_alvo"]) / chance
        dia.sort(reverse=True)
        m = e.fechar({**b, "ativo": at, "veste": base, "dia": dia[:b["vez"]]}, raca)
        if self.tac0s:
            m["leva_g"] *= acertam(self.tac0s, m["ca"]) / mc.acerto(m["inimigo"], m["ca"])
            m["tac0s"] = self.tac0s
        if m["rm"] < 100:
            m["leva_m"] *= (1 - m["rm"] / 100 * self.respeita) / (1 - m["rm"] / 100)
        else:  # a conta velha zerou: refaz sem ela, com a mesma jogada de protecao
            m["leva_m"] = (1 - self.respeita) * (1 - (21 - min(max(r["prot"] - at["prot"], 2), 20)) / 20 / 2)
        m["vida"] = m["pv"] / (.75 * m["leva_g"] + .25 * m["leva_m"])  # so para escolher a equipe
        return m


@lru_cache(None)
def acertam(tac0s, ca):
    """parte dos golpes dos inimigos que acerta esta armadura"""
    return sum(q * mc.acerto(t, ca) for t, q in tac0s)


def segura(m, armadura=0):
    """(quanto aguenta so de magia, por pessoa da equipe; quanto aguenta so de golpe) com esta armadura a mais; guardado na ficha, que a busca pergunta milhoes de vezes"""
    g = m.setdefault("segura", {})
    k = armadura, m["pv"]
    if k not in g:
        g[k] = m["pv"] / max(m["leva_m"], 1e-6) * 4, m["pv"] / m["leva_g"] * (acertam(m["tac0s"], m["ca"]) / acertam(m["tac0s"], m["ca"] - armadura) if armadura else 1)
    return g[k]


def dura(ms, armadura=0):
    """quanto dano (em pontos antes da defesa) a equipe aguenta: T tal que o que resta de cada um, depois da sua parte da magia, segura os golpes: soma de F(1 - T/4/n/M) = 3T/4"""
    n = len(ms)
    v = sorted([segura(x, armadura) for x in ms], reverse=True)
    # quem cai primeiro na magia para de segurar: tira um a um ate a conta fechar com todos de pe
    f = fm = 0
    for a, b in v:
        f += b
        fm += b / (a * n)
    while True:
        t, a = f / (.75 + fm), v[-1][0] * n
        if t <= a or len(v) == 1:
            return min(t, a)
        b = v.pop()[1]
        f, fm = f - b, fm - b / a


def forca(ms):
    """raiz(dano x quanto dura), com o melhor cantor cantando se render mais"""
    topo = sum([m["dano"] for m in ms]) * dura(ms)
    for m in ms if len(ms) > 1 else ():
        if m["cancoes"]:
            if "sons" not in m:
                m["sons"] = {tuple(c[k] for k in e.CANCAO) for c in m["cancoes"].values()}
            for c in m["sons"]:
                topo = max(topo, sum([e.com_cancao(x, c)[0] for x in ms if x is not m]) * dura(ms, c[2]))
    return topo ** .5


def vetor(m, sons):
    """tudo o que a forca da equipe le desta ficha, sem cancao e com cada uma: quem perde em todos nao pode render mais"""
    v = m.setdefault("vetor", {})
    k = sons, m["pv"]
    if k not in v:
        v[k] = (m["dano"], *segura(m), *(z for c in sons for z in (e.com_cancao(m, c)[0], *segura(m, c[2]))))
    return v[k]


def pode(x, p, lugar, usados, fora):
    if x is None:
        return True
    if x["grupos"] & fora or usados.get(x["nome"], 0) >= x["ha"]:
        return False
    return not x["sozinho"] or not any(y and y["sozinho"] for i, y in enumerate(p.veste) if i != lugar)


def maos_de(p, armas, escudos, usados, fora, tipo=None):
    """as melhores escolhas para as maos: cada estilo com a melhor arma livre, e cada uma das melhores armas"""
    uma, esquerda, duas, longe = [], [], [], []
    for a in armas:  # vem da melhor para a pior: para quando ja tem as que se usam
        cabe = [v for v, serve in ((uma, a["maos"] == 1), (esquerda, a["maos"] == 1 and a["esquerda"]), (duas, a["maos"] == 2), (longe, a["maos"] == 0)) if serve and len(v) < 4]
        if cabe and (tipo is None or tipo in a["grupos"]) and pode(a, p, None, usados, fora):
            for v in cabe:
                v.append(a)
        elif len(uma) + len(esquerda) + len(duas) + len(longe) == 16:
            break
    esc = [x for x in escudos if pode(x, p, None, usados, fora)][:4]
    out = []
    so = lambda a, est, itens=(), outra=0: out.append({"estilo": est, "vale": a["vale"], "outra": outra, "itens": [a, *itens]})  # noqa: E731
    for a in uma:
        so(a, "arma unica")
        for x in esc:
            so(a, "escudo", [x])
        for y in [y for y in esquerda if y["nome"] != a["nome"] or usados.get(y["nome"], 0) + 2 <= y["ha"]][:2]:
            so(a, "duas armas", [y], y["um"])
    for a in duas:
        so(a, "duas maos")
    for a in longe:
        so(a, "de longe")
    return [m for m in out if m["estilo"] not in fora]


def vestir(time, listas, fora=frozenset(), presa=None, de=None, troca=True):
    """veste a equipe, do nada ou a partir de `de` = {kit: (mao, vestidos)}, sem o que esta em `fora` (troca=False: sem passar item de um para outro, mais ligeiro): cada um troca uma peca por vez enquanto a forca de todos crescer. presa = {kit: grupo que tem de ficar nas maos}. Devolve (forca, equipe medida)"""
    fica = lambda x: x and not x["grupos"] & fora  # noqa: E731
    for p in time:
        mao, veste = de[p.kit] if de else (None, [None] * len(VESTIR))
        p.mao = mao if mao and mao["estilo"] not in fora and all(map(fica, mao["itens"])) and not (presa and p.kit in presa) else None
        p.veste = [x if fica(x) else None for x in veste]
    ms = [p.medir() for p in time]
    topo, mudou, volta = forca(ms) if de and not presa else 0, True, 0

    def usados(menos=()):
        return Counter(x["nome"] for p in time for x in p.itens()) - Counter(x["nome"] for x in menos if x)

    def tentar(i, p, opcoes, por):
        nonlocal topo, mudou
        antes, melhor = por(None), None
        sons = tuple(sorted({tuple(c[k] for k in e.CANCAO) for x in ms for c in x["cancoes"].values()}))
        tem = vetor(ms[i], sons) if topo else None
        for o in opcoes:
            por(o)
            m = p.medir()
            if tem and all(map(le, vetor(m, sons), tem)):
                continue
            f = forca([*ms[:i], m, *ms[i + 1:]])
            if f > topo * 1.0005:
                topo, melhor, ms[i] = f, o, m
                tem = vetor(m, sons)
        por(melhor if melhor is not None else antes)
        mudou |= melhor is not None

    while mudou and volta < 6:
        mudou, volta = False, volta + 1
        for i, p in enumerate(time):
            l = listas[p.kit]
            if p.b["r"]["classe"] != "MONK":
                def por(o, p=p):
                    a, p.mao = p.mao, o
                    return a
                pede = (presa or {}).get(p.kit)
                op = maos_de(p, l["armas"], l["escudos"], usados(p.mao["itens"] if p.mao else ()), fora, pede if pede and pede.startswith("tipo ") else None)
                if pede:
                    op = [m for m in op if m["estilo"] == pede or pede in m["itens"][0]["grupos"]]
                    if p.mao is None:
                        topo = 0  # a mao pedida entra mesmo que valha menos
                tentar(i, p, op, por)
            for s, lugar in enumerate(VESTIR):
                def por(o, p=p, s=s):
                    a, p.veste[s] = p.veste[s], o
                    return a
                u = usados([p.veste[s]])
                tentar(i, p, [x for x in l[lugar] if pode(x, p, s, u, fora)], por)
        if troca and not mudou and len(time) > 1 and not presa:
            topo, mudou = passar(time, ms, listas, fora, topo)
    return forca(ms), ms


def passar(time, ms, listas, fora, topo):
    """o item unico que esta com um pode render mais com outro: quem o tem o entrega e fica com o melhor livre. (forca, mudou)"""
    mudou = False

    def valeu(i, k, antes):
        """fica com a troca de i e k se a equipe toda ganha; senao desfaz"""
        nonlocal topo, mudou
        a, b = time[i].medir(), time[k].medir()
        t = list(ms)
        t[i], t[k] = a, b
        f = forca(t)
        if f > topo * 1.0005:
            topo, ms[i], ms[k], mudou = f, a, b, True
            return True
        for p, mao, veste in antes:
            p.mao, p.veste = mao, veste
        return False

    def nem_de_graca(i, p):
        """se nem com os dois usando o mesmo item a equipe ganha, entregar tambem nao ganha: poupa procurar o que o outro poria no lugar"""
        return forca([*ms[:i], p.medir(), *ms[i + 1:]]) <= topo * 1.0005

    for i, p in enumerate(time):
        for k, q in enumerate(time):
            if i == k:
                continue
            for s, lugar in enumerate(VESTIR):
                for t in [t for t, z in enumerate(VESTIR) if z == lugar and q.veste[t]]:
                    x = next((x for x in listas[p.kit][lugar] if x["nome"] == q.veste[t]["nome"]), None)
                    velho = p.veste[s]
                    if not x or velho and velho["nome"] == x["nome"]:
                        continue
                    p.veste[s] = x
                    a_toa = nem_de_graca(i, p)
                    p.veste[s] = velho
                    if a_toa:
                        continue
                    antes = [(p, p.mao, list(p.veste)), (q, q.mao, list(q.veste))]
                    p.veste[s] = q.veste[t] = None
                    usa = Counter(y["nome"] for z in time for y in z.itens())
                    if not pode(x, p, s, usa, fora):
                        p.veste, q.veste = antes[0][2], antes[1][2]
                        continue
                    p.veste[s] = x
                    usa[x["nome"]] += 1
                    q.veste[t] = next((y for y in listas[q.kit][lugar] if pode(y, q, t, usa, fora)), None)
                    valeu(i, k, antes)
            if "MONK" in (p.b["r"]["classe"], q.b["r"]["classe"]) or not q.mao:
                continue
            dele = {y["nome"] for y in q.mao["itens"]}
            sem_ele = Counter(y["nome"] for z in time for y in (z.veste if z in (p, q) else z.itens()) if y)
            quer = [m for m in maos_de(p, listas[p.kit]["armas"], listas[p.kit]["escudos"], sem_ele, fora) if dele & {y["nome"] for y in m["itens"]}]
            for m in quer:
                antes = [(p, p.mao, list(p.veste)), (q, q.mao, list(q.veste))]
                p.mao = m
                if nem_de_graca(i, p):
                    p.mao = antes[0][1]
                    continue
                usa = sem_ele + Counter(y["nome"] for y in m["itens"])
                q.mao, melhor = None, (0, None)
                for o in maos_de(q, listas[q.kit]["armas"], listas[q.kit]["escudos"], usa, fora):
                    q.mao = o
                    f = q.medir()
                    melhor = max(melhor, (f["dano"] * f["vida"], o), key=lambda z: z[0])
                q.mao = melhor[1]
                if valeu(i, k, antes):
                    break
    return topo, mudou


def vestir_bem(time, listas):
    """a melhor de varias partidas da busca: cada ordem de vestir para num topo diferente"""
    n = len(time)
    ordens = [list(range(n)), list(range(n))[::-1], [*range(n // 2, n), *range(n // 2)], [*range(0, n, 2), *range(1, n, 2)]]
    achada = 0, None
    for o in ordens[:n]:
        t = [time[i] for i in o]
        f, _ = vestir(t, listas)
        if f > achada[0]:
            achada = f, veste_de(time)
    por_na_equipe(time, achada[1])
    return achada


def refinar(time, listas, usa, topo, voltas=VOLTAS, fora=frozenset(), chega=float("inf"), presa=None):
    """(forca, roupa): desmancha um pedaco do que a equipe veste, veste de novo em outra ordem e fica com o que melhora. A semente e fixa: a mesma equipe da sempre o mesmo numero"""
    r, nada = random.Random(1), [None] * len(VESTIR)
    for _ in range(voltas if len(time) > 1 else 0):
        if topo >= chega:
            break
        de = {k: (m, list(v)) for k, (m, v) in usa.items()}
        o, sorte = r.sample(time, len(time)), r.random()
        if sorte < .55:  # duas pessoas (ou uma) do nada, primeiro ou depois das outras
            quem = o[:2 if sorte < .4 else 1]
            de.update({p.kit: (None, nada) for p in quem})
            if r.random() < .5:
                o = o[len(quem):] + quem
        elif sorte < .85:  # um lugar do corpo, ou as maos, de todos
            lugar = r.choice((*VESTIR, "maos"))
            de = {k: (None if lugar == "maos" else m, [None if z == lugar else x for z, x in zip(VESTIR, v)]) for k, (m, v) in de.items()}
        else:  # um terco das pecas, ao acaso
            de = {k: (None if r.random() < .3 else m, [None if r.random() < .3 else x for x in v]) for k, (m, v) in de.items()}
        f, _ = vestir(o, listas, fora, presa, de, troca=False)
        if topo * PERTO < f and not presa:
            f, _ = vestir(o, listas, fora, de=veste_de(time))
        if f > topo * 1.0002 and all(p.mao and presa[p.kit] in (p.mao["estilo"], *p.mao["itens"][0]["grupos"]) for p in time if presa and p.kit in presa):
            topo, usa = f, veste_de(time)
    por_na_equipe(time, usa)
    return topo, usa


def veste_de(time):
    return {p.kit: (p.mao, list(p.veste)) for p in time}


def por_na_equipe(time, usa):
    for p in time:
        p.mao, p.veste = usa[p.kit][0], list(usa[p.kit][1])


class Busca:
    """as equipes ja vestidas, cada uma medida uma vez so: toda pergunta ("sem fulano", "com fulano") aproveita as que outra pergunta achou"""

    def __init__(self, ps, listas, fora=frozenset()):
        self.ps, self.listas, self.fora = ps, listas, fora
        self.vistas, self.topo = {}, 0  # {kits: [forca, equipe, roupa, voltas de refino]}

    def medir(self, time, de=None):
        """a equipe vestida (a partir de `de`), com um refino curto se ficou perto do topo; devolve a chave dela"""
        k = frozenset(p.kit for p in time)
        if k not in self.vistas:
            f, _ = vestir(time, self.listas, self.fora, de={**{p.kit: (None, [None] * len(VESTIR)) for p in time}, **{x: v for x, v in de.items() if x in k}}, troca=False) if de else vestir_bem(time, self.listas)
            self.vistas[k] = [f, list(time), veste_de(time), 0]
            if f > PERTO * self.topo:
                self.afinar(k, PERTO_VOLTAS)
        return k

    def afinar(self, k, voltas=VOLTAS, chega=float("inf")):
        v = self.vistas[k]
        if v[3] < voltas and v[0] < chega:
            v[0], v[2] = refinar(v[1], self.listas, v[2], v[0], voltas, self.fora, chega)
            v[3] = voltas
        self.topo = max(self.topo, v[0])
        return v[0]

    def melhor(self, serve):
        return max((k for k in self.vistas if serve(k)), key=lambda k: self.vistas[k][0], default=None)

    def procurar(self, serve, chega=float("inf")):
        """a melhor equipe que serve, trocando uma pessoa por vez a partir da melhor ja vista; para quando chega"""
        olhadas = set()
        while True:
            k = self.melhor(serve)
            if self.vistas[k][0] >= chega:
                return k
            if k in olhadas:  # ninguem de fora ganha a vaga: refina as primeiras, e so volta se a ordem mudar
                for x in sorted((x for x in self.vistas if serve(x)), key=lambda x: -self.vistas[x][0])[:FINAIS]:
                    self.afinar(x, chega=chega)
                if (n := self.melhor(serve)) in olhadas:
                    return n
                continue
            olhadas.add(k)
            _, time, usa, _ = self.vistas[k]
            por_na_equipe(time, usa)
            ms = [p.medir() for p in time]
            # vestido como quiser, sem disputar: um teto folgado, so para por em ordem
            quem = sorted(((forca([*ms[:i], x.so, *ms[i + 1:]]), i, n) for i in range(len(time)) for n, x in enumerate(self.ps) if x.kit not in k and serve(k - {time[i].kit} | {x.kit})), reverse=True)
            for _, i, n in quem[:TENTA]:
                novo = self.medir([*time[:i], self.ps[n], *time[i + 1:]], usa)
                if self.vistas[novo][0] >= chega:
                    return novo


def equipes(ps, listas):
    """(topo, equipe, roupa, {grupo: (parte sem ele, parte com ele)}): a escolha de quem entra, com os itens disputados. O grupo e um kit ou uma classe inteira"""
    b = Busca(ps, listas)
    papel = lambda sem=(): b.medir([next(p for p in ps if p.kit == m["kit"]) for m in e.melhor([p.so for p in ps], sem, None)[1]])  # noqa: E731
    papel()
    grupos = {p.kit: {p.kit} for p in ps}
    for c in {p.b["r"]["classe"] for p in ps}:
        grupos["classe " + c] = {p.kit for p in ps if p.b["r"]["classe"] == c}
    while True:
        k = b.procurar(lambda _: True)
        topo, time, usa, _ = b.vistas[k]
        r = {}
        for g, ks in sorted(grupos.items()):
            sem, com = (lambda x, ks=ks: not ks & x), (lambda x, ks=ks: bool(ks & x))  # noqa: E731
            m = b.melhor(sem)
            if m is None or b.vistas[m][0] < CHEGA * topo:  # sem ele: a equipe do topo com os melhores no lugar de quem sai, e a melhor de papel sem o grupo
                novos = [p for p in time if p.kit not in ks]
                por_na_equipe(time, usa)
                ms = [p.medir() for p in novos]
                while len(novos) < len(time):
                    x = max((p for p in ps if p.kit not in ks and p not in novos), key=lambda p: forca([*ms, p.so]))
                    novos.append(x)
                    ms.append(x.so)
                b.medir(novos, usa)
                papel(ks)
                m = b.procurar(sem, CHEGA * topo)
            n = b.melhor(com)
            if n is None or b.vistas[n][0] < FOLGA * topo:  # com ele: no lugar de cada um da equipe do topo
                por_na_equipe(time, usa)
                ms = [p.medir() for p in time]
                _, i, x = max((forca([*ms[:i], x.so, *ms[i + 1:]]), i, n) for n, x in enumerate(ps) if x.kit in ks for i in range(len(time)))
                b.medir([*time[:i], ps[x], *time[i + 1:]], usa)
                n = b.procurar(com, FOLGA * topo)
            r[g] = b.vistas[m][0], b.vistas[n][0]
        if b.topo <= topo * 1.002:
            return topo, time, usa, {g: (min(1, x / topo), min(1, y / topo)) for g, (x, y) in r.items()}
        # tirar alguem achou equipe melhor: ela e que e o topo


def listas_de(p, itens, armas, fora=frozenset()):
    """o que esta pessoa pode usar, em cada lugar, do que mais soma sozinho para o que menos soma"""
    out = {}
    p.mao, p.veste = None, [None] * len(VESTIR)
    for lugar in (*dict.fromkeys(VESTIR), "escudo"):
        s = VESTIR.index(lugar) if lugar in VESTIR else 0  # o escudo se mede no lugar da armadura: e so para por em ordem
        v = []
        for x in itens:
            if x["lugar"] == lugar and p.kit in x["quem"] and not x["grupos"] & fora:
                x = x["por"][p.kit]
                p.veste[s] = x
                v.append((forca([p.medir()]), x["arq"], x))
        p.veste[s] = None
        v.sort(key=lambda t: (-t[0], t[1]))
        nada = forca([p.medir()])
        v = [t for t in v if t[0] > nada * 1.0005]
        # do comum ha quantos se queira: quem vem depois dele nunca e escolhido
        corte = next((i for i, t in enumerate(v) if t[2]["ha"] >= MUITOS), len(v))
        out[lugar if lugar != "escudo" else "escudos"] = [t[2] for t in v[:max(corte + 1, 1)]][:POUCOS] if not fora else [t[2] for t in v[:POUCOS]]
    out["armas"] = [a["por"][p.kit] for a in sorted(armas, key=lambda a: (-a["vale"], a["arq"])) if p.kit in a["quem"]]
    return out


def ataque(l, criaturas):
    """([(TAC0 com a Forca, parte)], parte do que as magias deles fazem que respeita a resistencia) dos inimigos do terco mais forte, com o que levam decorado"""
    sm, v = mc.ler_2da(l.ler("strmod", "2da").decode("latin-1"))[1], []
    for n in sorted(criaturas):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0" and d[0x270] >= 200 and (xp := struct.unpack_from("<I", d, 0x14)[0]):
            o, q = struct.unpack_from("<II", d, 0x2B0)
            v.append((xp, struct.unpack_from("<b", d, 0x52)[0] - int(sm.get(str(d[0x238]), {"TO_HIT": 0})["TO_HIT"]), [res(d[o + 12 * k:o + 12 * k + 8]) for k in range(q)]))
    v.sort(key=lambda t: t[0])
    v = v[len(v) * 2 // 3:]
    vistos = {}

    def respeita(s):
        """parte dos efeitos que o feitico poe no inimigo dele e que a resistencia barra; None = nao e ataque"""
        if s not in vistos:
            d, r = l.ler(s, "spl") or b"", []
            if len(d) >= 0x72 and struct.unpack_from("<I", d, 0x18)[0] & 0x400:  # hostil
                fx, = struct.unpack_from("<I", d, 0x6A)
                r = [d[o + 0xD] & 3 == 1 for o in range(fx, len(d) - 47, 48) if d[o + 2] == 2 and struct.unpack_from("<H", d, o)[0] not in dom.SO_DESENHO]
            vistos[s] = sum(r) / len(r) if r else None
        return vistos[s]

    r = [x for *_, ss in v for s in ss if (x := respeita(s)) is not None]
    return tuple((t, q / len(v)) for t, q in Counter(x[1] for x in v).items()), sum(r) / len(r) if r else 1


def juntar_itens(j, onde, kits, ha):
    """[{lugar, quem, por: {kit: ficha do item para o kit}}] do que se veste; onde = {item: posicao do momento}"""
    l = j.l
    sozinhos = {z.split()[0].lower() for z in l.ler("itemexcl", "2da").decode("latin-1").splitlines()[3:] if z.split()}
    magias, out = set(l.nomes("spl")), []
    nome_da = {"MAGE": "mago", "SORCERER": "mago", "FIGHTER": "guerreiro", "CLERIC": "clerigo", "THIEF": "ladrao", "BARD": "bardo", "PALADIN": "paladino", "DRUID": "druida", "SHAMAN": "druida", "RANGER": "patrulheiro", "MONK": "monge"}
    for n in sorted(onde):
        d = l.ler(n, "itm")
        x = d and dom.ler_item(l, n, d, sozinhos, lambda z: z.lower() in magias)
        if not x or x["maldito"] or x["lugar"] not in (*VESTIR, "escudo") or any(k[0] == 319 and k[2] in (10, 11) for v in x["classes"].values() for k in v["ruim"]):
            continue  # maldito, fora do corpo, ou de uma pessoa so (319 pelo nome: a armadura da Corwin e da Corwin)
        y = {"lugar": x["lugar"], "arq": n, "nome": x["nome"], "quando": onde[n], "nivel": x["nivel"], "cala": {a for op, _, a in {k[:3] for v in x["classes"].values() for k in v["ruim"]} if op == 145}, "por": {}, "grupos": {"item " + x["nome"]}}
        for kit, classe, mascara in kits:
            c = nome_da[classe]
            if CALA.get(classe) in y["cala"]:  # nao deixa conjurar: quem vive disso nao o veste
                continue
            if c in x["classes"] and jc.usavel(d, jc.BIT[classe], mascara):
                num = dict(x["classes"][c]["num"])
                if x["lugar"] == "armadura":  # la a base e o bonus ja vem somados em cada tipo: aqui a base volta a ser base
                    ca = numeros(num)["armadura"]
                    num = {k: v for k, v in num.items() if not str(k).startswith("CA ")} | {"CA de base": ca}
                y["por"][kit] = {"n": numeros(num), "nome": x["nome"], "arq": n, "ha": ha(x["nome"], x["magico"]), "sozinho": n in sozinhos, "grupos": y["grupos"]}
        y["quem"] = set(y["por"])
        if y["quem"]:
            out.append(y)
    return out


def juntar_armas(j, m, kits, ha):
    """as armas de um momento, com quanto valem perto da regua"""
    out, prof = [], {PERICIAS.get(int(r["ID"])): r for r in j.tab("weapprof").values()}
    nada = numeros({})
    for dano, _, nome, n, tipo, _, muni, _ in m["armas"]:
        d = j.l.ler(n, "itm")
        if d[0x31] not in PERICIAS:  # frasco e pedra que qualquer um atira: sem pericia, nao ha tipo a julgar
            continue
        marcas, pericia = struct.unpack_from("<I", d, 0x18)[0], PERICIAS[d[0x31]]
        x = {"arq": n, "nome": nome, "vale": dano / m["regua"], "maos": 0 if muni else 2 if marcas & DUAS_MAOS else 1, "esquerda": not marcas & SEM_ESQUERDA, "um": 0, "n": nada, "sozinho": False,
             "ha": ha(nome, bool(marcas & 0x40)), "grupos": {"item " + nome, "tipo " + pericia}}
        x["um"] = x["vale"]
        x["por"] = {kit: x for kit, classe, mascara in kits if int(prof[pericia].get(kit, prof[pericia].get(classe, 0))) and jc.usavel(d, jc.BIT[classe], mascara)}
        x["quem"] = set(x["por"])
        if x["quem"]:
            out.append(x)
    return out


def contar(l, alcancados, areas):
    """ha(nome, magico) = quantos existem ate este momento: o de nome proprio um; o comum e o generico, o que se conta em bau, criatura e loja"""
    vezes, comuns, nome_de, entram = Counter(), set(), {}, quem_entra(l)

    def nome(n):
        if n not in nome_de:
            d = l.ler(n, "itm") or b""
            a, b = struct.unpack_from("<ii", d, 8) if len(d) >= 0x72 else (-1, -1)
            nome_de[n] = (l.txt(b) or l.txt(a) or n).replace("\n", " ") if d else n
        return nome_de[n]

    for n in alcancados["itm"]:
        d = l.ler(n, "itm") or b""
        if len(d) >= 0x72 and not struct.unpack_from("<I", d, 0x18)[0] & 0x40:
            comuns.add(nome(n))
    for a in areas:
        d = l.ler(a, "are")
        if d[:8] == b"AREAV1.0":
            q, = struct.unpack_from("<H", d, 0x76)
            o, = struct.unpack_from("<I", d, 0x78)
            vezes.update(nome(res(d[o + 20 * k:o + 20 * k + 8])) for k in range(q))
    for c in alcancados["cre"]:
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0":
            vezes.update(nome(i) for i in o_que_larga(d, entram))
    for s in alcancados["sto"]:
        d = l.ler(s, "sto")
        for i, q, inf in ler_sto(d)[2] if d[:8] == b"STORV1.0" else ():
            vezes[nome(i)] += MUITOS if inf else q

    def ha(n, magico):
        n = n.replace("\n", " ")
        m = GENERICO.match(n)
        return max(1, min(vezes[n], MUITOS)) if not magico or m and m[1] in comuns else 1
    return ha


def acumular(alc, ordem):
    """a equipe leva o que achou nos jogos anteriores: soma itens e lojas de tras para a frente; os inimigos continuam os de cada jogo"""
    out, tem = {}, {"itm": set(), "sto": set(), "cre": set()}
    for jogo in ordem:
        tem = {t: tem[t] | alc[jogo][t] for t in tem}
        out[jogo] = {**alc[jogo], "itm": tem["itm"], "sto": tem["sto"], "todas": tem["cre"]}
    return {**alc, **out}


def abrir(pasta, nivel):
    """(jogo, medida das armas neste momento, itens ao alcance, contador), com o que veio dos jogos anteriores"""
    dado = al.carregar(pasta, False)
    l = dado[0]
    if "uvnarm" in set(l.nomes("cre")):
        raise SystemExit("SEM PROVA: esta copia tem o mod do Luth, que mistura as armas dos jogos; meca numa copia sem ele")
    ordem = list(dict.fromkeys(m[0] for m in al.MOMENTOS))
    momento = next(m for m in al.MOMENTOS if m[1] == nivel)
    somado = acumular(dado[1], ordem)
    al.carregar = lambda *_: (l, somado, *dado[2:])
    al.MOMENTOS = [momento]  # so o que se vai julgar: medir os sete em cada processo era metade do tempo
    ate = set(ordem[:ordem.index(momento[0]) + 1])
    aqui = somado[momento[0]]
    ha = contar(l, {**aqui, "cre": aqui["todas"]}, [a for a in l.nomes("are") if jogo_da_area(a) in ate])
    return e.abrir_jogo(pasta), fc.medir(pasta)[0], aqui["itm"], ha, ataque(l, aqui["cre"])


def julgar(time, reserva, listas, de=None, ps=()):
    """(topo, {grupo: parte sem ele, com outra pessoa no lugar de alguem (de ps) se ajudar}, {tipo ou estilo: parte com ele}, {item: (parte que some de quem o usa sozinho, quem)}, o que cada um usa)"""
    guarda = lambda: veste_de(time)  # noqa: E731
    topo, usa = de or vestir_bem(time, listas)
    while True:  # tirar um item e vestir de novo as vezes acha equipe melhor: entao ela e que e o topo
        grupos = {g for p in time for x in (*(usa[p.kit][0]["itens"] if usa[p.kit][0] else ()), *usa[p.kit][1]) if x for g in x["grupos"]} | {m["estilo"] for m, _ in usa.values() if m}
        sem, achou = {}, False
        for g in sorted(grupos):
            f = frozenset((g,))
            sem[g], _ = vestir(time, listas, f, de=usa)
            if sem[g] < CHEGA * topo:
                sem[g], _ = refinar(time, listas, guarda(), sem[g], fora=f, chega=CHEGA * topo)
            if sem[g] > topo * 1.002:
                topo, usa, achou = sem[g], guarda(), True
                break
            if sem[g] < FOLGA * topo and ps:
                b = Busca(ps, listas, f)
                b.vistas[frozenset(p.kit for p in time)] = [sem[g], list(time), guarda(), VOLTAS]
                b.topo = sem[g]
                sem[g] = b.vistas[b.procurar(lambda _: True, FOLGA * topo)][0]
        if not achou:
            break
    sem = {g: min(1, x / topo) for g, x in sem.items()}
    com = {}
    for g in (*ESTILOS, "de longe", *(f"tipo {t}" for t in PERICIAS.values())):
        if g in grupos:
            com[g] = 1
            continue
        com[g], perto = 0, None
        for p in [p for p in time if p.b["r"]["classe"] != "MONK"]:
            if g in ESTILOS or g == "de longe" or any(g in a["grupos"] for a in listas[p.kit]["armas"]):
                f, _ = vestir(time, listas, presa={p.kit: g}, de=usa)
                ficou = p.mao and (p.mao["estilo"] == g or g in p.mao["itens"][0]["grupos"])
                if ficou and f / topo > com[g]:
                    com[g], perto = f / topo, (p.kit, guarda())
                if com[g] >= FOLGA:
                    break
        if perto and com[g] < FOLGA:
            com[g] = refinar(time, listas, perto[1], com[g] * topo, chega=FOLGA * topo, presa={perto[0]: g})[0] / topo
    so = {}
    for p in reserva:
        tudo, _ = vestir([p], listas)
        dele = {p.kit: (p.mao, list(p.veste))}
        for g in {g for x in p.itens() for g in x["grupos"] if g.startswith("item ")}:
            perde = 1 - vestir([p], listas, frozenset((g,)), de=dele)[0] / tudo
            so[g] = max(so.get(g, (0, "")), (perde, p.kit))
    return topo, sem, com, so, usa


def um(x):
    """tudo de um momento, em todos os cenarios"""
    pasta, nivel = x
    e.forca = forca  # a equipe se escolhe com a mesma conta com que se julga
    j, m, onde, ha, inimigo = abrir(pasta, nivel)
    tab = tabelas(j)
    kits = [(q[0], mc.PURAS[q[1]], int(j.kits[q[0]]["UNUSABLE"], 16) if q[0] in j.kits and q[0] != mc.PURAS[q[1]] else 0x4000 if mc.PURAS[q[1]] == "MAGE" else 0) for q in j.classes()]
    itens = [i for i in juntar_itens(j, dict.fromkeys(onde, nivel), kits, ha) if i["nivel"] <= nivel]
    armas = juntar_armas(j, m, kits, ha)
    prof = {int(r["ID"]): r for r in j.tab("weapprof").values()}
    global DADO
    DADO = j, nivel, tab, prof, itens, armas, inimigo, m["jogo"]
    with ProcessPoolExecutor(len(e.CENARIOS), mp_context=FORK) as p:  # fork: o jogo ja aberto vai junto, sem abrir de novo
        return list(p.map(um_cenario, e.CENARIOS))


FORK = multiprocessing.get_context("fork")
MOMENTOS = "7,10,12,16,20,30"
VAGAS = FORK.BoundedSemaphore(int(os.environ.get("EET_VAGAS") or max(2, (os.cpu_count() or 4) // 2)))  # metade da maquina livre: ha montagem e partida ao lado (EET_VAGAS=4 deixa mais)


def um_cenario(cenario):
    with VAGAS:
        j, nivel, tab, prof, itens, armas, inimigo, jogo = DADO
        ps = []
        for q in j.classes():
            b = e.ler(j, q, nivel, cenario)
            b["circulos"] = e.espacos(j, q[0], b["r"]["classe"], nivel)
            pontos = {n: min(2, int(prof[i].get(q[0], prof[i].get(b["r"]["classe"], 0)))) for n, (_, i) in ESTILOS.items()}
            ps.append(Pessoa(b, tab, cenario[0], pontos, inimigo))
        listas = {p.kit: listas_de(p, itens, armas) for p in ps}
        for p in ps:  # quanto vale vestido como quiser, sem disputar: so para por em ordem quem vale a pena tentar
            vestir([p], listas)
            p.so = p.medir()
        topo, time, usa, classes = equipes(ps, listas)
        por_na_equipe(time, usa)
        return cenario, nivel, jogo, [p.kit for p in time], julgar(time, ps if cenario == e.CENARIOS[-1] else [], listas, (topo, usa), ps), classes, inimigo


def dizer(contas):
    """(linhas, quantos reprovam)"""
    l, sem, com, so, vezes = [], {}, {}, {}, {}
    for (juntos, lutas), n, jogo, time, (_, s, c, sozinho, usa), classes, (tac0s, respeita) in contas:
        vezes[n] = vezes.get(n, 0) + 1
        l.append(f"\n## {jogo}, nivel {n}, {juntos} inimigo(s), {lutas} lutas por dia (TAC0 media dos inimigos {sum(t * q for t, q in tac0s):.0f}; a resistencia barra {respeita:.0%} da magia deles)")
        for kit in time:
            mao, veste = usa[kit]
            l.append(f"  {kit}: {mao['estilo'] + ' (' + ', '.join(x['nome'] for x in mao['itens']) + ')' if mao else 'punhos'}; " + ", ".join(x["nome"] for x in veste if x))
        for g, (x, y) in classes.items():
            sem.setdefault(("quem: " + g, n), []).append(x)
            com["quem: " + g] = max(com.get("quem: " + g, 0), y)
        for g, x in s.items():
            sem.setdefault((g, n), []).append(x)
        for g, x in c.items():
            com[g] = max(com.get(g, 0), x)
        for g, (x, k) in sozinho.items():
            so[g] = max(so.get(g, (0, "", 0)), (x, k, n))
    ob = {k: v for k, v in sem.items() if len(v) == vezes[k[1]] and max(v) < FOLGA}
    mortos = {g: x for g, x in com.items() if x < FOLGA}
    l += ["", *(f"OBRIGATORIO {g} (nivel {n}): sem ele a equipe fica em {min(v):.0%} a {max(v):.0%}" for (g, n), v in sorted(ob.items(), key=lambda z: max(z[1])))]
    l += [f"MORTO {g}: com ele a equipe nunca passa de {x:.0%}" for g, x in sorted(mortos.items(), key=lambda z: z[1])]
    l += ["", "Os que mais pesam na equipe (parte que sobra sem ele, no pior cenario):", *(f"  {min(v):.1%} {g} (nivel {n})" for (g, n), v in sorted(sem.items(), key=lambda z: min(z[1]))[:25])]
    l += ["", "Os que mais pesam jogando com um so (parte da forca que some sem ele):", *(f"  {x:.1%} {g[5:]} ({k}, nivel {n})" for g, (x, k, n) in sorted(so.items(), key=lambda z: -z[1][0])[:25])]
    l.append(f"\n{len(ob)} obrigatorio(s), {len(mortos)} tipo(s) ou estilo(s) morto(s)")
    return l, len(ob) + len(mortos)


def juntar(arqs, quais):
    """(contas na ordem dos momentos, o que falta ou '')"""
    jogos, tem = set(), {}
    for p in arqs:
        if p.exists():
            jogo, d = pickle.loads(p.read_bytes())  # so as contas que o --guardar escreveu aqui
            jogos.add(jogo)
            tem |= d
    falta = [n for n in quais if n not in tem]
    if falta:
        return [], "falta o momento " + ", ".join(map(str, falta))
    return [c for n in quais for c in tem[n]], "" if len(jogos) == 1 else "contas de jogos diferentes: " + ", ".join(sorted(jogos))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", nargs="?")
    ap.add_argument("--momentos", default=MOMENTOS)
    ap.add_argument("--guardar", type=Path, help="so calcula e guarda a conta crua destes momentos; quem julga e o --juntar (morto so se sabe com todos)")
    ap.add_argument("--juntar", type=Path, nargs="+", help="julga as contas guardadas; saida 2 se falta algum dos --momentos ou se sao de jogos diferentes")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    quais, t0 = [int(n) for n in a.momentos.split(",")], time.monotonic()
    if a.juntar:
        contas, falta = juntar(a.juntar, quais)
        if falta:
            print("SEM RESULTADO: " + falta)
            return 2
    else:
        if not a.jogo:
            ap.error("falta o JOGO")
        with ProcessPoolExecutor(6, mp_context=FORK) as p:
            partes = list(p.map(um, [(a.jogo, n) for n in quais]))
        contas = [c for cs in partes for c in cs]
        if a.guardar:
            novo = a.guardar.with_suffix(".parte")  # troca de nome no fim: conta cortada no meio nunca parece inteira
            novo.write_bytes(pickle.dumps((str(Path(a.jogo).resolve()), dict(zip(quais, partes)))))
            novo.rename(a.guardar)
            print(f"guardados os momentos {a.momentos}: {len(contas)} contas em {time.monotonic() - t0:.0f} s; quem julga e o --juntar")
            return 0
    l, ruins = dizer(contas)
    print("\n".join(l))
    if a.md:
        a.md.write_text("# As armas e os itens na equipe de seis (P341)\n\nGerado por `ferramentas/equipe_de_itens.py JOGO --md`. Conta de papel, sem partida; as regras e os limites estão no cabeçalho do programa.\n\n```\n" + "\n".join(l) + "\n```\n", encoding="utf-8")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())

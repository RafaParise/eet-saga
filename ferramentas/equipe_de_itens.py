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
a classe e julgada com cada um vestido como quiser, sem disputar item. E conta de papel: escolhe o que ver em partida.
Uso: python3 ferramentas/equipe_de_itens.py JOGO [--momentos 7,10,12,16,20,30] [--md ARQ]      so em copia sem o Luth; saida 0 = nada obrigatorio nem morto
"""
import argparse
import re
import struct
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import itens_dominados as dom  # noqa: E402

sys.modules.pop("armas_de_longe", None)  # o univo-core tem outro programa com este nome: o dom ja ficou com o dele, daqui em diante vale o nosso
sys.path.insert(0, str(AQUI))
import armas_de_longe as al  # noqa: E402
import armas_fora_da_curva as fc  # noqa: E402
import equipe_de_seis as e  # noqa: E402
import juiz_classes as jc  # noqa: E402
import medir_classes as mc  # noqa: E402
from arremesso_variantes import jogo_da_area  # noqa: E402
from balanco_armas import PERICIAS  # noqa: E402
from estilos_do_livro import CERTO  # noqa: E402
from lojas_itens import ler_sto, res  # noqa: E402

FOLGA = e.FOLGA
VESTIR = ("armadura", "elmo", "amuleto", "cinto", "bota", "luva", "anel", "anel", "manto")
ESTILOS = {"duas maos": ("TWOHANDED", 111), "escudo": ("SWORDANDSHIELD", 112), "arma unica": ("SINGLEWEAPON", 113), "duas armas": ("TWOWEAPON", 114)}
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


def dura(ms, armadura=0):
    """quanto dano (em pontos antes da defesa) a equipe aguenta: T tal que o que resta de cada um, depois da sua parte da magia, segura os golpes: soma de F(1 - T/4/n/M) = 3T/4"""
    v = sorted(((x["pv"] / max(x["leva_m"], 1e-6) * 4 * len(ms), x["pv"] / x["leva_g"] * (acertam(x["tac0s"], x["ca"]) / acertam(x["tac0s"], x["ca"] - armadura) if armadura else 1)) for x in ms), reverse=True)
    # quem cai primeiro na magia para de segurar: tira um a um ate a conta fechar com todos de pe
    f, fm = sum(b for _, b in v), sum(b / a for a, b in v)
    while True:
        t = f / (.75 + fm)
        if t <= v[-1][0] or len(v) == 1:
            return min(t, v[-1][0])
        a, b = v.pop()
        f, fm = f - b, fm - b / a


def forca(ms):
    """raiz(dano x quanto dura), com o melhor cantor cantando se render mais"""
    topo = sum(m["dano"] for m in ms) * dura(ms)
    for m in ms if len(ms) > 1 else ():
        for c in {tuple(c[k] for k in e.CANCAO) for c in m["cancoes"].values()}:
            topo = max(topo, sum(e.com_cancao(x, c)[0] for x in ms if x is not m) * dura(ms, c[2]))
    return topo ** .5


def pode(x, p, lugar, usados, fora):
    if x is None:
        return True
    if x["grupos"] & fora or usados.get(x["nome"], 0) >= x["ha"]:
        return False
    return not x["sozinho"] or not any(y and y["sozinho"] for i, y in enumerate(p.veste) if i != lugar)


def maos_de(p, armas, escudos, usados, fora, tipo=None):
    """as melhores escolhas para as maos: cada estilo com a melhor arma livre, e cada uma das melhores armas"""
    livre = [a for a in armas if pode(a, p, None, usados, fora) and (tipo is None or tipo in a["grupos"])]
    esc = [x for x in escudos if pode(x, p, None, usados, fora)][:4]
    out, uma = [], [a for a in livre if a["maos"] == 1][:4]
    so = lambda a, est, itens=(), outra=0: out.append({"estilo": est, "vale": a["vale"], "outra": outra, "itens": [a, *itens]})  # noqa: E731
    for a in uma:
        so(a, "arma unica")
        for x in esc:
            so(a, "escudo", [x])
        for y in [y for y in livre if y["maos"] == 1 and y["esquerda"] and (y["nome"] != a["nome"] or usados.get(y["nome"], 0) + 2 <= y["ha"])][:2]:
            so(a, "duas armas", [y], y["um"])
    for a in [a for a in livre if a["maos"] == 2][:4]:
        so(a, "duas maos")
    for a in [a for a in livre if a["maos"] == 0][:4]:
        so(a, "de longe")
    return [m for m in out if m["estilo"] not in fora]


def vestir(time, listas, fora=frozenset(), presa=None, de=None):
    """veste a equipe, do nada ou a partir de `de` = {kit: (mao, vestidos)}, sem o que esta em `fora`: cada um troca uma peca por vez enquanto a forca de todos crescer. presa = {kit: grupo que tem de ficar nas maos}. Devolve (forca, equipe medida)"""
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
        for o in opcoes:
            por(o)
            m = p.medir()
            f = forca([*ms[:i], m, *ms[i + 1:]])
            if f > topo * 1.0005:
                topo, melhor, ms[i] = f, o, m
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
    return forca(ms), ms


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
    vezes, comuns, nome_de = Counter(), set(), {}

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
            o, q = struct.unpack_from("<II", d, 0x2BC)
            vezes.update(nome(res(d[o + 20 * k:o + 20 * k + 8])) for k in range(q))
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


def julgar(time, reserva, listas):
    """(topo, {grupo: parte sem ele}, {tipo ou estilo: parte com ele}, {item: (parte que some de quem o usa sozinho, quem)}, o que cada um usa)"""
    guarda = lambda: {p.kit: (p.mao, list(p.veste)) for p in time}  # noqa: E731
    topo, _ = vestir(time, listas)
    usa = guarda()
    while True:  # tirar um item e vestir de novo as vezes acha equipe melhor: entao ela e que e o topo
        grupos = {g for p in time for x in (*(usa[p.kit][0]["itens"] if usa[p.kit][0] else ()), *usa[p.kit][1]) if x for g in x["grupos"]} | {m["estilo"] for m, _ in usa.values() if m}
        sem, achou = {}, False
        for g in sorted(grupos):
            sem[g], _ = vestir(time, listas, frozenset((g,)), de=usa)
            if sem[g] > topo * 1.002:
                topo, usa, achou = sem[g], guarda(), True
                break
        if not achou:
            break
    sem = {g: min(1, x / topo) for g, x in sem.items()}
    com = {}
    for g in (*ESTILOS, "de longe", *(f"tipo {t}" for t in PERICIAS.values())):
        if g in grupos:
            com[g] = 1
            continue
        com[g] = 0
        for p in [p for p in time if p.b["r"]["classe"] != "MONK"]:
            if g in ESTILOS or g == "de longe" or any(g in a["grupos"] for a in listas[p.kit]["armas"]):
                f, _ = vestir(time, listas, presa={p.kit: g}, de=usa)
                ficou = p.mao and (p.mao["estilo"] == g or g in p.mao["itens"][0]["grupos"])
                com[g] = max(com[g], f / topo if ficou else 0)
                if com[g] >= FOLGA:
                    break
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
    saida = []
    for cenario in e.CENARIOS:
        ps = []
        for q in j.classes():
            b = e.ler(j, q, nivel, cenario)
            b["circulos"] = e.espacos(j, q[0], b["r"]["classe"], nivel)
            pontos = {n: min(2, int(prof[i].get(q[0], prof[i].get(b["r"]["classe"], 0)))) for n, (_, i) in ESTILOS.items()}
            ps.append(Pessoa(b, tab, cenario[0], pontos, inimigo))
        listas = {p.kit: listas_de(p, itens, armas) for p in ps}
        for p in ps:  # quem entra na equipe se escolhe ja vestido, cada um com o que quiser
            vestir([p], listas)
            p.so = p.medir()
        time = [next(p for p in ps if p.kit == m2["kit"]) for m2 in e.melhor([p.so for p in ps])[1]]
        classes = {g: x for g, x in e.julgar([p.so for p in ps])[2].items() if not g.startswith("familia ")}
        saida.append((cenario, nivel, m["jogo"], [p.kit for p in time], julgar(time, ps if cenario == e.CENARIOS[-1] else [], listas), classes, inimigo))
    return saida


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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--momentos", default="7,10,12,16,20,30")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    with ProcessPoolExecutor(6) as p:
        contas = [c for cs in p.map(um, [(a.jogo, int(n)) for n in a.momentos.split(",")]) for c in cs]
    l, ruins = dizer(contas)
    print("\n".join(l))
    if a.md:
        a.md.write_text("# As armas e os itens na equipe de seis (P341)\n\nGerado por `ferramentas/equipe_de_itens.py JOGO --md`. Conta de papel, sem partida; as regras e os limites estão no cabeçalho do programa.\n\n```\n" + "\n".join(l) + "\n```\n", encoding="utf-8")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""equipe_de_magias.py - P341: alguma magia e obrigatoria na equipe de 6 mais forte? (so le)

A forca e a do equipe_de_seis.py (raiz de dano x vida, os mesmos cenarios), mas quem conjura usa as magias DO JOGO, e nao o numero padrao da 5a edicao por circulo.
Equipe: os dois melhores guerreiros, o melhor ladrao, um clerigo, um druida e um mago: assim toda lista de magias esta presente. Cada um gasta a rodada na magia que mais soma a forca da equipe
naquela hora (a que rende mais por rodada, uma a uma), ate acabar o dia; reforco que dura mais que ENTRE_LUTAS e lancado antes e nao gasta rodada.
O que a magia faz, lido do .spl:
  dano       por alvo, ja com a jogada de protecao, a resistencia ao tipo e a resistencia a magia dos inimigos daquela altura (fichas do jogo), nunca mais que a vida deles; em area, em cada um dos juntos
  quem apanha: ninguem segura mais que um terco dos golpes, entao tornar um so invulneravel rende pouco
  controle   a parte das acoes do inimigo que some (imobiliza, dorme, atordoa, medo 100%; confusao 70%: a tabela do livro da 60% parado ou andando a toa e 20% em quem esta perto; lentidao 50%)
  isolar     Labirinto, Casco de Tartaruga: o inimigo sai da luta mas ninguem o fere, entao so conta quando ha outro para bater
  morte      vale a vida que o inimigo tinha
  reforco    acerto, dano, armadura, ataques, protecoes, resistencias, Forca, vida, imagens e peles (cada uma e um golpe que nao entra)
  chamado    o golpe e a vida de quem vem, no maximo 5 de cada vez (limite do motor)
  enfraquece o que baixa armadura, acerto, protecao ou resistencia do inimigo ajuda a equipe toda, inclusive a magia seguinte
Obrigatoria: sem ela, replanejando tudo, a forca fica abaixo de 95% em TODOS os cenarios de um nivel.
LIMITES: contingencia, desejo, dissipar, cura de estado, imunidade, protecao de elemento e contramagia NAO entram (saem na lista "sem conta"); a area que tambem pega aliado nao e descontada; efeito so contra um tipo
de criatura nao conta; a equipe e fixa, entao a conta acusa de mais, nunca de menos: quem reprovar se olha de perto. Conta de papel, nao partida.
Uso: python3 ferramentas/equipe_de_magias.py JOGO [--niveis 1,5,10,20,30] [--ver] [--md ARQ]      saida 0 = nenhuma obrigatoria
"""
import argparse
import heapq
import struct
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_de_seis as e6  # noqa: E402
import feiticos_iguais as f  # noqa: E402
import magias_iguais as g  # noqa: E402
import magias_que_valem as mv  # noqa: E402
import medir_classes as mc  # noqa: E402
import splprot  # noqa: E402

FOLGA, RODADAS, ENTRE_LUTAS = e6.FOLGA, e6.RODADAS, e6.ENTRE_LUTAS
LUTA = 6 * RODADAS
PRIMEIRA = .9  # o que se lanca com a luta andando perde meia rodada das cinco
AFASTA = {175: 1, 185: 1, 109: 1, 39: 1, 45: 1, 24: 1, 5: 1, 213: 1, 76: 1, 157: 1, 128: .7, 40: .5}
MATA = {13, 134, 211, 238}
ATE_VIDA = {209: 60, 210: 90, 217: 20}  # Palavras de Poder: so pegam quem tem ate esta vida
SALVA = {1: 4, 2: 3, 4: 0, 8: 1, 16: 2}  # bit do teste -> posicao na ficha (morte, varinha, petrificacao, sopro, magia)
RESISTE = {0: 8, 1: 3, 2: 1, 4: 2, 8: 0, 0x10: 9, 0x80: 10, 0x100: 7}  # tipo do dano -> posicao na ficha
SOMA = "acerto", "dano", "armadura", "ataque", "pressa", "dobro", "base", "prot", "rm", "fis", "vida", "golpes_fora"
CHAMADOS = 5
SEGURA = 3  # ninguem segura sozinho mais que um terco dos golpes: deixar um invulneravel nao salva os outros cinco
MAIS_DIFICIL, FACIL = 225, 226  # SPLPROT nosso: o ramo que vale, e o que nao vale, na dificuldade em que ele joga. O numero muda a cada montagem: o desta copia vem do filtros(), pelo nome
FICHA = {0: "vida", 0x10A: "ea", 0x10B: "geral", 0x10C: "raca", 0x10D: "classe"}  # o que o SPLPROT pergunta e a ficha responde
IDS = {2: "ea", 3: "geral", 4: "raca", 5: "classe"}  # o arquivo que o efeito 177 e o 283 consultam
RELACAO = {0: lambda a, b: a <= b, 1: lambda a, b: a == b, 2: lambda a, b: a < b, 3: lambda a, b: a > b, 4: lambda a, b: a >= b, 5: lambda a, b: a != b}
POR_TIPO = "monsum01", "monsum02", "monsum03", "anisum01", "anisum02"  # efeito 127 sem tabela com nome


def filtros(l):
    """{linha do SPLPROT: (pergunta, valor, relacao)}, mais "duro" e "facil", o numero das duas linhas da dificuldade nesta copia (225 e 226 na leva 21, 224 e 225 na montagem do zero). Vai na tabela, e nao em global, por causa dos outros processos"""
    nomes = splprot.linhas(l)
    n = lambda x: int(x, 0) if x not in ("*", "") else -1  # noqa: E731
    return {"duro": nomes.get("UV_INCHADA", MAIS_DIFICIL), "facil": nomes.get("UV_NAO_INCHADA", FACIL)} | {i: tuple(n(x) for x in c[1:4]) for i, s in enumerate(l.ler("splprot", "2da").decode("latin-1").splitlines()[3:]) if len(c := s.split()) > 3}


def vale(c, x, fs, fundo=0):
    """o filtro (326, 177 ou 283) deixa passar este inimigo? o que a ficha nao responde = nao"""
    op, p1, p2 = c
    if op != 326:
        return p1 == 0 or p2 in IDS and x[IDS[p2]] == p1
    if p2 in (0, fs.get("duro", MAIS_DIFICIL)):
        return True  # qualquer um; na dificuldade dele
    if p2 == 102:
        return p1 >= 200  # "o alvo e inimigo": as fichas medidas sao todas de inimigo
    pergunta, valor, relacao = fs.get(p2, (None, 0, 0))
    if p2 == fs.get("facil", FACIL) or fundo > 4 or pergunta is None:
        return False
    if pergunta in (0x103, 0x104):
        um_ou_outro = any(vale((326, p1, y), x, fs, fundo + 1) for y in (valor, relacao))
        return um_ou_outro == (pergunta == 0x103)
    return pergunta in FICHA and relacao in RELACAO and RELACAO[relacao](x[FICHA[pergunta]], p1 if valor == -1 else valor)


def inimigos(l, nivel, quantos=80):
    """fichas dos inimigos desta altura (a metade que da mais experiencia): nivel, protecoes, resistencias, resistencia a magia, vida, acerto e golpe"""
    v = []
    for n in sorted(l.nomes("cre")):
        d = l.ler(n, "cre")
        if d[:8] != b"CRE V1.0" or d[0x270] < 200 or not (xp := struct.unpack_from("<I", d, 0x14)[0]):
            continue
        nv = max(d[0x234:0x237])
        if abs(nv - nivel) <= 2 or nivel > 20 and nv >= 20:
            v.append((xp, n, d))
    v.sort(key=lambda t: t[:2])
    v = v[len(v) // 2:]
    v = v[::max(1, len(v) // quantos)]
    return [{"nivel": max(d[0x234:0x237]), "salva": tuple(d[0x54:0x59]), "res": struct.unpack_from("<11b", d, 0x59), "rm": d[0x5D], "vida": max(1, struct.unpack_from("<H", d, 0x26)[0]),
             "thac0": struct.unpack_from("<b", d, 0x52)[0], "golpe": mv.golpe(l, d), "ea": d[0x270], "geral": d[0x271], "raca": d[0x272], "classe": d[0x273]} for _, _, d in v]


def entra(e, x, pior=0, menos_rm=0):
    """(chance de o efeito pegar neste inimigo, chance de a protecao dele segurar)"""
    if e["op"] not in (12, 17) and (e["dados"] and x["nivel"] > e["dados"] or x["nivel"] < e["lados"]):
        return 0, 0
    passa = 1 - max(0, min(x["rm"], 100) - menos_rm) / 100 if e.get("rm", 1) & 3 == 1 else 1  # so a marca 1 respeita a resistencia a magia
    bits = [p for b, p in SALVA.items() if e["sv"] & b]
    if not bits:
        return passa * e.get("pct", 1), 0
    melhor = min(x["salva"][p] for p in bits)  # varios testes marcados: o motor usa o melhor para o alvo
    segura = min(max((21 - melhor + e["sb"] - pior) / 20, 0), .95)
    return passa * e.get("pct", 1), segura


def quando(e):
    """[segundos da luta em que o efeito bate]"""
    t0 = e.get("atraso", 0) + (e["dur"] if e["quando"] in (3, 4, 5) else 0)
    return [t0 + t for t in e.get("tempos", (0,)) if t0 + t < LUTA]


def parte(e):
    """a parte da luta em que o efeito esta de pe"""
    ts = quando(e)
    return min(LUTA - ts[0], LUTA if e["quando"] in (1, 9) else e["dur"]) / LUTA if ts else 0


def do_jogo(efs, linha=MAIS_DIFICIL):
    """sai o ramo facil quando ha o dificil"""
    duro = lambda e: any(c[0] == 326 and c[2] == linha for c in e.get("cond", ()))  # noqa: E731
    duros = {e["op"] for e in efs if duro(e)}
    return [e for e in efs if duro(e) or e["op"] not in duros]


def poupados(efs, nome):
    """para cada efeito, [(filtro, chance)] que protege o alvo do feitico de onde ele veio (324 e 318 lidos antes dele)"""
    origem, guarda, out = {0: nome}, [], []
    for e in efs:
        k = e.get("fundo", 0)
        origem = {f: n for f, n in origem.items() if f <= k}
        out.append([(c, p) for r, c, p in guarda if r in origem.values()])
        if e["op"] in (318, 324) and e["alvo"] == 2 and e["res"]:
            guarda.append((e["res"], (326, e["p1"], e["p2"]), e.get("pct", 1)))
        elif e["res"]:
            origem[k + 1] = e["res"]
    return out


class Obra:
    """uma magia em numeros. fere: dano por alvo; tira: parte das acoes de um alvo; reforco: {medida: valor} em quem recebe; todos: a equipe inteira recebe; juntos: pega cada inimigo da area"""

    def __init__(self, efs, u, misseis=1, chama=lambda e: None, fs=None, nome=""):
        efs = [{"alvo": 2, **e} for e in efs]  # o golpe da arma criada vem sem alvo
        efs = [{**e, "poupa": g_} for e, g_ in zip(efs, poupados(efs, nome))]
        self.efs = [e for e in do_jogo(efs, (fs or {}).get("duro", MAIS_DIFICIL)) if e["op"] not in f.ENFEITE or e["op"] in AFASTA]
        self.u, self.misseis, self.fs = u, misseis, fs or {}
        na_mao = [e for e in self.efs if e["op"] == 111]
        amigo = u["alvo"] in (5, 7) or u["poupa"] == "só aliados"
        self.todos = u["área"] > 0 and u["poupa"] == "só aliados" or u["alvo"] in (5, 7) and any(e["op"] == 131 for e in efs)
        self.si = u["alvo"] in (5, 7) and not self.todos
        self.area = u["área"] > 0 and u["poupa"] != "só aliados"
        self.guardado, soma = {}, {}
        ops = {e["op"] for e in self.efs if e["alvo"] == 2 and not e["sv"]}
        self.isola = 213 in ops or 120 in ops and bool(ops & {185, 175, 109})  # tira o inimigo da luta, mas ninguem o fere: contra um so, a luta apenas espera
        self.tempo = 3 if any(e["op"] == 231 for e in efs) else 0  # Parar o Tempo: tres rodadas de quem lanca (o texto, e os 18 s do efeito 144 no arquivo); os amigos param tambem
        self.mudo = any(e["op"] == 145 and e["alvo"] == 1 for e in efs)  # quem lanca fica sem lancar outra
        sem_pressa = any(e["op"] == 101 and e["p2"] == 16 for e in efs)
        self.reforco, self.dura, self.bicho = Counter(), 0, None
        # a arma ou o toque so bate se quem lancou gastar as rodadas batendo; o de um golpe so gasta mais uma
        self.custo = RODADAS if self.mudo else 1 if not na_mao else RODADAS if any(len(quando(e)) > 1 for e in self.efs if e.get("fundo")) else 2
        for e in self.efs:
            if e["op"] in (67, 127, 331) and (c := chama(e)):
                self.bicho = (c, parte(e)) if not self.bicho else self.bicho
                self.dura = max(self.dura, mv.dura(e))
            elif e["op"] != "arma" and not e.get("cond"):
                self._reforca(e, amigo, soma, sem_pressa)
        for (k, *_), v in soma.items():
            self.reforco[k] += v

        if any(e["op"] in AFASTA and e["alvo"] == 2 and not e["sv"] for e in self.efs) and not amigo:
            self.reforco = Counter()  # quem fica dentro da esfera nao apanha, mas tambem nao luta

    def _reforca(self, e, amigo, soma, sem_pressa):
        op, v, t2 = e["op"], mv.media(e) if e["op"] in (17, 18) else e["p1"], e["p2"]
        em_mim = e["alvo"] == 1 or amigo and e["alvo"] in (2, 3, 6)
        s = {}
        if op in (130, 131):
            s = {"acerto": v, "dano": v}
        elif op == 132:
            s = {"acerto": v / 2, "dano": v, "vida": v}
        elif op in (54, 278) and t2 == 0 and v > 0:
            s = {"acerto": v}
        elif op in (73, 285) and t2 == 0 and v > 0:
            s = {"dano": v}
        elif op == 0 and v > 0 and t2 in (0, 16):
            s = {"armadura": v} if t2 == 0 else {"base": max(0, 7 - v) / 2}  # base que vira N: so ajuda quem esta sem armadura
        elif op == 1 and t2 == 0 and mc.ATAQUES.get(v, 0) > 0:
            s = {"pressa" if sem_pressa else "ataque": mc.ATAQUES[v]}
        elif op == 16 and t2 in (0, 1):
            s = {"pressa": 1} if t2 == 0 else {"dobro": 1}
        elif op == 65:
            s = {"armadura": 3, "prot": 1}
        elif op == 20 and t2 == 1:
            s = {"armadura": 4}
        elif op == 325 and v > 0:
            s = {"prot": v}
        elif op in g_salvas and t2 == 0 and v > 0:
            s = {"prot": v / 5}
        elif op == 166 and v > 0:
            s = {"rm": v}
        elif op in (86, 87, 88, 89) and v > 0:
            s = {"fis": v / 4}
        elif op == 120 and (t2 == 1 or t2 == 0 and v >= 2):  # so contra arma comum nao conta
            s = {"fis": 100}
        elif op in (119, 218) and mv.media(e) > 0:
            s = {"golpes_fora": mv.media(e)}
        elif op in (17, 18) and t2 in (0, 2, 3) and v > 0:
            s = {"vida": v}
        if not s or not (em_mim or not self.si and u_amigo(op)):
            return
        p = 1 if op == 17 else parte(e)
        for k, x in s.items():
            q = k, op, t2  # o mesmo efeito duas vezes na mesma magia sao dois ramos (mesmo alinhamento ou nao): vale o maior, nao a soma
            soma[q] = max(soma.get(q, 0), x * p * e.get("pct", 1))
        self.dura = max(self.dura, 0 if op == 17 else mv.dura(e))

    def contra(self, xs, pior=0, menos_rm=0):
        """(dano por alvo, parte das acoes que some, {armadura, acerto, protecao e resistencia que o inimigo perde}) na media dos inimigos"""
        dono, r = self.guardado.get((pior, menos_rm), (None, None))
        if dono is xs:  # a mesma lista, e nao outra que nasceu no mesmo endereco
            return r
        fere = tira = 0
        perde = Counter()
        for x in xs:
            d, livre, tirou = 0, 1, Counter()
            for e in self.efs:
                op = e["op"]
                if not all(vale(c, x, self.fs) for c in e.get("cond", ())):
                    continue
                if op == "arma":
                    d += mv.media(e) * len(quando(e)) * .7
                    continue
                if e["alvo"] == 1 or self.u["poupa"] == "só aliados" or self.si and not e.get("fundo") and not self.area:
                    continue
                pega, segura = entra(e, x, pior, menos_rm)
                for c, chance in e["poupa"]:
                    pega *= 1 - chance * vale(c, x, self.fs)
                if op == 12 and (e["p2"] & 0xFFFF) == 0:
                    v = mv.media(e) * len(quando(e)) * self.misseis * self.u["vezes"]
                    r = RESISTE.get(e["p2"] >> 16)
                    d += v * pega * (1 - segura * (.5 if e["esp"] & 0x100 else 1)) * (1 - min(x["res"][r], 100) / 100 if r is not None else 1)
                    continue
                c = pega * (1 - segura)
                if op == 12:  # 1 = a vida vira N; 2 e 3 = parte da vida
                    d += (max(0, x["vida"] - mv.media(e)) if e["p2"] & 0xFFFF == 1 else x["vida"] * min(mv.media(e), 100) / 100) * c
                    continue
                if op == 25 and e["p2"] in (0, 2, 3):
                    d += (e["p1"] if e["p2"] == 2 else 1 / max(1, e["p1"]) if e["p2"] == 3 else 1) * min(e["dur"], LUTA) * c
                elif op in MATA or op == 209 and x["vida"] <= ATE_VIDA[209]:
                    d += x["vida"] * c
                elif op in (210, 217):
                    livre = min(livre, 1 - c * (x["vida"] <= ATE_VIDA[op]))
                elif op in AFASTA:
                    livre = min(livre, 1 - c * AFASTA[op] * parte(e))
                elif op == 74:
                    tirou["acerto"] = max(tirou["acerto"], 4 * c * parte(e))
                elif op in (0, 54, 278, 325, 166, 73, *g_salvas) and e["p2"] == 0 and e["p1"] < 0 or op == 137:
                    k = {0: "armadura", 54: "acerto", 278: "acerto", 137: "acerto", 166: "rm", 73: "dano"}.get(op, "salva")
                    tirou[k] += abs(e["p1"]) * c * parte(e) / (5 if op in g_salvas else 1)
            fere += min(d, x["vida"])
            tira += 1 - livre
            perde.update(tirou)
        n = max(1, len(xs))
        r = fere / n, tira / n, {k: v / n for k, v in perde.items()}
        self.guardado[pior, menos_rm] = xs, r
        return r

    def antes(self, xs):
        """da para lancar antes da luta: dura, e nao precisa do inimigo ali"""
        return self.dura >= ENTRE_LUTAS and not self.mudo and bool(self.reforco or self.bicho) and not any(map(bool, self.contra(xs)))

    def faz_algo(self, xs):
        d, t, p = self.contra(xs)
        return bool(self.reforco or self.bicho or self.tempo or d or t or p)


g_salvas = (33, 34, 35, 36, 37)


def u_amigo(op):
    """reforco com valor positivo numa magia que se aponta: vai num companheiro"""
    return op not in AFASTA


def bicho(c, xs, ca_alvo):
    """(dano por rodada, vida que aguenta) dos chamados, ate CHAMADOS deles"""
    n = min(c["quantos"], CHAMADOS)
    leva = sum(mc.acerto(x["thac0"], -c["armadura"]) for x in xs) / len(xs)
    return n * c["golpe"] * c["ataques"] * mc.acerto(20 - c["acerto"], ca_alvo), c["vida"] * n / c["quantos"] / (.75 * leva + .25 * .7)


def aguenta(vs):
    """a vida que a equipe poe na frente do inimigo, com cada um segurando no maximo 1/SEGURA dela"""
    vs, n = sorted(vs, reverse=True), min(SEGURA, max(1, len(vs) // 2))
    for k in range(n):
        resto = sum(vs[k:]) / (n - k)
        if vs[k] <= resto:
            return n * resto
    return n * vs[n - 1]


class Luta:
    """a equipe no meio do planejamento: o que ja foi lancado e a forca que da"""

    def __init__(self, time, xs, juntos, ca_alvo):
        self.time, self.xs, self.juntos, self.ca_alvo = time, xs, juntos, ca_alvo
        self.golpe = sum(x["golpe"] for x in xs) / len(xs)
        self.bate = [RODADAS] * len(time)  # rodadas que cada um tem para bater
        self.mais = [Counter() for _ in time]
        self.livre = 1.
        self.fere, self.perde, self.chamado = 0., Counter(), (0., 0.)
        self.feitas = Counter()  # quanto de cada magia ja esta no ar (as que nao somam consigo)

    def copia(self):
        o = object.__new__(Luta)
        o.__dict__.update(self.__dict__)
        o.bate, o.mais, o.perde, o.feitas = self.bate[:], [Counter(c) for c in self.mais], Counter(self.perde), Counter(self.feitas)
        return o

    def forca(self):
        dano, vidas = 0, []
        for i, m in enumerate(self.time):
            s = self.mais[i]
            chance = min(max(m["acerto"] + (s["acerto"] + self.perde["armadura"]) / 20, .05), .95)
            dobro = min(s["dobro"], 1)
            n = min((m["golpes"] + s["ataque"]) * (1 + dobro) + min(s["pressa"], 1) * (1 - dobro), 10)  # uma pressa nao soma com a outra
            dano += max(n * (m["por_golpe"] + s["dano"]) * chance, m["dano"]) * self.bate[i] / RODADAS
            leva_g = mc.acerto(m["inimigo"], m["ca"] - s["armadura"] - s["base"] - self.perde["acerto"]) / mc.acerto(m["inimigo"], m["ca"]) * m["leva_g"] * (1 - min(s["fis"], 90) / 100)
            leva_m = m["leva_m"] * (1 - min(s["prot"], 10) / 40) * (1 - min(s["rm"], 90) / 100)
            vidas.append((m["pv"] + s["vida"] + s["golpes_fora"] * self.golpe) / (.75 * leva_g + .25 * leva_m))
        vida = aguenta(vidas)
        return ((dano + self.fere / RODADAS + self.chamado[0]) * (vida + self.chamado[1]) / max(self.livre, .1)) ** .5

    def lancar(self, i, nome, o, w, antes):
        """a equipe depois que o membro i lanca esta magia (w = que parte dela cabe na media das lutas); None = nao cabe mais"""
        n = self.copia()
        k = 1 if antes else PRIMEIRA
        cabe = min(w, 1 - n.feitas[nome])
        dano, tira, perde = o.contra(n.xs, round(n.perde["salva"]), round(n.perde["rm"]))
        alvos = n.juntos if o.area else 1
        if o.isola and n.juntos == alvos:
            tira = 0
        n.fere += dano * alvos * w
        n.bate[i] -= 0 if antes else (o.custo - o.tempo) * w
        if tira:
            n.livre *= 1 - tira * k * w * alvos / n.juntos
        if cabe > 0:
            for q, v in perde.items():
                n.perde[q] += v * k * cabe * alvos / n.juntos
            if o.bicho:
                (c, p), (d, v) = o.bicho, bicho(o.bicho[0], n.xs, n.ca_alvo)
                novo = d * p * k * cabe, v * p * k * cabe
                if novo[0] * novo[1] > n.chamado[0] * n.chamado[1]:
                    n.chamado = novo
        if o.reforco:
            em = range(len(n.time)) if o.todos else [i] if o.si else [None]
            if em == [None]:
                em = [max(range(len(n.time)), key=lambda j: n.com(j, o.reforco, k * w).forca())]
            chave = [(nome, j) for j in em]
            for j, c in zip(em, chave):
                q = min(w, 1 - n.feitas[c]) if o.dura else w  # cura soma; reforco igual nao soma no mesmo
                if q > 0:
                    n._somar(j, o.reforco, k * q)
                    n.feitas[c] += q
        n.feitas[nome] += w
        return n

    def _somar(self, j, s, k):
        for q, v in s.items():
            self.mais[j][q] = max(self.mais[j][q], v * k) if q == "base" else self.mais[j][q] + v * k

    def com(self, j, s, k):
        n = self.copia()
        n._somar(j, s, k)
        return n


def planejar(luta, livros, lutas, fora=frozenset()):
    """(forca, {magia: quantas por luta}) lancando sempre a que mais soma por rodada. livros = [({circulo: por dia}, [(nome, circulo, Obra)])] por membro"""
    resta = [dict(c) for c, _ in livros]
    usou, atual, topo = Counter(), luta, luta.forca()

    def tentar(i, nome, c, o):
        antes = o.antes(atual.xs)
        cobre = max(1, min(int(o.dura // ENTRE_LUTAS), lutas)) if antes else 1
        w = min(1, resta[i].get(c, 0) * cobre / lutas, 1 if antes else atual.bate[i] / o.custo)
        if w < .05:
            return None
        n = atual.lancar(i, nome, o, w, antes)
        return (n.forca() - topo) / ((.1 if antes else o.custo) * w), n, w, cobre
    fila = [(-1e9, i, k) for i, (_, ms) in enumerate(livros) for k, (nome, _, _) in enumerate(ms) if nome not in fora]
    heapq.heapify(fila)
    volta = 0
    vista = {}
    while fila:  # o ganho so cai enquanto se lanca: basta refazer a conta de quem esta no alto da fila
        velho, i, k = heapq.heappop(fila)
        nome, c, o = livros[i][1][k]
        if vista.get((i, k)) != volta:
            t = tentar(i, nome, c, o)
            if t and t[0] > 1e-6:
                vista[i, k] = volta
                heapq.heappush(fila, (-t[0], i, k))
            continue
        t = tentar(i, nome, c, o)
        _, atual, w, cobre = t
        topo = atual.forca()
        resta[i][c] -= w * lutas / cobre
        usou[nome] += w
        volta += 1
        heapq.heappush(fila, (velho, i, k))
    return topo, usou


def livro(j, m, obras, quem, nivel):
    """({circulo: magias por dia}, [(nome, circulo, Obra)]) deste membro"""
    lista = {"MAGE": 1, "CLERIC": 2, "DRUID": 2}.get(quem["classe"])
    if not lista:
        return {}, []
    proibe = {"CLERIC": 0x40000000, "DRUID": 0x80000000}.get(quem["classe"], 0)
    esp = e6.espacos(j, quem["kit"], quem["classe"], nivel)
    return esp, [(n, m[n][1], o) for n, o in sorted(obras.items()) if m[n][0] == lista and m[n][1] in esp and not m[n][3] & proibe]


def escolher(ms):
    """a equipe da conta: dois guerreiros, um ladrao, clerigo, druida e mago"""
    vale = lambda m: -m["dano"] * m["vida"]  # noqa: E731
    g_ = sorted((m for m in ms if m["classe"] in e6.GUERREIROS), key=vale)[:2]
    l_ = sorted((m for m in ms if m["classe"] == "THIEF"), key=vale)[:1]
    return g_ + l_ + [next(m for m in ms if m["kit"] == k) for k in ("CLERIC", "DRUID", "MAGE")]


def chamados(l):
    """o invoca do magias_que_valem, mais as tabelas que se chamam por numero (331) e por soma de niveis (127)"""
    linhas = [s.split()[-1].lower() for s in l.ler("smtables", "2da").decode("latin-1").splitlines()[3:] if s.strip()]

    def chama(e):
        if e["op"] == 331 and not e["res"] and e["p2"] < len(linhas):
            e = {**e, "res": linhas[e["p2"]]}
        if e["op"] != 127:
            return mv.invoca(l, e)
        nome = e["res"] or (POR_TIPO[e["p2"]] if e["p2"] < len(POR_TIPO) else "")
        fs = [x for n in mv.tabela(l, nome) if (x := mv.criatura(l, n))]
        n = max(1, e["p1"] // max(1, round(sum(x["nível"] for x in fs) / len(fs)))) if fs else 1
        return mv.invoca(l, {**e, "op": 331, "res": nome, "p1": n, "dados": 0, "lados": 0})
    return chama


def obras_do_jogo(l, nivel):
    from conferir_magias import ensinadas, levantar as listas, magias
    m = magias(l)
    tem, _ = listas(m, ensinadas(l))
    ids, out, fs, chama = f.projeteis(l), {}, filtros(l), chamados(l)
    for n in tem[1] | tem[2]:
        d = l.ler(n, "spl")
        b = g.habilidade(d, nivel)
        if b is not None:
            u = mv.uso(l, ids, n, d, b)
            out[n] = Obra(g.colher(l.ler, "saga", n, nivel), u, mv.misseis(l, ids, struct.unpack_from("<H", d, b + 0x26)[0]), chama, fs, n)
    return m, out


def um(x):
    """[(cenario, nivel, equipe, forca, {magia: usos}, {magia: parte da forca sem ela})] e as magias sem conta de um nivel"""
    jogo, nivel = x
    g.LUTA = mv.LUTA = LUTA  # os dois contam a luta de 2 minutos; aqui ela tem 5 rodadas. So neste processo: quem importa este arquivo segue com a deles
    j = e6.abrir_jogo(jogo)
    xs, (m, obras) = inimigos(j.l, nivel), obras_do_jogo(j.l, nivel)
    ca_alvo, _ = mc.referencia(nivel)
    boas = {n: o for n, o in obras.items() if o.faz_algo(xs)}
    saida = []
    for juntos, lutas in e6.CENARIOS:
        time = escolher([e6.fechar({**e6.ler(j, q, nivel, (juntos, lutas)), "dia": []}) for q in j.classes()])
        livros = [livro(j, m, boas, t, nivel) for t in time]
        base, usou = planejar(Luta(time, xs, juntos, ca_alvo), livros, lutas)
        sem = {n: planejar(Luta(time, xs, juntos, ca_alvo), livros, lutas, {n})[0] / base for n in usou}
        saida.append(((juntos, lutas), nivel, [t["kit"] for t in time], base, dict(usou), sem))
    return saida, {n: m[n][2] for n in m if n in obras}, set(obras) - set(boas)


def resumo(contas):
    """{magia: {nivel: [parte da forca sem ela, por cenario]}}; a que o plano nem usa num cenario nao faz falta nele"""
    out = {}
    for _, n, _, _, _, sem in contas:
        for k in sem:
            out.setdefault(k, {}).setdefault(n, [])
    for k, v in out.items():
        for n in v:
            v[n] = [c[5].get(k, 1.) for c in contas if c[1] == n]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--niveis", default="1,5,10,20,30")
    ap.add_argument("--ver", action="store_true", help="mostra o plano de cada luta")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    with ProcessPoolExecutor(4) as p:
        rs = list(p.map(um, [(a.jogo, int(n)) for n in a.niveis.split(",")]))
    contas, nomes, mudas = [c for r in rs for c in r[0]], {k: v for r in rs for k, v in r[1].items()}, set.intersection(*(r[2] for r in rs))
    dito = lambda n: f"{nomes.get(n, n)} ({n})"  # noqa: E731
    l = []
    if a.ver:
        for (juntos, lutas), n, time, base, usou, _ in contas:
            l.append(f"nivel {n}, {juntos} inimigo(s), {lutas} lutas, forca {base:.0f} [{', '.join(time)}]: " + ", ".join(f"{dito(k)} x{v:.1f}" for k, v in sorted(usou.items(), key=lambda t: -t[1])))
    r = resumo(contas)
    ob = {k: {n: x for n, x in v.items() if max(x) < FOLGA} for k, v in r.items()}
    ob = {k: v for k, v in ob.items() if v}
    l += [f"OBRIGATORIA {dito(k)}: sem ela a equipe fica em " + ", ".join(f"{min(x):.0%} a {max(x):.0%} (nivel {n})" for n, x in v.items()) for k, v in sorted(ob.items())]
    perto = sorted(((min(x), k, n) for k, v in r.items() if k not in ob for n, x in v.items() if min(x) < FOLGA))
    l += [f"so em alguns cenarios: {dito(k)}, {x:.0%} no nivel {n}" for x, k, n in perto]
    l.append(f"{len(ob)} obrigatorias, de {len(r)} que a equipe chega a usar; {len(mudas)} magias sem conta: " + ", ".join(sorted(dito(n) for n in mudas)))
    print("\n".join(l))
    if a.md:
        a.md.write_text("# As magias na equipe de seis (P341)\n\nGerado por `ferramentas/equipe_de_magias.py JOGO --md`. Conta de papel, sem partida; as regras e os limites estão no cabeçalho do programa.\n\n```\n" + "\n".join(l) + "\n```\n", encoding="utf-8")
    return int(bool(ob))


if __name__ == "__main__":
    sys.exit(main())

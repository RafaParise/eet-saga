#!/usr/bin/env python3
"""gerar_fala_uma_vez.py - escreve o fala_uma_vez.d e o .tra: cada pessoa diz cada fala uma vez, primeiro as que dao registro, e termina numa frase final (P306 e P307; parise-linux, 30/12/2026)

Entra DEPOIS do componente dos registros primeiro (2520 da EET, gerar_registro_primeiro.py), ou sem ele: as marcas UVR sao lidas como se nao estivessem la, e o gatilho novo toma o lugar do dele.
Cada fala sorteada (RandomNum) de conversa que alguem usa vira uma destas:
  vez       sai uma vez so: o sorteio da lugar a Global("UVF<soma>","GLOBAL",0), e toda resposta dela liga a variavel
  centro    abre loja, ou o grupo inteiro e a saudacao de quem oferece missao que se pode recusar: sai uma vez e, com todas ditas, volta ao sorteio. Nunca se fecha
  oferta    a que se pode recusar no meio das outras: sai uma vez e, com todas ditas, volta ate o jogador aceitar (variavel UVT)
  intocada  so vale na primeira conversa (NumTimesTalkedTo(0)) e faz andar a historia: fica como esta
A soma e do TEXTO da fala (ou do registro, se outra conversa da o mesmo): o vizinho que so diria o que o jogador ja ouviu vai direto para a frase final (P307).
A frase final (frases_finais.py) entra logo depois do grupo que sozinho cobria o sorteio todo, e no fim da conversa nos outros: nada que hoje fica escondido aparece por causa dela.
Fora, e listado: conversa de companheiro que entra e sai da equipe, conversa que nenhuma criatura usa e condicao que o programa nao sabe trocar.
O .d leva numero de estado: gerar de novo a cada leva, sobre a copia onde ele vai entrar.
Uso: python3 gerar_fala_uma_vez.py COPIA [--saida PASTA] [--conversa NOME]          compila numa pasta a parte (a copia nao muda) e confere conversa por conversa
     python3 gerar_fala_uma_vez.py COPIA --instalado          depois de instalar: ainda ha fala sorteada que volta antes de as outras sairem? E, com a copia de seguranca do WeiDU
                                                               (univo_eet/backup/2530), a mesma conferencia conversa por conversa, do jogo de antes para o de agora
Saida 0 = compilou e a conferencia passou (ou nada sobrou); 1 = a conferencia reprovou; 2 = nao compilou, nao e uma pasta do jogo, ou o conserto ja esta (ou ainda nao esta) nela
"""
import argparse
import collections
import functools
import itertools
import math
import random
import re
import struct
import sys
import zlib
from pathlib import Path

import falas_sorteadas as f
import frases_finais as ff
import gerar_registro_primeiro as g

SORTE = re.compile(r"(!?)RandomNum(LT|GT)?\((\d+),(\d+)\)", re.I)
FORTE = re.compile(r"startstore|giveitem|givegold|givepartygold|createitem|setglobal|incrementglobal|addxp|addexperience|createcreature|joinparty|startcutscene|reputationinc", re.I)
MARCA = re.compile(rb'"UVF[0-9A-F]{8}"')
MARCA_TEXTO = re.compile(r'"UVF[0-9A-F]{8}"')
COMPONENTE = "2530"
MUITA_GENTE = 4  # conversa usada por tanta gente ganha tres frases finais, sorteadas


@functools.lru_cache(None)
def chave(linha):
    return "".join(linha.split()).lower()


def clausulas(gatilho):
    """[(linhas)] de um gatilho: a linha solta e uma clausula de uma linha; OR(n) junta as n seguintes"""
    fila, out = g.linhas_de(gatilho), []
    while fila:
        x = fila.pop(0)
        if m := re.fullmatch(r"OR\s*\(\s*(\d+)\s*\)", x, re.I):
            n = int(m[1])
            out.append(tuple(fila[:n]))
            fila = fila[n:]
        else:
            out.append((x,))
    return out


def separar(gatilho):
    """(clausulas do sorteio, as outras); ValueError se uma clausula mistura sorteio e historia"""
    sorte, resto = [], []
    for c in clausulas(gatilho):
        quais = [bool(SORTE.fullmatch(chave(x))) for x in c]
        if any(quais) and not all(quais):
            raise ValueError("OR que mistura sorteio e historia")
        (sorte if all(quais) else resto).append(c)
    return sorte, resto


def nome_do_resto(resto):
    return frozenset("|".join(sorted(map(chave, c))) for c in resto) - {"true()", "!false()"}


@functools.lru_cache(None)
def sorteio_de(linha):
    """(tipo, N, k, nega) da linha de sorteio, ou None"""
    m = SORTE.fullmatch(chave(linha))
    return m and ((m[2] or "").lower(), int(m[3]), int(m[4]), bool(m[1]))


def sorte_vale(linha, dado):
    """dado = funcao N -> numero que saiu de 1 a N"""
    tipo, n, k, nega = sorteio_de(linha)
    v = dado(n)
    return (v == k if not tipo else v < k if tipo == "lt" else v > k) != nega


def cobre(sorte):
    """(N, os numeros em que a fala sai); N = None se a fala usa sorteios de tamanhos diferentes"""
    tam = {int(SORTE.fullmatch(chave(x))[3]) for c in sorte for x in c}
    if len(tam) != 1:
        return None, set()
    n = tam.pop()
    return n, {k for k in range(1, n + 1) if all(any(sorte_vale(x, lambda _: k) for x in c) for c in sorte)}


class Caminhos:
    """o que se alcanca a partir de uma fala, e se o jogador pode recusar"""

    def __init__(self, conversas):
        self.c = conversas

    def saidas(self, n, i):
        estados, respostas = self.c[n][:2]
        p, q, _ = estados[i]
        return list(enumerate(respostas[p:p + q]))

    def segue(self, t):
        return (t[4], t[5]) if t[4] in self.c and t[5] < len(self.c[t[4]][0]) else None

    @staticmethod
    def da(t):
        return bool(t[1] or f.DIARIO.search(t[3]) or any(FORTE.match(x) for x in f.SERVICO.findall(t[3])))

    def alcanca(self, n, i):
        """[(conversa, estado, resposta)] que dao registro ou servico"""
        visto, fila, out = {(n, i)}, [(n, i)], []
        while fila:
            a, b = fila.pop()
            for k, t in self.saidas(a, b):
                if self.da(t):
                    out.append((a, b, k))
                elif (v := self.segue(t)) and v not in visto:
                    visto.add(v)
                    fila.append(v)
        return out

    def foge(self, n, i, visto=frozenset()):
        """ha caminho que acaba sem dar nada?"""
        if (n, i) in visto:
            return False
        for _k, t in self.saidas(n, i):
            if not self.da(t) and (self.foge(*v, visto | {(n, i)}) if (v := self.segue(t)) else True):
                return True
        return False

    def recusa(self, n, i, visto=frozenset()):
        """o jogador ESCOLHE entre dar e nao dar? (resposta sem texto quem escolhe e o motor, pela historia: nao conta)"""
        if (n, i) in visto:
            return False
        v = visto | {(n, i)}
        saidas = [t for _, t in self.saidas(n, i)]
        escolhas = [t for t in saidas if t[0] & 1]
        chega = lambda t: self.da(t) or bool((s := self.segue(t)) and self.alcanca(*s))  # noqa: E731
        sai = lambda t: not self.da(t) and (self.foge(*s, v) if (s := self.segue(t)) else True)  # noqa: E731
        if len(escolhas) > 1 and any(map(chega, escolhas)) and any(map(sai, escolhas)):
            return True
        return any(self.recusa(*s, v) for t in saidas if not self.da(t) and (s := self.segue(t)))


REGISTRO = re.compile(r'global\("uvr[0-9a-f]{8}","global",[01]\)')
LIGA_REGISTRO = re.compile(r'\s*SetGlobal\("UVR[0-9A-F]{8}","GLOBAL",1\)', re.I)


def sem_registro(gatilho):
    """o gatilho como era antes do componente dos registros primeiro: OR(2) RandomNum / UVR volta a ser so o RandomNum, e o OR que so espera as outras falas sai"""
    if "uvr" not in (gatilho or "").lower():
        return gatilho
    out = []
    for c in clausulas(gatilho):
        if any(REGISTRO.fullmatch(chave(x)) for x in c):
            c = tuple(x for x in c if SORTE.fullmatch(chave(x)))
            if not c:
                continue
        out.append(c)
    return "\n".join(escreve_clausulas(out))


def lida_sem_registro(c):
    """a conversa do g.ler sem as marcas UVR"""
    return {**c, "gatilhos": [sem_registro(x) for x in c["gatilhos"]], "respostas": [{**r, "faz": LIGA_REGISTRO.sub("", r["faz"])} for r in c["respostas"]]}


def conversas_sem_registro(conversas):
    """o mesmo, nas do falas_sorteadas.ler_jogo"""
    return {n: ([(p, q, sem_registro(c)) for p, q, c in es], [(*r[:3], LIGA_REGISTRO.sub("", r[3]), *r[4:]) for r in rs], t) for n, (es, rs, t) in conversas.items()}


def soma(letra, texto):
    return f"UV{letra}{zlib.crc32(texto.encode('utf-8')):08X}"


def planejar(n, lida, sorteios, caminhos, txt, alheios, tipo, gente):
    """o plano de uma conversa: {"falas": {estado: {...}}, "finais": [...], "ordem": [estado ou ("fim", k)], "fora": [(estado, motivo)]}
    sorteios = os do falas_sorteadas para ela; alheios = registros (texto) que outra conversa tambem da"""
    gat = lambda i: lida["gatilhos"][lida["estados"][i][3]]  # noqa: E731
    velha = g.ordem(lida)
    dados = {x["estado"]: (s["classe"], x) for s in sorteios for x in s["falas"]}
    falas, fora, grupos = {}, [], collections.OrderedDict()
    for i in velha:
        if i not in dados:
            continue
        classe, x = dados[i]
        try:
            sorte, resto = separar(gat(i))
            tam, numeros = cobre(sorte)
            motivo = "companheiro" if classe == "companheiro" else "sorteios de tamanhos diferentes" if tam is None else None
        except ValueError as e:
            motivo = str(e)
        if motivo:
            fora.append((i, motivo))
            continue
        diario = {f.igual(txt(j)) for j in x["diario"]}
        falas[i] = {"resto": resto, "nome": nome_do_resto(resto), "tam": tam, "numeros": numeros, "diario": bool(diario), "sorte": sorte,
                    "var": soma("F", "registro\n" + "\n".join(sorted(diario)) if diario and diario <= alheios else f.igual(x["texto"]))}
        grupos.setdefault((tam, falas[i]["nome"]), []).append(i)
    soltos = [nome_do_resto(separar(gat(i))[1]) for i in velha if not SORTE.search(chave(gat(i)))]
    for (_t, nome), quais in list(grupos.items()):
        serve = [i for i in quais if any(FORTE.match(y) for y in dados[i][1]["faz"])]
        if "numtimestalkedto(0)" in nome and serve:
            fora += [(i, "intocada: so na primeira conversa, e faz andar a historia") for i in quais]
            for i in quais:
                del falas[i]
            del grupos[_t, nome]
            continue
        loja = [i for i in quais if "startstore" in dados[i][1]["faz"]]
        recusa = [i for i in quais if i not in loja and caminhos.recusa(n, i)]
        for i in quais:
            falas[i]["jeito"] = "centro" if i in loja or len(recusa) + len(loja) == len(quais) else "oferta" if i in recusa else "vez"
        voltam = [i for i in quais if falas[i]["jeito"] != "vez"]
        for k, i in enumerate(voltam, 1):
            # ha abertura sem sorteio que hoje divide a vez com o grupo: volta o sorteio de antes, senao ela nunca mais sai; nao ha: sorteio novo, sem buraco
            falas[i]["volta"] = falas[i]["sorte"] if any(s <= nome for s in soltos) else [(f"RandomNum({len(voltam)},{k})",)] if len(voltam) > 1 else []
            falas[i]["outras"] = sorted({falas[j]["var"] for j in quais} - {falas[i]["var"]})
            if falas[i]["jeito"] == "oferta":
                falas[i]["aceita"] = soma("T", n + "\n" + f.igual(dados[i][1]["texto"]))
                falas[i]["onde"] = [(b, k2) for a, b, k2 in caminhos.alcanca(n, i) if a == n]
    # a ordem: cada grupo ocupa os lugares que ja eram dele, com o registro na frente e o que volta no fim
    lugar = {}
    for quais in grupos.values():
        novos = sorted(quais, key=lambda i: (falas[i]["jeito"] != "vez", not falas[i]["diario"], velha.index(i)))
        lugar.update(zip(quais, novos))
    ordem = [lugar.get(i, i) for i in velha]
    if tipo == "objeto":
        for quais in grupos.values():
            falas[max(quais, key=ordem.index)]["jeito"] = "fica"
        return {"falas": falas, "finais": [], "ordem": ordem, "fora": fora}
    finais, depois, tarde = [], {}, []
    for (_t, nome), quais in grupos.items():
        if any(falas[i]["jeito"] == "centro" for i in quais):
            continue
        if set.union(*(falas[i]["numeros"] for i in quais)) == set(range(1, _t + 1)):
            depois[max(quais, key=ordem.index)] = len(finais)
            finais.append(falas[quais[0]]["resto"])
        else:
            tarde.append((nome, falas[quais[0]]["resto"]))
    postos = [nome_do_resto(r) for r in finais] + soltos
    for nome, resto in sorted(tarde, key=lambda x: len(x[0])):
        if not any(p <= nome for p in postos):
            ordem.append(("fim", len(finais)))
            finais.append(resto)
            postos.append(nome)
    for i, k in depois.items():
        ordem.insert(ordem.index(i) + 1, ("fim", k))
    return {"falas": falas, "finais": finais, "ordem": ordem, "fora": fora, "frases": ff.escolher(n, tipo, 3 if gente >= MUITA_GENTE else 1)}


def escreve_clausulas(cs):
    """sem clausula nenhuma vira True(): gatilho vazio o WeiDU guarda como estado sem abertura, e a pessoa fica calada"""
    return [y for c in cs for y in ([f"  {c[0]}"] if len(c) == 1 else [f"  OR({len(c)})", *(f"    {x}" for x in c)])] or ["  True()"]


def gatilho(x):
    """as clausulas da fala no jogo novo"""
    zero = f'Global("{x["var"]}","GLOBAL",0)'
    if x["jeito"] == "fica":
        return x["resto"]
    if x["jeito"] == "vez":
        return [*x["resto"], (zero,)]
    return [*x["resto"], *([(f'Global("{x["aceita"]}","GLOBAL",0)',)] if "aceita" in x else []), *((zero, *c) for c in x["volta"]),
            *((zero, f'Global("{v}","GLOBAL",1)') for v in x["outras"])]


def escrever(planos):
    """(o .d com @numero, o .tra)"""
    linhas, numeros = ["// gerado por gerar_fala_uma_vez.py; NAO editar a mao: o numero dos estados e o da copia em que foi gerado"], {}
    for n, p in sorted(planos.items()):
        linhas.append(f"\n// {n}")
        for i, x in sorted(p["falas"].items()):
            linhas += [f"REPLACE_STATE_TRIGGER ~{n}~ {i} ~", *escreve_clausulas(gatilho(x)), "~"]
            if x["jeito"] != "fica":
                linhas.append(f'ADD_TRANS_ACTION ~{n}~ BEGIN {i} END BEGIN END ~SetGlobal("{x["var"]}","GLOBAL",1)~')
            linhas += [f'ADD_TRANS_ACTION ~{n}~ BEGIN {b} END BEGIN {k} END ~SetGlobal("{x["aceita"]}","GLOBAL",1)~' for b, k in x.get("onde", ())]
        novos = []
        for peso, i in enumerate(p["ordem"], 1):
            if isinstance(i, int):
                linhas.append(f"SET_WEIGHT ~{n}~ {i} #{10 * peso}")
                continue
            for k, frase in enumerate(p["frases"]):
                sorte = [(f"RandomNum({len(p['frases'])},{k + 1})",)] if k + 1 < len(p["frases"]) else []  # a ultima nao sorteia: se o numero falhar, ainda ha quem responda
                numeros.setdefault(frase, len(numeros) + 1)
                novos += [f"IF WEIGHT #{10 * peso + k} ~", *escreve_clausulas([*p["finais"][i[1]], *sorte]), f"~ THEN BEGIN UVFIM{i[1]}_{k} SAY @{numeros[frase]} IF ~~ THEN EXIT END"]
        if novos:
            linhas += [f"APPEND ~{n}~", *novos, "END"]
    return "\n".join(linhas) + "\n", "".join(f"@{k} = ~{t}~\n" for t, k in numeros.items())


# ---- conferencia: joga a conversa velha e a nova, com o dado do jogo e as condicoes da historia que valem em cada grupo

@functools.lru_cache(None)
def marca_de(linha):
    m = re.fullmatch(r'global\("(uv[ft][0-9a-f]{8})","global",([01])\)', chave(linha))
    return m and (m[1].upper(), m[2] == "1")


def vale(cs, dado, valem, ligadas):
    def linha(x):
        if sorteio_de(x):
            return sorte_vale(x, dado)
        if m := marca_de(x):
            return (m[0] in ligadas) == m[1]
        x = chave(x)
        if x in ("true()", "!false()"):
            return True
        return x in valem if not x.startswith("!") else x in valem or x[1:] not in valem
    return all(any(map(linha, c)) for c in cs)


def reduzir(lista, valem):
    """a lista com a historia ja resolvida: sobram so as clausulas que dependem do dado ou das variaveis UV; sai quem nao pode abrir"""
    out = []
    for i, cs in lista:
        falta = []
        for c in cs:
            muda = tuple(x for x in c if sorteio_de(x) or marca_de(x))
            if any(vale([(x,)], None, valem, ()) for x in c if x not in muda):
                continue
            falta.append(muda)
        if all(falta):
            out.append((i, falta))
        if not falta:
            break  # esta abre sempre: ninguem depois dela e alcancado
    return out


def todas(lista, sorteio, limite=4000):
    """as aberturas possiveis, com cada resultado do dado; combinacao demais: sorteia"""
    tam = sorted({sorteio_de(x)[1] for _, cs in lista for c in cs for x in c if sorteio_de(x)})
    if math.prod(tam) <= limite:
        dados = (dict(zip(tam, v)).__getitem__ for v in itertools.product(*(range(1, n + 1) for n in tam)))
    else:
        dados = (dados_de(sorteio) for _ in range(limite))
    return {abre(lista, d, (), ()) for d in dados}


def abre(lista, dado, valem, ligadas):
    return next((i for i, cs in lista if vale(cs, dado, valem, ligadas)), None)


def dados_de(sorteio):
    guardados = {}
    return lambda n: guardados.setdefault(n, sorteio.randint(1, n))


def mesma_marca(nova, p, estados):
    """a conversa do jogo com as marcas do plano. A marca sai do TEXTO na hora de instalar; o corretor de nomes muda o texto depois ("Selune" > "Selûne", zero de 01/01/2027) e o plano de hoje
    pediria outra, com o jogo certo. So vale a troca um por um: toda resposta da fala liga a marca que o gatilho dela espera, e nenhuma outra fala usa essa marca; o resto fica, e e acusado"""
    do_plano, troca = {x["var"] for x in p["falas"].values()}, {}
    for i, x in p["falas"].items():
        if x["jeito"] == "fica" or x["var"] in troca.values():
            continue
        gat = nova["gatilhos"][nova["estados"][i][3]] if nova["estados"][i][3] >= 0 else ""
        liga = [{m.strip('"') for m in MARCA_TEXTO.findall(r["faz"])} for r in nova["respostas"][estados[i][1]:sum(estados[i][1:3])]]
        acha = set.intersection(*liga) & {m.strip('"') for m in MARCA_TEXTO.findall(gat)} if liga else set()
        if len(acha) == 1 and not acha & (do_plano | set(troca)):
            troca[acha.pop()] = x["var"]
    if not troca:
        return nova
    muda = lambda t: MARCA_TEXTO.sub(lambda m: f'"{troca.get(m[0][1:-1], m[0][1:-1])}"', t)  # noqa: E731
    return {**nova, "gatilhos": [muda(x) for x in nova["gatilhos"]], "respostas": [{**r, "faz": muda(r["faz"])} for r in nova["respostas"]]}


def conferir(velha, nova, p, textos, vezes=60):
    """([defeitos], [aberturas que passaram a aparecer]) de uma conversa"""
    ruim, novidade = [], set()
    total = len(velha["estados"])
    if [e[:3] for e in velha["estados"]] != [e[:3] for e in nova["estados"][:total]]:
        ruim.append("mudou fala ou resposta de um estado que ja existia")
    poe = collections.defaultdict(set)
    for i, x in p["falas"].items():
        if x["jeito"] != "fica":
            for r in range(velha["estados"][i][1], sum(velha["estados"][i][1:3])):
                poe[r].add(x["var"])
        for b, k in x.get("onde", ()):
            poe[velha["estados"][b][1] + k].add(x["aceita"])
    for i, (a, b) in enumerate(zip(velha["respostas"], nova["respostas"])):
        if {k: v for k, v in a.items() if k != "faz"} != {k: v for k, v in b.items() if k != "faz"}:
            ruim.append(f"resposta {i} mudou")
        faz = chave(b["faz"])
        for v in poe[i]:
            if chave(f'SetGlobal("{v}","GLOBAL",1)') not in faz:
                ruim.append(f"resposta {i} nao liga {v}")
            faz = faz.replace(chave(f'SetGlobal("{v}","GLOBAL",1)'), "")
        if faz != chave(a["faz"]):
            ruim.append(f"acao da resposta {i} mudou")
    lista = lambda c: [(i, clausulas(c["gatilhos"][c["estados"][i][3]])) for i in g.ordem(c)]  # noqa: E731
    antes, agora = lista(velha), lista(nova)
    sobra = [i for i, _ in agora if i < total]
    if sobra != [i for i in p["ordem"] if isinstance(i, int)]:
        ruim.append("a ordem das aberturas nao e a do plano")
    for i, cs in antes:
        if i not in p["falas"] and dict(agora)[i] != cs:
            ruim.append(f"gatilho do estado {i} mudou")
    for nome in {x["nome"] for x in p["falas"].values()}:
        valem = {y for c in nome for y in c.split("|")}
        rng = random.Random(zlib.crc32("".join(sorted(nome)).encode()))
        saia, viva = todas(reduzir(antes, valem), rng), reduzir(agora, valem)
        ligadas, ditas = set(), []
        prazo = vezes + 3 * len(p["falas"])
        for _ in range(prazo):
            i = abre(viva, dados_de(rng), (), ligadas)
            ditas.append(i)
            if i in p["falas"]:
                x = p["falas"][i]
                ligadas |= {x["var"]} - ({x["var"]} if x["jeito"] == "fica" else set())
                if "aceita" in x and rng.random() < .2:
                    ligadas.add(x["aceita"])
        onde = sorted(nome) or "nada mais"
        conta = collections.Counter(ditas)
        if None in conta and None not in saia:
            ruim.append(f"com {onde}: a pessoa fica calada, e antes respondia sempre")
        rep = [i for i in conta if i in p["falas"] and p["falas"][i]["jeito"] == "vez" and conta[i] > 1]
        if rep:
            ruim.append(f"com {onde}: repete {rep}")
        ouvidos = {textos[i] for i in conta if i is not None and i < total}
        pediu = {p["falas"][i]["var"] for i in conta if i in p["falas"]}
        perdidas = [i for i in saia if i is not None and textos[i] not in ouvidos and not (i in p["falas"] and p["falas"][i]["var"] in pediu)]
        if perdidas:
            ruim.append(f"com {onde}: nunca mais sai {perdidas}")
        cedo = next((k for k, i in enumerate(ditas) if i is not None and i >= total), None)
        if cedo is not None and any(i in p["falas"] and p["falas"][i]["jeito"] == "vez" for i in ditas[cedo:]):
            ruim.append(f"com {onde}: a frase final sai antes de acabar o assunto")
        novidade |= {(i, tuple(sorted(nome))) for i in conta if i is not None and i < total and i not in saia}
    return sorted(set(ruim)), sorted(novidade)


def corpos(l, criaturas, nomes):
    out = set()
    for c in criaturas:
        d = l.ler(c, "cre")
        if d[:4] == b"CRE ":
            a = struct.unpack_from("<I", d, 0x28)[0]
            out.add(nomes.get(a, hex(a)))
    return out


def ler_ids(l, nome):
    d = l.ler(nome, "ids")
    out = {}
    for x in (d if isinstance(d, str) else d.decode("latin-1")).splitlines():
        a = x.split(None, 1)
        if len(a) == 2 and re.fullmatch(r"(0x)?[0-9a-f]+", a[0], re.I):
            out[int(a[0], 16 if a[0].lower().startswith("0x") else 10)] = a[1].strip()
    return out


def montar(copia, so=None):
    """(planos, conversas lidas, textos por conversa, conversas sorteadas que ninguem usa)"""
    import missoes as m
    conversas, txt, pessoas, _ = f.ler_jogo(copia)
    conversas = conversas_sem_registro(conversas)
    if ja_instalado(conversas):
        print("o conserto ja esta nesta copia: gerar sobre a copia de antes dele (ou conferir com --instalado)")
        sys.exit(2)
    l = m.Leitor(copia)
    animate = ler_ids(l, "animate")
    por = collections.defaultdict(list)
    for s in f.sorteios(conversas, txt):
        por[s["conversa"]].append(s)
    de = collections.defaultdict(set)
    for n, (_e, respostas, _t) in conversas.items():
        if pessoas.get(n):
            for r in respostas:
                for j in ([r[1]] if r[1] else []) + [int(x) for x in f.DIARIO.findall(r[3])]:
                    de[f.igual(txt(j))].add(n)
    alheios = {t for t, q in de.items() if len(q) > 1}
    caminhos, planos, lidas, textos = Caminhos(conversas), {}, {}, {}
    for n, sorteios in sorted(por.items()):
        gente = pessoas.get(n, {}).get("criaturas", [])
        if not gente or (so and n not in so):
            continue
        lidas[n] = lida_sem_registro(g.ler(l.ler(n, "dlg")))
        p = planejar(n, lidas[n], sorteios, caminhos, txt, alheios, ff.tipo_da_conversa(corpos(l, gente, animate)), len(gente))
        if p["falas"]:
            planos[n], textos[n] = p, {i: f.igual(txt(t)) for i, t in enumerate(conversas[n][2])}
        elif p["fora"]:
            planos.setdefault("", {"fora": []})["fora"] += [(f"{n} {i}", mot) for i, mot in p["fora"]]
    return planos, lidas, textos, sorted(n for n in por if not pessoas.get(n, {}).get("criaturas"))


def sobra(sorteios, gatilhos, gente):
    """[(conversa, estado)] de fala sorteada que o conserto nao cobre; gatilhos = {conversa: {estado: gatilho}}. A frase final sorteia de proposito"""
    finais = {f.igual(x) for v in ff.FRASES.values() for x in v}
    out = []
    for s in sorteios:
        n = s["conversa"]
        if not gente(n) or s["classe"] == "companheiro":
            continue
        primeira = any(chave(r) == "numtimestalkedto(0)" for r in s["resto"]) and any(FORTE.match(y) for x in s["falas"] for y in x["faz"])
        out += [(n, x["estado"]) for x in s["falas"] if not primeira and "uvf" not in chave(gatilhos[n][x["estado"]]) and f.igual(x["texto"]) not in finais]
    return out


def desde_o_backup(copia, backup):
    """([defeitos], quantas conversas): do jogo de antes do componente (a copia de seguranca do WeiDU, ou o .bif se nenhum mod tinha mudado a conversa) para o de agora, com o mesmo plano e a mesma conferencia"""
    import missoes as m
    hoje = m.Leitor(copia)
    mexidas = {n for n in hoje.nomes("dlg") if MARCA.search(hoje.ler(n, "dlg"))}
    velhas = {p.name.lower(): p for p in Path(backup).glob("*") if p.suffix.lower() == ".dlg"}
    original = m.Leitor

    class Antes(original):
        def __init__(self, pasta):
            super().__init__(pasta)
            for n in mexidas:
                self.over.pop(f"{n}.dlg", None)
                if p := velhas.get(f"{n}.dlg"):
                    self.over[f"{n}.dlg"] = p
    m.Leitor = Antes
    try:
        planos, lidas, textos, _ = montar(copia)
    finally:
        m.Leitor = original
    planos.pop("", None)
    ruim = [f"{n}: ficou de fora" for n in sorted(set(planos) - mexidas)] + [f"{n}: mudada sem estar no plano" for n in sorted(mexidas - set(planos))]
    for n in sorted(mexidas & set(planos)):
        nova = lida_sem_registro(g.ler(hoje.ler(n, "dlg")))
        ruim += [f"{n}: {x}" for x in conferir(lidas[n], mesma_marca(nova, planos[n], lidas[n]["estados"]), planos[n], textos[n])[0]]
        ditas = {f.igual(hoje.txt(e[0])) for e in nova["estados"][len(lidas[n]["estados"]):]}
        quer = {f.igual(x) for x in planos[n].get("frases", ())} if planos[n]["finais"] else set()
        if ditas != quer:
            ruim.append(f"{n}: a frase final nao e a do plano: {sorted(ditas ^ quer)[:3]}")
    return ruim, len(planos)


def ja_instalado(conversas):
    return sum("UVF" in (e[2] or "").upper() and bool(re.search(r'"UVF[0-9A-F]{8}"', e[2], re.I)) for c in conversas.values() for e in c[0])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--conversa")
    ap.add_argument("--instalado", action="store_true")
    a = ap.parse_args(argv)
    if not (a.copia / "chitin.key").is_file():
        print("nao e uma pasta do jogo")
        return 2
    copia = a.copia.resolve()
    if a.instalado:
        conversas, txt, pessoas, _ = f.ler_jogo(copia)
        marcadas = ja_instalado(conversas)
        if not marcadas:
            print("o conserto nao esta nesta copia")
            return 2
        falta = sobra(f.sorteios(conversas, txt), {n: {i: e[2] or "" for i, e in enumerate(c[0])} for n, c in conversas.items()}, lambda n: pessoas.get(n, {}).get("criaturas"))
        print(f"{marcadas} falas com marca; sorteadas sem conserto: {len(falta)}", *falta[:30], sep="\n")
        backup = copia / "univo_eet/backup" / COMPONENTE
        if not backup.is_dir():
            print(f"sem {backup}: conferido so o que sobrou, nao conversa por conversa")
            return int(bool(falta))
        ruim, n = desde_o_backup(copia, backup)
        print(f"{n} conversas comparadas com as de antes, {len(ruim)} defeitos", *ruim[:60], sep="\n")
        return int(bool(falta or ruim or not n))
    planos, lidas, textos, sem = montar(copia, a.conversa and {a.conversa.lower()})
    fora = planos.pop("", {"fora": []})["fora"] + [(f"{n} {i}", mot) for n, p in planos.items() for i, mot in p["fora"]]
    d, tra = escrever(planos)
    novas, saida = g.compilar(copia, re.sub(r"SAY @\d+", "SAY #1", d))  # com numero que ja existe, o WeiDU nao tem texto novo para gravar no dialog.tlk
    if set(novas) != set(planos):
        print("nao compilou:", sorted(set(planos) - set(novas))[:20], saida, sep="\n")
        return 2
    ruim, novidade = [], []
    for n, p in sorted(planos.items()):
        r, nov = conferir(lidas[n], lida_sem_registro(g.ler(novas[n])), p, textos[n])
        ruim += [f"{n}: {x}" for x in r]
        novidade += [(n, *x) for x in nov]
    if a.saida:
        a.saida.mkdir(parents=True, exist_ok=True)
        (a.saida / "fala_uma_vez.d").write_text(d, encoding="utf-8")
        (a.saida / "fala_uma_vez.tra").write_text(tra, encoding="utf-8")
    jeitos = collections.Counter(x["jeito"] for p in planos.values() for x in p["falas"].values())
    print(f"{len(planos)} conversas; falas: {dict(jeitos)}; {len({x['var'] for p in planos.values() for x in p['falas'].values()})} variaveis; {sum(len(p['finais']) for p in planos.values())} lugares de frase final")
    print(f"fora: {dict(collections.Counter(m for _, m in fora))}; {len(sem)} conversas que ninguem usa")
    print(f"aberturas que so agora aparecem: {len(novidade)}", *(novidade if a.conversa else novidade[:6]), sep="\n  ")
    print(*ruim[:60] or ["conferido: cada fala uma vez, nenhuma perdida, ninguem calado, a final por ultimo"], sep="\n")
    if len(ruim) > 60:
        print(f"... {len(ruim)} defeitos ao todo")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())

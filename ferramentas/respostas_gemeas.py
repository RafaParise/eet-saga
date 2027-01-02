#!/usr/bin/env python3
"""respostas_gemeas.py - P82: a mesma resposta, que leva ao mesmo lugar, dita de dois pontos da conversa, e so num deles ela anota o diario ou marca a missao. So le o jogo (02/01/2027)

E o desenho de um defeito do Icewind Dale: quem chega por um caminho recebe a anotacao, quem chega pelo outro nao (Joril: sem a marca, uma pergunta do DFROSTBI nunca aparece).
Duas listas:
  falta     a resposta tem menos marcas (SetGlobal, IncrementGlobal, AddJournalEntry, anotacao da propria resposta) que a irma, e se chega nela sem a marca. Irma = a de mesmo
            texto e destino; a maioria das que levam ao mesmo lugar; ou a que poe a mesma marca e anota o diario. Ficam fora: quem ja pergunta pela marca (ali e de proposito)
            e a marca que so esta conversa le ou que outro arquivo tambem poe
  recua     a resposta poe a marca num valor MENOR do que outra da mesma conversa poe, sem perguntar por ela: refeita, a missao anda para tras (DNYM)
So candidatos: cada um se le antes de mexer. Os lidos ficam em docs/respostas-gemeas-motivos.json ("conversa:fala.resposta": motivo).
--todas inclui a marca que outro arquivo tambem poe (foi assim que o Joril apareceu inteiro: duas falas de mod a repetem).
Uso: python3 respostas_gemeas.py JOGO [--lista] [--recua] [--todas] [--so PREFIXO,PREFIXO]     saida 0 = nenhum sem motivo; 1 = ha
"""
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
MOTIVOS = Path(__file__).resolve().parent.parent / "docs/respostas-gemeas-motivos.json"
SET = re.compile(r'\b(SetGlobal|IncrementGlobal)\s*\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*(-?\d+)\s*\)', re.I)
DIARIO = re.compile(r"\bAddJournalEntry\s*\(\s*(\d+)", re.I)


def conversa(b):
    """[(texto da fala, condicao, [resposta])]; resposta = dict(texto, cond, acao, diario, fim, dlg, fala)"""
    if b[:8] != b"DLG V1.0":
        return []
    ns, os_, nt, ot, og, ng, oh, nh, oa, na = struct.unpack_from("<10I", b, 8)

    def trecho(o, n, i):
        if not 0 <= i < n:
            return ""
        p, t = struct.unpack_from("<II", b, o + 8 * i)
        return b[p:p + t].decode("latin-1")
    out = []
    for i in range(ns):
        texto, pri, q, g = struct.unpack_from("<IIIi", b, os_ + 16 * i)
        rs = []
        for k in range(pri, min(pri + q, nt)):
            f, t, j, h, a, dlg, fala = struct.unpack_from("<5I8sI", b, ot + 32 * k)
            rs.append({"texto": t if f & 1 else None, "cond": trecho(oh, nh, h) if f & 2 else "", "acao": trecho(oa, na, a) if f & 4 else "", "diario": j if f & 16 else None,
                       "fim": bool(f & 8), "dlg": dlg.split(b"\0")[0].decode("latin-1").lower(), "fala": fala})
        out.append((texto, trecho(og, ng, g), rs))
    return out


def marcas(r):
    m = {(n.lower(), a.lower(), v.lower(), int(x)) for n, v, a, x in SET.findall(r["acao"])}
    m |= {("diario", int(x)) for x in DIARIO.findall(r["acao"])}
    return m | ({("diario", r["diario"])} if r["diario"] is not None else set())


def nome(m):
    return f"diario {m[1]}" if m[0] == "diario" else f"{m[2]}={m[3]}" if m[0] == "setglobal" else f"{m[2]}+{m[3]}"


def pergunta(cond, v):
    """a condicao pergunta pela marca? `Global("V",...,0)` e `!Global("V",...,1)` nao contam: quem exige isso e justamente quem chega sem ela"""
    return f'"{v}"' in re.sub(r'(?<!!)\bglobal\("[^"]*","[^"]*",0\)|!global\("[^"]*","[^"]*",[1-9]\d*\)', "", cond.lower().replace(" ", ""))


def chega_sem(c, fala, sem, perguntadas):
    """da para estar nesta fala, vindo de uma entrada da conversa, sem ter passado por resposta que poe uma das marcas de `sem`? Entrada que ja pergunta por uma das `perguntadas` nao conta"""
    vem = collections.defaultdict(set)
    for i, (_, _, rs) in enumerate(c):
        for r in rs:
            if not r["fim"] and not (marcas(r) & sem) and not any(pergunta(r["cond"], v) for v in perguntadas):
                vem[r["fala"]].add(i)
    visto, pilha = set(), [fala]
    while pilha:
        i = pilha.pop()
        if i in visto or i >= len(c):
            continue
        visto.add(i)
        cf = c[i][1].lower()
        if any(pergunta(cf, v) for v in perguntadas):
            continue
        if cf.strip() and cf.strip() != "false()":
            return True
        pilha += vem[i]
    return False


def faltas(c, lida=None, fora=None):
    """[(fala, resposta, [marcas])]: o que a resposta irma poe e esta nao, quando se chega nela sem a marca
    lida(variavel) = alguem de fora desta conversa pergunta por ela; fora(variavel) = outro arquivo tambem a poe. Sem elas, so o diario conta com certeza"""
    junto, g, irmas = collections.defaultdict(set), collections.defaultdict(list), collections.defaultdict(list)
    for i, (_, cf, rs) in enumerate(c):
        for k, r in enumerate(rs):
            m = marcas(r)
            for x in m:
                junto[x] |= {y[2] for y in m if y[0] != "diario"}  # a marca que acompanha a anotacao: quem pergunta por ela ja sabe se anotou
                if x[0] != "diario":
                    irmas[x].append((i, k, r, m))
            if not r["fim"]:
                g[r["dlg"], r["fala"]].append((i, k, r, m))
    out = collections.defaultdict(set)
    # marca de apresentacao: TODAS as respostas de uma fala a poem. Ela diz "ja nos falamos", e quem chega por fala de retorno ja a tem
    conheceu = set().union(*(set.intersection(*(marcas(r) for r in rs)) for _, _, rs in c if len(rs) > 1))

    def julga(i, k, r, x):
        if x[0] != "diario" and (x[3] == 0 or (fora and fora(x[2])) or (lida and not lida(x[2]))):
            return
        if x in conheceu or (x[0] != "diario" and any(y[0] != "diario" and y[2] == x[2] for y in marcas(r))):  # a mesma variavel com outro valor e escolha, nao falta
            return
        per = junto[x] if x[0] == "diario" else {x[2]}
        if not any(pergunta(r["cond"], p) for p in per) and chega_sem(c, i, {x}, per):
            out[i, k].add(x)
    for v in g.values():
        for x in set().union(*(m for *_, m in v)):
            com, sem = [r for *_, r, m in v if x in m], [(i, k, r) for i, k, r, m in v if x not in m]
            for i, k, r in sem:
                if len(sem) < len(com) or (r["texto"] is not None and any(r["texto"] == y["texto"] for y in com)):
                    julga(i, k, r, x)
    for v in irmas.values():  # a mesma marca posta aqui e ali, e so ali com a anotacao
        for x in {x for *_, m in v for x in m if x[0] == "diario"}:
            sem = [(i, k, r) for i, k, r, m in v if not any(y[0] == "diario" for y in m)]
            if 2 * len(sem) <= len(v):
                for i, k, r in sem:
                    julga(i, k, r, x)
    return sorted((i, k, sorted(f, key=str)) for (i, k), f in out.items())


def recuos(c):
    """[(fala, resposta, marca, valor posto, maior da conversa)]"""
    maior = collections.defaultdict(int)
    todos = [(i, k, cf, r, m) for i, (_, cf, rs) in enumerate(c) for k, r in enumerate(rs) for m in marcas(r) if m[0] == "setglobal"]
    for *_, m in todos:
        maior[m[1:3]] = max(maior[m[1:3]], m[3])
    return [(i, k, m[2], m[3], maior[m[1:3]]) for i, k, cf, r, m in todos if 0 < m[3] < maior[m[1:3]] and f'"{m[2]}"' not in (cf + r["cond"]).lower()]


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if not a or a[0].startswith("-"):
        print(__doc__)
        return 2
    from lojas_itens import Leitor
    l = Leitor(Path(a[0]))
    motivos = json.loads(MOTIVOS.read_text()) if MOTIVOS.exists() else {}
    todas = {n: conversa(l.ler(n, "dlg")) for n in l.nomes("dlg")}
    le, poe = collections.defaultdict(set), collections.defaultdict(set)
    for n, c in todas.items():
        for _, cf, rs in c:
            for v in re.findall(r'"([^"]+)"', " ".join([cf] + [r["cond"] for r in rs]).lower()):
                le[v].add(n)
            for r in rs:
                for m in marcas(r):
                    if m[0] != "diario":
                        poe[m[2]].add(n)
    for n in l.nomes("bcs"):
        t = l.ler(n, "bcs").decode("latin-1").lower()
        for marca, onde in (("tr\n", le), ("ac\n", poe)):  # os blocos abrem e fecham com a mesma linha: os pedacos impares sao o miolo
            for v in re.findall(r'"([^"\n]{7,})"', "\n".join(t.split(marca)[1::2])):
                onde[v[6:]].add(n + ".bcs")  # a area vem colada na frente, em seis letras (GLOBAL, MYAREA, LOCALS, AR1000)
    ruim = lidos = total = 0
    so = tuple(a[a.index("--so") + 1].split(",")) if "--so" in a else ("",)
    for n, c in todas.items():
        if not n.startswith(so):
            continue
        total += bool(c)
        achados = [(i, k, "falta " + ", ".join(map(nome, f))) for i, k, f in faltas(c, lambda v: le[v] - {n}, None if "--todas" in a else lambda v: poe[v] - {n})]
        if "--recua" in a:
            achados += [(i, k, f"recua {v} para {x}, e a conversa chega a {y}") for i, k, v, x, y in recuos(c)]
        for i, k, o in achados:
            if f"{n}:{i}.{k}" in motivos:
                lidos += 1
                continue
            ruim += 1
            if "--lista" in a:
                print(f"{n}:{i}.{k}\t{o}\t{l.txt(c[i][2][k]['texto'])[:90] if c[i][2][k]['texto'] is not None else '(sem resposta)'}")
    print(f"{total} conversas; {ruim} respostas a ler, {lidos} ja lidas com motivo")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""conta_do_mau.py - P331: quanto as conversas de cada jogo da saga pagam ao bom, ao neutro e ao mau: experiencia, ouro e itens (so le; 30/12/2026)

Usa o grafo e as portas do portas_do_mau.py. Tres condutas:
  bom     reputacao 18; nunca pega a resposta que baixa a reputacao
  neutro  reputacao 10; pega a que paga mais
  mau     reputacao 1;  onde a conversa oferece os dois lados, pega o que baixa a reputacao; onde so ha um, aceita o que pagam
Em cada conversa, de cada fala por onde ela pode comecar, segue o caminho que mais paga (experiencia por pessoa + ouro + preco dos itens: a soma e convencao nossa, so para escolher o caminho). O mesmo pagamento na mesma conversa
conta uma vez, e o que foi recusado naquele caminho nao volta por outra entrada. Cada conversa pertence ao primeiro jogo que a alcanca.
Experiencia: a da equipe vale um sexto por pessoa; AddXP2DA le a xplist.2da ("P_" = da equipe inteira).
LIMITES: nao conta o que se saqueia ou se ganha matando, nem o que um roteiro paga depois por uma marca (os que perguntam reputacao ou alinhamento saem numa lista a parte). E teto do que se pode receber, nao uma partida.
Preco nas lojas: repmodst.2da, na reputacao de cada um.
Uso: python3 texto_do_jogo.py JOGO PASTA (25 s) e depois  python3 conta_do_mau.py JOGO PASTA [--md docs/CONTA-DO-MAU.md]     ~1 min
Saida 0 = na saga inteira o mau recebe pelo menos PISO do que recebe o bom, em experiencia e em ouro com itens, e nao paga nas lojas mais que o neutro; 1 = ficou atras; 2 = nao deu para ler
O jogo em que ele fica atras sai escrito, mas so a soma reprova (o pedido e o total). Marlowe, no Trono: entregar a Malla ao lich paga 6.000 e salvar 15.000; e do original, sem fonte publica que mude, e fica.
"""
import argparse
import re
import struct
import sys
from multiprocessing import get_context
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portas_do_mau as pm  # noqa: E402
from balanco_armas import JOGOS, alcance  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

CONDUTAS = {"bom": "bom18", "neutro": "neutro10", "mau": "mau1"}
PISO = .95  # a mesma folga da conta da equipe
FUNDO = 40
SEM = "sem lugar achado"
RE_REP, RE_2DA = re.compile(r"ReputationInc\((-?\d+)\)", re.I), re.compile(r'AddXP2DA\("([^"]+)"\)', re.I)


def tabela_xp(txt):
    """{linha: experiencia por pessoa} da xplist.2da: 'P_600' e da equipe inteira"""
    out = {}
    for x in txt.splitlines()[3:]:
        c = x.split()
        if len(c) > 2 and (m := re.fullmatch(r"(P_)?(\d+)", c[2], re.I)):
            out[c[0].lower()] = int(m[2]) / (6 if m[1] else 1)
    return out


def paga(acoes, xps):
    """(experiencia por pessoa, ouro, itens)"""
    x, o, i = pm.ganho(acoes)
    return x + round(sum(xps.get(n.lower(), 0) for n in RE_2DA.findall(acoes))), o, tuple(sorted(n.lower() for n in i))


def lados(g, k, pode):
    """{falas da conversa a partir de k: conjunto de sinais (-1, 1) que ainda se alcancam dali}, com as respostas que o perfil pode dar"""
    vistas, pilha, liga = {k}, [k], {}
    sinal = lambda a: {1 if int(n) > 0 else -1 for n in RE_REP.findall(a) if int(n)}  # noqa: E731
    while pilha:
        f = pilha.pop()
        liga[f] = [(set(sinal(a)), v if v in g and v[0] == k[0] else None) for c, _, a, v in g[f][2] if pode(c)]
        for _, v in liga[f]:
            if v and v not in vistas:
                vistas.add(v)
                pilha.append(v)
    s, mudou = {f: set() for f in vistas}, True
    while mudou:
        mudou = False
        for f, rs in liga.items():
            novo = set().union(*(a | (s[v] if v else set()) for a, v in rs)) if rs else set()
            if novo - s[f]:
                s[f] |= novo
                mudou = True
    return s, sinal


def serve(rs, conduta, s, sinal):
    """as respostas que a conduta aceita, de [(i, acoes, destino)]"""
    def alcance_de(r):
        return sinal(r[1]) | s.get(r[2], set())
    if conduta == "bom":
        return [r for r in rs if -1 not in sinal(r[1])]
    if conduta == "mau" and any(-1 in alcance_de(r) for r in rs):
        return [r for r in rs if -1 in alcance_de(r) or 1 not in alcance_de(r)]
    return rs


def conversa(g, entradas, pode, conduta, xps, preco):
    """[pagamento] que a conduta recebe numa conversa inteira. entradas: falas por onde ela pode comecar"""
    ja, fora, recebe = set(), set(), []
    for k in entradas:
        s, sinal = lados(g, k, pode)
        memo = {}

        def melhor(f, trilha):
            if f in memo:
                return memo[f]
            rs = serve([(i, a, v if v in s else None) for i, (c, _, a, v) in enumerate(g[f][2]) if pode(c)], conduta, s, sinal)
            topo = (0, ())
            for i, a, v in rs:
                p = paga(a, xps)
                novo = any(p) and p not in ja and p not in fora
                vale = p[0] + p[1] + sum(preco(n) for n in p[2]) if novo else 0
                resto = (0, ())
                if v and v not in trilha and len(trilha) < FUNDO:
                    resto = melhor(v, trilha | {v})
                if vale + resto[0] > topo[0]:
                    topo = vale + resto[0], ((f, i, p if novo else None), *resto[1])
            memo[f] = topo  # conversa em circulo: a volta conta como fim
            return topo
        _, caminho = melhor(k, frozenset({k}))
        pegos = [p for _, _, p in caminho if p]
        for f, i, _ in caminho:
            fora |= {p for n, (_, _, a, _) in enumerate(g[f][2]) if n != i and any(p := paga(a, xps))} - set(pegos)
        for p in dict.fromkeys(pegos):
            ja.add(p)
            recebe.append(p)
    return recebe


_D = None


def _conta(conduta):
    g, fechadas, xps, precos = _D
    perfil, fech, memo = pm.PERFIS[CONDUTAS[conduta]], fechadas[conduta], {}

    def pode(c):
        if c not in memo:
            memo[c] = pm.pode(c, perfil, fech)
        return memo[c]
    interessa = {c for (c, _), v in g.items() for _, _, a, _ in v[2] if any(paga(a, xps))}
    portas = {}
    for k, (cond, _, _) in g.items():
        if k[0] in interessa and cond and pode(cond):
            portas.setdefault(k[0], []).append(k)
    return {c: conversa(g, ks, pode, conduta, xps, lambda n: precos.get(n, 0)) for c, ks in portas.items()}


def precos_de(l, g):
    """{item: preco de tabela} dos que alguma conversa entrega"""
    out = {}
    for n in {i.lower() for v in g.values() for _, _, a, _ in v[2] for i in pm.ganho(a)[2]}:
        d = l.ler(n, "itm")
        out[n] = struct.unpack_from("<I", d, 0x34)[0] if len(d) > 0x38 else 0
    return out


def somar(contas, lugar, precos):
    """{jogo: {conduta: [experiencia, ouro, preco dos itens, itens]}}"""
    t = {j: {c: [0, 0, 0, 0] for c in CONDUTAS} for j in (*JOGOS, SEM)}
    for c, x in contas.items():
        for conv, ps in x.items():
            v = t[lugar.get(conv, SEM)][c]
            for xp, ouro, itens in ps:
                v[0] += xp
                v[1] += ouro
                v[2] += sum(precos.get(i, 0) for i in itens)
                v[3] += len(itens)
    return t


TUDO = "a saga inteira"


def reprova(ruins, loja):
    """so a soma e o preco da loja reprovam"""
    return any(j == TUDO for j, _, _ in ruins) or not loja or loja["mau"] > loja["neutro"]


def atras(t):
    """[(jogo, medida, parte)] em que o mau recebe menos de PISO do bom"""
    todos = {c: [sum(v[c][i] for v in t.values()) for i in range(4)] for c in CONDUTAS}
    out = []
    for j, v in [*t.items(), (TUDO, todos)]:
        for nome, f in (("experiencia", lambda x: x[0]), ("ouro e itens", lambda x: x[1] + x[2])):
            if f(v["bom"]) and f(v["mau"]) < PISO * f(v["bom"]):
                out.append((j, nome, f(v["mau"]) / f(v["bom"])))
    return out, todos


def precos_da_loja(txt):
    r = [x.split() for x in txt.splitlines()[2:] if x.split()]
    return {c: int(r[1][1 + r[0].index(str(pm.PERFIS[p][1]))]) for c, p in CONDUTAS.items()} if len(r) > 1 else {}


def diferencas(contas, lugar, precos):
    """[(jogo, conversa, {conduta: (experiencia, ouro, itens)})] onde o mau e o bom nao recebem o mesmo"""
    out = []
    for conv in sorted(set().union(*contas.values())):
        v = {c: (sum(p[0] for p in x.get(conv, ())), sum(p[1] for p in x.get(conv, ())), sorted(i for p in x.get(conv, ()) for i in p[2])) for c, x in contas.items()}
        if v["bom"] != v["mau"]:
            out.append((lugar.get(conv, SEM), conv, v))
    peso = lambda x: x[0] + x[1] + sum(precos.get(i, 0) for i in x[2])  # noqa: E731
    return sorted(out, key=lambda x: peso(x[2]["mau"]) - peso(x[2]["bom"]))


def documento(t, todos, ruins, dif, loja, rot):
    n = lambda x: f"{x:,}".replace(",", ".")  # noqa: E731
    s = ["# Quanto a saga paga ao bom, ao neutro e ao mau (P331)", "", "Gerado por `ferramentas/conta_do_mau.py` (não editar a mão). Só o que as conversas entregam; as condutas e os limites estão no cabeçalho do programa.",
         "Experiência por pessoa, equipe de 6. O valor dos itens é o preço de tabela.", "", "| Jogo | Conduta | Experiência | Ouro | Itens | Valor dos itens |", "|---|---|---|---|---|---|"]
    for j, v in [*t.items(), ("**A saga inteira**", todos)]:
        s += [f"| {j} | {c} | {n(x[0])} | {n(x[1])} | {x[3]} | {n(x[2])} |" for c, x in v.items() if any(any(y) for y in v.values())]
    s += ["", "## Onde o mau fica atrás", ""] + ([f"- {j}: {m}, {p:.1%} do que o bom recebe." for j, m, p in ruins] or ["Em lugar nenhum."])
    if loja:
        s += ["", "## Preço nas lojas", "", "Por cento do preço normal, na reputação de cada um: " + ", ".join(f"{c} {v}" for c, v in loja.items()) + "."]
    s += ["", f"## Conversas que pagam diferente: {len(dif)}", "", "Da que mais prejudica o mau à que mais o favorece.", "", "| Jogo | Conversa | Bom: exp. | ouro | itens | Mau: exp. | ouro | itens |", "|---|---|---|---|---|---|---|---|"]
    s += [f"| {j} | {c} | " + " | ".join(f"{v[q][0]} | {v[q][1]} | {', '.join(v[q][2])}" for q in ("bom", "mau")) + " |" for j, c, v in dif]
    s += ["", f"## Roteiros que pagam só a um lado: {len(rot)}", "", "| Roteiro | Bloco | Só para | Fechado a | Experiência | Ouro | Itens |", "|---|---|---|---|---|---|---|"]
    s += [f"| {r['roteiro']} | {r['bloco']} | {r['de']} | {r['para']} | {p[0]} | {p[1]} | {', '.join(p[2])} |" for r, p in rot]
    return "\n".join(s) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    global _D
    with open(o.pasta / "dlg.txt", encoding="utf-8", errors="replace") as f:
        g = pm.ler(f)
    if not g:
        print("nao li conversa nenhuma")
        return 2
    l = Leitor(o.jogo)
    xps, precos = tabela_xp(l.ler("xplist", "2da").decode("latin-1")), precos_de(l, g)
    _, al = pm.portas(g, o.pasta)
    _D = g, {c: al[p][2] for c, p in CONDUTAS.items()}, xps, precos
    with get_context("fork").Pool(3) as fila:
        contas = dict(zip(CONDUTAS, fila.map(_conta, CONDUTAS)))
    lugar = {}
    for j, x in alcance(l).items():
        for d in x["dlg"]:
            lugar.setdefault(d, j)
    t = somar(contas, lugar, precos)
    ruins, todos = atras(t)
    rot = [(r, p) for r in pm.roteiros(o.pasta) if any(p := paga(" ".join(r["acoes"]), xps))]
    loja = precos_da_loja(l.ler("repmodst", "2da").decode("latin-1"))
    doc = documento(t, todos, ruins, diferencas(contas, lugar, precos), loja, rot)
    if o.md:
        o.md.write_text(doc, encoding="utf-8")
    print(doc.partition("## Conversas que pagam")[0])
    return int(reprova(ruins, loja))


if __name__ == "__main__":
    sys.exit(main())

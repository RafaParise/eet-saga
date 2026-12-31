#!/usr/bin/env python3
"""arma_que_fere.py - P314: com qualquer classe e qualquer pericia de arma, ha arma que fere todo inimigo de cada jogo da saga? (so le; univo-core, 30/12/2026)

INIMIGO: toda ficha com experiencia que uma area do jogo poe ou cria (o grafo do origem_dos_itens.py); o que so vem de conversa de companheiro (ela anda por todos os jogos), magia ou item vai a parte; "hostil" = ja nasce inimiga, "vira" = nasce neutra e so luta se o roteiro ou o jogador quiser. O que o defende da arma: a resistencia a corte, pancada, ponta e projetil (ficha mais o que veste) e a imunidade a arma (efeito 120: por encanto, magica,
         comum, prata, ferro frio, duas maos), da ficha e do que veste. Resistencia de elemento tambem: arma que da fogo fere quem aguenta o corte.
ARMA:    a que se alcanca ate aquele jogo: BG1 > SoD > BG2 > ToB; no Vale entra o caminho ate ele (IWD1 depois do BG1, IWD2 depois do BG2). As do Vale NAO contam para os outros, porque a viagem e opcional.
         Arco, besta e funda precisam da municao, e e o encanto DELA que conta. Classe pela trava do item, e so pericia que a classe treina (weapprof.2da).
FERE:    o golpe passa da imunidade e tira algo: o tipo dele com menos de 100% de resistencia, ou um elemento com menos de 100%.
NAO VE:  protecao que o inimigo LANCA (Protecao contra Armas Magicas: passa), quantas armas ha para a equipe, se o golpe acerta, imortalidade de roteiro.
Uso: python3 arma_que_fere.py JOGO [--md ARQ] [--json ARQ]     (~40 s)
OBRIGATORIO: quem algum bloco que move a historia espera ver morto (gatilhos_chefes.py da EET: capitulo, cena, tela de texto, fim). E lista larga: cena de missao opcional entra. Quem morre e so abre porta fica de fora.
Saida 0 = toda dupla de classe e pericia fere todo inimigo obrigatorio que nasce hostil; 1 = ha obrigatorio que alguma dupla nao fere; 2 = falta dado
"""
import argparse
import json
import os
import struct
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

from armas_de_longe import Leitor, alcance, efeitos
from balanco_armas import PERICIAS
from origem_dos_itens import Grafo

CAMINHO = {"BG1": ("BG1",), "Dragonspear": ("BG1", "Dragonspear"), "BG2": ("BG1", "Dragonspear", "BG2"), "Trono de Bhaal": ("BG1", "Dragonspear", "BG2", "Trono de Bhaal"),
           "Icewind Dale 1": ("BG1", "Icewind Dale 1"), "Icewind Dale 2": ("BG1", "Dragonspear", "BG2", "Icewind Dale 2")}
NO_GRAFO = {"Dragonspear": "SoD", "Trono de Bhaal": "ToB", "Icewind Dale 1": "IWD1", "Icewind Dale 2": "IWD2"}
COLUNA = {"guerreiro": "fighter", "patrulheiro": "ranger", "paladino": "paladin", "clerigo": "cleric", "druida": "druid", "mago": "mage", "ladrao": "thief", "bardo": "bard", "monge": "monk"}
CLASSES = {"guerreiro": 0x800, "patrulheiro": 0x200000, "paladino": 0x100000, "clerigo": 0x80, "druida": 0x40000000, "mago": 0x40000, "ladrao": 0x400000, "bardo": 0x40, "monge": 0x20000000}
TIPOS = {1: ("perf",), 2: ("esm",), 3: ("corte",), 4: ("dist",), 5: ("esm",), 6: ("perf", "esm"), 7: ("perf", "corte"), 8: ("esm", "corte"), 9: ("dist", "esm")}
ELEMENTO = {0x0: "esm", 0x1: "acido", 0x2: "frio", 0x4: "raio", 0x8: "fogo", 0x10: "perf", 0x20: "veneno", 0x40: "magia", 0x80: "dist", 0x100: "corte", 0x200: "fogo magico", 0x400: "frio magico"}
HISTORIA = {"invulner"}  # o item que o jogo poe em quem nao pode morrer ainda, e o roteiro tira (o coracao do Yaga-Shura): mede-se sem ele, e diz-se quem o usa
RES_ELEM = {"corte": (0x60, 86), "esm": (0x61, 87), "perf": (0x62, 88), "dist": (0x63, 89), "fogo": (0x59, 30), "frio": (0x5A, 28), "raio": (0x5B, 29), "acido": (0x5C, 27), "fogo magico": (0x5E, 84), "frio magico": (0x5F, 85)}
MUNICAO = {5: "arco", 0x1F: "besta", 0x0E: "funda"}
LANCADOR = {103: 0x1F, 104: 5, 105: 5, 107: 0x0E}
DUAS, MALDITA, MAGICA, PRATA, FERRO = 0x2, 0x10, 0x40, 0x100, 0x200


def barra(tipo, valor, arma):
    """o efeito 120 (tipo, encanto maximo) barra esta arma? arma = {enc, flags}"""
    f = arma["flags"]
    mag, prata = bool(f & MAGICA) or arma["enc"] > 0, bool(f & PRATA)
    return {0: arma["enc"] <= valor, 1: mag, 2: not mag, 3: prata, 4: not prata, 5: not prata and not mag, 6: bool(f & DUAS), 7: not f & DUAS, 8: bool(f & MALDITA), 9: not f & MALDITA, 10: bool(f & FERRO),
            11: not f & FERRO}.get(tipo, False)


def fere(golpe, alvo):
    return not any(barra(t, v, golpe) for t, v in alvo["imune"]) and any(alvo["res"].get(t, 0) < 100 for t in golpe["tipos"])


def golpes(d):
    """[(distancia?, tipos de dano)] de cada uso de arma do item: 1 de perto, 2 arremesso ou municao, 4 lancador"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    oe = struct.unpack_from("<I", d, 0x6A)[0]
    for k in range(n):
        p = o + 0x38 * k
        if p + 0x38 > len(d) or d[p] not in (1, 2, 4):
            continue
        tipo = struct.unpack_from("<H", d, p + 0x1C)[0]
        q, i = struct.unpack_from("<HH", d, p + 0x1E)
        extra = {ELEMENTO[p2 >> 16] for op, p1, p2, *_ in efeitos(d, oe + 0x30 * i, q) if op == 12 and p2 >> 16 in ELEMENTO}
        yield d[p], set(TIPOS.get(tipo, ())) | extra


def ler_arma(d):
    flags, trava = struct.unpack_from("<I", d, 0x18)[0], struct.unpack_from("<I", d, 0x1E)[0]
    return {"cat": struct.unpack_from("<H", d, 0x1C)[0], "per": d[0x31], "enc": struct.unpack_from("<I", d, 0x60)[0], "flags": flags, "trava": trava, "golpes": list(golpes(d))}


def treina(texto):
    """{classe: {pericia}} da weapprof.2da"""
    ls = texto.lower().splitlines()[2:]
    col = ls[0].split()
    linhas = [c for z in ls[1:] if len(c := z.split()) > 4 and c[1].isdigit()]
    return {c: {int(z[1]) for z in linhas if (k := col.index(n) + 1 if n in col else 0) and k < len(z) and z[k].isdigit() and int(z[k]) > 0} for c, n in COLUNA.items()}


def armas(l, nomes, sabe):
    """{(classe, pericia): [golpe]}, um golpe por jeito diferente de ferir"""
    lidas = []
    for n in sorted(nomes):
        d = l.ler(n, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72 and struct.unpack_from("<I", d, 0x18)[0] & 4:
            lidas.append((n, ler_arma(d)))
    r = defaultdict(dict)
    for c, bit in CLASSES.items():
        tiros = defaultdict(list)
        for n, a in lidas:
            if a["cat"] in MUNICAO and not a["trava"] & bit:
                tiros[a["cat"]] += [{"enc": a["enc"], "flags": a["flags"], "tipos": frozenset(t), "arma": n} for g, t in a["golpes"] if t]
        for n, a in lidas:
            if a["per"] not in PERICIAS or a["per"] not in sabe[c] or a["trava"] & bit or a["cat"] in MUNICAO:
                continue
            for g, t in a["golpes"]:
                usa = [{**x, "flags": x["flags"] | a["flags"] & DUAS} for x in tiros[LANCADOR.get(a["per"], 0)]] if g == 4 else [{"enc": a["enc"], "flags": a["flags"], "tipos": frozenset(t), "arma": n}] if t else []
                for x in usa:
                    r[c, PERICIAS[a["per"]]].setdefault((x["enc"], x["flags"] & 0x352, x["tipos"]), x)
    return {k: sorted(v.values(), key=lambda x: -x["enc"]) for k, v in r.items()}


def efeitos_da_ficha(d):
    o, n = struct.unpack_from("<II", d, 0x2C4)
    if not d[0x33]:
        yield from ((op, p1, p2) for op, p1, p2, *_ in efeitos(d, o, n))
        return
    for k in range(n):
        p = o + 0x108 * k
        if p + 0x20 <= len(d):
            yield struct.unpack_from("<I", d, p + 8)[0], *struct.unpack_from("<iI", d, p + 0x14)


def veste(l, d, cache):
    """os efeitos do que o inimigo tem no corpo e nas quatro armas (nao na mochila). A arma so vale na mao, mas ele troca de arma no meio da luta: conta como se valesse sempre (31/12: a segunda do Belhifet de Dragonspear barra ate +2)"""
    ps, pi = struct.unpack_from("<II", d, 0x2B8)
    for s in [*range(0, 13), *range(17, 21), 38]:
        if ps + 2 * s + 2 > len(d) or (k := struct.unpack_from("<h", d, ps + 2 * s)[0]) < 0 or pi + 20 * k + 8 > len(d):
            continue
        n = d[pi + 20 * k:pi + 20 * k + 8].split(b"\0")[0].decode("latin-1").lower()
        if n not in cache:
            b = l.ler(n, "itm")
            cache[n] = [(op, p1, p2) for op, p1, p2, *_ in efeitos(b, struct.unpack_from("<I", b, 0x6A)[0] + 0x30 * struct.unpack_from("<H", b, 0x6E)[0], struct.unpack_from("<H", b, 0x70)[0])] if len(b) >= 0x72 else []
        yield from [("historia", 0, 0)] if n in HISTORIA else cache[n]


def inimigos(l, nomes, c2):
    r = {}
    for n in nomes:
        d = l.ler(n, "cre")
        if d[:8] != b"CRE V1.0" or not struct.unpack_from("<I", d, 0x14)[0]:
            continue
        ef = [*efeitos_da_ficha(d), *veste(l, d, c2)]
        re = {}
        for t, (p, op) in RES_ELEM.items():
            v = struct.unpack_from("<b", d, p)[0]
            for o, p1, p2 in ef:
                if o == op:
                    v = p1 if p2 == 1 else v + p1
            re[t] = max(-100, min(100, v)) if t in ("corte", "esm", "perf", "dist") else v
        r[n] = {"nome": l.txt(struct.unpack_from("<i", d, 8)[0]) or n, "interno": d[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower(), "hostil": d[0x270] >= 200, "historia": any(o == "historia" for o, *_ in ef), "xp": struct.unpack_from("<I", d, 0x14)[0], "res": re, "imune": sorted({(p2, p1) for o, p1, p2 in ef if o == 120})}
    return r


def comecar_obrigatorios(jogo, pasta):
    """o levantamento da EET num processo a parte: em paralelo, e porque la ha outro armas_de_longe.py"""
    f = os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas")
    return subprocess.Popen([sys.executable, "gatilhos_chefes.py", str(jogo.resolve()), "--json", f"{pasta}/g.json"], cwd=f, stdout=subprocess.DEVNULL)


def obrigatorios(gatilhos):
    """nomes internos de quem a historia espera ver morto"""
    return {str(q).lower() for g in gatilhos for q in [*g.get("mortes", ()), *g.get("por_variavel", ())]}


def medir(jogo):
    pasta = tempfile.TemporaryDirectory()
    p = comecar_obrigatorios(jogo, pasta.name)
    l = Leitor(jogo)
    alc, c2, sai, total, sabe, presos = alcance(l), {}, [], {}, treina(l.ler("weapprof", "2da").decode("latin-1")), defaultdict(set)
    g = Grafo(l)
    g.montar().andar()
    p.wait(300)
    lido = json.loads(Path(pasta.name, "g.json").read_text(encoding="utf-8"))
    deve, quantos = obrigatorios(lido if isinstance(lido, list) else lido["gatilhos"]), {}
    for j, antes in CAMINHO.items():
        arsenal, alvos = armas(l, set().union(*(alc[a]["itm"] for a in antes)), sabe), inimigos(l, sorted(n for (t, n), js in g.chega.items() if t == "cre" and NO_GRAFO.get(j, j) in js), c2)
        total[j] = (len(alvos), len(arsenal))
        quantos[j] = sum(a["interno"] in deve for a in alvos.values())
        for n, a in alvos.items():
            if a["historia"]:
                presos[j].add(a["nome"])
            nao = sorted(k for k, gs in arsenal.items() if not any(fere(g, a) for g in gs))
            if nao:
                sai.append({"jogo": j, "ficha": n, **a, "nao": nao, "deve": a["interno"] in deve, "de": len(arsenal), "chamado": any(t in ("itm", "spl") or t == "dlg" and q in g.de_companheiro for t, q in g.caminho(("cre", n), NO_GRAFO.get(j, j)))})
    return total, sai, presos, quantos


def defesa(x):
    q = {0: "imune a encanto ate +{}", 1: "imune a magica", 2: "imune a comum", 3: "imune a prata", 4: "so prata", 5: "so prata ou magica", 6: "imune a duas maos", 7: "so duas maos", 10: "imune a ferro frio", 11: "so ferro frio"}
    return "; ".join([q.get(t, f"imune tipo {t}").format(v) for t, v in x["imune"]] + [f"{t} {v}%" for t, v in x["res"].items() if v >= 100 and t in ("corte", "esm", "perf", "dist")])


def por_pericia(nao):
    d = defaultdict(list)
    for c, p in nao:
        d[p].append(c)
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    o = ap.parse_args(argv)
    total, sai, presos, quantos = medir(o.jogo)
    if not all(a and b for a, b in total.values()) or not all(quantos[j] for j in ("BG1", "BG2", "Trono de Bhaal")):
        print("SEM PROVA: jogo sem inimigo ou sem arma lida", total)
        return 2
    m = ["# Arma que fere todo inimigo, por classe e perícia (P314)", "", "Gerado por `arma_que_fere.py JOGO --md`. Não editar à mão. Conta feita nos arquivos, não partida.", "", "| Jogo | Inimigos | Obrigatórios | Duplas de classe e perícia | Inimigos que alguma dupla não fere | Obrigatórios e hostis que alguma dupla não fere |", "|---|---|---|---|---|---|"]
    m += [f"| {j} | {a} | {quantos[j]} | {b} | {sum(x['jogo'] == j for x in sai)} | {sum(x['jogo'] == j and x['deve'] and x['hostil'] and not x['chamado'] for x in sai)} |" for j, (a, b) in total.items()]
    grupos = defaultdict(list)
    for x in sai:
        grupos[x["jogo"], x["nome"], defesa(x), tuple(x["nao"]), x["hostil"] and not x["chamado"], x["deve"]].append(x)
    partes = {"Hostil que alguma dupla não fere": [], "Hostil que arma nenhuma fere": [], "Nasce neutro, ou só vem de magia, item ou conversa de companheiro: só importa se virar inimigo": []}
    for (j, nome, defe, nao, host, deve), xs in sorted(grupos.items(), key=lambda z: (list(CAMINHO).index(z[0][0]), -len(z[0][3]), z[0][1])):
        q = "TODAS" if len(nao) == xs[0]["de"] else "; ".join(f"{p}: {', '.join(c)}" for p, c in sorted(por_pericia(nao).items()))
        partes[list(partes)[2 if not host else int(q == "TODAS")]].append(f"| {'**obrigatório** ' if deve else ''}{j} | {nome} | {', '.join(x['ficha'] for x in xs[:4])}{' e mais ' + str(len(xs) - 4) if len(xs) > 4 else ''} | {defe} | {q} |")
    for t, ls in partes.items():
        m += ["", f"## {t}: {len(ls)}", "", "| Jogo | Inimigo | Fichas | Defesa | Duplas que não ferem |", "|---|---|---|---|---|", *ls]
    m += ["", "## Não morre ainda, por história (item INVULNER; medido sem ele)", ""] + [f"- **{j}:** {', '.join(sorted(v))}" for j, v in presos.items()]
    print("\n".join(m))
    if o.md:
        o.md.write_text("\n".join(m) + "\n", encoding="utf-8")
    if o.json:
        o.json.write_text(json.dumps(sai, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return int(any(x["deve"] and x["hostil"] and not x["chamado"] for x in sai))


if __name__ == "__main__":
    sys.exit(main())

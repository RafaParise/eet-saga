#!/usr/bin/env python3
"""balanco_armas.py - P308 a P314: por pericia e por jogo da saga, que armas se alcancam, e quanto cada tipo de dano perde nos inimigos (so le).

Alcance: da area seguem-se criaturas, conversas, roteiros, lojas e recipientes (nomes entre aspas nas acoes e nos roteiros); so area nao se segue, para um jogo nao vazar no outro.
Arma = item de pericia 89 a 115 (fora os estilos) que se larga. Encanto = 0x60. Dano = media dos dados do golpe + bonus + dano extra (efeito 12) vezes a chance.
Resistencia = ficha + o que a criatura veste (efeitos 86 a 89). Inimigo = lealdade 200 ou mais, com experiencia.
Uso: python3 ferramentas/balanco_armas.py JOGO [--bases | --armas [PERICIA] | --resistencias [--lista TIPO] | --piso [--mais 'JOGO=arq,arq;...'] | --json ARQ]   (~40 s)
"""
import argparse
import collections
import json
import re
import statistics
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arremesso_variantes import JOGOS, jogo_da_area  # noqa: E402
from dado_grande import e_grande, ganho, marcas  # noqa: E402
from itens_orfaos import espalhar  # noqa: E402
from itens_presos import linhas_de_sorteio  # noqa: E402
from lojas_itens import Leitor, ler_sto, res  # noqa: E402

PERICIAS = {89: "bastarda", 90: "longa", 91: "curta", 92: "machado", 93: "duas maos", 94: "katana", 95: "cimitarra/wak/ninja", 96: "adaga", 97: "martelo", 98: "lanca",
            99: "alabarda", 100: "mangual/estrela", 101: "maca", 102: "cajado", 103: "besta", 104: "arco longo", 105: "arco curto", 106: "dardo", 107: "funda", 115: "clava"}
TIPO_DANO = {0: "-", 1: "perf", 2: "esm", 3: "corte", 4: "dist", 5: "punho", 6: "perf/esm", 7: "perf/corte", 8: "esm/corte", 9: "dist esm"}
RES = {"corte": (0x60, 86), "esm": (0x61, 87), "perf": (0x62, 88), "dist": (0x63, 89)}
# roteiros da saga inteira (rodam em todo lugar) e os de loja do Norte: seguidos, levariam as armas de um jogo aos outros
GERAIS = {"baldur", "baldur25", "bdbaldur", "uvnorte", "uvnortc", "k#famrem", "k#famsum"}
ASPAS = re.compile(rb'"([A-Za-z0-9_#\-!~\']{2,8})"')


def efeitos(d, o, n):
    for i in range(n):
        p = o + 0x30 * i
        if p + 0x30 <= len(d):
            op, = struct.unpack_from("<H", d, p)
            p1, p2 = struct.unpack_from("<iI", d, p + 4)
            yield op, p1, p2, d[p + 0x0C], d[p + 0x12], d[p + 0x13], struct.unpack_from("<II", d, p + 0x1C)


def arma(d):
    """dados de um ITM que e arma, ou None"""
    if d[:4] != b"ITM " or len(d) < 0x72 or d[0x31] not in PERICIAS:
        return None
    flags, cat = struct.unpack_from("<IH", d, 0x18)
    enc, o, n, oe, ini, q = struct.unpack_from("<IIHIHH", d, 0x60)
    golpes = []
    for i in range(n):
        p = o + 0x38 * i
        if p + 0x38 > len(d) or d[p] not in (1, 2, 4):
            continue
        thac0, lados = struct.unpack_from("<hB", d, p + 0x14)
        bonus, tipo, nf, k = struct.unpack_from("<hHHH", d, p + 0x1A)
        extra = sum((p1 + a * (b + 1) / 2) * min(100, max(0, c - e + 1)) / 100 for op, p1, _, _, c, e, (a, b) in efeitos(d, oe + 0x30 * k, nf) if op == 12 and p1 >= 0)
        golpes.append({"modo": {1: "corpo", 2: "arremesso", 4: "lancador"}[d[p]], "dado": f"{d[p + 0x18]}d{lados}{bonus:+d}", "tipo": TIPO_DANO.get(tipo, str(tipo)), "vel": d[p + 0x12],
                       "alcance": struct.unpack_from("<H", d, p + 0x0E)[0], "thac0": thac0, "dano": round(d[p + 0x18] * (lados + 1) / 2 + bonus + extra, 1), "efeitos": nf, "forca": struct.unpack_from("<I", d, p + 0x26)[0] & 1})
    if not golpes:
        return None
    return {"pericia": d[0x31], "enc": enc, "duas": bool(flags & 2), "larga": bool(flags & 4), "cat": cat, "peso": struct.unpack_from("<I", d, 0x4C)[0], "vestir": q, "golpes": golpes}


def resistencias(l, d, cache):
    """{tipo: resistencia} da ficha mais o que veste"""
    r = {t: struct.unpack_from("<b", d, p)[0] for t, (p, _) in RES.items()}
    slots, itens = struct.unpack_from("<I", d, 0x2B8)[0], struct.unpack_from("<I", d, 0x2BC)[0]
    por_op = {op: t for t, (_, op) in RES.items()}
    for s in list(range(0, 21)):
        if slots + 2 * s + 2 > len(d) or 9 <= s <= 12:  # armas: so a que estiver na mao, e varia
            continue
        k, = struct.unpack_from("<h", d, slots + 2 * s)
        if k < 0 or itens + 20 * k + 8 > len(d):
            continue
        n = res(d[itens + 20 * k:itens + 20 * k + 8])
        if n not in cache:
            b = l.ler(n, "itm")
            cache[n] = []
            if b[:4] == b"ITM " and len(b) >= 0x72:
                oe, ini, q = struct.unpack_from("<IHH", b, 0x6A)
                cache[n] = [(por_op[op], p1, p2) for op, p1, p2, *_ in efeitos(b, oe + 0x30 * ini, q) if op in por_op]
        for t, p1, p2 in cache[n]:
            r[t] = p1 if p2 == 1 else r[t] + p1
    return {t: max(-100, min(100, v)) for t, v in r.items()}


# acao que poe um item no jogo: (numero no .bcs, qual dos textos dela e o item). Quem so pergunta (HasItem), tira ou destroi nao entrega nada
ENTREGAM = {"createitem": (82, 0), "giveitemcreate": (140, 0), "giveitem": (15, 0), "takeitemreplace": (278, 0), "transformitem": (356, 1), "addstoreitem": (363, 1), "createitemglobal": (256, -1)}
POR_NUMERO = {n: k for n, k in ENTREGAM.values()}
ACAO_BCS, ACAO_DLG, TEXTO = re.compile(rb"AC\r?\n(\d+)OB(.*?)AC\r?\n", re.S), re.compile(rb"(\w+)\((?=([^()]*))"), re.compile(rb'"([^"]*)"')


def entrega(d, e):
    """{item que este roteiro ou conversa poe no jogo}"""
    if e == "bcs":  # os textos da acao vem depois do ultimo objeto, que tambem pode ter nome entre aspas
        q = [(POR_NUMERO[int(m[1])], re.split(rb"OB\r?\n", m[2])[-1]) for m in ACAO_BCS.finditer(d) if int(m[1]) in POR_NUMERO]
    else:
        q = [(ENTREGAM[f][1], m[2]) for m in ACAO_DLG.finditer(d) if (f := m[1].decode("latin-1").lower()) in ENTREGAM]
    out = set()
    for k, texto in q:
        t = TEXTO.findall(texto)
        if e == "bcs" and k == -1:
            t = [x for x in t if x]  # sobra um texto vazio no fim da acao
        if -len(t) <= k < len(t):
            out.add(t[k].decode("latin-1").lower())
    return out - {""}


CENAS = {"startcutscene": 120, "startcutsceneex": 120, "changeaiscript": 60, "setareascript": 352}  # numeros da ACTION.IDS


def cenas(d, e):
    """{cena ou roteiro que este roteiro ou conversa poe para rodar}: a Lilarcor so sai de uma"""
    if e == "bcs":
        return {t[0].decode("latin-1").lower() for m in ACAO_BCS.finditer(d) if int(m[1]) in CENAS.values() and (t := TEXTO.findall(re.split(rb"OB\r?\n", m[2])[-1]))} - {""}
    return {t[0].decode("latin-1").lower() for m in ACAO_DLG.finditer(d) if m[1].decode("latin-1").lower() in CENAS and (t := TEXTO.findall(m[2]))} - {""}


def citados(d, e):
    """{nome entre aspas}, menos os de RemoveStoreItem (362): tirar um item de uma loja nao leva ninguem a ela (o 2920 cita as lojas da saga inteira)"""
    d = ACAO_BCS.sub(lambda m: b"" if int(m[1]) == 362 else m[0], d) if e == "bcs" else re.sub(rb"(?i)RemoveStoreItem\([^)]*\)", b"", d)
    return {x.decode("latin-1").lower() for x in ASPAS.findall(d)}


def roteiros_do_mapa(d):
    """{roteiro de regiao, bau e porta da area}: o cano dos esgotos que devolve a Lilarcor e uma regiao"""
    (o, n), (co, cn), (n2, po) = (struct.unpack_from("<HI", d, 0x5A)[::-1], struct.unpack_from("<IH", d, 0x70), struct.unpack_from("<II", d, 0xA4))
    return {res(d[p:p + 8]) for ini, q, tam, k in ((o, n, 0xC4, 0x7C), (co, cn, 0xC0, 0x48), (po, n2, 0xC8, 0x80)) for p in range(ini + k, ini + k + q * tam, tam)}


def o_que_larga(d, entram=frozenset()):
    """[itens que a equipe pode tirar desta ficha]: o marcado para nao cair (8) fica no corpo, menos o de quem entra na equipe (nome de roteiro no pdialog.2da)"""
    o, q = struct.unpack_from("<II", d, 0x2BC)
    dele = d[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower() in entram
    return [res(d[p:p + 8]) for p in range(o, o + 20 * q, 20) if dele or not d[p + 16] & 8]


def quem_entra(l):
    """{nome de roteiro} dos recrutaveis"""
    return {x.split()[0].lower() for x in l.ler("pdialog", "2da").decode("latin-1").splitlines()[3:] if x.split()}


LOJAS_DE_TESTE = {"test"}  # vende tudo sem fim, so a conversa de depuracao a abre


def alcance(l, sorteio=False):
    """{jogo: {tipo: {nome}}} seguindo os nomes a partir das areas de cada jogo. sorteio=True soma o que so sai do tesouro sorteado: cada bau da UMA das armas da linha, entao e sorte, nao garantia"""
    linhas = linhas_de_sorteio(l) if sorteio else {}
    tem = {e: set(l.nomes(e)) for e in ("itm", "cre", "sto", "dlg", "bcs")}
    tem["sto"] -= LOJAS_DE_TESTE
    tem["cena"] = tem["bcs"] - GERAIS
    reais, entram = set(tem["itm"]), quem_entra(l)
    tem["itm"] |= set(linhas)
    lido = {}

    def filhos(n, e):
        if (n, e) in lido:
            return lido[n, e]
        d, f = b"" if e == "cena" else l.ler(n, e), set()
        if e == "cre" and d[:8] == b"CRE V1.0":
            f |= {(i, "itm") for i in o_que_larga(d, entram)} | {(res(d[0x2CC:0x2D4]), "dlg")}
            f |= {(res(d[p:p + 8]), "bcs") for p in range(0x248, 0x270, 8)}
        elif e == "sto" and d[:8] == b"STORV1.0":
            f |= {(i, "itm") for i, _, _ in ler_sto(d)[2]}
        elif e in ("dlg", "bcs"):
            f |= {(x, t) for x in citados(d, e) for t in ("cre", "sto") if x in tem[t]}
            f |= {(x, "itm") for x in entrega(d, e)} | {(x, "cena") for x in cenas(d, e)}
        elif e == "cena":  # vale pelo que entrega: as criaturas que mostra podem ser de outro jogo
            d = l.ler(n, "bcs")
            f |= {(x, "itm") for x in entrega(d, "bcs")} | {(x, "cena") for x in cenas(d, "bcs")}
        f = set() if n in GERAIS and e == "bcs" else f
        lido[n, e] = {(n, t) for n, t in f if n in tem[t]}
        return lido[n, e]

    out = {}
    por_jogo = collections.defaultdict(list)
    for a in l.nomes("are"):
        por_jogo[jogo_da_area(a)].append(a)
    for j in JOGOS:
        fila = set()
        for a in por_jogo.get(j, ()):
            d = l.ler(a, "are")
            if d[:8] != b"AREAV1.0":
                continue
            o, q = struct.unpack_from("<IH", d, 0x54)
            for k in range(q):
                p = o + 0x110 * k
                fila |= {(res(d[p + 0x80:p + 0x88]), "cre"), (res(d[p + 0x48:p + 0x50]), "dlg")} | {(res(d[x:x + 8]), "bcs") for x in range(p + 0x50, p + 0x80, 8)}
            q, = struct.unpack_from("<H", d, 0x76)
            o, = struct.unpack_from("<I", d, 0x78)
            fila |= {(res(d[o + 20 * k:o + 20 * k + 8]), "itm") for k in range(q)} | {(res(d[0x94:0x9C]), "bcs"), (a, "bcs")}
            fila |= {(n, "bcs") for n in roteiros_do_mapa(d)}
        fila = {(n, t) for n, t in fila if n in tem[t]}
        visto = set(fila)
        while fila:
            novos = set().union(*(filhos(n, t) for n, t in fila if t != "itm")) - visto
            visto |= novos
            fila = novos
        out[j] = {t: {n for n, u in visto if u == t} for t in tem}
        out[j]["itm"] = espalhar(out[j]["itm"], linhas) & reais
    return out


def medir(pasta, sorteio=False):
    l = Leitor(pasta)
    alc, armas, cache, ms = alcance(l, sorteio), {}, {}, marcas()
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if (x := arma(d)) and x["larga"]:
            g, i = struct.unpack_from("<ii", d, 8)
            x["nome"] = l.txt(i) or l.txt(g)
            x["grande"] = ganho(d)
            armas[n] = x
    inimigos = collections.defaultdict(dict)
    for j, t in alc.items():
        for n in t["cre"]:
            d = l.ler(n, "cre")
            if d[:8] == b"CRE V1.0" and d[0x270] >= 200 and struct.unpack_from("<I", d, 0x14)[0]:
                inimigos[j][n] = {"nome": l.txt(struct.unpack_from("<i", d, 8)[0]), "raca": d[0x272], "grande": e_grande(d[0x272], d[0x273], ms), "res": resistencias(l, d, cache)}
    return {"armas": armas, "alcance": {j: sorted(t["itm"] & set(armas)) for j, t in alc.items()}, "inimigos": inimigos}


def por_pericia(m):
    """[(pericia, {jogo: (quantas magicas, maior encanto, melhor dano)})]"""
    out = []
    for p, nome in PERICIAS.items():
        x = {}
        for j in JOGOS:
            v = [m["armas"][n] for n in m["alcance"][j] if m["armas"][n]["pericia"] == p]
            mag = {(a["nome"]) for a in v if a["enc"]}
            x[j] = (len(mag), max((a["enc"] for a in v), default=0), max((g["dano"] for a in v for g in a["golpes"]), default=0))
        out.append((nome, x))
    return out


MIRA = {103, 104, 105, 107}  # besta, arcos e funda: o dano esta na municao
PISO = 0.8


def piso(m, mais=None):
    """[(jogo, piso, {pericia: (nota, quantas magicas)})]: nota = media do dano das 5 melhores armas magicas alcancaveis (com o bonus contra grandes, na proporcao de inimigos grandes do jogo); piso = 80% da mediana das notas das pericias de corpo a corpo e arremesso.
    mais = {jogo: [arquivos]}: simula armas postas naquele jogo"""
    out = []
    for j in JOGOS:
        nomes = set(m["alcance"].get(j, ())) | set((mais or {}).get(j, ()))
        notas, ini = {}, m.get("inimigos", {}).get(j, {}).values()
        parte = sum(bool(i.get("grande")) for i in ini) / len(ini) if ini else 0  # quantos inimigos sao grandes: o bonus do livro (2110) so vale contra eles
        for p, nome in PERICIAS.items():
            v = {}  # o mesmo nome em dois arquivos conta uma vez
            for n in nomes:
                a = m["armas"].get(n)
                if p not in MIRA and a and a["pericia"] == p and a["enc"] and a["larga"]:
                    v[a["nome"]] = max(v.get(a["nome"], 0), max((g["dano"] for g in a["golpes"]), default=0) + a.get("grande", 0) * parte)
            if p not in MIRA:
                notas[nome] = (round(sum(sorted(v.values())[-5:]) / 5, 1), len(v))
        if any(q for _, q in notas.values()):
            out.append((j, round(PISO * statistics.median(x for x, _ in notas.values()), 1), notas))
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", help="pasta do jogo, ou o .json de --json")
    a.add_argument("--bases", action="store_true")
    a.add_argument("--armas", nargs="?", const="")
    a.add_argument("--resistencias", action="store_true")
    a.add_argument("--lista")
    a.add_argument("--json")
    a.add_argument("--sorteio", action="store_true", help="soma as armas que so saem do tesouro sorteado (sorte, nao garantia)")
    a.add_argument("--piso", action="store_true", help="P309: a pericia que fica abaixo do piso em cada jogo; saida 1 se houver")
    a.add_argument("--mais", default="", help="com --piso, simula: 'BG1=uvj412,uvj413;Dragonspear=uvj418'")
    a = a.parse_args(argv)
    m = json.loads(Path(a.jogo).read_text()) if a.jogo.endswith(".json") else medir(a.jogo, a.sorteio)
    if a.json:
        Path(a.json).write_text(json.dumps(m, ensure_ascii=False))
    if a.bases:
        for p, nome in PERICIAS.items():
            v = [(n, x) for n, x in m["armas"].items() if x["pericia"] == p and not x["enc"]]
            for n, x in v:
                print(f"{nome:20}{n:9}{x['nome'][:30]:31}{'2 maos ' if x['duas'] else ''}" + " | ".join(f"{g['modo']} {g['dado']} {g['tipo']} vel {g['vel']} alc {g['alcance']}" for g in x["golpes"]))
    if a.armas is not None and a.armas == "":
        print(f"{'magicas (quantas/maior encanto/maior dano)':22}" + "".join(f"{j[:14]:>17}" for j in JOGOS))
        for nome, x in por_pericia(m):
            print(f"{nome:22}" + "".join("{:>17}".format("{}/+{}/{}".format(*x[j])) for j in JOGOS))
    elif a.armas:
        for j in JOGOS:
            for n in m["alcance"][j]:
                x = m["armas"][n]
                if PERICIAS[x["pericia"]].startswith(a.armas) and x["enc"]:
                    print(f"{j:16}{n:9}+{x['enc']} {x['nome'][:44]:45}" + " | ".join(f"{g['dado']} {g['tipo']} (medio {g['dano']}) thac0 {g['thac0']:+d} ef {g['efeitos']}" for g in x["golpes"]) + f" vestir {x['vestir']}")
    if a.piso:
        mais = {k: v.split(",") for k, _, v in (x.partition("=") for x in a.mais.split(";") if x)}
        if ruins := set(mais) - set(JOGOS) | {i for v in mais.values() for i in v if i not in m["armas"]}:
            raise SystemExit(f"nao conheco: {', '.join(sorted(ruins))}")
        abaixo = 0
        for j, corte, notas in piso(m, mais):
            fracas = {n: x for n, x in notas.items() if x[0] < corte}
            abaixo += len(fracas)
            print(f"{j:16} piso {corte:4} | " + ("; ".join(f"{n} {x} ({q})" for n, (x, q) in sorted(fracas.items(), key=lambda z: z[1])) or "nenhuma abaixo"))
        return int(bool(abaixo))
    if a.resistencias:
        print(f"{'jogo':18}{'inimigos':>9}" + "".join(f"{t + ': media, >=50, >=90':>28}" for t in RES))
        for j in JOGOS:
            v = [i["res"] for i in m["inimigos"].get(j, {}).values()]
            if v:
                print(f"{j:18}{len(v):>9}" + "".join("{:>28}".format(f"{sum(r[t] for r in v) / len(v):.1f}%, {100 * sum(r[t] >= 50 for r in v) / len(v):.0f}%, {100 * sum(r[t] >= 90 for r in v) / len(v):.0f}%") for t in RES))
    if a.lista:
        c = collections.Counter()
        for j in JOGOS:
            for i in m["inimigos"].get(j, {}).values():
                if i["res"][a.lista] >= 50:
                    c[i["nome"], i["res"][a.lista]] += 1
        for (n, r), q in c.most_common(60):
            print(f"{q:4} {r:4}% {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

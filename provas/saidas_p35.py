#!/usr/bin/env python3
"""saidas_p35.py - P35 da EET: cada fala em que alguem SAI da equipe e vai embora ou some tem volta, ou motivo escrito? (so le; 26/12/2026)

Le os dialogos direto do .dlg (sem o WeiDU). Para cada saida: a conversa, a fala, o gatilho que abre o caminho ate ela, se a mesma saida existe no jogo comprado (BG1 com
Dragonspear, BG2, IWD1) e a resposta de saidas_p35.json, por conversa e fala. A resposta guarda a marca das acoes: mudou a saida, o motivo deixa de valer.
Uso: python3 saidas_p35.py [--jogo PASTA] [--md ARQ] [--bruto]       saida 1 = saida sem resposta, resposta que sobrou ou defeito em aberto
"""
import argparse
import hashlib
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

RESPOSTAS = Path(__file__).with_name("saidas_p35.json")
SAI = re.compile(r'(?:ActionOverride\("?([^",()]+)"?,\s*)?LeaveParty\(\)', re.I)


def ler_dlg(d):
    """[(gatilho, [(condicao, acoes, dlg seguinte, fala seguinte)], strref)]"""
    if d[:8] != b"DLG V1.0":
        return []
    ns, os_, nt, ot, ost, nst, ott, ntt, oa, na = struct.unpack_from("<10I", d, 8)

    def textos(o, n):
        return [d[a:a + b].decode("latin-1") for a, b in (struct.unpack_from("<II", d, o + 8 * i) for i in range(n))]
    g, c, a = textos(ost, nst), textos(ott, ntt), textos(oa, na)
    ts = []
    for i in range(nt):
        f, _r, _j, tc, ta = struct.unpack_from("<5I", d, ot + 32 * i)
        prox, est = d[ot + 32 * i + 20:ot + 32 * i + 28].split(b"\0")[0].decode("latin-1").lower(), struct.unpack_from("<I", d, ot + 32 * i + 28)[0]
        ts.append((c[tc] if f & 2 and tc < ntt else "", a[ta] if f & 4 and ta < na else "", "" if f & 8 else prox, est))
    out = []
    for i in range(ns):
        r, pt, n, tg = struct.unpack_from("<4I", d, os_ + 16 * i)
        out.append((g[tg] if tg < nst else "", ts[pt:pt + n], r))
    return out


def limpo(t):
    return re.sub(r"\s+", "", t).lower()


def marca(acoes):
    return hashlib.sha1(limpo(acoes).encode()).hexdigest()[:8]


FORA = re.compile(r"(?<![,\w])(EscapeArea(Destroy)?|DestroySelf)\(", re.I)
LIMBO = re.compile(r'EscapeAreaMove\("\w+",\s*-1,\s*-1', re.I)  # Keldorn: a masmorra do Irenicus sem posicao; so volta se algum roteiro o buscar


def saidas(nome, estados, classe, espera=False):
    """uma por LeaveParty que e vai-embora ou some, na ordem do saidas_da_equipe.py da EET; num dialogo de espera, tambem a de quem ja saiu da equipe e vai embora do jogo"""
    for e, (gat, ts, _r) in enumerate(estados):
        for n, (cond, ac, _p, _s) in enumerate(ts):
            ac = re.sub(r"//[^\n]*", "", ac)
            if "leaveparty" in ac.lower() and (k := classe(re.sub(r"\s*\n\s*", " ", ac))) in ("vai-embora", "some"):
                for s in SAI.finditer(ac):
                    yield dict(dlg=nome, fala=e, resp=n, quem=(s[1] or "").lower(), classe=k, gatilho=gat, cond=cond, acoes=ac)
            elif LIMBO.search(ac) or espera and "leaveparty" not in ac.lower() and FORA.search(ac):
                yield dict(dlg=nome, fala=e, resp=n, quem="", classe="fora", gatilho=gat, cond=cond, acoes=ac)


def de_espera(l):
    """os dialogos que o jogo da a quem saiu da equipe, nas quatro tabelas"""
    out = set()
    for t in ("pdialog", "bgdialog", "25dialog"):
        for x in (l.ler(t, "2da") or b"").decode("latin-1").splitlines()[3:]:
            if len(x.split()) > 2 and "*" not in x.split()[1]:
                out.add(x.split()[1].lower())
    return out


def de_encontro(dlgs, espera):
    """os dialogos em que alguem pode entrar na equipe sem nunca ter saido: a resposta errada tambem manda a pessoa embora (26/12/2026, pela M'Khiin)"""
    return {n for n, es in dlgs.items() if n not in espera and any(re.search(r"(?<!,)JoinParty\(\)", a, re.I) for _g, ts, _r in es for _c, a, _p, _s in ts)}


def entradas(dlgs):
    """{(dlg, fala): {(dlg, fala) de onde se chega}}"""
    out = defaultdict(set)
    for n, es in dlgs.items():
        for i, (_g, ts, _r) in enumerate(es):
            for c, _a, p, s in ts:
                if p and not re.search(r"(?<![\w!])False\(\)", c, re.I):  # resposta desligada nao leva a lugar nenhum
                    out[p, s].add((n, i))
    return out


def raizes(dlgs, chega, alvo):
    """falas que abrem conversa (tem gatilho) de onde se chega ao alvo; vazio = ninguem chega"""
    visto, fila, out = {alvo}, [alvo], []
    while fila:
        n, i = fila.pop()
        if i < len(dlgs.get(n, [])) and dlgs[n][i][0].strip():
            out.append((n, i))
        for x in chega[n, i] - visto:
            visto.add(x)
            fila.append(x)
    return sorted(out)


def carregar(l):
    return {n.lower(): ler_dlg(l.ler(n, "dlg") or b"") for n in l.nomes("dlg")}


def levantar(pasta):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import magias_iguais as g
    sys.path.insert(0, str(g.EET / "ferramentas"))
    from kits_saga import ORIGINAIS
    from lojas_itens import Leitor
    from saidas_da_equipe import classe
    l = Leitor(pasta)
    dlgs, orig, espera = carregar(l), {}, de_espera(l)
    for j, p in ORIGINAIS.items():
        if j != "IWD2":
            o = Leitor(g.EET / p)
            o.over = {}  # so os .bif: o override da pasta do BG1 tem 138 mods
            od = carregar(o)
            conta_o = de_encontro(od, espera)
            orig[j] = Counter(limpo(x["acoes"]) for n, es in od.items() for x in saidas(n, es, classe, n in espera or n in conta_o))
    chega = entradas(dlgs)
    conta = espera | de_encontro(dlgs, espera)
    out = []
    for n in sorted(dlgs):
        for x in saidas(n, dlgs[n], classe, n in conta):
            x["de"] = [j for j in orig if orig[j][limpo(x["acoes"])]]
            x["raiz"] = raizes(dlgs, chega, (n, x["fala"]))
            x["texto"] = " ".join(l.txt(dlgs[n][x["fala"]][2]).split())
            x["porta"] = [" ".join(dlgs[a][b][0].split()) for a, b in x["raiz"]]
            out.append(x)
    return out, l, dlgs


DESLIGADA = re.compile(r"(?<![\w!])False\(\)", re.I)
INFELIZ = re.compile(r"(?<!!)HappinessLT\(Myself,\s*(-?\d+|\w+)\)", re.I)
RESPOSTAS_CERTAS = {"volta": "volta sozinha", "aceita": "fica como está", "fora": "não é recrutável", "eet": "com a EET (1440)"}
DUAS = re.compile(r"\)[ \t]+\w+\(")
LINHA_DUPLA = "duas ações na mesma linha: o motor só faz a primeira"
FALTA = {"conserto": "falta conserto", "suspeita": "suspeita, ver em jogo", "decidir": "a EET decide"}


def felicidade(l):
    """(a menor felicidade que a tabela da, {nome do limite: numero})"""
    t = (l.ler("happy", "2da") or b"").decode("latin-1").splitlines()[3:]
    ids = dict(reversed(x.split()[:2]) for x in (l.ler("happy", "ids") or b"").decode("latin-1").splitlines()[1:] if len(x.split()) > 1)
    return min(int(n) for x in t for n in x.split()[1:]), {k.upper(): int(v) for k, v in ids.items()}


def fechada(x, menor, limites):
    """por que ninguem chega a esta saida, ou vazio"""
    def infeliz(p):
        m = INFELIZ.search(p)
        return m and menor >= (limites[m[1].upper()] if m[1].upper() in limites else int(m[1]))
    if DESLIGADA.search(x["cond"]):
        return "resposta desligada no jogo (condição False())"
    if infeliz(x["cond"]):
        return f"a resposta só aparece com infelicidade abaixo do que a tabela dá (mínimo {menor})"
    vivas = [p for p in x["porta"] if not DESLIGADA.search(p)]
    if not vivas:
        return "nenhuma conversa ligada chega a esta fala"
    if all(infeliz(p) for p in vivas):
        return f"só com infelicidade abaixo do que a tabela dá (mínimo {menor}, componente 3121 do CDTweaks)"
    return ""


def roteiros(l):
    """{roteiro: [(condicoes, acoes)]}, ligados; so nome, textos e numeros"""
    import historia_intacta as h
    ids = {}
    for t in ("action", "trigger"):
        ids[t] = {int(m[1], 0): m[2] for x in l.ler(t, "ids").decode("latin-1").splitlines()[::-1] if (m := re.match(r"\s*(0x[0-9a-f]+|\d+)\s+(\w+)", x, re.I))}

    def nome(t, x):
        n = int(re.match(r"\d+", x)[0])
        return f"{ids[t].get(n, n)}({','.join(s for s in re.findall(r'\"([^\"]*)\"', x) if s)})"
    return lambda n: [([nome("trigger", t) for t in c], [nome("action", a) for _p, z in r for a in z]) for c, r in h.bcs(l.ler(n, "bcs"))]


def provada(prova, ler):
    """a volta: [roteiro, acao]; existe, e o bloco nao esta desligado"""
    return any(any(limpo(prova[1]) in limpo(a) for a in ac) and "False()" not in c for c, ac in ler(prova[0]))


CEDO = re.compile(r'changeaiscript\("",default\)(?=leaveparty\(\))|actionoverride\("(\w+)",changeaiscript\("",default\)\)(?=actionoverride\("\1",leaveparty\(\)\))')


def sem_roteiro_cedo(volta):
    """a acao como esta, e sem cada ChangeAIScript que o 1450 poe logo antes do LeaveParty() (gerar_saidas.py, cedo): so ele se acrescenta"""
    onde = [m.span() for m in CEDO.finditer(volta)]
    for n in range(2 ** min(len(onde), 6)):
        v = volta
        for i, (a, b) in reversed(list(enumerate(onde[:6]))):
            if n >> i & 1:
                v = v[:a] + v[b:]
        yield v


def consertada(k, r, dlgs):
    """None = a fala nao foi mexida; "" = consertada e certa; texto = consertada e quebrada. Prova: desfeita a troca, a acao volta a ter a marca de antes"""
    dlg, fala = k.split(":")
    if r["resposta"] == "eet":  # 1440: a mesma fala ainda tira a pessoa, mas para um lugar
        ts = dlgs.get(dlg, [])[int(fala):int(fala) + 1]
        ac = [a for _g, xs, _r in ts for _c, a, _p, _s in xs if "leaveparty" in a.lower()]
        ac = ac or [a for _g, xs, _r in ts for _c, a, _p, _s in xs if re.search(r"EscapeAreaMove|MoveBetweenAreas", a, re.I)]
        certa = bool(ac) and all(re.search(r"EscapeAreaMove|MoveBetweenAreas", a, re.I) for a in ac)
        return (LINHA_DUPLA if any(DUAS.search(a) for a in ac) else "") if certa else None
    achou = []
    for _g, ts, _r in dlgs.get(dlg, []):
        for _c, a, _p, _s in ts:
            volta = limpo(re.sub(r"//[^\n]*", "", a))
            for c in sorted(r.get("conserta", []), key=lambda c: -len(c["depois"])):
                if limpo(c["depois"]) not in volta:
                    break
                volta = volta.replace(limpo(c["depois"]), limpo(c["antes"]))
            else:
                if r.get("conserta") and any(marca(v) in r["marcas"] for v in sem_roteiro_cedo(volta)):
                    achou.append(a)
    if not achou:
        return None
    return LINHA_DUPLA if any(DUAS.search(a) for a in achou) else ""


def julgar(xs, respostas, menor, limites, ler, dlgs=None):
    """[(saida, resposta, por que, erro)] e as respostas que sobraram"""
    out, usadas, marcas = [], set(), defaultdict(set)
    pendentes = {f"{x['dlg']}:{x['fala']}" for x in xs if marca(x["acoes"]) in respostas.get(f"{x['dlg']}:{x['fala']}", {}).get("marcas", [])}  # a fala irma, com o mesmo texto, pode ja ter lugar
    feitas = {k: f for k, r in respostas.items() if k not in pendentes and r["resposta"] in (*FALTA, "eet") and (f := consertada(k, r, dlgs or {})) is not None}
    for k, f in feitas.items():
        d, n = k.split(":")
        out.append((dict(dlg=d, fala=int(n), quem="", texto="", porta=[], de=[]), "consertada", respostas[k]["por"], f))
    xs = [x for x in xs if f"{x['dlg']}:{x['fala']}" not in feitas]
    for x in xs:
        if not fechada(x, menor, limites):
            marcas[f"{x['dlg']}:{x['fala']}"].add(marca(x["acoes"]))
    for x in xs:
        k = f"{x['dlg']}:{x['fala']}"
        r = respostas.get(k)
        if (m := fechada(x, menor, limites)) and not (r and r["resposta"] == "eet"):
            out.append((x, "fechada", m, ""))
            continue
        if not r:
            out.append((x, "", "", "sem resposta"))
            continue
        usadas.add(k)
        erro = ""
        if sorted(marcas[k]) != r["marcas"]:
            erro = "a saída mudou: rever a resposta"
        elif r["resposta"] == "volta" and not provada(r["prova"], ler):
            erro = "o roteiro que trazia a pessoa de volta não existe ou está desligado"
        elif r["resposta"] in FALTA and r["resposta"] != "decidir" and not all(limpo(c["antes"]) in limpo(x["acoes"]) for c in r.get("conserta", [{"antes": "sem conserto escrito"}])):
            erro = "o conserto procura uma ação que a fala não tem"
        out.append((x, r["resposta"], r["por"], erro))
    return out, sorted(set(respostas) - usadas - set(feitas))


def relatorio(js, sobra, jogo):
    nomes = {"fechada": "ninguém chega lá", "consertada": "consertada", **RESPOSTAS_CERTAS, **FALTA}
    t = Counter(r for _x, r, _p, _e in js)
    linhas = ["# As saídas da equipe, uma a uma (P35)", "", f"Gerado por `saidas_p35.py` em cima de `{jogo}`; respostas em `saidas_p35.json`. Não editar à mão. Só leitura.", "",
              f"{len(js)} despedidas em que alguém vai embora ou some (199 de quem está na equipe e as de quem já saiu dela): " + ", ".join(f"{n} {nomes.get(k, k)}" for k, n in t.most_common()) + ".",
              "Prova de volta = o roteiro que traz a pessoa existe e está ligado. Tudo aqui é lido dos arquivos, menos as falas do quadro abaixo, vistas em jogo com `provar_saidas.py`.", "",
              "## Visto em jogo", "", "| Fala | Resultado |", "|---|---|"]
    linhas += [f"| {k.upper()} | {v['visto']} |" for k, v in json.loads(RESPOSTAS.read_text(encoding="utf-8")).items() if "visto" in v] + [""]

    def tabela(quais, so=None):
        g = {}
        for x, r, p, e in js:
            if (r in quais or e and not quais) and (so is None or f"{x['dlg']}:{x['fala']}" in so):
                g.setdefault((x["dlg"], x["fala"], r, p, e), []).append(x)
        out = ["| Conversa e fala | Quem sai | O que diz | O que abre | Origem | Resposta |", "|---|---|---|---|---|---|"]
        for (d, f, r, p, e), v in g.items():
            quem = ", ".join(sorted({x["quem"] or "quem fala" for x in v}))
            porta = " ou ".join(f"`{q.replace('|', '/')[:150]}`" for q in list(dict.fromkeys(v[0]["porta"]))[:2]) or "nada"
            out.append(f"| {d.upper()}:{f} ({len(v)}) | {quem} | {v[0]['texto'][:110].replace('|', '/')} | {porta} | {' e '.join(v[0]['de']) or 'mod, ou mexida por mod'} | {nomes.get(r, r)}: {p}{' **' + e + '**' if e else ''} |")
        return out + [""]
    onde = json.loads(RESPOSTAS.read_text(encoding="utf-8"))
    for o in ("Throne of Bhaal", "Baldur's Gate II", "Baldur's Gate 1"):
        falas = {f"{x['dlg']}:{x['fala']}" for x, r, *_z in js if r == "conserto" and onde[f"{x['dlg']}:{x['fala']}"]["onde"] == o}
        n = sum(r == "conserto" and f"{x['dlg']}:{x['fala']}" in falas for x, r, *_z in js)
        linhas += [f"## Defeito de verdade em {o}: {len(falas)} falas, {n} saídas", ""] + tabela({"conserto"}, falas)
    linhas += ["## O conserto de cada fala", "", "Troca pelo CONTEÚDO da ação (o número da fala muda de montagem para montagem). `antes` e `depois` completos em `saidas_p35.json`, campo `conserta`.", "",
               "| Fala | Pessoa | Onde espera |", "|---|---|---|"]
    linhas += [f"| {k.upper()} | {c['pessoa']} | {c['area']} {c['x']}.{c['y']} |" for k, v in onde.items() for c in v.get("conserta", [])] + [""]
    linhas += ["## A decidir", ""] + tabela({"suspeita", "decidir"})
    linhas += ["## Resposta com problema", ""] + tabela(set()) if any(e for *_r, e in js) else []
    if any(r == "consertada" for _x, r, *_z in js):
        linhas += ["## Consertada nesta cópia", ""] + tabela({"consertada"})
    linhas += ["## Com a EET", ""] + tabela({"eet"}) + ["## Volta sozinha, ou fica como está", ""] + tabela({"volta", "aceita", "fora"}) + ["## Ninguém chega lá", ""] + tabela({"fechada"})
    return "\n".join(linhas) + "\n"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--jogo", default=str(Path.home() / "Jogos/_prova-iwd2ui"))
    a.add_argument("--md")
    a.add_argument("--bruto", action="store_true", help="as saidas abertas com a marca, para escrever a resposta")
    a = a.parse_args(argv)
    xs, l, _d = levantar(Path(a.jogo))
    menor, limites = felicidade(l)
    if a.bruto:
        for x in xs:
            if not fechada(x, menor, limites):
                print(f"{x['dlg']}:{x['fala']}", marca(x["acoes"]), x["quem"] or "-", x["texto"][:80])
        return 0
    js, sobra = julgar(xs, json.loads(RESPOSTAS.read_text(encoding="utf-8")), menor, limites, roteiros(l), _d)
    if a.md:
        Path(a.md).write_text(relatorio(js, sobra, Path(a.jogo).name), encoding="utf-8")
    print(len(js), "saidas:", dict(Counter(r or "sem resposta" for _x, r, _p, _e in js)), "| com problema:", sum(bool(e) for *_r, e in js), "| respostas que sobraram:", sobra)
    for x, _r, _p, e in js:
        if e:
            print("  ", f"{x['dlg']}:{x['fala']}", e)
    return int(any(e or r in FALTA for _x, r, _p, e in js) or bool(sobra))


if __name__ == "__main__":
    sys.exit(main())

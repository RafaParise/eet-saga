#!/usr/bin/env python3
"""portas_do_mau.py - P331, P332 e P333: o que cada conversa da saga da ou nega ao heroi pelo alinhamento e pela reputacao (so le; 29/12/2026)

Percorre o grafo inteiro das conversas uma vez por perfil (bom com 18, mau com 10, bom com 1, mau com 1, neutro com 10). Condicao de alinhamento ou reputacao do heroi vale o que o perfil diz;
qualquer outra conta como possivel. Marca que so se ganha por uma porta fechada fecha tambem o que depende dela (nas conversas e nos roteiros), ate nao mudar mais.
O que um perfil alcanca e outro nao, na mesma conversa, e uma porta: loja, item, ouro, experiencia, companheiro, diario, marca. "Fechada" quer dizer fechada por ESSA fala: outro caminho pelo roteiro se confere lendo.
Cada conversa que fecha algo ao mau ou ao mal-afamado precisa de veredito em docs/portas-do-mau-motivos.json: sem ele, sai 1.
Uso: python3 texto_do_jogo.py JOGO PASTA (25 s) e depois  python3 portas_do_mau.py PASTA [--json SAIDA] [--md docs/PORTAS-DO-MAU.md]        ~25 s; saida 0 = tudo lido; 1 = falta veredito; 2 = nao deu para ler
"""
import argparse
import collections
import functools
import json
import re
import subprocess
import sys
from multiprocessing import get_context
from pathlib import Path

RE_T = re.compile(r'(!?)([A-Za-z_][A-Za-z_0-9]*)\(((?:"[^"]*"|[^()"])*)\)')
RE_L = re.compile(r"^(\S+)\.dlg f(\d+)(?: r(\d+))? IF (.*?) ?(DIZ|RESP) (.*)$")
SO_LEMBRA = re.compile(r'SetGlobal\("UVF[0-9A-F]{8}","GLOBAL",1\)', re.I)  # a fala que sai uma vez so (componente 2530): a marca so diz que foi dita, nada se perde sem ela
HEROI = {"lasttalkedtoby", "player1", "protagonist", "lasttalkedtoby(myself)"}
PERFIS = {"bom18": ("GOOD", 18), "mau10": ("EVIL", 10), "bom1": ("GOOD", 1), "mau1": ("EVIL", 1), "neutro10": ("NEUTRAL", 10)}
TIPOS = [("companheiro", r"joinparty"), ("loja", r"startstore"), ("item", r"giveitem|createitem|giveitemcreate"), ("ouro", r"givegold|givepartygold"), ("experiencia", r"addexperience|addxp"),
         ("reputacao", r"reputation"), ("alinhamento", r"changealignment"), ("luta", r"enemy|attack|shout"), ("diario", r"journal|quest"), ("marca", r"setglobal|incrementglobal")]


def moral(valor):
    v = valor.upper()
    if "GENEUTRAL" in v or v == "NEUTRAL" or v.endswith("_NEUTRAL") and not v.startswith("MASK"):
        return "NEUTRAL"
    return "GOOD" if "GOOD" in v else "EVIL" if "EVIL" in v else None


def gatilho(nao, nome, args, perfil, fechadas):
    """True, False ou None (nao se sabe) de um gatilho para o perfil"""
    a, n, r = [x.strip().strip('"') for x in args.split(",")], nome.lower(), None
    if n in ("alignment", "reputation", "reputationgt", "reputationlt") and a[0].lower() in HEROI:
        if n == "alignment":
            m = moral(a[1])
            r = None if m is None else False if m != perfil[0] else True if a[1].upper().startswith("MASK") else None
        else:
            x = int(a[1])
            r = perfil[1] > x if n.endswith("gt") else perfil[1] < x if n.endswith("lt") else perfil[1] == x
    elif n == "global" and len(a) == 3 and (a[1] + a[0]).upper() in fechadas and a[2] in fechadas[(a[1] + a[0]).upper()]:
        r = False
    return r if r is None or not nao else not r


@functools.lru_cache(None)
def partes(cond):
    return tuple(RE_T.findall(cond))


def pode(cond, perfil, fechadas):
    """a condicao inteira pode valer para o perfil? OR(n) junta os n gatilhos seguintes"""
    ts, i = partes(cond), 0
    while i < len(ts):
        if ts[i][1].lower() == "or" and ts[i][2].strip().isdigit():
            n = int(ts[i][2])
            if ts[i + 1:i + 1 + n] and all(gatilho(*t, perfil, fechadas) is False for t in ts[i + 1:i + 1 + n]):
                return False
            i += n + 1
        else:
            if gatilho(*ts[i], perfil, fechadas) is False:
                return False
            i += 1
    return True


def ler(linhas):
    """{(conversa, fala): [condicao, texto, [(condicao, resposta, acoes, destino)]]}"""
    g = {}
    for x in linhas:
        m = RE_L.match(x)
        if not m:
            continue
        k = (m[1].lower(), int(m[2]))
        if m[5] == "DIZ":
            g[k] = [m[4].strip(), m[6].strip(), []]
        elif k in g:
            resp, _, resto = m[6].partition("FAZ ")
            faz, _, vai = resto.rpartition("VAI ")
            d = re.match(r"(\S+) f(\d+)", vai)
            g[k][2].append((m[4].strip(), resp.strip(), re.sub(r"\s+", " ", faz).strip() + (" JournalEntry()" if " DIARIO" in vai else ""), (d[1].lower(), int(d[2])) if d else None))
    return g


def alcanca(g, perfil, fechadas):
    """{(conversa, acao): (fala, resposta)} de tudo o que o perfil consegue fazer acontecer, e as falas que ouve"""
    fila = [k for k, (c, _, _) in g.items() if c and pode(c, perfil, fechadas)]
    visto, faz = set(fila), {}
    while fila:
        k = fila.pop()
        for i, (c, _, acoes, vai) in enumerate(g[k][2]):
            if not pode(c, perfil, fechadas):
                continue
            for a in RE_T.findall(acoes):
                faz.setdefault((k[0], f"{a[1]}({a[2]})"), (k[1], i))
            if vai in g and vai not in visto:
                visto.add(vai)
                fila.append(vai)
    return faz, visto


def marcas(faz):
    """{ESCOPO+NOME: {valores}} que as acoes gravam; '*' = conta que sobe, valor que nao se sabe"""
    d = collections.defaultdict(set)
    for _, a in faz:
        m = RE_T.match(a)
        x = [y.strip().strip('"') for y in m[3].split(",")]
        if m[2].lower() == "setglobal" and len(x) == 3:
            d[(x[1] + x[0]).upper()].add(x[2])
        elif "global" in m[2].lower() and len(x) >= 2:
            d[(x[1] + x[0]).upper()].add("*")
    return d


def nos_roteiros(pasta, nomes):
    """{nome: {valores}} que algum roteiro tambem grava: essas marcas nao se fecham"""
    d = collections.defaultdict(set)
    if nomes:
        lista = "\n".join(nomes)
        r = subprocess.run(["rg", "-iNoF", "-f", "-", str(pasta / "bcs.txt"), "--no-filename"], input=lista, capture_output=True, text=True, errors="replace").stdout
        tem = sorted({x.upper() for x in r.split("\n") if x})
        if tem:
            q = re.compile(r'(\w*Global\w*)\((-?\d+)[^"()]*"([^"]*)"', re.I)
            r = subprocess.run(["rg", "-iNF", "-f", "-", str(pasta / "bcs.txt"), "--no-filename"], input="\n".join(f'"{x}"' for x in tem), capture_output=True, text=True, errors="replace").stdout
            for x in r.splitlines():
                for f, v, n in q.findall(x.partition(" THEN ")[2]):
                    d[n.upper()].add(v if f.lower() == "setglobal" else "*")
    return d


def fechar(g, perfil, base, pasta):
    """o que o perfil alcanca, com as marcas que so a porta fechada dava fechadas tambem; base = marcas do perfil de comparacao"""
    fechadas = {}
    for _ in range(8):
        faz, visto = alcanca(g, perfil, fechadas)
        tem = marcas(faz)
        faltam = {n: vs - tem.get(n, set()) - {"0", "*"} for n, vs in base.items() if "*" not in tem.get(n, set())}
        faltam = {n: v for n, v in faltam.items() if v}
        rot = nos_roteiros(pasta, faltam)
        novo = {n: v - rot.get(n, set()) for n, v in faltam.items() if "*" not in rot.get(n, set())}
        novo = {n: v for n, v in novo.items() if v}
        if novo == fechadas:
            break
        fechadas = novo
    return faz, visto, fechadas


_G = None


def _fecha(perfil):
    g, base, pasta = _G
    return fechar(g, perfil, base, pasta)


def do_roteiro(cond):
    """a condicao do roteiro na lingua das conversas: #21 = Player1, e o alinhamento em numero vira a mascara dele (1 bom, 2 neutro, 3 mau no ultimo algarismo; 0 = so leal ou caotico)"""
    def alinha(m):
        n = int(m[1])
        nome = {1: "GOOD", 2: "NEUTRAL", 3: "EVIL"}.get(n & 15)
        return f"Alignment(Player1,{'' if n > 15 else 'MASK_'}{'GE' if n == 2 else ''}{nome})" if nome else "True()"
    return re.sub(r"Alignment\(#21,(\d+)\)", alinha, cond).replace("(#21", "(Player1")


def roteiros(pasta):
    """[{roteiro, bloco, de, para, acoes, condicao}]: blocos que olham reputacao ou alinhamento do heroi e fazem, para um perfil, o que nenhum bloco do mesmo roteiro faz para o outro"""
    r = subprocess.run(["rg", "-iN", "--no-filename", r" IF .*(Reputation(LT|GT)?|Alignment)\(#21,.* THEN ", str(pasta / "bcs.txt")], capture_output=True, text=True, errors="replace").stdout
    por = collections.defaultdict(list)
    for x in r.splitlines():
        cab, _, resto = x.partition(" IF ")
        cond, _, faz = resto.partition(" THEN ")
        por[cab.split()[0].lower()].append((cab.split()[1], do_roteiro(cond), [re.sub(r"( 0)+(?=[\")])", "", f"{a[1]}({a[2]})") for a in RE_T.findall(faz)]))
    out = []
    for nome, bs in por.items():
        tem = {n: {a for _, c, faz in bs if pode(c, p, {}) for a in faz} for n, p in PERFIS.items()}
        for a, b in (("bom18", "mau1"), ("mau1", "bom18"), ("bom18", "mau10"), ("mau10", "bom18")):
            for bloco, c, faz in bs:
                so = [x for x in faz if x not in tem[b]]
                if so and pode(c, PERFIS[a], {}):
                    out.append({"roteiro": nome, "bloco": bloco, "de": a, "para": b, "acoes": so, "condicao": c})
    return out


def tipo(acao):
    n = acao.partition("(")[0].lower()
    return next((t for t, r in TIPOS if re.search(r, n)), "outra")


def portas(g, pasta):
    """[{de, para, conversa, tipo, acao, fala, resposta, texto}]: o que 'de' alcanca e 'para' nao, nos dois sentidos"""
    base = marcas(alcanca(g, ("", 0), {})[0] | {k: v for p in PERFIS.values() for k, v in alcanca(g, p, {})[0].items()})
    global _G
    _G = g, base, pasta
    with get_context("fork").Pool(3) as fila:  # 3: o PC tambem roda partidas
        al = dict(zip(PERFIS, fila.map(_fecha, PERFIS.values())))
    out = []
    for a, b in (("bom18", "mau1"), ("mau1", "bom18"), ("bom18", "mau10"), ("mau10", "bom18"), ("bom18", "bom1"), ("bom1", "bom18")):
        for (c, acao), (f, r) in al[a][0].items():
            if (c, acao) not in al[b][0] and not SO_LEMBRA.fullmatch(acao):
                out.append({"de": a, "para": b, "conversa": c, "tipo": tipo(acao), "acao": acao, "fala": f, "resposta": r, "condicao": (g[c, f][0] + " | " + g[c, f][2][r][0]).strip(" |"), "texto": (g[c, f][2][r][1] or g[c, f][1])[:200]})
    return out, al


def ganho(acoes):
    """(experiencia por pessoa, ouro, itens) de um texto de acoes. Experiencia da equipe vale um sexto por pessoa; AddXP2DA (tabela por dificuldade) nao entra"""
    xp = sum(int(x) / 6 for x in re.findall(r"AddexperienceParty\((\d+)\)", acoes, re.I)) + max([int(x) for x in re.findall(r"AddXPObject\([^,()]*,(\d+)\)", acoes, re.I)] or [0])
    ouro = sum(int(x) for x in re.findall(r"Give(?:PartyGold|GoldForce|PartyGoldGlobal)\((\d+)\)", acoes, re.I) if int(x) < 10**6)  # um milhao (lena, zhurlo) = tudo o que a pessoa tiver no bolso
    return round(xp), ouro, tuple(re.findall(r'GiveItem(?:Create)?\("([^"]+)"', acoes, re.I))


def caminhos(g, k, visto=(), acoes=""):
    """as acoes somadas de cada caminho da fala k ate o fim da conversa, sem passar duas vezes na mesma fala"""
    for _, _, a, vai in g[k][2]:
        if vai in g and vai not in visto and vai != k and len(visto) < 14:
            yield from caminhos(g, vai, (*visto, k), acoes + " " + a)
        else:
            yield acoes + " " + a


def escolhas(g, teto=4000):
    """[{conversa, fala, bem, mal}]: falas de onde sai tanto um caminho que sobe a reputacao quanto um que a baixa, com o melhor ganho de cada lado. So a fala mais funda de cada conversa conta"""
    sinal = collections.defaultdict(set)
    for (c, _), v in g.items():
        sinal[c] |= {x[0] for r in v[2] for x in re.findall(r"ReputationInc\((-?[1-4])\)", r[2])}
    quais = {c for c, s in sinal.items() if "-" in s and s - {"-"}}
    out = []
    for k in g:
        if k[0] not in quais:
            continue
        lados = {1: None, -1: None}
        for i, a in enumerate(caminhos(g, k)):
            if i > teto:
                break
            s = sum(int(x) for x in re.findall(r"ReputationInc\((-?\d+)\)", a))
            if s:
                lado, v = 1 if s > 0 else -1, ganho(a)
                if lados[lado] is None or (v[0], v[1], len(v[2])) > (lados[lado][0], lados[lado][1], len(lados[lado][2])):
                    lados[lado] = v
        if lados[1] and lados[-1]:
            out.append({"conversa": k[0], "fala": k[1], "bem": lados[1], "mal": lados[-1]})
    tem = {(e["conversa"], e["fala"]) for e in out}
    return [e for e in out if not any(r[3] in tem and r[3] != (e["conversa"], e["fala"]) for r in g[e["conversa"], e["fala"]][2])]


MOTIVOS = Path(__file__).resolve().parent.parent / "docs/portas-do-mau-motivos.json"
FECHA = [("bom18", "mau1"), ("bom18", "mau10"), ("bom18", "bom1")]


def texto(ps, motivos, es=()):
    """o documento"""
    def lado(sentidos):
        d = {}
        for p in ps:
            if (p["de"], p["para"]) in sentidos and p["tipo"] not in ("outra",):
                d.setdefault(p["conversa"], {})[p["acao"]] = p
        return d
    fecha, abre = lado(FECHA), lado([(b, a) for a, b in FECHA])
    s = ["# O que a saga fecha e abre para quem e mau ou tem ma reputacao (P331, P332, P333)", "",
         "Gerado por `ferramentas/portas_do_mau.py` (nao editar a mao; vereditos em `docs/portas-do-mau-motivos.json`). Compara o bom com reputacao 18, o mau com 10 e com 1, e o bom com 1, no grafo inteiro das conversas.",
         "Limite: so conversas. Guardas, precos e companheiro infeliz moram no motor e nos roteiros (abaixo).", "", f"## Fechado ao mau ou ao mal-afamado: {len(fecha)} conversas", "", "| Conversa | Veredito | O que e | O que deixa de acontecer |", "|---|---|---|---|"]
    ordem = {k: i for i, k in enumerate(["defeito, consertado", "recompensa ou missao a menos", "companheiro", "so a fala muda"])}
    for c in sorted(fecha, key=lambda c: (ordem.get(motivos.get(c, [""])[0], -1), c)):
        v = motivos.get(c, ["**FALTA LER**", ""])
        s.append(f"| {c} | {v[0]} | {v[1]} | {resumo(fecha[c])} |")
    s += ["", f"## So o mau ou o mal-afamado: {len(abre)} conversas", "", "| Conversa | Fala | O que acontece |", "|---|---|---|"]
    for c in sorted(abre):
        s.append(f"| {c} | f{next(iter(abre[c].values()))['fala']} | {resumo(abre[c])} |")  # so o endereco: texto do jogo nao vai para o git
    ditos = {}
    for e in es:
        ditos.setdefault((e["conversa"], e["bem"], e["mal"]), e)
    dif = [e for e in ditos.values() if e["bem"] != e["mal"]]
    s += ["", f"## Escolha boa contra escolha má na mesma conversa: {len(ditos)} pares, {len(dif)} com ganho diferente", "",
          "O melhor caminho que sobe a reputação e o melhor que a baixa. Experiência por pessoa, equipe de 6; ouro e itens entregues na conversa. Não conta o que se saqueia de quem morre, nem o que o roteiro dá depois.", "",
          "| Conversa | Bem: exp. | ouro | itens | Mal: exp. | ouro | itens |", "|---|---|---|---|---|---|---|"]
    for e in sorted(dif, key=lambda e: e["mal"][0] - e["bem"][0]):
        s.append(f"| {e['conversa']} f{e['fala']} | " + " | ".join(f"{x[0]} | {x[1]} | {', '.join(x[2])}" for x in (e["bem"], e["mal"])) + " |")
    por = {}  # uma vez por conversa: a de maior ganho
    for e in dif:
        por[e["conversa"]] = max(por.get(e["conversa"], e), e, key=lambda e: e["bem"][0] + e["mal"][0])
    soma = [sum(e[lado][i] for e in por.values()) for lado in ("bem", "mal") for i in (0, 1)]
    s += ["", f"Soma, uma vez por conversa: bem {soma[0]} de experiência e {soma[1]} de ouro; mal {soma[2]} e {soma[3]}."]
    return "\n".join(s) + "\n"


def resumo(d):
    c = collections.Counter(p["tipo"] for p in d.values())
    itens = [re.search(r'"([^"]+)"', a)[1] for a, p in d.items() if p["tipo"] == "item"]
    return ", ".join(f"{t} {n}" for t, n in c.items() if t != "item") + (("; " if len(c) > 1 else "") + "itens: " + ", ".join(itens) if itens else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--motivos", type=Path, default=MOTIVOS)
    o = ap.parse_args(argv)
    with open(o.pasta / "dlg.txt", encoding="utf-8", errors="replace") as f:
        g = ler(f)
    ps, al = portas(g, o.pasta)
    print(f"{len(g)} falas; portas por sentido e tipo:")
    c = collections.Counter((p["de"], p["para"], p["tipo"]) for p in ps)
    for (a, b) in dict.fromkeys((p["de"], p["para"]) for p in ps):
        print(f"  {a} faz e {b} nao:", ", ".join(f"{t} {n}" for (x, y, t), n in c.most_common() if (x, y) == (a, b)))
    if o.json:
        o.json.write_text(json.dumps({"portas": ps, "roteiros": roteiros(o.pasta), "marcas_fechadas": {n: {k: sorted(v) for k, v in x[2].items()} for n, x in al.items()}}, ensure_ascii=False, indent=1), encoding="utf-8")
    motivos = json.loads(o.motivos.read_text(encoding="utf-8"))
    if o.md:
        fim = "\n## Escrito a mao\n"
        velho = o.md.read_text(encoding="utf-8").partition(fim)[2] if o.md.exists() else ""
        o.md.write_text(texto(ps, motivos, escolhas(g)) + fim + velho, encoding="utf-8")
    falta = sorted({p["conversa"] for p in ps if (p["de"], p["para"]) in FECHA and p["tipo"] != "outra"} - motivos.keys())
    print("sem veredito:", ", ".join(falta) or "nenhuma")
    return 2 if not g else int(bool(falta))


if __name__ == "__main__":
    sys.exit(main())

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
from pathlib import Path

RE_T = re.compile(r'(!?)([A-Za-z_][A-Za-z_0-9]*)\(((?:"[^"]*"|[^()"])*)\)')
RE_L = re.compile(r"^(\S+)\.dlg f(\d+)(?: r(\d+))? IF (.*?) ?(DIZ|RESP) (.*)$")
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


def tipo(acao):
    n = acao.partition("(")[0].lower()
    return next((t for t, r in TIPOS if re.search(r, n)), "outra")


def portas(g, pasta):
    """[{de, para, conversa, tipo, acao, fala, resposta, texto}]: o que 'de' alcanca e 'para' nao, nos dois sentidos"""
    base = marcas(alcanca(g, ("", 0), {})[0] | {k: v for p in PERFIS.values() for k, v in alcanca(g, p, {})[0].items()})
    al = {n: fechar(g, p, base, pasta) for n, p in PERFIS.items()}
    out = []
    for a, b in (("bom18", "mau1"), ("mau1", "bom18"), ("bom18", "mau10"), ("mau10", "bom18"), ("bom18", "bom1"), ("bom1", "bom18")):
        for (c, acao), (f, r) in al[a][0].items():
            if (c, acao) not in al[b][0]:
                out.append({"de": a, "para": b, "conversa": c, "tipo": tipo(acao), "acao": acao, "fala": f, "resposta": r, "condicao": (g[c, f][0] + " | " + g[c, f][2][r][0]).strip(" |"), "texto": (g[c, f][2][r][1] or g[c, f][1])[:200]})
    return out, al


MOTIVOS = Path(__file__).resolve().parent.parent / "docs/portas-do-mau-motivos.json"
FECHA = [("bom18", "mau1"), ("bom18", "mau10"), ("bom18", "bom1")]


def texto(ps, motivos):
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
    s += ["", f"## So o mau ou o mal-afamado: {len(abre)} conversas", "", "| Conversa | O que acontece | Fala |", "|---|---|---|"]
    for c in sorted(abre):
        s.append(f"| {c} | {resumo(abre[c])} | {next(iter(abre[c].values()))['texto'][:90].replace('|', '/')} |")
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
        o.json.write_text(json.dumps({"portas": ps, "marcas_fechadas": {n: {k: sorted(v) for k, v in x[2].items()} for n, x in al.items()}}, ensure_ascii=False, indent=1), encoding="utf-8")
    motivos = json.loads(o.motivos.read_text(encoding="utf-8"))
    if o.md:
        fim = "\n## Escrito a mao\n"
        velho = o.md.read_text(encoding="utf-8").partition(fim)[2] if o.md.exists() else ""
        o.md.write_text(texto(ps, motivos) + fim + velho, encoding="utf-8")
    falta = sorted({p["conversa"] for p in ps if (p["de"], p["para"]) in FECHA and p["tipo"] != "outra"} - motivos.keys())
    print("sem veredito:", ", ".join(falta) or "nenhuma")
    return 2 if not g else int(bool(falta))


if __name__ == "__main__":
    sys.exit(main())

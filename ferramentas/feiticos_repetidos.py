#!/usr/bin/env python3
"""feiticos_repetidos.py - P389 e P392: 100% dos .spl do jogo, agrupados pelo que FAZEM, com quem usa cada um. So le.

Dois feiticos sao IGUAIS quando tem o mesmo tipo, circulo, escola, protecao contra dissipar, alvo, alcance, tempo, projetil e os mesmos efeitos de regra,
seguindo a cadeia: "lanca X" e "lanca Y" contam como iguais se X e Y forem iguais, e "barra a si mesmo" conta como a mesma coisa nos dois.
  gemeo     igual em tudo, ate na luz e no som
  so-visual igual na regra, diferente na luz, na cor ou no som
  so-numero os mesmos efeitos na mesma ordem, com outro valor, duracao ou jogada (familia: pode ser o crescimento por nivel, ou o "quase igual" do pedido)
Quem usa: ficha, item, feitico, .eff, projetil, tabela, roteiro, conversa, tela e motor. "barra" = so aparece em imunidade ou retirada: ninguem o lanca por ali.
SOLTO = ninguem que exista chega ate ele, nem pela cadeia. Na duvida conta como usado (tela que monta o nome por pedacos usa a familia inteira).
Uso: python3 ferramentas/feiticos_repetidos.py JOGO [--json ARQ] [--md ARQ] [--motivos docs/repetidos-motivos.json]
Saida 0 = todo grupo gemeo ou so-visual que resta tem motivo escrito, nenhum esta marcado para juntar e nenhum solto com nome falta decidir, tirar ou reaproveitar; 1 = falta
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import habilidades_originais as h  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from origem_override import TIPOS  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
MOTIVOS = RAIZ / "docs/repetidos-motivos.json"
VISUAL = h.VISUAL
POR_EFF = {177, 183, 272, 248, 249, 283}  # 183 (com esta arma na mao, vale o .eff): faltava, e o 2780 apagou o UVQ71M do talento das armas leves (leva 19)
BARRA = {172, 206, 318, 321, 324}  # citam o nome para tirar ou impedir
NAO_FEITICO = VISUAL | {42, 60, 62, 67, 82, 111, 112, 122, 123, 134, 135, 143, 151, 187, 238, 255, 265, 309, 319}  # o recurso destes e item, criatura, roteiro ou variavel
# sem recurso escrito, o motor chama o nome do proprio feitico com uma letra no fim (IESDP, bgee.htm); o sequenciador (257) da o par "D" ou "P". 31/12: o OHPMYS6D quase saiu por parecer sem uso
SUFIXO = {**dict.fromkeys((78, 200, 201, 223, 226, 227, 228, 259, 333), "b"), 257: "dp"}
PINTURA = re.compile(r"uv(i[123][0-5]|k[ahklmnps])[0-9a-f]{2}$")  # gerar_aparencias.py: uma por cor e lugar da roupa


def nome8(b):
    return b.split(b"\0")[0].decode("latin1").lower().strip()


class Base:
    def __init__(self, jogo):
        self.l = Leitor(Path(jogo))
        self.spl = {n: d for n in self.l.nomes("spl") if len(d := self.l.ler(n, "spl")) >= 0x72 and d[:4] == b"SPL "}
        self.eff = {n: e for n in self.l.nomes("eff") if (e := h.efeito_v2(self.l.ler(n, "eff")))}
        self.magia = {n: h.magia(d) for n, d in self.spl.items()}

    def nome(self, n):
        return self.l.txt(struct.unpack_from("<i", self.spl[n], 8)[0])

    def descricao(self, n):
        return self.l.txt(struct.unpack_from("<i", self.spl[n], 0x50)[0])


def ligacoes(b, efs, dono=""):
    """[(feitico citado, 'lanca' ou 'barra')] de uma lista de efeitos, por dentro dos .eff tambem; dono = o feitico que tem a lista, para os chamados por sufixo"""
    out = []
    for e in efs:
        op, rec = e["op"], e["rec"].lower()
        if op == 257 or not rec:
            out += [(dono[:7] + x, "lanca") for x in SUFIXO.get(op, "") if dono and dono[:7] + x in b.spl]
        if op in POR_EFF:
            e2 = b.eff.get(rec)
            if e2 and e2["op"] not in NAO_FEITICO | POR_EFF and e2["rec"].lower() in b.spl:
                out.append((e2["rec"].lower(), "barra" if e2["op"] in BARRA else "lanca"))
        elif op not in NAO_FEITICO and rec in b.spl:
            out.append((rec, "barra" if op in BARRA else "lanca"))
    return out


def assinatura(b, n, classe, *, visual, numeros=True):
    def rec(e):
        r, op = e["rec"].lower(), e["op"]
        if op in POR_EFF:
            e2 = b.eff.get(r)
            return ("eff", um(e2)) if e2 else "sem-eff"
        if op in NAO_FEITICO or op == 214 and e["p2"] == 0:  # item, criatura ou desenho: o de mesmo nome do feitico e outro arquivo (o AX1H01 devolve o machado AX1H01, e nao outro); o 214 com p2 = 0 abre a TABELA desse nome
            return r
        if op == 171 and r in b.spl and r != n:  # quem DA um poder: a pessoa le o nome dele na ficha. 01/01/2027: o monge recrutado recebia o Salto nas sombras no lugar do Passo abundante, de efeito igual
            return classe[r], b.nome(r)
        return "@eu" if r == n else classe.get(r, r)

    def um(e):
        fixo = (e["op"], e.get("alvo"), rec(e))
        return fixo + (tuple(sorted((k, str(v)) for k, v in e.items() if k not in ("op", "alvo", "rec"))) if numeros else (e["p2"] if e["op"] in (12, 233, 328, 318, 324, 326) else None,))

    fica = lambda efs: tuple(um(e) for e in efs if visual or e["op"] not in VISUAL)  # noqa: E731
    d, m = b.spl[n], b.magia[n]
    cab = (struct.unpack_from("<H", d, 0x1C)[0], struct.unpack_from("<I", d, 0x34)[0] if numeros else 0, d[0x25], d[0x27])  # tipo, circulo, escola, tipo secundario
    niveis = [(c["alvo"], c["alcance"], c["vel"], c["proj"], lv, fica(e)) if numeros else (c["alvo"], fica(e)) for lv, c, e in m["niveis"]]
    if not numeros:
        niveis = sorted(set(niveis), key=repr)  # um cabecalho por nivel: na familia conta uma vez
    return cab, fica(m["globais"]), tuple(niveis)


def classes(b, **k):
    """{feitico: numero do grupo}: refina ate parar, para duas cadeias iguais cairem juntas (como se minimiza um automato)"""
    classe, antes = dict.fromkeys(b.spl, 0), 0
    while True:
        ids = {}
        nova = {n: ids.setdefault((classe[n], assinatura(b, n, classe, **k)), len(ids)) for n in b.spl}
        if len(ids) == antes:
            return nova
        classe, antes = nova, len(ids)


def efeitos_ficha(d):
    """efeitos presos na ficha (.cre)"""
    if len(d) < 0x2D4:
        return []
    o, n = struct.unpack_from("<II", d, 0x2C4)
    if d[0x33] == 1:
        return [e for i in range(n) if (e := {"op": struct.unpack_from("<I", d, o + 264 * i + 8)[0], "rec": nome8(d[o + 264 * i + 0x28:o + 264 * i + 0x30])})] if o + 264 * n <= len(d) else []
    return [h.efeito(d, o + 48 * i) for i in range(n)] if o + 48 * n <= len(d) else []


def citados_na_conversa(d):
    """simbolos e numeros de feitico numa conversa: ela guarda o texto do roteiro, e Spell(LastTalkedToBy(),DECK_SUN) tem parentese no meio (31/12: cinco cartas do baralho pareciam sem uso)"""
    return re.findall(rb"[A-Za-z][A-Za-z0-9_]{3,}", d) + [x for m in re.findall(rb"(?i)spell\w*\([^\r\n]*", d) for x in re.findall(rb"\b([1-4]\d{3})\b", m)]


def assinaturas(ids):
    """{numero: ('i' ou 's')} das acoes ou gatilhos que recebem feitico: por numero, por nome, ou pelos dois"""
    out = collections.defaultdict(set)
    for x in re.finditer(r"^\s*(\w+)\s+\w+\(([^)]*)\)", ids, re.M):
        if re.search(r"I:Spell\*Spell\b", x[2], re.I):
            out[int(x[1], 0)].add("i")
        elif re.match(r"\w+\s+\w*spell\w*RES\(S:", x[0].strip(), re.I):
            out[int(x[1], 0)].add("s")
    return out


ACAO = re.compile(rb'(?<=AC\n)(\d+)(OB\n(?:(?!AC\n)[^\n]*\n)*?)(-?\d+)((?: -?\d+){4} ?)"([^"\n]*)"( ?"[^"\n]*" ?AC\n)')
GATILHO = re.compile(rb'(?<=TR\n)(\d+)( )(-?\d+)((?: -?\d+){3} ?)"([^"\n]*)"( ?"[^"\n]*" ?OB)')


def lancados(d, acoes, gatilhos):
    """numeros de feitico que um roteiro compilado cita dentro de acao ou gatilho de feitico"""
    d = d.replace(b"\r\n", b"\n")
    return {int(m[3]) for r, quais in ((ACAO, acoes), (GATILHO, gatilhos)) for m in r.finditer(d) if "i" in quais.get(int(m[1]), ())}


def quem_usa(b):
    """{feitico: {(tipo, dono)}}, tipo em ficha, item, feitico, barra, tabela, roteiro, conversa, tela, projetil, motor, biblioteca, numero (o numero esta no roteiro, mas fora de acao de feitico: na duvida nao esta solto)"""
    usa, l = collections.defaultdict(set), b.l

    def efs(lista, tipo, dono):
        for n, como in ligacoes(b, lista, dono if tipo == "feitico" else ""):
            usa[n].add((tipo if como == "lanca" else "barra", dono))

    for n, m in b.magia.items():
        efs(m["globais"] + [e for *_, es in m["niveis"] for e in es], "feitico", n)
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if len(d) >= 0x72:
            o = struct.unpack_from("<I", d, 0x6A)[0]
            efs([h.efeito(d, p) for p in range(o, len(d) - 47, 48)], "item", n)
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if len(d) < 0x2D4:
            continue
        ko, kn, _, _, mo, mn = struct.unpack_from("<6I", d, 0x2A0)
        for o, k in ((ko, kn), (mo, mn)):
            for i in range(k):
                if (x := nome8(d[o + 12 * i:o + 12 * i + 8])) in b.spl:
                    usa[x].add(("ficha", n))
        efs(efeitos_ficha(d), "ficha", n)
    for n in l.nomes("pro"):
        for x in set(re.findall(rb"[A-Za-z0-9_#!-]{3,8}", l.ler(n, "pro")[0x100:])):
            if (x := x.decode().lower()) in b.spl:
                usa[x].add(("projetil", n))
    for n in l.nomes("2da"):
        for x in set(re.findall(r"\S+", l.ler(n, "2da").decode("latin1").lower())):
            if (y := re.sub(r"^(ap|ga)_", "", x)) in b.spl:
                usa[y].add(("tabela", n))
    por_numero = {}
    for x in re.finditer(r"^\s*(\d+)\s+\S", l.ler("spell", "ids").decode("latin1"), re.M):
        k = int(x[1])
        por_numero[k] = f"{ {1: 'sppr', 2: 'spwi', 3: 'spin', 4: 'spcl'}.get(k // 1000, '?') }{k % 1000:03d}"
    acoes, gatilhos = (assinaturas(b.l.ler(n, "ids").decode("latin1")) for n in ("action", "trigger"))
    for ext, tipo in (("bcs", "roteiro"), ("bs", "roteiro"), ("dlg", "conversa")):
        for n in l.nomes(ext) if ext != "bs" else [x[:-3] for x in l.over if x.endswith(".bs")]:
            d = l.ler(n, ext) if ext != "bs" else l.over[f"{n}.bs"].read_bytes()
            for x in set(re.findall(rb'"([^"\s]{3,8})"', d)):
                if (x := x.decode("latin1").lower()) in b.spl:
                    usa[x].add((tipo, n))
            numeros = re.findall(rb"(?<![\d.\-])([1-4]\d{3})(?![\d.])", d) if ext != "dlg" else citados_na_conversa(d)
            certos = lancados(d, acoes, gatilhos) if ext != "dlg" and any(por_numero.get(int(x)) in b.spl for x in numeros) else ()
            for x in set(numeros):
                alvo = por_numero.get(int(x)) if x.isdigit() else simbolos(b).get(x.decode().upper())
                if alvo in b.spl:
                    usa[alvo].add((tipo if ext == "dlg" or int(x) in certos else "numero", n))
    familias = []
    for dono, x, inicio in da_biblioteca([p for n, p in l.over.items() if re.fullmatch(r"uv\w+\.txt", n)] + sorted((RAIZ / "ferramentas").glob("*/*.c")) + sorted((RAIZ / "ferramentas").glob("*.c"))):
        for s in [s for s in b.spl if s.startswith(x)] if inicio else [x] if x in b.spl else []:
            usa[s].add(("biblioteca", dono))
    textos = [(n, p.read_text(encoding="latin1").lower()) for n, p in sorted(l.over.items()) if n.endswith((".lua", ".menu"))]
    for n, t in textos:
        for x in set(re.findall(r"[a-z0-9#_!-]{3,8}", t)):
            if x in b.spl:
                usa[x].add(("tela", n))
        familias += [(x, n) for x in re.findall(r"""["']((?:uv|sp|dw#)[a-z0-9#_]{1,6})(?:%[^"']*["']|["']\s*\.\.)""", t)]
    for p in sorted(Path(l.jogo.pasta if hasattr(l.jogo, "pasta") else b.pasta).glob("*")):
        if p.is_file() and (p.suffix in (".so", ".exe") or not p.suffix) and p.stat().st_size > 10000:
            t = p.read_bytes().lower()
            for x in set(re.findall(rb"[a-z0-9#_!-]{4,8}(?=\0)", t)):
                if (x := x.decode()) in b.spl:
                    usa[x].add(("motor", p.name))
            familias += [(x.decode(), p.name) for x in re.findall(rb"((?:uv|sp)[a-z0-9_#]{1,6})%", t)]
    for x, n in set(familias):
        for s in b.spl:
            if s.startswith(x):
                usa[s].add(("tela", n))
    return usa


def da_biblioteca(arquivos):
    """[(arquivo, nome, so o comeco?)]: o que as nossas bibliotecas (.so) lancam, pelos uv*.txt que elas leem e pelo codigo-fonte. 31/12: a pericias.so lanca UVSW05 e UVSURPR%d, e os dois pareciam sem uso"""
    out = set()
    for p in arquivos:
        t = p.read_text(encoding="latin1").lower()
        if p.suffix == ".txt":
            out |= {(p.name, x, False) for x in re.findall(r"[a-z0-9#_!-]{3,8}", t)}
        else:
            out |= {(p.name, x, bool(f)) for x, f in re.findall(r'"([a-z][a-z0-9#_]{4,7})(%\w+)?"', t)}
    return sorted(out)


_sim = {}


def simbolos(b):
    if not _sim:
        for x in re.finditer(r"^\s*(\d+)\s+(\S+)", b.l.ler("spell", "ids").decode("latin1"), re.M):
            k = int(x[1])
            _sim[x[2].upper()] = f"{ {1: 'sppr', 2: 'spwi', 3: 'spin', 4: 'spcl'}.get(k // 1000, '?') }{k % 1000:03d}"
    return _sim


def alcancados(b, usa):
    """os que alguem que existe usa de verdade, seguindo a cadeia de feitico em feitico"""
    vivos = {n for n, q in usa.items() if any(t not in ("feitico", "barra") for t, _ in q)}
    filhos = collections.defaultdict(set)
    for n, q in usa.items():
        for t, dono in q:
            if t == "feitico" and dono != n:
                filhos[dono].add(n)
    fila = list(vivos)
    while fila:
        for f in filhos[fila.pop()] - vivos:
            vivos.add(f)
            fila.append(f)
    return vivos


def pecas_de(b, nomes):
    """os feiticos que estes lancam, seguindo a cadeia: copia sem uso que tem de ficar na pasta fica inteira"""
    out, fila = set(), list(nomes)
    while fila:
        n = fila.pop()
        m = b.magia[n]
        for x, como in ligacoes(b, m["globais"] + [e for *_, es in m["niveis"] for e in es], n):
            if como == "lanca" and x not in out:
                out.add(x)
                fila.append(x)
    return out


def faz(b, n):
    """'nada' (nenhum efeito), 'aparencia' (so luz, cor e som) ou 'regra'"""
    efs = b.magia[n]["globais"] + [e for *_, es in b.magia[n]["niveis"] for e in es]
    if any(e["op"] not in VISUAL for e in efs):
        return "regra"
    if any(c["proj"] > 1 for _, c, _ in b.magia[n]["niveis"]) and not efs:
        return "aparencia"
    return "aparencia" if efs else "nada"


def juntos(classe, quais):
    g = collections.defaultdict(list)
    for n in quais:
        g[classe[n]].append(n)
    return [sorted(v) for v in g.values() if len(v) > 1]


# o SCS sorteia, a cada instalacao, qual peca de preparo cada mago recebe: a que sobra muda com a montagem, e lista-la por nome parou o 2750 no ensaio de 01/01/2027
PREPARO = re.compile(r"dw#(cc|dt|ms|sq|tg)\d+b?$")
SOBROU = "sai: peça de preparo do SCS que sobrou, sem criatura que a use; o jogo tem as outras do mesmo nome em uso"


SOMBRA = re.compile(r"\buvd\d{3}(?=[a-z]?\b)")
NOMES = Path(__file__).resolve().parent.parent / "docs/sombras-nomes.json"


def pelo_dono(motivos, nomes, sombras):
    """as sombras do 1250 (UVDnnn) sao numeradas na montagem, e o mesmo numero vira outro feitico se uma delas nao nasce. A lista foi escrita com os numeros de `nomes` ({numero: dono});
    aqui cada um vira o numero que o mesmo dono tem neste jogo (`sombras`: {dono: [numeros]}, de univo_eet/dificuldade.json). Dono sem sombra aqui: sai da lista"""
    agora = {f"{k}#{i}".lower(): n.lower() for k, v in sombras.items() for i, n in enumerate(v)}
    de = {n: agora.get(d.lower()) for n, d in nomes.items()}
    some = lambda t: any(de.get(x, x) is None for x in SOMBRA.findall(t))  # noqa: E731
    troca = lambda t: SOMBRA.sub(lambda m: de.get(m[0], m[0]) or m[0], t)  # noqa: E731
    out = dict(motivos)
    for c in ("soltos", "nome_proprio"):
        if c in motivos:
            out[c] = {troca(n): troca(m) for n, m in motivos[c].items() if not some(n)}
    if "grupos" in motivos:
        out["grupos"] = {",".join(g): troca(m) for k, m in motivos["grupos"].items() if len(g := sorted(troca(x) for x in k.split(",") if not some(x))) > 1}
    if "juntar" in motivos:
        out["juntar"] = [g for v in motivos["juntar"] if len(g := [troca(x) for x in v if not some(x)]) > 1]  # sem ordenar: o primeiro e quem fica
    return out


def por_uso(motivos, r):
    """os motivos desta montagem: peca de preparo com nome sai se ninguem a usa e fica se alguem usa, diga a lista o que disser"""
    b = r["base"]
    guia = Path(getattr(b, "pasta", "")) / "univo_eet/dificuldade.json"
    if guia.is_file():
        motivos = pelo_dono(motivos, json.loads(NOMES.read_text(encoding="utf-8")), json.loads(guia.read_text(encoding="utf-8"))["sombras"])
    fixos = {n: m for n, m in motivos.get("soltos", {}).items() if not PREPARO.match(n)}
    return motivos | {"soltos": fixos | {n: SOBROU for n in b.spl if PREPARO.match(n) and n not in r["vivo"] and b.nome(n)}}


def levantar(jogo):
    b = Base(jogo)
    b.pasta = jogo
    usa = quem_usa(b)
    vivo, oque = alcancados(b, usa), {n: faz(b, n) for n in b.spl}
    tinta = {n for n in b.spl if PINTURA.match(n)}
    regra = [n for n in b.spl if oque[n] == "regra" and n not in tinta]
    exato, sem_visual, familia = classes(b, visual=True), classes(b, visual=False), classes(b, visual=False, numeros=False)
    gemeos = juntos(exato, regra)
    em_gemeo = {n: i for i, g in enumerate(gemeos) for n in g}
    visual = [g for g in juntos(sem_visual, regra) if len({exato[n] for n in g}) > 1]
    numero = [g for g in juntos(familia, regra) if len({sem_visual[n] for n in g}) > 1]
    return {"base": b, "usa": usa, "vivo": vivo, "oque": oque, "tinta": tinta, "gemeos": gemeos, "visual": visual, "numero": numero, "em_gemeo": em_gemeo,
            "aparencia_igual": juntos(exato, [n for n in b.spl if oque[n] == "aparencia" and n not in tinta])}


def chave(grupo):
    return ",".join(grupo)


def decisao(grupo, m, b, usa):
    """'fica: motivo', 'junta: quem fica' (ainda a fazer: some da lista quando a versao final nao tiver mais a copia) ou None"""
    proprios = [n for n in grupo if n in m.get("nome_proprio", {})]
    if len(resto := [n for n in grupo if n not in proprios]) < 2 and proprios:
        return "fica: " + m["nome_proprio"][proprios[0]]
    grupo = resto
    for f in m.get("familias", []):
        if all(re.search(f["padrao"], n) for n in grupo) and any(re.search(f.get("so_com", ""), n) for n in grupo) and not (f.get("sem_nome") and any(b.nome(n) for n in grupo)) and not (f.get("barra_a_si") and not all(("barra", n) in usa.get(n, ()) for n in grupo)):
            return f"junta: {min(grupo)}" if f.get("junta") else "fica: " + f["motivo"]
    for q, *saem in m.get("juntar", []):
        if set(grupo) <= {q, *saem}:
            return f"junta: {q}"
    # o que restou de um grupo ja decidido segue a decisao dele (31/12: a quarta aura saiu no 2750 e as outras tres ficaram "sem decisao")
    return next(("fica: " + v for k, v in m.get("grupos", {}).items() if set(grupo) <= set(k.split(","))), None)


def ja_juntou(grupo, usa):
    """True = so um do grupo ainda tem quem o use. Os outros ficaram porque moram no .bif comprado ou um save os cita (enxuga.py conferir diz se algum devia ter saido)"""
    return sum(any(t not in ("tela", "motor", "numero", "barra") and dono not in grupo for t, dono in usa.get(n, ())) for n in grupo) < 2


def relatorio(r, m):
    b, usa = r["base"], r["usa"]
    quem = lambda n: ", ".join(f"{t} {k}" for t, k in sorted(collections.Counter(t for t, _ in usa.get(n, ())).items())) or "ninguem"  # noqa: E731
    out = ["# Feitiços repetidos (P389 e P392)", "", f"Gerado por `feiticos_repetidos.py`; não editar à mão. {len(b.spl)} feitiços lidos, {len(r['tinta'])} deles só de tinta (uma cor por lugar da roupa).", ""]
    for k, titulo in (("gemeos", "Iguais em tudo"), ("visual", "Iguais na regra, com luz ou som diferente")):
        out += [f"## {titulo}", "", "| Códigos | Nome | Quem usa o primeiro | Decisão |", "|---|---|---|---|"]
        for g in sorted(r[k]):
            out.append(f"| {' '.join(g[:12])}{f' e mais {len(g) - 12}' if len(g) > 12 else ''} | {b.nome(g[0])[:40].replace('|', '/')} | {quem(g[0])} | {decisao(g, m, b, usa) or 'FALTA DECIDIR'} |")
        out.append("")
    soltos = sorted(n for n in b.spl if n not in r["vivo"] and n not in r["tinta"])
    out += ["## Ninguém alcança", "", "Nenhuma ficha, item, tabela, roteiro, conversa, tela ou o próprio jogo chega neles. Faltam a prova nos saves e a decisão um a um (P392).", "", "| Código | Nome | O que faz | Decisão |", "|---|---|---|---|"]
    out += [f"| {n} | {b.nome(n)[:40].replace('|', '/')} | {r['oque'][n]} | {m.get('soltos', {}).get(n, 'FALTA DECIDIR')} |" for n in soltos]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--motivos", type=Path, default=MOTIVOS)
    o = ap.parse_args(argv)
    r = levantar(o.jogo)
    b, usa, vivo = r["base"], r["usa"], r["vivo"]
    motivos = por_uso(json.loads(o.motivos.read_text()) if o.motivos.exists() else {}, r)
    soltos = sorted(n for n in b.spl if n not in vivo and n not in r["tinta"])
    com_nome = [n for n in soltos if b.nome(n)]
    print(f"{len(b.spl)} feiticos: {len(r['tinta'])} de tinta (uma por cor), {collections.Counter(r['oque'][n] for n in b.spl if n not in r['tinta'])}")
    print(f"soltos {len(soltos)}, com nome {len(com_nome)}")
    for k in ("gemeos", "visual", "numero", "aparencia_igual"):
        print(f"{k}: {len(r[k])} grupos, {sum(map(len, r[k]))} arquivos")
    if o.json:
        o.json.write_text(json.dumps({"soltos": {n: [b.nome(n), r["oque"][n]] for n in soltos}, "nada": {n: b.nome(n) for n in b.spl if r["oque"][n] == "nada"},
                                      **{k: r[k] for k in ("gemeos", "visual", "numero", "aparencia_igual")},
                                      "usa": {n: sorted(q) for n, q in usa.items()}, "nomes": {n: b.nome(n) for n in b.spl}}, ensure_ascii=False))
    if o.md:
        o.md.write_text(relatorio(r, motivos))
    ds = collections.Counter("ja junto" if (d := decisao(g, motivos, b, usa) or "falta decidir").startswith("junta") and ja_juntou(g, usa) else d.split(":")[0] for g in r["gemeos"] + r["visual"])
    com_par = {n for g in r["gemeos"] + r["visual"] if (decisao(g, motivos, b, usa) or "").startswith("junta") for n in g}
    com_nome = [n for n in com_nome if n in motivos.get("soltos", {}) or n not in com_par]  # a copia que ja ninguem usa responde pelo grupo dela
    sem = [n for n in com_nome if n not in motivos.get("soltos", {})]
    print(f"grupos: {dict(ds)}; soltos com nome sem decisao: {len(sem)}")
    bif = {n for n, k in b.l.jogo.recursos if k == TIPOS["spl"]} & b.spl.keys()
    bif |= pecas_de(b, {n for n in bif if n not in vivo})
    dec = collections.Counter("no .bif comprado" if n in bif and motivos.get("soltos", {}).get(n, "").startswith("sai") else (motivos.get("soltos", {}).get(n) or "falta decidir").split(":")[0] for n in com_nome)
    print(f"soltos com nome: {dict(dec)}")
    falta = ds["junta"] + ds["falta decidir"] + len(sem) + dec["sai"] + dec["reaproveitar"]
    for g in r["gemeos"] + r["visual"]:
        d = decisao(g, motivos, b, usa) or "falta decidir"
        if d == "falta decidir" or d.startswith("junta") and not ja_juntou(g, usa):
            print(f"  {d}: {' '.join(f'{n} ({b.nome(n)})' for n in g)}")
    print(*(f"  solto: {n} ({b.nome(n)}) {motivos.get('soltos', {}).get(n, 'falta decidir')}" for n in com_nome if n in sem or n not in bif and motivos["soltos"][n].startswith(("sai", "reaproveitar"))), sep="\n")
    return int(bool(falta))


if __name__ == "__main__":
    sys.exit(main())

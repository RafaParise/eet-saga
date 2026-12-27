#!/usr/bin/env python3
"""pontos_sem_volta.py - que passagem do jogo nao tem caminho de volta, e o que os roteiros fecham no mapa (so le o jogo; pedidos P284 e P285, 26/12/2026)

Fonte: as portas das areas (.are), o mapa-mundi (.wmp), e as acoes que levam a equipe ou mexem no mapa, nos roteiros (.bcs) e nas conversas (.dlg). Nada de memoria.
Tres tipos de caminho: porta (a pe, quando quiser), mapa (viagem) e cena (roteiro ou conversa leva; em geral uma vez so).
"Sem volta" = cena que leva de A para B, e de B nao se chega a A nem somando porta, mapa e outra cena. E o lado seguro: o que sai na lista nao tem volta mesmo; o mapa
aqui conta como aberto, e quem o fecha sai na lista de fechamentos. Condicao de roteiro nao e julgada: caminho que so abre as vezes conta como caminho.
Uso: python3 ferramentas/pontos_sem_volta.py JOGO [--md docs/SEM-VOLTA.md] [--json ARQ]        saida 0 = leu tudo; 2 = nao deu para ler
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from matriz_mods import JOGOS, RE_NOME, jogo_da_area, so_recursos  # noqa: E402
from missoes import companheiros  # noqa: E402
from unicos_repetidos import textos_dlg  # noqa: E402

LEVA = {91: "LeaveArea", 110: "LeaveAreaLUA", 189: "LeaveAreaLUAPanic", 225: "MoveBetweenAreas", 350: "LeaveAreaLUAEntry", 351: "LeaveAreaLUAPanicEntry", 372: "MoveToCampaign"}
FECHA = {251: "HideAreaOnMap", 374: "RemoveWorldmapAreaFlag"}
ABRE = {170: "RevealAreaOnMap", 373: "AddWorldmapAreaFlag"}
CENA = {120: "StartCutScene"}
UMA_PESSOA = 225  # move so quem executa: conta como viagem da equipe quando quem anda e um dos seis
RE_EQUIPE = re.compile(r"\b(?:Player[1-6]|Protagonist|LeaderOf|PartySlot)", re.I)
CRIA = re.compile(r"CreateCreature\w*|ChangeAIScript|SetAreaScript|StartCutScene\w*", re.I)
MUITAS = 12  # quem esta em mais areas que isto e geral
RE_BCS = re.compile(r"AC\n(\d+)OB\n(.*?)AC\n", re.S)
RE_DLG = re.compile(r'(\w+)\(((?:[^()"]|"[^"]*"|\([^()]*\))*)\)')
POR_NOME = {n.lower(): i for i, n in {**LEVA, **FECHA, **ABRE, **CENA}.items()} | {"movebetweenareaseffect": 225, "startcutsceneex": 120}


def acoes_bcs(t):
    """[(numero da acao, [textos], numeros)]: os textos vem depois do ultimo objeto; antes dele so ha nome de criatura"""
    for m in RE_BCS.finditer(t):
        fim = m[2].rsplit("OB\n", 1)[-1]
        yield int(m[1]), [x.lower() for x in re.findall(r'"([^"]*)"', fim)], [int(x) for x in re.findall(r"-?\d+", fim.split('"')[0])]


def acoes_dlg(t):
    for m in RE_DLG.finditer(t):
        if (n := POR_NOME.get(m[1].lower())) is not None:
            yield n, [x.lower() for x in re.findall(r'"([^"]*)"', m[2])], [int(x) for x in re.findall(r"(?<![\w.\[])-?\d+", re.sub(r'"[^"]*"', "", m[2]))]


def portas(d):
    """{area de destino} das passagens a pe (regiao de tipo 2)"""
    if d[:8] != b"AREAV1.0":
        return set()
    o, n = struct.unpack_from("<I", d, 0x5C)[0], struct.unpack_from("<H", d, 0x5A)[0]
    return {res(d[p + 0x38:p + 0x40]) for p in range(o, o + 0xC4 * n, 0xC4) if struct.unpack_from("<H", d, p + 0x20)[0] == 2} - {""}


def mapa(d):
    """({area: bandeira}, {(de, para)}) de um mapa-mundi"""
    marca, liga = {}, set()
    n, o = struct.unpack_from("<II", d, 8)
    for m in range(n):
        q, oa, ol = struct.unpack_from("<III", d, o + m * 0xB8 + 0x20)
        nome = [res(d[p:p + 8]) for p in range(oa, oa + 0xF0 * q, 0xF0)]
        for i, a in enumerate(nome):
            marca[a] = struct.unpack_from("<I", d, oa + 0xF0 * i + 0x30)[0]
            for k in range(4):
                s, c = struct.unpack_from("<II", d, oa + 0xF0 * i + 0x50 + 8 * k)
                liga |= {(a, nome[struct.unpack_from("<I", d, ol + 0xD8 * j)[0]]) for j in range(s, s + c)}
    return marca, {x for x in liga if x[0] != x[1]}


def seguintes(d):
    """conversas para onde esta passa a palavra"""
    if d[:8] != b"DLG V1.0":
        return set()
    n, o = struct.unpack_from("<II", d, 0x10)
    return {res(d[p + 0x14:p + 0x1C]) for p in range(o, o + 0x20 * n, 0x20) if not struct.unpack_from("<I", d, p)[0] & 8} - {""}


def levantar(l):
    """{'areas', 'porta', 'mapa': {(de, para)}, 'cena': {(de, para): {quem}}, 'fecha'/'abre': [(quem, [areas], alvo, bandeira)], 'marca'}; area '*' = quem leva nao foi ligado a lugar"""
    areas = set(l.nomes("are"))
    existe = {e: set(l.nomes(e)) for e in ("bcs", "dlg", "cre")}
    acoes, vizinho = collections.defaultdict(list), collections.defaultdict(set)
    ids = [x.split(None, 1) for x in l.ler("action", "ids").decode("latin-1").splitlines()]
    cria = {int(x[0]) for x in ids if len(x) == 2 and x[0].isdigit() and x[1].lower().startswith("createcreature")}
    cenas = da_equipe(l, existe["bcs"])
    for b in existe["bcs"]:
        t = l.ler(b, "bcs").decode("latin-1")
        for n, s, i in acoes_bcs(t):
            if n != UMA_PESSOA or b in cenas:
                acoes["bcs", b].append((n, s, i))
            if n in CENA and s and s[0] in existe["bcs"]:
                vizinho["bcs", b].add(("bcs", s[0]))
            elif n in cria:
                vizinho["bcs", b] |= {("cre", x) for x in s if x in existe["cre"]}
    for g in existe["dlg"]:
        d = l.ler(g, "dlg")
        t = textos_dlg(d)
        acoes["dlg", g] = list(acoes_dlg(t))
        vizinho["dlg", g] = {("dlg", x) for x in seguintes(d) if x in existe["dlg"]}
        acoes["dlg", g] = [x for x in acoes["dlg", g] if x[0] != UMA_PESSOA or RE_EQUIPE.search(t)]
        for m in RE_DLG.finditer(t):
            if CRIA.fullmatch(m[1]):
                vizinho["dlg", g] |= {(e, x.lower()) for x in re.findall(r'"([^"]*)"', m[2]) for e in ("cre", "bcs") if x.lower() in existe[e]}

    def citados(n, e, quais):
        nomes = {x.decode("latin-1").lower() for x in RE_NOME.findall(so_recursos(l.ler(n, e), e))}
        return {(q, x) for q in quais for x in nomes if x in existe[q]}
    for c in existe["cre"]:
        vizinho["cre", c] = citados(c, "cre", ("bcs", "dlg"))

    comeco = campanhas(l, areas)
    gente = {("dlg", x) for x in companheiros(l)}  # fala com todo mundo em todo lugar: nao passa a cena adiante
    onde = donos({a: citados(a, "are", ("bcs", "dlg", "cre")) for a in areas}, {k: v for k, v in vizinho.items() if k not in gente})
    r = {"areas": areas, "porta": {(a, b) for a in areas for b in portas(l.ler(a, "are")) if b in areas and b != a}, "mapa": set(), "marca": {}, "comeco": set(comeco.values()),
         "cena": collections.defaultdict(set), "fecha": [], "abre": []}
    for w in l.nomes("wmp"):
        marca, liga = mapa(l.ler(w, "wmp"))
        r["marca"] |= {a: f for a, f in marca.items() if a not in r["marca"]}
        r["mapa"] |= {(a, b) for a, b in liga if a in areas and b in areas}
    for (e, nome), lista in acoes.items():
        de = sorted(onde.get((e, nome), ()))
        if not de or len(de) > MUITAS:
            de = ["*"]  # roteiro geral (feitico, companheiro, conferencia do jogo): nao pertence a um lugar
        for n, s, i in lista:
            if n == 372 and s:
                s = [comeco.get(s[0], "")]
            if n in LEVA and s and s[0] in areas:
                for a in de:
                    if a != s[0]:
                        r["cena"][a, s[0]].add(f"{nome}.{e}")
            elif n in FECHA or n in ABRE:
                if s and s[0]:
                    r["fecha" if n in FECHA else "abre"].append((f"{nome}.{e}", de, s[0], i[0] if n in (373, 374) and i else 0))
    return r


def da_equipe(l, bcs):
    """cenas que movem um dos seis: o objeto 21 a 26 (Player1 a Player6 no object.ids) aparece como quem age"""
    seis = {x.split()[0] for x in l.ler("object", "ids").decode("latin-1").splitlines() if re.match(r"\d+\s+Player[1-6]\s*$", x)}
    marca = re.compile(r"OB\n(?:-?\d+ )+?(?:" + "|".join(sorted(seis)) + r") 0 0 0 0 ")
    return {b for b in bcs if marca.search(l.ler(b, "bcs").decode("latin-1"))}


def donos(raiz, vizinho, passos=6):
    """{recurso: {areas}}: de quem e cada cena; so as areas que chegam a ela no menor numero de passos"""
    perto = {}
    for a, frente in raiz.items():
        visto = set()
        for k in range(passos):
            for x in frente:
                if k < perto.get(x, (99,))[0]:
                    perto[x] = (k, {a})
                elif k == perto[x][0]:
                    perto[x][1].add(a)
            visto |= frente
            frente = {y for x in frente for y in vizinho.get(x, ())} - visto
    return {x: v[1] for x, v in perto.items()}


def campanhas(l, areas):
    """{campanha: area onde ela comeca}, pela coluna STARTARE da campaign.2da"""
    linhas = [x.lower().split() for x in l.ler("campaign", "2da").decode("latin-1").splitlines()[2:]]
    if not linhas or "startare" not in linhas[0]:
        return {}
    col, out = linhas[0].index("startare") + 1, {}
    for x in linhas[1:]:
        if len(x) > col:
            achou = [y for y in l.ler(x[col], "2da").decode("latin-1").lower().split() if y in areas]
            if achou:
                out[x[0]] = achou[0]
    return out


def alcance(de, saidas):
    visto, pilha = {de}, [de]
    while pilha:
        for b in saidas.get(pilha.pop(), ()):
            if b not in visto:
                visto.add(b)
                pilha.append(b)
    return visto


def grafo(*conjuntos):
    g = collections.defaultdict(set)
    for c in conjuntos:
        for a, b in c:
            g[a].add(b)
    return g


def soltas(r):
    """areas onde ninguem chega jogando: nenhum caminho a partir do comeco das campanhas (salas de teste do fabricante)"""
    g = grafo(r["porta"], r["mapa"], r["cena"])
    g_geral = {b for a, b in r["cena"] if a == "*"}
    vivas = set().union(*(alcance(a, g) for a in set(r["comeco"]) | g_geral)) if r["comeco"] else r["areas"]
    return r["areas"] - vivas


def sem_volta(r):
    """[(de, para, quem, 'nunca'|'so por cena'|'so pelo mapa')] das cenas; a que tem volta a pe nao entra"""
    pe, livre, tudo = grafo(r["porta"]), grafo(r["porta"], r["mapa"]), grafo(r["porta"], r["mapa"], r["cena"])
    conta, fora = {}, soltas(r)
    out = []
    for (a, b), quem in sorted(r["cena"].items()):
        if a == "*" or a in fora:
            continue
        if b not in conta:
            conta[b] = [alcance(b, g) for g in (pe, livre, tudo)]
        p, m, t = conta[b]
        if a not in p:
            out.append((a, b, sorted(quem), "so pelo mapa" if a in m else "so por cena" if a in t else "nunca"))
    return out


def linhas_area(r):
    """{area: linhas} para citar como prova (recurso NOME.area do o_que_se_perde.py): 'PORTA|MAPA|CENA a > b', nas duas pontas, com o juizo da volta"""
    livre, tudo = grafo(r["porta"], r["mapa"]), grafo(r["porta"], r["mapa"], r["cena"])
    alc, out = {}, collections.defaultdict(list)
    for tipo, k in (("PORTA", "porta"), ("MAPA", "mapa"), ("CENA", "cena")):
        for a, b in sorted(r[k]):
            if b not in alc:
                alc[b] = alcance(b, livre), alcance(b, tudo)
            volta = "" if a == "*" or a in alc[b][0] else " VOLTA SO POR CENA" if a in alc[b][1] else " SEM VOLTA"
            linha = f"{tipo} {a} > {b}{volta}" + (f" ({', '.join(sorted(r[k][a, b]))})" if k == "cena" else "")
            for x in {a, b} - {"*"}:
                out[x].append(linha)
    return out


def entre_jogos(r):
    """{(jogo, jogo): {tipo: [(de, para)]}}"""
    out, fora = collections.defaultdict(lambda: collections.defaultdict(list)), soltas(r)
    for tipo in ("porta", "mapa", "cena"):
        for a, b in sorted(r[tipo]):
            x, y = jogo_da_area(a), jogo_da_area(b)
            if x and y and x != y and a not in fora:
                out[x, y][tipo].append((a, b))
    return out


def texto_md(r):
    s, e = sem_volta(r), entre_jogos(r)
    t = ["# O que não tem volta (P284 e P285)", "", "Gerado por `ferramentas/pontos_sem_volta.py`; não editar à mão. Lido nos arquivos do jogo. Em partida só foi vista uma: do BG2 ao BG1 pelo mapa (`provar_volta_mapa.py`, 26/12, saída 0). Quem já visitou Nashkel sai pelo portão de Athkatla e chega em 1 dia e 8 horas; quem nunca visitou não a vê no mapa. A marca de Nashkel foi posta no save, não veio de jogar a cena da AR0602.", "",
         f"{len(r['areas'])} áreas, {len(r['porta'])} portas, {len(r['mapa'])} ligações do mapa, {len(r['cena'])} caminhos de cena.", "", "Sem volta = nem porta, nem mapa, nem outra cena leva de volta. O mapa conta aqui como aberto; quem o fecha está na segunda tabela. Condição de roteiro não é julgada.", "", "## Entre os jogos", "", "| De | Para | Porta | Mapa | Cena |", "|---|---|---|---|---|"]
    for (x, y), d in sorted(e.items(), key=lambda i: tuple(map(JOGOS.index, i[0]))):
        cel = [", ".join(f"{a}>{b}" for a, b in d[k][:4]) + (f" e mais {len(d[k]) - 4}" if len(d[k]) > 4 else "") or "-" for k in ("porta", "mapa", "cena")]
        t.append(f"| {x} | {y} | " + " | ".join(cel) + " |")
    t += ["", "## O que os roteiros fecham no mapa", "", "| Quem | Onde | Fecha | Marca |", "|---|---|---|---|"]
    t += [f"| {q} | {', '.join(de[:4])}{' ...' if len(de) > 4 else ''} | {a} | {'some' if not f else f} |" for q, de, a, f in sorted(r["fecha"])]
    for tipo, titulo in (("nunca", "Cena sem caminho de volta nenhum"), ("so por cena", "Cena cuja volta só existe por outra cena")):
        x = [i for i in s if i[3] == tipo]
        t += ["", f"## {titulo} ({len(x)})", "", "| Jogo | De | Para | Quem leva |", "|---|---|---|---|"]
        t += [f"| {jogo_da_area(a) or '?'} | {a} | {b} | {', '.join(q[:4])} |" for a, b, q, _ in x]
    geral = collections.defaultdict(set)
    for (a, b), q in r["cena"].items():
        if a == "*":
            for x in q:
                geral[x].add(b)
    t += ["", f"## Levam a equipe, mas não são de um lugar so ({len(geral)}): olhar um a um", "", "| Quem | Para |", "|---|---|"] + [f"| {q} | {', '.join(sorted(b))} |" for q, b in sorted(geral.items())]
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print(f"nao e uma pasta de jogo: {a.jogo}")
        return 2
    r = levantar(Leitor(a.jogo))
    s = sem_volta(r)
    print(f"{len(r['areas'])} areas, {len(r['porta'])} portas, {len(r['mapa'])} ligacoes do mapa, {len(r['cena'])} caminhos de cena, {len(r['fecha'])} fechamentos do mapa")
    print("cenas sem volta a pe:", dict(collections.Counter(x[3] for x in s)))
    if a.md:
        a.md.write_text(texto_md(r), encoding="utf-8")
    if a.json:
        a.json.write_text(json.dumps({"sem_volta": s, "fecha": r["fecha"], "abre": r["abre"], "entre_jogos": {f"{x}>{y}": d for (x, y), d in entre_jogos(r).items()}}, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

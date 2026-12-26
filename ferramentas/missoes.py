#!/usr/bin/env python3
"""missoes.py - todas as missoes do diario, onde cada uma comeca e com quem (so le o jogo; pedidos P29 e P30, 24/12/2026)

Fonte: createQuest/createEntry do bgee.lua (o diario do proprio jogo), as conversas e os roteiros que poem cada entrada no diario, as criaturas que
tem essas conversas e as areas em que elas estao. Nada de curadoria a mao: missao sem lugar provado no codigo sai na lista de 'sem lugar'.
Uso: python3 ferramentas/missoes.py JOGO [--json ARQ] [--area BG2300] [--gerar mods/univo_eet/lib]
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
from matriz_mods import JOGOS, jogo_da_area  # noqa: E402
from unicos_repetidos import atores_are, textos_dlg  # noqa: E402

RE_QUEST = re.compile(r"^\s*createQuest\s*\(\s*(\d+)", re.M)
RE_ENTRY = re.compile(r"^\s*createEntry\s*\(\s*(\d+)\s*,\s*-?\d+\s*,\s*(\d+)\s*,", re.M)
RE_CRIA = re.compile(r'"([^"]{1,8})"')
# acoes de roteiro compilado que poem linha no diario: AddJournalEntry (173) e SetQuestDone (235), do action.ids; o 1o inteiro e o texto
RE_ACAO_DIARIO = re.compile(r"AC\n(173|235)OB\n.*?\nOB\n(-?\d+) ", re.S)


def diario(texto):
    """{missao: [entradas na ordem]} e {entrada: missao}"""
    m, de = {int(q): [] for q in RE_QUEST.findall(texto)}, {}
    for q, e in RE_ENTRY.findall(texto):
        m.setdefault(int(q), []).append(int(e))
        de.setdefault(int(e), int(q))
    return m, de


def entradas_dlg(d):
    """{entrada: resolvida?} que as respostas de uma conversa poem no diario (bandeira 0x10; 0x100 = resolvida) e as das acoes"""
    out = {}
    if d[:8] != b"DLG V1.0":
        return out
    n, o = struct.unpack_from("<II", d, 0x10)
    for i in range(n):
        f, _t, j = struct.unpack_from("<Iii", d, o + 32 * i)
        if f & 0x10 and j > 0:
            out[j] = out.get(j, False) or bool(f & 0x100)
    for acao, j in re.findall(r"(AddJournalEntry|SetQuestDone)\s*\(\s*(\d+)", textos_dlg(d), re.I):
        out[int(j)] = out.get(int(j), False) or acao.lower() == "setquestdone"
    return out


def entradas_bcs(t):
    return {int(j): a == "235" for a, j in RE_ACAO_DIARIO.findall(t) if int(j) > 0}


def conversas_are(d):
    """{(conversa, criatura)} que a area poe no proprio ator (0x48 do ator): vale no lugar da conversa da ficha"""
    o, n = struct.unpack_from("<I", d, 0x54)[0], struct.unpack_from("<H", d, 0x58)[0]
    pares = {(res(d[p + 0x48:p + 0x50]), res(d[p + 0x80:p + 0x88])) for p in range(o, o + 0x110 * n, 0x110)}
    return {(c, q) for c, q in pares if c and c != "none" and q}


def lugares(l):
    """{criatura: {areas}}, pelos atores da area e pelo que o roteiro dela cria; {roteiro: {areas}}; e {conversa: {(area, criatura)}} do ator"""
    onde, fixo, rot, ator = (collections.defaultdict(set) for _ in range(4))
    cres = set(l.nomes("cre"))
    for g in l.nomes("gam"):  # recrutavel nao esta na area: a partida ja nasce com ele fora da equipe, no lugar dele
        d = l.ler(g, "gam")
        o, n = struct.unpack_from("<II", d, 0x30) if d[:7] == b"GAMEV2." else (0, 0)
        for p in range(o, o + 0x160 * n, 0x160):
            if jogo_da_area(res(d[p + 0x18:p + 0x20])):
                fixo[res(d[p + 0xC:p + 0x14])].add(res(d[p + 0x18:p + 0x20]))
    for a in l.nomes("are"):
        d = l.ler(a, "are")
        if d[:8] != b"AREAV1.0" or not jogo_da_area(a):
            continue
        for c in atores_are(d):
            fixo[c].add(a)
        for conversa, c in conversas_are(d):
            ator[conversa].add((a, c))
        s = res(d[0x94:0x9C])
        rot[s].add(a)
        for c in {x.lower() for x in RE_CRIA.findall(l.ler(s, "bcs").decode("latin-1"))} & cres:
            onde[c].add(a)
    return {**onde, **fixo}, rot, ator  # quem ja mora numa area: so ela; recrutavel citado em dez roteiros nao "comeca" em dez lugares


def levantar(l):
    """[{missao, nome, area, quem, jogo, conversa}] e os numeros das missoes sem lugar provado"""
    texto = l.over["bgee.lua"].read_text(encoding="utf-8", errors="replace")
    m, de = diario(texto)
    onde, rot, ator = lugares(l)
    fala = collections.defaultdict(set)
    nomes = {}
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0" and c in onde:
            fala[res(d[0x2CC:0x2D4])].add(c)
            nomes[c] = struct.unpack_from("<i", d, 0xC)[0] if struct.unpack_from("<i", d, 0xC)[0] > 0 else struct.unpack_from("<i", d, 8)[0]
    fontes = collections.defaultdict(list)  # entrada -> [(area, criatura|None)]
    for n in l.nomes("dlg"):
        lug = [(a, c) for c in fala.get(n, ()) for a in onde[c]] + list(ator.get(n, ()))
        for j, _fim in entradas_dlg(l.ler(n, "dlg")).items():
            if j in de:
                fontes[j] += lug
    for n, areas in rot.items():
        for j in entradas_bcs(l.ler(n, "bcs").decode("latin-1")):
            if j in de:
                fontes[j] += [(a, None) for a in areas]
    out, sem = [], []
    for q, entradas in m.items():
        achou = next((e for e in entradas if fontes.get(e)), None)
        if achou is None:
            sem.append(q)
            continue
        vistos = set()
        for a, c in sorted(fontes[achou], key=lambda x: (x[0], x[1] or "")):
            quem = nomes.get(c, -1)
            if (a, quem) not in vistos:
                vistos.add((a, quem))
                out.append({"missao": q, "nome": l.txt(q), "area": a, "quem": quem, "quem_nome": l.txt(quem) if quem > 0 else "", "jogo": jogo_da_area(a)})
    return out, sem, m


def grupo(area):
    """BG3301 (casa) e BG3300 (cidade) sao o mesmo lugar para quem procura missao"""
    return area[:4]


def nomes_mapa(l):
    """{grupo: numero do nome no mapa-mundi}"""
    w, out = l.ler("worldmap", "wmp"), {}
    n, o = struct.unpack_from("<II", w, 8)
    for m in range(n):
        q, a = struct.unpack_from("<II", w, o + 0xB8 * m + 0x20)
        for k in range(q):
            e = a + 0xF0 * k
            nome = struct.unpack_from("<i", w, e + 0x40)[0]
            if nome > 0 and l.txt(nome):
                out.setdefault(grupo(res(w[e:e + 8])), nome)
    return out


def gerar_lua(l, linhas, m, maximo=4):
    """uvGuiaDados[numero do lugar] = {jogo, nome, {missao, quem}...}; (texto, {grupo: numero}, missoes espalhadas demais)"""
    por = collections.defaultdict(dict)
    grupos_de = collections.defaultdict(set)
    for x in linhas:
        grupos_de[x["missao"]].add(grupo(x["area"]))
    for x in linhas:
        if len(grupos_de[x["missao"]]) <= maximo:
            d = por[grupo(x["area"])]
            if x["missao"] not in d or d[x["missao"]] <= 0:
                d[x["missao"]] = x["quem"]
    todos = sorted({grupo(a) for a in l.nomes("are") if jogo_da_area(a)})
    num, nomes = {g: i for i, g in enumerate(todos, 1)}, nomes_mapa(l)
    t = ["-- Gerado por ferramentas/missoes.py --gerar; nao editar a mao. Lugar, nome no mapa e as missoes que comecam nele (so numeros de texto).", "uvGuiaDados = {"]
    for g in todos:
        ms = ", ".join(f"{{{q}, {max(w, 0)}}}" for q, w in sorted(por[g].items()))
        t.append(f"  [{num[g]}] = {{jogo = '{jogo_da_area(g + '00')}', nome = {nomes.get(g, 0)}, {ms}}},")
    return "\n".join(t) + "\n}\n", num, [q for q, gs in grupos_de.items() if len(gs) > maximo]


def gerar_tpa(l, num):
    """tabela roteiro de area -> numero do lugar; roteiro que serve a dois lugares fica de fora"""
    rot = collections.defaultdict(set)
    for a in l.nomes("are"):
        d = l.ler(a, "are")
        if d[:8] == b"AREAV1.0" and grupo(a) in num and res(d[0x94:0x9C]) not in ("", "none"):
            rot[res(d[0x94:0x9C])].add(num[grupo(a)])
    bons = {s: next(iter(v)) for s, v in rot.items() if len(v) == 1 and l.ler(s, "bcs")}
    pares = [f"~{s}~ => {n}" for s, n in sorted(bons.items())]
    return ("// Gerado por ferramentas/missoes.py --gerar: cada area diz em que lugar do guia a equipe esta.\nACTION_DEFINE_ASSOCIATIVE_ARRAY uv_lugar BEGIN\n"
            + "\n".join("  " + "  ".join(pares[k:k + 6]) for k in range(0, len(pares), 6)) + "\nEND\n"), len(bons)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--area")
    ap.add_argument("--gerar", type=Path, help="pasta lib do univo_eet: escreve guiadados.lua e guialugar.tpa")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    linhas, sem, m = levantar(l)
    com = {x["missao"] for x in linhas}
    print(f"{len(m)} missoes no diario; {len(com)} com lugar provado, {len(sem)} sem; areas com missao: {len({x['area'] for x in linhas})}")
    por = collections.Counter(j for j in JOGOS for q in com if any(x["missao"] == q and x["jogo"] == j for x in linhas))
    print("por jogo:", dict(por))
    if a.area:
        for x in linhas:
            if x["area"] == a.area.lower():
                print(f"  {x['nome']} <- {x['quem_nome'] or '(o lugar)'}")
    if a.gerar:
        lua, num, soltas = gerar_lua(l, linhas, m)
        tpa, scripts = gerar_tpa(l, num)
        (a.gerar / "guiadados.lua").write_text(lua, encoding="utf-8")
        (a.gerar / "guialugar.tpa").write_text(tpa, encoding="utf-8")
        print(f"guia: {len(num)} lugares, {len(com) - len(soltas)} missoes; {len(soltas)} em lugares demais (andam com a equipe); {scripts} roteiros de area")
    if a.json:
        a.json.write_text(json.dumps({"linhas": linhas, "sem": [{"missao": q, "nome": l.txt(q), "entradas": len(m[q])} for q in sem]}, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

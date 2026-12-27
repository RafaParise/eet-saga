#!/usr/bin/env python3
"""missoes.py - todas as missoes do diario, onde cada uma comeca e com quem (so le o jogo; pedidos P29 e P30, 24/12/2026)

Fonte: createQuest/createEntry do bgee.lua (o diario do proprio jogo), as conversas e os roteiros que poem cada entrada no diario, as criaturas que
tem essas conversas e as areas em que elas estao. Nada de curadoria a mao: missao sem lugar provado no codigo sai na lista de 'sem lugar'.
Quem nao tem lugar direto e seguido pela cadeia (quem cria a criatura, quem chama a cena) ate uma area; missao de companheiro e missao espalhada andam com a
equipe (grupo proprio do guia); entrada que o jogo esqueceu de ligar a missao dela vem de docs/missoes-ligadas.json.
Uso: python3 ferramentas/missoes.py JOGO [--json ARQ] [--area BG2300] [--gerar mods/univo_eet/lib | --aplicar | --conferir]
  --aplicar   numa COPIA ja montada (o numero dos textos muda a cada montagem): refaz os dados do guia e liga as entradas no bgee.lua. Pode repetir
  --conferir  saida 0 = toda missao esta no guia instalado ou tem motivo, e toda entrada de missao tem dono; 1 = lista o que falta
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
from unicos_repetidos import atores_are, textos_dlg  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
SEM_DIARIO = LIB.parent / "missoes-sem-diario.json"  # o que o jogo nao registra: pista dos guias publicos, pessoa e area conferidas no jogo (univo-core)
LIGADAS = Path(__file__).resolve().parent.parent / "docs/missoes-ligadas.json"
MARCA = "-- UNIVO P184: entradas que o jogo esqueceu de ligar"

RE_QUEST = re.compile(r"^\s*createQuest\s*\(\s*(\d+)", re.M)
RE_ENTRY = re.compile(r"^\s*createEntry\s*\(\s*(\d+)\s*,\s*-?\d+\s*,\s*(\d+)\s*,", re.M)
RE_CRIA = re.compile(r'"([^"]{1,8})"')
# acoes de roteiro compilado que poem linha no diario: AddJournalEntry (173) e SetQuestDone (235), do action.ids; o 1o inteiro e o texto
RE_ACAO_DIARIO = re.compile(r'AC\r?\n(173|235)OB\r?\n(?:(?!AC\r?\n).)*?OB\r?\n(-?\d+)(?: -?\d+){4} ?"', re.S)  # so a linha dos cinco inteiros; a do alvo tem doze (26/12: lia 0 de 951)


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


def tipos_dlg(d):
    """entradas que a conversa grava como MISSAO (QUEST ou QUEST_DONE), nao como anotacao (INFO)"""
    out = set()
    if d[:8] != b"DLG V1.0":
        return out
    n, o = struct.unpack_from("<II", d, 0x10)
    for i in range(n):
        f, _t, j = struct.unpack_from("<Iii", d, o + 32 * i)
        if f & 0x10 and f & 0x140 and j > 0:
            out.add(j)
    return out | {int(j) for j in re.findall(r"AddJournalEntry\s*\(\s*(\d+)\s*,\s*(?:QUEST\w*|1|2)\b|SetQuestDone\s*\(\s*(\d+)", textos_dlg(d), re.I) for j in j if j}


def limpo(t):
    return " ".join(t.lower().split())


def orfas(l, m, de):
    """([(entrada, missao)], [entrada sem dono nem motivo]) das entradas de missao que o bgee.lua nao liga a nenhuma"""
    d = json.loads(LIGADAS.read_text(encoding="utf-8"))
    titulos = {}
    for q in m:  # dois titulos iguais: vale a que tem mais entradas
        if limpo(l.txt(q)) not in titulos or len(m[q]) > len(m[titulos[limpo(l.txt(q))]]):
            titulos[limpo(l.txt(q)).rstrip(".")] = q
    ligar, soltas = [], []
    for j in sorted({j for n in l.nomes("dlg") for j in tipos_dlg(l.ler(n, "dlg"))} - set(de)):
        t = limpo(l.txt(j))
        dono = next((titulos.get(limpo(b)) for a, b in d["ligar"].items() if t.startswith(limpo(a))), None)
        if dono:
            ligar.append((j, dono))
        elif not any(t.startswith(limpo(a)) if a else not t for a in d["anotacao"]):
            soltas.append(j)
    return ligar, soltas


def companheiros(l):
    """{conversa ou roteiro de recrutavel: numero do nome dele}"""
    linhas = [x.lower().split() for tab in ("pdialog", "interdia") for x in l.ler(tab, "2da").decode("latin-1").splitlines()[3:]]
    dono = {r: x[0] for x in linhas for r in x[1:] if r not in ("***", "none", "multig")}
    dvs, nome, rot = set(dono.values()), {}, {}
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0" and (dv := res(d[0x280:0x2A0])) in dvs:
            n = max(struct.unpack_from("<ii", d, 8))
            if n > 0:
                nome.setdefault(dv, n)
            for k in range(5):
                if (r := res(d[0x248 + 8 * k:0x250 + 8 * k])) == dv:
                    rot[r] = dv
            rot.setdefault(res(d[0x2CC:0x2D4]), dv)
    return {r: nome.get(dv, 0) for r, dv in {**rot, **dono}.items() if r}


def cadeia(l, alvos, onde, rot, comp, passos=4):
    """{conversa ou roteiro: ({areas}, nome do companheiro|None)}: anda por quem cria a criatura, chama a cena ou passa a palavra, ate a primeira area"""
    cita, fala, usa = (collections.defaultdict(set) for _ in range(3))
    for n in l.nomes("dlg"):
        d = l.ler(n, "dlg")
        if d[:8] != b"DLG V1.0":
            continue
        q, o = struct.unpack_from("<II", d, 0x10)
        for r in {x.lower() for x in RE_CRIA.findall(textos_dlg(d))} | {res(d[o + 32 * i + 20:o + 32 * i + 28]) for i in range(q)}:
            cita[r].add(n)
    for n in l.nomes("bcs"):
        for r in {x.lower() for x in RE_CRIA.findall(l.ler(n, "bcs").decode("latin-1"))}:
            cita[r].add(n)
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0":
            for r in {res(d[0x2CC:0x2D4]), *(res(d[0x248 + 8 * k:0x250 + 8 * k]) for k in range(5))}:
                usa[r].add(c)
    rot = {k: set(v) for k, v in rot.items()}
    bcs = set(l.nomes("bcs"))
    for a in l.nomes("are"):  # roteiro de armadilha, porta, bau e passagem
        d = l.ler(a, "are")
        if d[:8] == b"AREAV1.0" and jogo_da_area(a):
            for r in {x.decode("latin-1").lower() for x in RE_NOME.findall(so_recursos(d, "are"))} & bcs:
                rot.setdefault(r, set()).add(a)
    for n in l.nomes("sto"):  # boatos da taverna e do templo: quem abre a loja
        d = l.ler(n, "sto")
        for r in {res(d[0x44:0x4C]), res(d[0x54:0x5C])} if d[:4] == b"STOR" else ():
            cita[r].add(n)
    cres = {c for v in usa.values() for c in v}
    for ext in ("spl", "itm"):  # magia ou item que cria a criatura
        for n in l.nomes(ext):
            for r in {x.decode("latin-1").lower() for x in RE_NOME.findall(l.ler(n, ext))} & cres:
                cita[r].add(n)
    out = {}
    for alvo in alvos:
        if alvo in comp:
            out[alvo] = (set(), comp[alvo])
            continue
        frente, visto = {alvo}, set()
        for _ in range(passos):
            for r in sorted(frente & set(comp)):  # so vale se nenhuma area aparecer: a Hexxat comenta o Kangaxx, mas a missao nao e dela
                out.setdefault(alvo, (set(), comp[r]))
            frente -= set(comp)
            cres = {c for r in frente for c in usa.get(r, ())}
            if areas := {a for r in frente for a in rot.get(r, ())} | {a for c in cres for a in onde.get(c, ())}:
                out[alvo] = (areas, None)
                break
            visto |= frente | cres
            frente = {q for r in frente | cres for q in cita.get(r, ())} - visto - {"", "none", "baldur"}
            if not frente:
                break
    return out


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
    for j, dono in (orfas(l, m, de)[0] if LIGADAS.exists() else []):
        m[dono].append(j)
        for n in l.nomes("dlg") if j not in fontes else ():
            if j in tipos_dlg(l.ler(n, "dlg")):
                fontes[j] += [(a, c) for c in fala.get(n, ()) for a in onde[c]] + list(ator.get(n, ()))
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


def jogo_vizinho(q, ordem, jogo_de):
    """o jogo da maioria das vinte vizinhas na lista do diario, que vem jogo por jogo"""
    i = ordem.index(q)
    perto = collections.Counter(jogo_de[x] for x in ordem[max(0, i - 10):i + 11] if x in jogo_de).most_common(1)
    return perto[0][0] if perto else JOGOS[0]


def pela_equipe(l, linhas, sem, m):
    """acha o que levantar() deixou sem lugar: (linhas a mais, [(missao, companheiro, jogo)], {missao: motivo})"""
    de = {e: q for q in sem for e in m[q]}
    quem_poe = collections.defaultdict(set)
    for ext, ler in (("dlg", entradas_dlg), ("bcs", lambda d: entradas_bcs(d.decode("latin-1")))):
        for n in l.nomes(ext):
            for j in ler(l.ler(n, ext)):
                if j in de:
                    quem_poe[de[j]].add(n)
    onde, rot, _ator = lugares(l)
    achou = cadeia(l, {n for v in quem_poe.values() for n in v}, onde, rot, companheiros(l))
    jogo_de, ordem = {x["missao"]: x["jogo"] for x in linhas}, list(m)
    mais, equipe, motivo = [], [], {}
    for q in sem:
        perto = jogo_vizinho(q, ordem, jogo_de)
        r = [achou[n] for n in sorted(quem_poe[q]) if n in achou]
        areas = {a for ar, _ in r for a in ar}
        if (comp := next((c for _, c in r if c is not None), None)) is not None and not areas:
            equipe.append((q, comp, perto))
        elif areas:
            mais += [{"missao": q, "nome": l.txt(q), "area": a, "quem": -1, "quem_nome": "", "jogo": jogo_da_area(a)} for a in sorted(areas)]
        elif quem_poe[q]:
            motivo[q] = "posta no diario por " + ", ".join(sorted(quem_poe[q])[:4]) + ", que nada no jogo chama"
        else:
            motivo[q] = "missao vazia no diario do jogo" if not m[q] else "nenhuma conversa nem roteiro do jogo a poe no diario"
    return mais, equipe, motivo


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


def gerar_lua(l, linhas, m, maximo=4, equipe=(), num=None):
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
    num, nomes = dict(num or {}), nomes_mapa(l)
    for g in todos:  # lugar que os roteiros instalados nao numeraram fica depois deles
        num.setdefault(g, max(num.values(), default=0) + 1)
    todos.sort(key=num.get)
    t = ["-- Gerado por ferramentas/missoes.py --gerar; nao editar a mao. Lugar, nome no mapa e as missoes que comecam nele (so numeros de texto).", "uvGuiaDados = {"]
    for g in todos:
        ms = ", ".join(f"{{{q}, {max(w, 0)}}}" for q, w in sorted(por[g].items()))
        t.append(f"  [{num[g]}] = {{jogo = '{jogo_da_area(g + '00')}', nome = {nomes.get(g, 0)}, {ms}}},")
    soltas = [q for q, gs in grupos_de.items() if len(gs) > maximo]
    jogo_de = {x["missao"]: x["jogo"] for x in linhas}
    t += ["}", "-- missoes que andam com a equipe: as dos companheiros {missao, companheiro} e as que acontecem em muitos lugares {missao, 0}", "uvGuiaEquipe = {"]
    for j in JOGOS:
        ms = [(q, c) for q, c, jj in equipe if jj == j] + [(q, 0) for q in sorted(soltas) if jogo_vizinho(q, list(m), jogo_de) == j]
        t.append(f"  {{jogo = '{j}', nome = 0, andam = true, " + ", ".join(f"{{{q}, {max(c, 0)}}}" for q, c in ms) + "},")
    return "\n".join(t) + "\n}\n", num, soltas


def num_instalado(l):
    """{grupo: numero} que os roteiros de area do jogo ja gravam em UVLUGAR: o guia tem de usar o mesmo"""
    out = {}
    for a in l.nomes("are"):
        d = l.ler(a, "are")
        if d[:8] == b"AREAV1.0" and jogo_da_area(a):
            if x := re.search(r'OB\n(\d+) [^\n]*"(?:GLOBAL)?UVLUGAR"', l.ler(res(d[0x94:0x9C]), "bcs").decode("latin-1")):
                out.setdefault(grupo(a), int(x[1]))
    return out


def sem_marca(texto):
    """o bgee.lua do jogo, sem o nosso bloco (tambem o de 25/12, que ficava no fim do arquivo)"""
    return re.sub(r"[ \t]*" + re.escape(MARCA) + r"\n(?:[ \t]*createEntry[ \t]*\([^\n]*(?:\n|$))*", "", texto)


def texto_bgee(texto, ligar):
    """bgee.lua com as entradas esquecidas ligadas DENTRO de buildQuestsTable(), que e quem cria a tabela quests; no fim do arquivo o jogo nem abria (26/12). Repetir nao duplica"""
    texto = sem_marca(texto)
    ini = texto.index("function buildQuestsTable()")
    fim = texto.index("\nend", ini) + 1
    return texto[:fim] + "\t" + MARCA + "\n" + "".join(f"\tcreateEntry\t( {q}, -1, {j}, {{}}, nil )\n" for j, q in ligar) + texto[fim:]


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


def sem_diario(l, num, itens):
    """(lua do uvGuiaFora, [defeito]): as missoes que o jogo nao poe no diario. A pessoa entra pelo numero do nome dela, que ja vem em portugues"""
    por, ruim, tem = collections.defaultdict(list), [], set(l.nomes("cre"))
    for x in itens:
        n, quem = num.get(grupo(x["area"])), 0
        if x["criatura"]:
            if x["criatura"] not in tem:
                ruim.append(f"sem registro no diario: {x['nome']}: nao ha a criatura {x['criatura']}")
                continue
            d = l.ler(x["criatura"], "cre")
            quem = next((r for r in struct.unpack_from("<ii", d, 8)[::-1] if r > 0 and l.txt(r).strip() not in ("", "<NO TEXT>")), 0)
        if not n:
            ruim.append(f"sem registro no diario: {x['nome']}: o lugar {x['area']} nao esta no guia")
            continue
        por[n].append((x["nome"], quem))
    linhas = [f"  [{n}] = {{" + ", ".join(f"{{[[{a}]], {q}}}" for a, q in v) + "}," for n, v in sorted(por.items())]
    return "-- missoes sem registro no diario do jogo: {nome, pessoa}; o jogo nao diz se foram feitas\nuvGuiaFora = {\n" + "\n".join(linhas) + "\n}\n", ruim


def guia(l, aplicar):
    """--aplicar e --conferir"""
    bg = l.over["bgee.lua"].read_text(encoding="utf-8", errors="replace")
    crua, de = diario(sem_marca(bg))
    ligar, sem_dono = orfas(l, crua, de)
    if aplicar:
        l.over["bgee.lua"].write_text(texto_bgee(bg, ligar), encoding="utf-8")
    linhas, sem, m = levantar(l)
    mais, equipe, motivo = pela_equipe(l, linhas, sem, m)
    lua, num, soltas = gerar_lua(l, linhas + mais, m, equipe=equipe, num=num_instalado(l))
    itens = json.loads(SEM_DIARIO.read_text(encoding="utf-8"))
    fora, ruim_fora = sem_diario(l, num, itens)
    inteiro = (LIB / "guia.lua").read_text(encoding="utf-8") + lua + fora
    if aplicar:
        l.over["m_uvguia.lua"].write_text(inteiro, encoding="utf-8")
    posto = l.over["m_uvguia.lua"].read_text(encoding="utf-8")
    no_guia = {int(q) for q in re.findall(r"\{(\d+), \d+\}", posto)}
    ruins = [f"fora do guia, sem motivo: {q} {l.txt(q)}" for q in m if q not in no_guia and q not in motivo]
    ruins += [f"entrada de missao sem dono: {j} {l.txt(j)[:80]!r}" for j in sem_dono]
    ruins += ruim_fora
    ruins += [] if posto == inteiro else ["o guia instalado nao e o deste jogo: rode --aplicar"]
    ruins += [] if aplicar or not ligar or texto_bgee(bg, ligar) == bg else [f"{len(ligar)} entradas por ligar no bgee.lua, ou ligadas fora do lugar: rode --aplicar"]
    print(f"{len(m)} missoes: {len(no_guia)} no guia ({len(mais and {x['missao'] for x in mais})} pela cadeia, {len(equipe)} de companheiros, {len(soltas)} em muitos lugares), "
          f"{len(motivo)} com motivo; {len(ligar)} entradas ligadas; mais {len(itens) - len(ruim_fora)} sem registro no diario")
    print(*(f"  motivo: {q} {l.txt(q)[:60]}: {t}" for q, t in motivo.items()), *(f"FALTA {x}" for x in ruins), sep="\n")
    return int(bool(ruins))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--area")
    ap.add_argument("--gerar", type=Path, help="pasta lib do univo_eet: escreve guiadados.lua e guialugar.tpa")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    if a.aplicar and "/Jogos/_prova-" not in str(a.jogo.resolve()):
        ap.error("--aplicar so numa copia ~/Jogos/_prova-*")
    if a.aplicar or a.conferir:
        return guia(l, a.aplicar)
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

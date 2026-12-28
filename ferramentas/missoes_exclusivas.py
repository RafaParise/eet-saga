#!/usr/bin/env python3
"""missoes_exclusivas.py - que escolha fecha uma missao para sempre, e ate que capitulo cada uma ainda anda (so le o jogo; pedido P285, 27/12/2026)

Fonte: as missoes do diario (bgee.lua), e cada resposta de conversa (.dlg) e bloco de roteiro (.bcs) que escreve nelas, com as variaveis que exige e as que grava.
Uma missao FECHA quando alguem grava numa variavel um valor com que NENHUM dos lugares que escrevem nela pode mais acontecer, e nada no jogo devolve um valor que sirva.
"exclui"  = quem grava escreve no diario de OUTRA missao na mesma hora: escolher uma perde a outra;   "escolha" = quem grava nao escreve em missao nenhuma.
Lado seguro: a condicao de uma conversa so conta se valer em todos os caminhos ate a resposta; condicao dentro de OU, variavel somada e variavel local ficam de fora.
Por isso o que sai aqui e candidato com lugar e linha para ler, e o que NAO sai nao esta provado: perda por morte, por sumico de alguem, por prazo (timer) ou por area que fecha nao passa por
variavel; area que fecha e com o pontos_sem_volta.py.
Uso: python3 ferramentas/missoes_exclusivas.py JOGO [--json ARQ] [--missao TEXTO]        saida 0 = leu tudo; 2 = nao deu para ler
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
from missoes import diario  # noqa: E402

OPS = {16399: "=", 16436: ">", 16437: "<"}
NOMES = {"global": "=", "globalgt": ">", "globallt": "<"}
OU = 0x4089
RE_GAT = re.compile(r'(!?)\s*(\w+)\s*\(((?:[^()"]|"[^"]*"|\([^()]*\))*)\)')
RE_TR = re.compile(r'TR\r?\n(\d+) (-?\d+) (\d+) -?\d+ -?\d+ "([^"]*)" "([^"]*)" OB')
RE_RS = re.compile(r"\nRS(?=\r?\n)")  # a LINHA RS separa condicao e resposta; as letras RS tambem estao em CRUSADERS e PERSON
RE_AC = re.compile(r'AC\r?\n(\d+)OB\r?\n(.*?)AC\r?\n', re.S)
RE_FIM_AC = re.compile(r'(-?\d+) -?\d+ -?\d+ -?\d+ -?\d+ ?"([^"]*)" "([^"]*)" *$')
NUM = re.compile(r"-?\d+$")
RE_ONDE = re.compile(r"(.+)\.dlg fala (\d+) resposta (\d+)")


def serve(atomo, v):
    """o valor v cumpre a condicao?"""
    op, n, nega = atomo
    return ({"=": v == n, ">": v > n, "<": v < n}[op]) != nega


def condicoes_dlg(t):
    """{(variavel, condicao)} das variaveis GLOBAL que o texto exige; o que esta dentro de OR nao e exigido"""
    out, ou = set(), 0
    for m in RE_GAT.finditer(t):
        nome = m[2].lower()
        if nome == "or":
            ou = int(m[3]) if m[3].strip().isdigit() else 0
        elif ou:
            ou -= 1
        elif nome in NOMES:
            a = [x.strip().strip('"').lower() for x in m[3].split(",")]
            if len(a) == 3 and a[1] == "global" and NUM.match(a[2]):
                out.add((a[0], (NOMES[nome], int(a[2]), bool(m[1]))))
    return frozenset(out)


def acoes_dlg(t):
    """({variavel: valor}, {variavel de valor incerto}, {entradas do diario}) que o texto grava"""
    poe, solta, diz = {}, set(), set()
    for m in RE_GAT.finditer(t):
        nome, a = m[2].lower(), [x.strip().strip('"').lower() for x in m[3].split(",")]
        if nome == "setglobal" and len(a) == 3 and a[1] == "global":
            if NUM.match(a[2]):
                poe[a[0]] = int(a[2])
            else:
                solta.add(a[0])
        elif "global" in nome and nome not in ("setglobal", "setglobaltimer", "realsetglobaltimer") and a and a[0]:
            solta.add(a[0])
        elif nome in ("addjournalentry", "setquestdone") and a[0].isdigit():
            diz.add(int(a[0]))
    return poe, solta, diz


def blocos_bcs(t):
    """[(condicoes, poe, solta, diz)]: um por resposta de cada bloco do roteiro compilado"""
    for b in re.split(r"(?:^|\n)CR\r?\n", t):
        if "CO" not in b or not RE_RS.search(b):
            continue
        antes, depois = RE_RS.split(b, 1)
        exige, ou = set(), 0
        for m in RE_TR.finditer(antes):
            n = int(m[1])
            if n == OU:
                ou = int(m[2])
            elif ou:
                ou -= 1
            elif n in OPS and m[4][:6].upper() == "GLOBAL":
                exige.add((m[4][6:].lower(), (OPS[n], int(m[2]), bool(int(m[3]) & 1))))
        for r in re.split(r"(?<=\n)RE\r?\n", depois)[1:]:
            poe, solta, diz = {}, set(), set()
            for a in RE_AC.finditer(r):
                n, f = int(a[1]), RE_FIM_AC.search(a[2].strip())
                if not f:
                    continue
                v = f[2][6:].lower() if f[2][:6].upper() == "GLOBAL" else None
                if n == 30 and v:
                    poe[v] = int(f[1])
                elif n in (109, 255, 364, 446):
                    solta |= {x[6:].lower() if x[:6].upper() == "GLOBAL" else x.lower() for x in (f[2], f[3]) if x}
                elif n in (173, 235):
                    diz.add(int(f[1]))
            if poe or solta or diz:
                yield frozenset(exige), poe, solta, diz


def ler_dlg(d):
    """(estados [(1a resposta, quantas, condicao)], respostas [(bandeira, entrada, condicao, acao, conversa, estado)], condicoes, acoes)"""
    if d[:8] != b"DLG V1.0":
        return [], []
    ne, oe, nr, orr, oce, nce, ocr, ncr, oa, na = struct.unpack_from("<10I", d, 8)

    def textos(o, n):
        return [d[p:p + q].decode("latin-1") for p, q in (struct.unpack_from("<II", d, o + 8 * i) for i in range(n))]
    ce, cr, ac = textos(oce, nce), textos(ocr, ncr), textos(oa, na)
    es = []
    for i in range(ne):
        _t, r, n, c = struct.unpack_from("<iIIi", d, oe + 16 * i)
        es.append((r, n, ce[c] if 0 <= c < nce else None))
    rs = []
    for i in range(nr):
        f, _t, j, c, a, dlg, s = struct.unpack_from("<Iiiii8sI", d, orr + 32 * i)
        rs.append((f, j if f & 0x10 and j > 0 else 0, cr[c] if f & 2 and 0 <= c < ncr else "", ac[a] if f & 4 and 0 <= a < na else "", None if f & 8 else res(dlg).lower(), s))
    return es, rs


def lugares_dlg(conversas):
    """[(lugar, condicoes, poe, solta, diz)] de todas as conversas; conversas: {nome: ler_dlg()}. A condicao anda de fala em fala: num estado vale so o que TODOS os caminhos ate ele exigem"""
    vale, fila = {}, collections.deque()

    def chega(k, c):
        velho = vale.get(k)
        novo = c if velho is None else velho & c
        if novo != velho:
            vale[k] = novo
            fila.append(k)
    cond = {n: [condicoes_dlg(r[2]) for r in rs] for n, (_, rs) in conversas.items()}
    for n, (es, _) in conversas.items():
        for i, (_, _, c) in enumerate(es):
            if c is not None:
                chega((n, i), condicoes_dlg(c))
    while fila:
        n, i = k = fila.popleft()
        es, rs = conversas[n]
        for j in range(es[i][0], min(es[i][0] + es[i][1], len(rs))):
            para = rs[j][4], rs[j][5]
            if para[0] in conversas and para[1] < len(conversas[para[0]][0]):
                chega(para, vale[k] | cond[n][j])
    for n, (es, rs) in conversas.items():
        for i, (a, q, _) in enumerate(es):
            if (n, i) not in vale:  # estado que so um roteiro abre: nada se sabe do caminho
                vale[n, i] = frozenset()
            for j in range(a, min(a + q, len(rs))):
                poe, solta, diz = acoes_dlg(rs[j][3])
                if rs[j][1]:
                    diz.add(rs[j][1])
                if poe or solta or diz:
                    yield f"{n}.dlg fala {i} resposta {j - a + 1}", vale[n, i] | cond[n][j], poe, solta, diz


def seguidor(conversas):
    """segue(onde, var, v): os lugares a que a MESMA conversa ainda chega depois da resposta `onde` ter gravado v em var. A condicao da entrada ja passou; so vale a das respostas dali em diante"""
    cond = {n: [condicoes_dlg(r[2]) for r in rs] for n, (_, rs) in conversas.items()}
    feito = {}

    def segue(onde, var, v):
        p = RE_ONDE.fullmatch(onde)
        if not p or p[1] not in conversas:
            return frozenset()
        r = conversas[p[1]][1][conversas[p[1]][0][int(p[2])][0] + int(p[3]) - 1]
        k = r[4], r[5], var, v
        if k not in feito:
            vistos, fila, acha = {k[:2]}, [k[:2]], set()
            while fila:
                n, i = fila.pop()
                if n not in conversas or i >= len(conversas[n][0]):
                    continue
                (a, q, _), rs = conversas[n][0][i], conversas[n][1]
                for j in range(a, min(a + q, len(rs))):
                    if all(serve(c, v) for x, c in cond[n][j] if x == var):
                        acha.add(f"{n}.dlg fala {i} resposta {j - a + 1}")
                        para = rs[j][4], rs[j][5]
                        if para not in vistos:
                            vistos.add(para)
                            fila.append(para)
            feito[k] = frozenset(acha)
        return feito[k]
    return segue


def fechos(lugares, de, segue=None):
    """[{missao, variavel, valor, onde, tipo, outras}]; lugares: [(lugar, condicoes, poe, solta, diz)]; de: {entrada: missao}; segue: do seguidor(), sem ele a conversa que grava e continua conta como fim"""
    escreve, grava, solta = collections.defaultdict(list), collections.defaultdict(lambda: collections.defaultdict(list)), set()
    for x in lugares:
        solta |= x[3]
        ms = {de[e] for e in x[4] if e in de}
        for m in ms:
            escreve[m].append(x)
        for var, v in x[2].items():
            grava[var][v].append((x[0], ms, x[1]))
    out = []
    for m, xs in escreve.items():
        for var in set.intersection(*[{a for a, _ in x[1]} for x in xs]) - solta - {"chapter"}:
            exige = [[c for a, c in x[1] if a == var] for x in xs]

            def anda(v, exige=exige):
                return any(all(serve(c, v) for c in cs) for cs in exige)

            for v, quem in grava[var].items():
                if any(anda(w) for w in _chega(grava[var], var, v)):
                    continue
                for onde, ms, _ in quem:
                    if m in ms and len(ms) == 1:
                        continue  # a propria missao andando ou acabando
                    if segue and not {x[0] for x in xs}.isdisjoint(segue(onde, var, v)):
                        continue  # a conversa ainda chega na missao depois de gravar
                    out.append({"missao": m, "variavel": var, "valor": v, "onde": onde, "tipo": "exclui" if ms - {m} else "escolha", "outras": sorted(ms - {m})})
    return out


def _chega(grava, var, v):
    """os valores a que var ainda chega saindo de v, em quantos passos for (v incluso)"""
    vistos, fila = {v}, [v]
    while fila:
        u = fila.pop()
        for w in grava:
            if w not in vistos and _volta(grava[w], var, u):
                vistos.add(w)
                fila.append(w)
    return vistos


def _volta(quem, var, v):
    """alguem que grava um valor bom pode agir com a variavel em v?"""
    return any(all(serve(c, v) for a, c in exige if a == var) for _, _, exige in quem)


def capitulos(lugares, de, maximo=30):
    """{missao: ultimo capitulo em que ainda anda}, so de quem para antes do fim"""
    fim = {}
    for _, exige, _, _, diz in lugares:
        cs = [c for a, c in exige if a == "chapter"]
        ate = max((v for v in range(maximo + 1) if all(serve(c, v) for c in cs)), default=-1)
        for m in {de[e] for e in diz if e in de}:
            fim[m] = max(fim.get(m, -1), ate)
    return {m: v for m, v in fim.items() if 0 <= v < maximo}


def levantar(l):
    texto = l.over["bgee.lua"].read_text(errors="replace") if "bgee.lua" in l.over else l.ler("bgee", "lua").decode("utf-8", "replace")
    _, de = diario(texto)
    conversas = {n: ler_dlg(l.ler(n, "dlg")) for n in l.nomes("dlg")}
    lug = list(lugares_dlg(conversas))
    for n in l.nomes("bcs"):
        for i, x in enumerate(blocos_bcs(l.ler(n, "bcs").decode("latin-1")), 1):
            lug.append((f"{n}.bcs resposta {i}", *x))
    return lug, de, seguidor(conversas)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--missao", help="so as missoes com este texto no nome")
    o = ap.parse_args(argv)
    if not (o.jogo / "chitin.key").is_file():
        print("SEM PROVA: nao e pasta de jogo:", o.jogo)
        return 2
    l = Leitor(o.jogo)
    lug, de, segue = levantar(l)
    if not lug or not de:
        print("SEM PROVA: diario ou conversas nao lidos")
        return 2
    nome = {m: l.txt(m) or str(m) for m in set(de.values())}
    fs = fechos(lug, de, segue)
    caps = capitulos(lug, de)
    com = {de[e] for x in lug for e in x[4] if e in de}
    if o.json:
        o.json.write_text(json.dumps({"fechos": [{**f, "nome": nome[f["missao"]], "outras_nomes": [nome[x] for x in f["outras"]]} for f in fs],
                                      "capitulos": {nome[m]: v for m, v in caps.items()}}, ensure_ascii=False, indent=1))
    por = collections.defaultdict(list)
    for f in fs:
        por[f["tipo"], f["missao"]].append(f)
    for (tipo, m), xs in sorted(por.items(), key=lambda z: (z[0][0] != "exclui", nome[z[0][1]])):
        if not o.missao or o.missao.lower() in nome[m].lower():
            print(f"{tipo:7} {nome[m][:50]:50} {'; '.join(sorted({'%s=%s em %s%s' % (f['variavel'], f['valor'], f['onde'], ' (' + ', '.join(nome[x] for x in f['outras']) + ')' if f['outras'] else '') for f in xs})[:3])[:260]}")
    print(f"{len(com)} missoes com lugar que escreve nelas, de {len(nome)}; {len(lug)} lugares lidos")
    print(f"fecham por escolha de outra missao: {len({m for t, m in por if t == 'exclui'})}; por escolha sem diario: {len({m for t, m in por if t == 'escolha'})}; param num capitulo: {len(caps)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

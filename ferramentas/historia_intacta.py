#!/usr/bin/env python3
"""historia_intacta.py - P87: o que cada mod de personagem mudou do ORIGINAL (diálogo, roteiro, área, ficha, tabela, texto). Só lê (24/12/2026).

  python3 ferramentas/historia_intacta.py ANTES DEPOIS [--json ARQ] [--md ARQ] [--mod PEDAÇO]

ANTES é a cópia do jogo sem os mods; DEPOIS é a mesma cópia com eles. Quem mudou o quê sai do próprio WeiDU: cada componente guarda em BACKUP/N o arquivo como
estava antes dele (MAPPINGS.N) e a lista do que tocou (UNINSTALL.N). O que veio de .bif não tem guarda: vale o de ANTES. Mudança que ninguém registrou aparece à parte.
Acréscimo não é defeito. GRAVE: fala, resposta, bloco, ator ou texto original que sumiu ou virou outro. LEVE: ganhou condição, ação ou desvio que volta ao mesmo lugar.
"""
import argparse
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chave_jogo import K  # noqa: E402

TIPOS = {1: "BMP", 2: "MVE", 4: "WAV", 6: "PLT", 1000: "BAM", 1001: "WED", 1002: "CHU", 1003: "TIS", 1004: "MOS", 1005: "ITM", 1006: "SPL", 1007: "BCS", 1008: "IDS",
         1009: "CRE", 1010: "ARE", 1011: "DLG", 1012: "2DA", 1013: "GAM", 1014: "STO", 1015: "WMP", 1016: "EFF", 1017: "BS", 1018: "CHR", 1019: "VVC", 1020: "VEF",
         1021: "PRO", 1022: "BIO", 1023: "WBM", 1024: "FNT", 1026: "GUI", 1027: "SQL", 1028: "PVRZ", 1029: "GLSL", 1032: "MENU", 1033: "LUA", 1034: "TTF", 1035: "PNG", 0x802: "INI"}
NENHUM = 0xFFFFFFFF
TEXTO = {"2DA", "IDS", "INI", "LUA", "MENU", "GLSL", "SQL", "BIO"}


class Jogo(K):
    """todo recurso do jogo pelo nome 'X.DLG': o override na frente do .bif (sem abrir o cabeçalho do .bif a cada leitura)"""
    def __init__(s, pasta):
        super().__init__(pasta)
        s.solto = {p.name.upper(): p for p in (s.j / "override").iterdir() if p.is_file()}
        s.chave = {f"{n}.{TIPOS[t]}": (n, t) for (n, t) in s.r if t in TIPOS}
        s.tabelas = {}

    def nomes(s, *tipos):
        return sorted({n for n in (*s.solto, *s.chave) if n.rpartition(".")[2] in tipos})

    def do_bif(s, nome):
        if nome not in s.chave:
            return None
        loc = s.r[s.chave[nome]]
        i = loc >> 20
        if i not in s.tabelas:
            p = s.j
            for parte in s.bif[i].split("/"):
                p = p / parte if (p / parte).exists() else next((x for x in p.iterdir() if x.name.lower() == parte.lower()), p / parte)
            if not p.is_file():
                return None
            with open(p, "rb") as f:
                nf, _, o = struct.unpack_from("<III", f.read(20), 8)
                f.seek(o)
                t = f.read(16 * nf)
            s.tabelas[i] = p, {a & 0x3FFF: (b, c) for a, b, c, _ in struct.iter_unpack("<IIII", t)}
        p, t = s.tabelas[i]
        if loc & 0x3FFF not in t:
            return None
        de, tam = t[loc & 0x3FFF]
        with open(p, "rb") as f:
            f.seek(de)
            return f.read(tam)

    def dado(s, nome):
        p = s.solto.get(nome)
        return p.read_bytes() if p else s.do_bif(nome)


def frases(t):
    """'Global("X","GLOBAL",1) !Dead("y")' vira lista de comandos sem espaço nem caixa, para comparar"""
    t = re.sub(r'("[^"]*")|//[^\n]*', lambda m: m[1] or "", t)  # // dentro de aspas e texto, nao comentario
    out, atual, aspas, fundo = [], "", False, 0
    for c in t:
        if c == '"':
            aspas = not aspas
        if not aspas and c.isspace():
            continue
        atual += c.lower()
        if not aspas:
            fundo += (c == "(") - (c == ")")
            if c == ")" and fundo <= 0:
                out.append(atual)
                atual, fundo = "", 0
    return tuple(out + ([atual] if atual else []))


def dlg(d):
    """[(texto, condição, [(texto, diário, condição, ação, diálogo, estado)])] de cada estado"""
    if d[:4] != b"DLG ":
        return []
    ns, os_, nt, ot, oe, ne, oc, nc, oa, na = struct.unpack_from("<10I", d, 8)

    def tabela(o, n):
        return [d[a:a + b].decode("latin-1").rstrip("\0") for a, b in struct.iter_unpack("<II", d[o:o + 8 * n])]
    est, con, aco = tabela(oe, ne), tabela(oc, nc), tabela(oa, na)

    def pega(t, i):
        return t[i] if i < len(t) else ""
    trans = []
    for f, tx, di, ic, ia, prox, para in struct.iter_unpack("<5I8sI", d[ot:ot + 32 * nt]):
        fim = bool(f & 8)
        trans.append((tx if f & 1 else NENHUM, di if f & 16 else NENHUM, pega(con, ic) if f & 2 else "", pega(aco, ia) if f & 4 else "",
                      "" if fim else prox.split(b"\0")[0].decode("latin-1").upper(), -1 if fim else para))
    return [(tx, pega(est, i), trans[p:p + n]) for tx, p, n, i in struct.iter_unpack("<4I", d[os_:os_ + 16 * ns])]


def bcs(d):
    """[(condições, [(peso, ações)])] de cada bloco do roteiro compilado, com o espaço normalizado"""
    out = []
    for c, r in re.findall(r"CR\s+CO\s(.*?)CO\s+RS\s(.*?)RS\s+CR", d.decode("latin-1"), re.S):
        trs = tuple(" ".join(x.split()) for x in re.findall(r"TR\s(.*?)TR\s", c, re.S))
        res = []
        for x in re.findall(r"RE\s(.*?)RE\s", r, re.S):
            peso = re.match(r"\s*(\d+)", x)
            res.append((int(peso[1]) if peso else 0, tuple(" ".join(a.split()) for a in re.findall(r"AC\s(.*?)AC\s", x, re.S))))
        out.append((trs, tuple(res)))
    return out


def dentro(menor, maior):
    """todos os comandos de menor estão em maior, na mesma ordem"""
    i = iter(maior)
    return all(x in i for x in menor)


def nome8(b):
    return b.split(b"\0")[0].decode("latin-1").upper()


def tira(b, *trechos):
    b = bytearray(b)
    for o, n in trechos:
        b[o:o + n] = bytes(n)
    return bytes(b)


def are(d):
    """{(tipo, nome): [conteúdo]} do que há na área; fora os índices de vértice e de item, que mudam só por alguém pôr outra coisa antes"""
    u32, u16 = (lambda o: struct.unpack_from("<I", d, o)[0]), (lambda o: struct.unpack_from("<H", d, o)[0])
    out = defaultdict(list)

    def varre(tipo, o, n, tam, *fora):
        for i in range(n):
            b = d[o + i * tam:o + (i + 1) * tam]
            out[tipo, b[:32].split(b"\0")[0].decode("latin-1")].append(tira(b, *fora))
    varre("ator", u32(0x54), u16(0x58), 272, (0x88, 8))
    varre("gatilho", u32(0x5C), u16(0x5A), 196, (0x2C, 4))
    varre("nascedouro", u32(0x60), u32(0x64), 200)
    varre("entrada", u32(0x68), u32(0x6C), 104)
    varre("baú", u32(0x70), u16(0x74), 192, (0x40, 8), (0x50, 4))
    varre("porta", u32(0xA8), u32(0xA4), 200, (0x2C, 4), (0x34, 4), (0x48, 4), (0x50, 4))
    varre("animação", u32(0xB0), u32(0xAC), 76)
    itens = u32(0x78)
    for i in range(u16(0x74)):
        b = d[u32(0x70) + 192 * i:][:192]
        p, n = struct.unpack_from("<II", b, 0x40)
        for k in range(p, p + n):
            out["item do baú " + b[:32].split(b"\0")[0].decode("latin-1"), nome8(d[itens + 20 * k:][:8])].append(b"")
    out["roteiro da área", nome8(d[0x94:0x9C])].append(b"")
    return out


CAMPOS_CRE = [("nome", 8, 8), ("vida", 0x24, 4), ("animação", 0x28, 4), ("retrato", 0x34, 16), ("níveis e atributos", 0x46, 0x50 - 0x46), ("perícias, talentos e resistências", 0x50, 0x82 - 0x50),
              ("facção e níveis", 0x234, 3), ("atributos", 0x238, 8), ("kit", 0x244, 4), ("roteiros", 0x248, 40), ("inimigo ou aliado", 0x270, 1), ("raça", 0x272, 1), ("classe", 0x273, 1),
              ("gênero", 0x275, 1), ("alinhamento", 0x27B, 1), ("variável de morte", 0x280, 32), ("diálogo", 0x2CC, 8)]
HISTORIA_CRE = {"nome", "roteiros", "inimigo ou aliado", "variável de morte", "diálogo"}


def cre(d):
    campos = {n: d[o:o + t] for n, o, t in CAMPOS_CRE}
    for n in ("roteiros", "diálogo", "retrato"):
        campos[n] = tuple(nome8(campos[n][i:i + 8]) for i in range(0, len(campos[n]), 8))
    campos["variável de morte"] = campos["variável de morte"].split(b"\0")[0].lower()
    o, n = struct.unpack_from("<II", d, 0x2BC)
    return campos, Counter(nome8(d[o + 20 * i:][:8]) for i in range(n))


def linhas(d):
    return [tuple(x.split()) for x in d.decode("latin-1").replace("\t", " ").splitlines() if x.split()]


class Comparar:
    """achados = [(peso, o que, onde, antes, depois)] do elo antes->depois, contando só o que já existia no original"""
    def __init__(s, fala, destinos=None, tlk_original=NENHUM):
        s.fala, s.destinos, s.limite = fala, destinos or (lambda n: None), tlk_original

    def __call__(s, nome, original, antes, depois):
        tipo = nome.rpartition(".")[2]
        if antes == depois:
            return []
        f = {"DLG": s.dlg, "BCS": s.bcs, "BS": s.bcs, "ARE": s.are, "CRE": s.cre, "STO": s.sto}.get(tipo, s.texto if tipo in TEXTO else None)
        if f:
            try:
                return f(original, antes, depois)
            except (struct.error, IndexError) as e:
                return [("GRAVE", "arquivo que não se lê", nome, "", str(e))]
        if tipo in ("ITM", "SPL", "EFF", "PRO"):
            return [("LEVE", "item, magia ou efeito com outros bytes", f"{sum(a != b for a, b in zip(antes, depois))} bytes", str(len(antes)), str(len(depois)))]
        return [("LEVE", "arquivo trocado", tipo, str(len(antes)), str(len(depois)))]

    def dlg(s, original, antes, depois):
        o, a, d, out = dlg(original), dlg(antes), dlg(depois), []
        if len(d) < len(o):
            out.append(("GRAVE", "estados originais apagados", "", str(len(o)), str(len(d))))
        for i, ((to, co, ro), (ta, ca, ra), (td, cd, rd)) in enumerate(zip(o, a, d)):
            onde = f"estado {i}"
            if ta == to and td != ta:
                out.append(("GRAVE", "fala trocada", onde, s.fala(ta), s.fala(td)))
            fa, fd = frases(ca), frases(cd)
            if fa != fd:
                a_mais = dentro(fa, fd) and (fa or len(fd))
                out.append(("LEVE" if a_mais else "GRAVE", "condição a mais na fala" if a_mais else "condição da fala trocada", onde, ca, cd))
            conta = Counter(map(s.igual, rd))
            falta = []
            for r in ra:
                if conta[s.igual(r)]:
                    conta[s.igual(r)] -= 1
                elif any(r[0] == x[0] and r[4:] == x[4:] for x in ro) or any(r[0] == x[0] != NENHUM for x in ro) or any(s.igual(r) == s.igual(x) for x in ro):
                    falta.append(r)
            sobra = [r for r in rd if conta[s.igual(r)] > 0]
            for r in falta:
                out += s.resposta(r, sobra, f"{onde}, resposta {s.fala(r[0])!r}" if r[0] != NENHUM else f"{onde}, saída sem texto")
        return out

    @staticmethod
    def igual(r):
        return (r[0], r[1], frases(r[2]), frases(r[3]), r[4], r[5])

    def resposta(s, r, sobra, onde):
        def nota(x):
            return 4 * (x[0] == r[0]) + 3 * (x[4:] == r[4:]) + 2 * (frases(x[3]) == frases(r[3])) + (frases(x[2]) == frases(r[2]))
        perto = max(sobra, key=nota, default=None)
        if perto is None or nota(perto) < 3 or (perto[0] != r[0] and perto[4:] != r[4:]):
            return [("GRAVE", "resposta sumiu", onde, f"{r[2]} -> {r[4]} {r[5]} {r[3]}".strip(), "")]
        sobra.remove(perto)
        out = []
        if perto[0] != r[0]:
            out.append(("GRAVE", "resposta com outro texto", onde, s.fala(r[0]), s.fala(perto[0])))
        if perto[1] != r[1]:
            out.append(("GRAVE" if r[1] != NENHUM else "LEVE", "diário trocado" if r[1] != NENHUM else "diário a mais", onde, s.fala(r[1]), s.fala(perto[1])))
        for i, que in ((2, "condição"), (3, "ação")):
            a, d = frases(r[i]), frases(perto[i])
            if a != d:
                mais = dentro(a, d)
                out.append(("LEVE" if mais else "GRAVE", f"{que} a mais na resposta" if mais else f"{que} da resposta trocada", onde, r[i], perto[i]))
        if perto[4:] != r[4:]:
            volta = s.volta(perto[4:], r[4:])
            out.append(("LEVE" if volta else "GRAVE", "desvio que volta ao mesmo lugar" if volta else "destino trocado", onde, f"{r[4]} {r[5]}", f"{perto[4]} {perto[5]}"))
        return out

    def volta(s, de, para, limite=400):
        """seguindo as falas a partir do destino novo, a conversa ainda chega ao destino original (fim de conversa conta como destino)"""
        visto, fila = set(), [de]
        while fila and len(visto) < limite:
            x = fila.pop(0)
            if x == para:
                return True
            if x in visto or x[1] < 0:
                continue
            visto.add(x)
            est = s.destinos(x[0])
            if est and x[1] < len(est):
                fila += [t[4:] for t in est[x[1]][2]]
        return False

    def bcs(s, original, antes, depois):
        o, a, d, out = bcs(original), bcs(antes), bcs(depois), []
        conta = Counter(d)
        falta = []
        co, ao = {b[0] for b in o}, {b[1] for b in o}
        for i, b in enumerate(a):
            if conta[b]:
                conta[b] -= 1
            elif b[0] in co or b[1] in ao:
                falta.append((i, b))
        sobra = [b for b in d if conta[b] > 0]
        for i, (c, r) in falta:
            onde = f"bloco {i + 1} de {len(a)}"
            texto = " | ".join((*c, "=>", *(x for _, y in r for x in y)))
            igual_c, igual_r = [b for b in sobra if b[0] == c], [b for b in sobra if b[1] == r]
            if igual_r:
                n = max(igual_r, key=lambda b: len(set(b[0]) & set(c)))
                mais = dentro(c, n[0])
                out.append(("LEVE" if mais else "GRAVE", "condição a mais no bloco" if mais else "condição do bloco trocada", onde, " | ".join(c), " | ".join(n[0])))
            elif igual_c:
                n = igual_c[0]
                mais = len(n[1]) >= len(r) and all(any(dentro(x[1], y[1]) for y in n[1]) for x in r)
                out.append(("LEVE" if mais else "GRAVE", "ação a mais no bloco" if mais else "ação do bloco trocada", onde, texto, " | ".join(x for _, y in n[1] for x in y)))
            else:
                n = next((b for b in sobra if dentro(c, b[0]) and len(b[1]) >= len(r) and all(any(dentro(x[1], y[1]) for y in b[1]) for x in r)), None)
                out.append(("LEVE", "condição e ação a mais no bloco", onde, texto, "") if n else ("GRAVE", "bloco original sumiu", onde, texto, ""))
        return out

    def are(s, original, antes, depois):
        o, a, d, out = are(original), are(antes), are(depois), []
        for k, v in a.items():
            if k not in o:
                continue
            falta = Counter(v) - Counter(d.get(k, []))
            if falta:
                sumiu = len(d.get(k, [])) < len(v)
                antes_, depois_ = "", ""
                if not sumiu:
                    x, y = next(iter(falta)), next(iter(Counter(d[k]) - Counter(v)))
                    onde = [i for i, (p, q) in enumerate(zip(x, y)) if p != q]
                    antes_ = depois_ = f"bytes {', '.join(hex(i) for i in onde[:8])}"
                    antes_, depois_ = f"{antes_}: {x[onde[0]:onde[-1] + 1][:24]!r}", f"{y[onde[0]:onde[-1] + 1][:24]!r}"
                out.append(("GRAVE", f"{k[0]} original {'sumiu' if sumiu else 'mudou'}", k[1], antes_, depois_ or ", ".join(x[1] for x in d if x[0] == k[0] and x not in a)[:80]))
        return out

    def cre(s, original, antes, depois):
        (co, io), (ca, ia), (cd, id_) = cre(original), cre(antes), cre(depois)

        def ver(n, v):
            if n == "nome":
                return " / ".join(s.fala(x) for x in struct.unpack("<II", v))
            return " ".join(v) if isinstance(v, tuple) else v.decode("latin-1") if n == "variável de morte" else v.hex()
        vazio = {"", "NONE", "none"}

        def so_encheu(v, w):
            return all(x == y or x in vazio for x, y in zip(v, w)) if isinstance(v, tuple) else v.decode("latin-1") in vazio
        out = []
        for n, v in ca.items():
            if cd[n] != v and not (n == "nome" and ver(n, v) == ver(n, cd[n])):
                encheu = n in ("roteiros", "diálogo", "variável de morte") and so_encheu(v, cd[n])
                out.append(("GRAVE" if n in HISTORIA_CRE and not encheu else "LEVE", f"ficha: {n}" + (" (estava vazio)" if encheu else ""), "", ver(n, v), ver(n, cd[n])))
        if ia - id_:
            out.append(("LEVE", "ficha: item original saiu", "", ", ".join((ia - id_).elements()), ", ".join((id_ - ia).elements())))
        return out

    def sto(s, original, antes, depois):
        def venda(d):
            o, n = struct.unpack_from("<II", d, 0x34)
            return Counter(nome8(d[o + 28 * i:][:8]) for i in range(n))
        falta = venda(antes) - venda(depois)
        return [("GRAVE", "mercadoria original saiu da loja", "", ", ".join(falta.elements()), "")] if falta else []

    def texto(s, original, antes, depois):
        o, d = set(linhas(original)), linhas(depois)
        tem, comeco = set(d), defaultdict(list)
        for x in d:
            comeco[x[0]].append(x)
        falta = [x for x in linhas(antes) if x in o and x not in tem and not any(y[:len(x)] == x for y in comeco[x[0]])]
        return [("LEVE", "linha original da tabela mudou ou saiu", x[0], " ".join(x)[:200], " ".join(next(iter(comeco[x[0]]), ()))[:200]) for x in falta]


def tlk(p):
    d = p.read_bytes()
    n, base = struct.unpack_from("<II", d, 10)
    return [d[base + o:base + o + t] for o, t in (struct.unpack_from("<II", d, 18 + 26 * i + 18) for i in range(n))]


def componentes(antes, depois):
    """[(ordem, mod, componente, {arquivo: guarda ou None})] do que DEPOIS tem no WeiDU.log e ANTES não"""
    def log(j):
        return [(a, int(b)) for a, b in re.findall(r"^~([^~]+)~\s+#\d+\s+#(\d+)", (j / "WeiDU.log").read_bytes().decode("utf-8", "replace"), re.M)]
    velhos = Counter((a.upper(), b) for a, b in log(antes))
    guardas = defaultdict(list)
    for u in depois.rglob("UNINSTALL.*"):
        if u.suffix[1:].isdigit() and not (antes / u.relative_to(depois)).exists():
            guardas[int(u.suffix[1:])].append(u)
    out, sem = [], []
    for tp2, n in log(depois):
        if velhos[tp2.upper(), n]:
            velhos[tp2.upper(), n] -= 1
            continue
        pasta = pasta_de_guarda(depois, tp2)
        u = next((x for x in guardas[n] if pasta and x.parent.parent == pasta), None)
        if u is None:
            sem.append((tp2, n))
            continue
        mapa = u.with_name(f"MAPPINGS.{n}")
        guarda = {}
        if mapa.is_file():
            # o separador do WeiDU 11 e a marca TB#"SPACE"; em versao mais nova, um espaco
            for x in mapa.read_bytes().decode("latin-1").splitlines():
                p = x.split('TB#"SPACE"') if 'TB#"SPACE"' in x else x.rsplit(" ", 1)
                if len(p) == 2:
                    guarda[p[0].lower().replace("\\", "/")] = p[1].replace("\\", "/")
        tocados = {}
        for x in u.read_bytes().decode("latin-1").splitlines():
            f = x.strip().lower().replace("\\", "/")
            if f.startswith("override/") and f.count("/") == 1:
                g = guarda.get(f)
                tocados[f.partition("/")[2].upper()] = achar(depois, g) if g else None
        out.append((tp2, n, tocados))
    return out, sem


def achar(raiz, relativo):
    p = raiz
    for parte in relativo.split("/"):
        if parte in ("", "."):
            continue
        q = p / parte
        p = q if q.exists() else next((x for x in p.iterdir() if x.name.lower() == parte.lower()), None) if p.is_dir() else None
        if p is None:
            return None
    return p


def pasta_de_guarda(jogo, tp2):
    p = achar(jogo, tp2.replace("\\", "/"))
    m = p and re.search(r'^\s*BACKUP\s+[~"]([^~"]+)[~"]', p.read_bytes().decode("latin-1"), re.M | re.I)
    return achar(jogo, m[1].replace("\\", "/")) if m else None


def curto(tp2):
    return re.split(r"[/\\]", tp2)[-1].lower().removesuffix(".tp2").removeprefix("setup-")


def gravacoes(d, tipo):
    """Counter de (variável, comando) que o arquivo grava no escopo GLOBAL; o relógio e a conta também contam"""
    out = Counter()
    if tipo == "DLG":
        for _, _, rs in dlg(d):
            for r in rs:
                for f in frases(r[3]):
                    m = re.match(r'(?:setglobal|incrementglobal|setglobaltimer\w*)\("([^"]+)","global",', f)
                    if m:
                        out[m[1], f] += 1
    else:
        for _, rs in bcs(d):
            for _, acoes in rs:
                for a in acoes:
                    m = re.match(r'(30|109|115|268)OB.*OB ?(-?\d+)[^"]*"GLOBAL([^"]+)"', a)
                    if m:
                        nome = m[3].lower()
                        out[nome, f'setglobal("{nome}","global",{m[2]})' if m[1] == "30" else f'{m[1]}("{nome}",{m[2]})'] += 1
    return out


def do_original(a):
    """tudo o que o jogo original grava: {variável}, {comando}"""
    nomes, comandos = set(), set()
    for n in a.nomes("DLG", "BCS", "BS"):
        try:
            for v, c in gravacoes(a.dado(n) or b"", "DLG" if n.endswith(".DLG") else "BCS"):
                nomes.add(v)
                comandos.add(c)
        except (struct.error, IndexError):
            pass
    return nomes, comandos


def comparar(antes, depois, so=None, diz=lambda x: None):
    a, d = Jogo(antes), Jogo(depois)
    pt = "lang/pt_BR/dialog.tlk"
    ta, td = tlk(antes / pt), tlk(depois / pt)

    def fala(n):
        return "" if n == NENHUM else td[n].decode("utf-8", "replace")[:160] if n < len(td) else f"#{n}"
    abertos = {}

    def destinos(n):
        if n not in abertos:
            x = d.dado(n + ".DLG")
            abertos[n] = dlg(x) if x else None
        return abertos[n]
    comps, sem = componentes(antes, depois)
    ver = Comparar(fala, destinos, len(ta))
    corrente = defaultdict(list)
    for i, (_, _, t) in enumerate(comps):
        for f, g in t.items():
            corrente[f].append((i, g))
    achados, tocou = defaultdict(list), defaultdict(set)
    for f, elos in sorted(corrente.items()):
        original = a.dado(f)
        if original is None:
            continue  # recurso novo, de mod
        versoes = [(g.read_bytes() if g and g.is_file() else original) for _, g in elos] + [d.dado(f)]
        for k, (i, _) in enumerate(elos):
            if versoes[k] == versoes[k + 1]:
                continue
            m = f"{curto(comps[i][0])} #{comps[i][1]}"
            tocou[m].add(f)
            if not so or so in m:
                achados[m] += [(p, q, f, *resto) for p, q, *resto in ver(f, original, versoes[k], versoes[k + 1])]
    # variável da história original que o mod passa a gravar, no arquivo dele ou no do jogo, com valor que o original nunca grava
    nomes, comandos = do_original(a)
    for f, elos in sorted(corrente.items()):
        tipo = f.rpartition(".")[2]
        if tipo not in ("DLG", "BCS", "BS"):
            continue
        versoes = [(g.read_bytes() if g and g.is_file() else a.dado(f) or b"") for _, g in elos] + [d.dado(f) or b""]
        for k, (i, _) in enumerate(elos):
            m = f"{curto(comps[i][0])} #{comps[i][1]}"
            if versoes[k] != versoes[k + 1] and (not so or so in m):
                for (v, c), n in (gravacoes(versoes[k + 1], tipo) - gravacoes(versoes[k], tipo)).items():
                    if v in nomes and c not in comandos:
                        achados[m].append(("LEVE", "grava em variável do original um valor que o original não grava", f, v, c))
    diz(f"{len(comps)} componentes, {len(corrente)} arquivos tocados")
    fora = [f for f in d.solto if f not in corrente and (o := a.dado(f)) is not None and o != d.solto[f].read_bytes()]
    quem = {}
    for u in depois.rglob("UNSETSTR.*.TEXT"):
        if not (antes / u.relative_to(depois)).exists():
            for n in re.findall(r"^#(\d+) ", u.read_bytes().decode("latin-1"), re.M):
                quem.setdefault(int(n), str(u.relative_to(depois).parent))
    textos = [(i, quem.get(i, "?"), x.decode("utf-8", "replace"), y.decode("utf-8", "replace")) for i, (x, y) in enumerate(zip(ta, td)) if x != y]
    return {"componentes": [f"{curto(t)} #{n}" for t, n, _ in comps], "sem_guarda": [f"{curto(t)} #{n}" for t, n in sem], "achados": achados,
            "tocou": {k: sorted(v) for k, v in tocou.items()}, "sem_dono": sorted(fora), "textos": textos}


def documento(r):
    out = ["# O que cada mod de personagem mudou do original (P87)", "", "Gerado por `ferramentas/historia_intacta.py`. Acréscimo não conta. GRAVE = algo do original sumiu ou virou outra coisa;",
           "LEVE = o original continua lá, com condição, ação ou desvio a mais, ou é número de ficha, item e tabela.", ""]
    graves = {m: sum(x[0] == "GRAVE" for x in v) for m, v in r["achados"].items()}
    limpos = [m for m in r["componentes"] if not r["achados"].get(m)]
    out += [f"- Componentes conferidos: {len(r['componentes'])}. Sem nenhum achado: {len(limpos)}. Com GRAVE: {sum(v > 0 for v in graves.values())}.",
            f"- Textos originais trocados no dialog.tlk: {len(r['textos'])}. Arquivos originais mudados sem registro do WeiDU: {len(r['sem_dono'])}. Sem pasta de guarda: {', '.join(r['sem_guarda']) or 'nenhum'}.", "",
            *(["Textos originais trocados:", ""] + [f"- #{i} ({q}): \"{x[:80]}\" virou \"{y[:80]}\"" for i, q, x, y in r["textos"]] + [""] if r["textos"] else []),
            "| mod | arquivos originais tocados | GRAVE | LEVE | o que é GRAVE |", "|---|---|---|---|---|"]
    for m in sorted(r["achados"], key=lambda m: (-graves[m], m)):
        v = r["achados"][m]
        if v:
            tipos = Counter(x[1] for x in v if x[0] == "GRAVE")
            out.append(f"| {m} | {len(r['tocou'][m])} | {graves[m]} | {len(v) - graves[m]} | {', '.join(f'{k} ({n})' for k, n in tipos.most_common())} |")
    return "\n".join(out) + "\n"


def sem_motivo(achados, motivos):
    """{componente: {tipo: quantos}} das GRAVE sem motivo escrito; o do componente vale antes do da família, e 'tipos' limita o que ele cobre"""
    out = {}
    for c, l in achados.items():
        ms = [motivos[k] for k in (c, c.rpartition(" #")[0]) if k in motivos]
        falta = Counter(x[1] for x in l if x[0] == "GRAVE" and not any(m["motivo"] and x[1] in m.get("tipos", [x[1]]) for m in ms))
        if falta:
            out[c] = dict(falta)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("antes", type=Path)
    p.add_argument("depois", type=Path)
    p.add_argument("--json", type=Path)
    p.add_argument("--md", type=Path)
    p.add_argument("--mod", help="só os mods com este pedaço no nome")
    p.add_argument("--motivos", type=Path, help="docs/historia-motivos.json: saída 1 se houver GRAVE sem motivo")
    p.add_argument("--ler", type=Path, help="não compara de novo: usa este JSON já gravado (com --motivos)")
    a = p.parse_args(argv)
    r = json.loads(a.ler.read_text()) if a.ler else comparar(a.antes.resolve(), a.depois.resolve(), a.mod, lambda x: print(x, file=sys.stderr))
    if a.json:
        a.json.write_text(json.dumps(r, ensure_ascii=False, indent=1))
    if a.motivos:
        falta = sem_motivo(r["achados"], json.loads(a.motivos.read_text(encoding="utf8")))
        graves = sum(x[0] == "GRAVE" for l in r["achados"].values() for x in l)
        print(f"{graves} mudanças graves; componentes com alguma sem motivo: {len(falta)}")
        for c, f in falta.items():
            print("  ", c, f)
        if a.ler:
            return int(bool(falta))
    t = documento(r)
    if a.md:
        a.md.write_text(t)
    print(t)
    return int(bool(a.motivos and falta))


if __name__ == "__main__":
    sys.exit(main())

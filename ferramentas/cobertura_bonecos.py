#!/usr/bin/env python3
"""cobertura_bonecos.py - P126 e a parte de dados do P147: todo corpo do jogo mostra todo tipo de item, em todo movimento e direção? (só lê)

Cruza cada altura de corpo (INI: height_code) com cada boneco de item (as duas letras do ITM, 0x22) e cada movimento que o item pede:
os golpes saem das porcentagens do próprio item (alto, revés, estocada), uma ou duas mãos; arco, besta, funda e arremesso têm o seu; elmo pede todos.
Acusa: FALTA (o arquivo não existe), CURTO (menos quadros que o corpo na mesma direção: a arma some no meio do golpe; vale o corpo da maioria daquela altura),
VAZIO (direção sem desenho, e na maioria das outras alturas há), CORPO (nível de armadura sem o movimento), CORPO VAZIO (o movimento existe e uma direção dele não tem desenho) e SEM LETRAS (item que se veste e não aparece no corpo).
Também diz, sem reprovar, as alturas que repetem byte a byte o boneco de outra (não estão na escala delas: P133).

Uso: python3 cobertura_bonecos.py JOGO [--ferramentas PASTA] [--originais PASTA...] [--motivos JSON] [--json SAIDA] [--md SAIDA]
  --originais  os jogos comprados: o que já é assim lá ganha o motivo "de fábrica" (a raça nova responde pela altura de onde os bonecos dela nasceram),
               e arquivo igual byte a byte ao de lá ganha "arte original". Motivo não é absolvição: diz que não foi a nossa montagem que estragou
  --motivos  {"FALTA WQM MH *": "por quê"}: a chave é "TIPO ALTURA LETRAS MOVIMENTO" e aceita *
Saída 0 = nada sem motivo; 1 = há achado; 2 = não deu para ler o jogo. A saída leva só códigos: nenhum texto do jogo.
NÃO prova: arma na mão certa e à distância certa (P117), cor, nem o que o motor faz quando falta arquivo. Isso é foto em jogo.
"""
import argparse
import collections
import fnmatch
import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path

BAM, ITM, INI = 1000, 0x3ED, 0x802
ELMO, ESCUDO, ARMADURA = (7, 72), (12, 41, 47, 49, 53), (2, 60, 61, 62, 63, 64, 65, 66, 67, 68)
ARMAS = {15: "arco", 16: "adaga", 17: "maça", 18: "funda", 19: "espada curta", 20: "espada", 21: "martelo", 22: "estrela da manhã", 23: "mangual", 24: "dardo", 25: "machado",
         26: "cajado", 27: "besta", 29: "lança", 30: "alabarda", 44: "clava", 57: "espada grande", 69: "ninjato"}
TIPOS = {**ARMAS, **dict.fromkeys(ELMO, "elmo"), **dict.fromkeys(ESCUDO, "escudo"), 32: "capa"}
UMA, DUAS, DUPLA = ("A1", "A3", "A5"), ("A2", "A4", "A6"), ("A7", "A8", "A9", "OA7", "OA8", "OA9", "OG1")
CORPO_NOVO = ("A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "CA", "G1", *(f"G1{i}" for i in range(1, 10)), "SA", "SS", "SX")
# corpo dividido (split_bams=1): os 99 ciclos existem nos dez G1*, mas so um arquivo toca cada movimento; nos outros o ciclo e sobra (de fabrica, a queda 45 a 53 tem 6 de 19 quadros no G14 e inteira no G15)
TOCA = {"G11": range(9), "G1": range(9, 18), "G12": range(18, 27), "G13": range(27, 36), "G14": range(36, 45), "G15": range(45, 54), "G16": range(54, 63), "G17": range(63, 72), "G18": range(72, 81), "G19": range(81, 99)}
CORPO_VELHO = tuple(m + e for m in ("A1", "A2", "A3", "A4", "A5", "A6", "CA", "G1", "SA", "SX", "W2") for e in ("", "E"))


class Jogo:
    """os recursos por nome e tipo; o K do projeto relê o índice do BIF a cada arquivo, aqui ele fica na memória"""

    def __init__(self, pasta, ferramentas):
        sys.path.insert(0, str(ferramentas))
        sys.dont_write_bytecode = True
        from chave_jogo import K
        self.k, self.tab = K(pasta), {}
        ov = Path(pasta) / "override"  # o jogo comprado pode não ter essa pasta
        self.k.ov = {p.name.upper(): p for p in ov.iterdir()} if ov.is_dir() else {}

    def nomes(self, tipo):
        fim = "." + {BAM: "BAM", ITM: "ITM", INI: "INI"}[tipo]
        return {n for n, t in self.k.r if t == tipo} | {n[:-4] for n in self.k.ov if n.endswith(fim)}

    def pega(self, n, tipo):
        p = self.k.ov.get(f"{n}.{ {BAM: 'BAM', ITM: 'ITM', INI: 'INI'}[tipo]}")
        if p:
            return p.read_bytes()
        loc = self.k.r[n, tipo]
        arq, itens = self.tab.get(loc >> 20) or self._abre(loc >> 20)
        o, tam = itens[loc & 0x3FFF]
        arq.seek(o)
        return arq.read(tam)

    def _abre(self, i):
        q = self.k.j
        for parte in self.k.bif[i].split("/"):
            q = q / parte if (q / parte).exists() else next(x for x in q.iterdir() if x.name.lower() == parte.lower())
        f = open(q, "rb")
        nf, _, o = struct.unpack_from("<III", f.read(20), 8)
        f.seek(o)
        t = f.read(16 * nf)
        self.tab[i] = f, {(e := struct.unpack_from("<III", t, 16 * j))[0] & 0x3FFF: e[1:] for j in range(nf)}
        return self.tab[i]


def ciclos(b):
    """[(quadros, quadros com desenho)] de cada ciclo de um BAM (BAMC, V1 ou V2). Quadro de até 1 pixel de lado não é desenho."""
    if b[:4] == b"BAMC":
        b = zlib.decompress(b[12:])
    if b[:4] != b"BAM ":
        raise ValueError("não é BAM")
    if b[4:8] == b"V2  ":
        nf, nc, _, of, oc = struct.unpack_from("<5I", b, 8)
        cic = [struct.unpack_from("<HH", b, oc + 4 * i) for i in range(nc)]
        quadros = [range(p, p + n) for n, p in cic]
    else:
        nf, nc = struct.unpack_from("<HB", b, 8)
        of, _, ol = struct.unpack_from("<3I", b, 0xC)
        cic = [struct.unpack_from("<HH", b, of + 12 * nf + 4 * i) for i in range(nc)]
        quadros = [struct.unpack_from(f"<{n}H", b, ol + 2 * p) for n, p in cic]
    visto = [min(struct.unpack_from("<HH", b, of + 12 * i)) > 1 for i in range(nf)]
    return [(len(q), sum(1 for i in q if i < nf and visto[i])) for q in quadros]


def pedidos(b):
    """(tipo, letras, {golpes}) de um ITM que se larga e tem ícone; None para o resto. Golpes: 'A'lto, 'R'evés, 'E'stocada, 'D'uas mãos, 'T'iro, arremess'O'."""
    if len(b) < 0x72 or b[:4] != b"ITM " or not b[0x18] & 4 or not b[0x3A:0x42].strip(b"\0"):
        return None
    t = struct.unpack_from("<H", b, 0x1C)[0]
    if t not in TIPOS and t not in ARMADURA:
        return None
    letras, g = b[0x22:0x24].decode("latin1").strip("\0 ").upper(), set()
    if t in ARMAS:
        oa, na = struct.unpack_from("<IH", b, 0x64)
        duas = "D" if b[0x18] & 2 else ""
        for q in range(oa, oa + 56 * na, 56):
            if q + 56 > len(b):
                break
            if b[q] == 1:
                g |= {duas + x for x, p in zip("ARE", struct.unpack_from("<3H", b, q + 0x2C)) if p}
            elif b[q] == 2 and t not in (15, 18, 27):  # arco com golpe do tipo 2 é o arco sem flecha: atira do mesmo jeito
                g.add(duas + "O")
            elif b[q] in (2, 4):
                g.add("T")
    return t, letras, g


def movimentos(t, golpes, velho):
    """os arquivos de movimento que o boneco daquele item precisa ter, no corpo novo ou no do BG1"""
    if t in ELMO:
        m = {"A1", "A2", "A3", "A4", "A5", "A6", "CA", "G1", "SA", "SX"} | (set() if velho else {"A7", "A8", "A9", "SS"})
    elif t in ESCUDO:
        m = {"G1", *UMA} | (set() if velho else {"SS"})
    elif t == 32:
        m = {"G1"}
    else:
        m = {"G1"}
        for x in golpes:
            serie = DUAS if x[0] == "D" and len(x) == 2 else UMA
            if x == "T":
                m.add({15: "SA", 27: "SX", 18: "A1" if velho else "SS"}.get(t, "A1"))
            else:
                m.add(serie["ARE".index(x[-1])] if x[-1] != "O" else serie[0])
        if not velho and any(len(x) == 1 and x in "ARE" for x in golpes):
            m |= set(DUPLA)
    if velho:
        m = {x + e for x in m | {"W2"} for e in ("", "E")}
    return m


def corpos(j):
    """[(número, família, altura, altura do escudo, altura do elmo, [prefixos por nível])] dos corpos que mostram equipamento; e a conta dos que não mostram"""
    out, fora = [], collections.Counter()
    bams = j.nomes(BAM)
    for n in sorted(j.nomes(INI)):
        if not re.fullmatch("[0-9A-F]{4}", n):
            continue
        t = j.pega(n, INI).decode("latin1").replace("\r", "")
        v = dict(re.findall(r"^(\w+)=(\S*)", t, re.M))
        h = v.get("height_code", "").upper()
        if not h or v.get("hide_weapons") == "1":
            fora["esconde a arma" if h else "tipo " + v.get("animation_type", "?")] += 1
            continue
        rr, niveis = v.get("resref", "").upper(), int(v.get("armor_max_code") or 4)
        esp = v.get("resref_armor_specific", "").upper()
        pre = [f"{rr}{i}" for i in range(1, niveis + 1)]
        if niveis == 4 and esp and f"{rr[:3]}{esp}4G1" in bams:
            pre[3] = f"{rr[:3]}{esp}4"
        out.append((n, "velho" if "[character_old]" in t else "novo", h, v.get("height_code_shield", "").upper() or h, v.get("height_code_helmet", "").upper() or h, pre))
    return out, fora


def inteiros(j):
    """os corpos novos que juntam os 99 ciclos no G1 (split_bams=0): nao pedem G11 a G19"""
    return {n for n in j.nomes(INI) if re.fullmatch("[0-9A-F]{4}", n) and re.search(r"^split_bams=0", j.pega(n, INI).decode("latin1").replace("\r", ""), re.M)}


def cobertura(j):
    bams, memo = j.nomes(BAM), {}

    def le(n):
        if n not in memo:
            try:
                b = j.pega(n, BAM)
                memo[n] = ciclos(b), hashlib.sha1(b).hexdigest()
            except (ValueError, struct.error, zlib.error, KeyError):
                memo[n] = [], ""
        return memo[n]

    bonecos, itens, sem = collections.defaultdict(set), collections.defaultdict(list), collections.defaultdict(list)
    quem = collections.defaultdict(list)
    for n in sorted(j.nomes(ITM)):
        p = pedidos(j.pega(n, ITM))
        if not p:
            continue
        if p[0] in ARMADURA or (p[0] == 32 and re.fullmatch("[2-4][AW]", p[1])):
            continue  # a armadura (e a capa que muda o nível) é o corpo no nível dela: conferida em CORPO
        if not p[1]:
            sem[TIPOS[p[0]]].append(n)
            continue
        bonecos[p[1], "elmo" if p[0] in ELMO else "escudo" if p[0] in ESCUDO else "arma"].add((p[0], frozenset(p[2])))
        itens[p[1]].append(n)
        for m in movimentos(p[0], p[2], False) | movimentos(p[0], p[2], True):
            quem[f"{p[1]} {m}"].append(n)
    (lista, fora), juntos = corpos(j), inteiros(j)
    achados, vistos, usados = [], set(), collections.defaultdict(set)
    # o corpo primeiro: quantos quadros tem cada ciclo, por altura e movimento, e em quantos corpos
    quadros, pele = collections.defaultdict(collections.Counter), collections.defaultdict(dict)
    for num, fam, h, he, hc, pre in lista:
        for p in pre:
            for m in CORPO_VELHO if fam == "velho" else CORPO_NOVO:
                if fam == "novo" and num in juntos and m in TOCA and m != "G1":
                    pele[fam, m][p] = [d for _, d in le(p + "G1")[0]]  # o mesmo movimento, no arquivo em que este corpo o tem
                    continue
                if p + m not in bams:
                    achados.append(("CORPO", num, p, m, ""))
                    continue
                c = tuple(q for q, _ in le(p + m)[0])
                pele[fam, m][p] = [d for _, d in le(p + m)[0]]
                for alt in {h, he, hc}:
                    quadros[fam, alt, "G1" if fam == "novo" and m[:2] == "G1" else m][c] += 1
    for (fam, m), por in sorted(pele.items()):  # corpo sem desenho numa direção em que a maioria dos corpos tem: some no meio do movimento
        for i in range(max(map(len, por.values()))):
            if fam == "novo" and m in TOCA and i not in TOCA[m]:
                continue
            com = {p for p, d in por.items() if i < len(d) and d[i]}
            if len(com) * 2 > len(por):
                achados += [("CORPO VAZIO", p, "", m, f"direção {i}") for p in sorted(set(por) - com)]
    desenho = collections.defaultdict(dict)
    for fam, h, he, hc in sorted({x[1:5] for x in lista}):
        for (letras, classe), pede in sorted(bonecos.items()):
            alt = {"escudo": he, "elmo": hc}.get(classe, h)
            movs = set().union(*(movimentos(t, g, fam == "velho") for t, g in pede))
            for m in sorted(movs) + ["INV"]:
                n = f"WP{alt[2]}{letras}INV" if m == "INV" else alt + letras + m
                if (fam, n) in vistos:
                    continue
                vistos.add((fam, n))
                if n not in bams:
                    achados.append(("FALTA", n[:3], letras, m, classe))
                    continue
                if m == "INV":
                    continue
                cic, sha = le(n)
                usados[alt].add((letras + m, sha))
                # o molde da altura é o conjunto de quadros da maioria: um corpo raro com animação própria não acusa a arma de todos
                moldes = quadros.get((fam, alt, m[1:] if m[0] == "O" else m))
                corpo = moldes.most_common(1)[0][0] if moldes else ()
                curtos = [i for i, q in enumerate(corpo) if q > (cic[i][0] if i < len(cic) else 0)]
                if curtos:
                    achados.append(("CURTO", alt, letras, m, f"{len(curtos)} de {len(corpo)} direções, a primeira é a {curtos[0]}"))
                desenho[fam, letras + m][alt] = [d for _, d in cic]
    for (fam, lm), por in sorted(desenho.items()):
        for i in range(max(map(len, por.values()), default=0)):
            com = [a for a, d in por.items() if i < len(d) and d[i]]
            if len(com) * 2 > len(por):
                achados += [("VAZIO", a, lm[:2], lm[2:], f"direção {i}") for a in por if a not in com]
    iguais = {}
    for a in usados:
        for b in usados:
            if a < b and (x := len(usados[a] & usados[b])) > len(usados[a]) / 2:
                iguais[f"{a} = {b}"] = x
    return {"corpos": len(lista), "alturas": len(usados), "bonecos": len(bonecos), "conferidos": len(vistos), "fora": dict(fora), "achados": achados, "sem letras": dict(sem), "itens": dict(itens), "quem": dict(quem), "iguais": iguais}


def bases(ferramentas):
    """{altura da raça nova: altura de onde os bonecos dela nasceram}, da tabela do gerar_corpos.py; vazio se ele não estiver lá"""
    p = Path(ferramentas) / "gerar_corpos.py"
    if not p.exists():
        return {}
    return {para: de for de, para in re.findall(r'^    "[^"]+": \("\w", "[MF]", "\w+", "(W\w\w)", "(W\w\w)"', p.read_text(encoding="utf-8"), re.M)}


def de_fabrica(achados, originais, base):
    """{chave do achado: motivo} do que o jogo comprado já tem igual: mesmo problema, mesmo boneco, mesmo movimento, na mesma altura ou na de origem"""
    la = collections.defaultdict(list)
    for nome, xs in originais.items():
        for k in {x[:4] for x in xs}:
            la[k].append(nome)
    out = {}
    for t, a, l, m, _ in achados:
        de = la.get((t, base.get(a, a), l, m))
        if de:
            out[f"{t} {a} {l} {m}"] = "de fábrica: " + ", ".join(de) + (f" ({base[a]})" if a in base else "")
    return out


# os corpos antigos do BG1 (alto e baixo) vieram por mod; o jogo comprado só usa a altura do meio, com a mesma arte e as mesmas faltas
ANTIGAS = {"WPL": "WPM", "WPS": "WPM"}


def mesma_arte(achados, j, originais):
    """{chave: motivo} dos achados CURTO e VAZIO em que o arquivo é, byte a byte, o de um jogo comprado: é a arte de lá, não obra nossa"""
    out = {}
    for t, a, l, m, _ in achados:
        n = a + l + m
        if t in ("CURTO", "VAZIO", "CORPO VAZIO") and f"{t} {a} {l} {m}" not in out:
            b = j.pega(n, BAM)
            igual = [nome for nome, o in originais.items() if n in o.nomes_bam and o.pega(n, BAM) == b]
            if igual:
                out[f"{t} {a} {l} {m}"] = "arte original, byte a byte: " + ", ".join(igual)
    return out


def lados(b):
    """de cada ciclo, o menor lado do maior desenho: quantos pixels a arma tem naquela direção"""
    if b[:4] == b"BAMC":
        b = zlib.decompress(b[12:])
    nf, nc = struct.unpack_from("<HB", b, 8)
    of, _, ol = struct.unpack_from("<3I", b, 0xC)
    out = []
    for i in range(nc):
        n, p = struct.unpack_from("<HH", b, of + 12 * nf + 4 * i)
        out.append(max((min(struct.unpack_from("<HH", b, of + 12 * q)) for q in struct.unpack_from(f"<{n}H", b, ol + 2 * p) if q < nf), default=0))
    return out


def reduzidos(achados, j, base):
    """{chave: motivo} dos VAZIO de raça pequena em que a arma já tem 2 pixels na altura de origem, em TODAS as direções acusadas: some no arredondamento"""
    por, out = collections.defaultdict(list), {}
    for t, a, l, m, det in achados:
        if t == "VAZIO" and a in base:
            por[a, l, m].append(int(det.split()[-1]))
    for (a, l, m), dirs in por.items():
        o = j.pega(base[a] + l + m, BAM)
        if o[:8] != b"BAM V2  " and all(0 < lados(o)[i] <= 2 for i in dirs):
            out[f"VAZIO {a} {l} {m}"] = f"2 pixels na origem, 1 na escala da raça ({base[a]})"
    return out


def separa(achados, motivos):
    """junta os achados iguais (VAZIO vira uma linha por boneco) e separa os que têm motivo"""
    junto = collections.OrderedDict()
    for tipo, a, l, m, det in achados:
        junto.setdefault((tipo, a, l, m), []).append(det)
    aberto, explicado = [], []
    for k, dets in junto.items():
        mot = motivos.get(" ".join(k)) or next((v for p, v in motivos.items() if "*" in p and fnmatch.fnmatchcase(" ".join(k), p)), None)
        det = f"{len(dets)} direções" if k[0].endswith("VAZIO") else dets[0]
        (explicado if mot else aberto).append((*k, mot or det))
    return aberto, explicado


def relatorio(r, aberto, explicado):
    c = collections.Counter(x[0] for x in aberto)
    s = [f"{r['corpos']} corpos com equipamento em {r['alturas']} alturas, {r['bonecos']} bonecos de item, {r['conferidos']} arquivos exigidos.",
         f"Sem motivo: {len(aberto)} ({', '.join(f'{k} {v}' for k, v in sorted(c.items())) or 'nada'}); com motivo: {len(explicado)}.", ""]
    if aberto:
        por = collections.defaultdict(list)
        for t, a, l, m, d in aberto:
            por[(t, l, "") if not t.startswith("CORPO") else (t, a, l)].append((a, m, d))
        s += ["| O quê | Boneco (ou corpo) | Itens | Onde |", "|---|---|---|---|"]
        for (t, l, p), xs in sorted(por.items()):
            onde = collections.defaultdict(list)
            for a, m, d in xs:
                onde[a].append(m)
            quem = sorted({i for _, m, _ in xs for i in r.get("quem", {}).get(f"{l} {m}", [])})
            s.append(f"| {t} | {l} {p} | {' '.join(quem) if 0 < len(quem) < 9 else len(quem) or len(r['itens'].get(l, [])) or '-'} | {'; '.join(f'{a}: ' + ' '.join(ms) for a, ms in sorted(onde.items()))} |")
    if explicado:
        por = collections.Counter((x[0], x[2] if not x[0].startswith("CORPO") else x[1], x[4].split(" (")[0]) for x in explicado)
        s += ["", "Com motivo:", "", "| O quê | Boneco (ou corpo) | Achados | Motivo |", "|---|---|---|---|"]
        s += [f"| {t} | {l} | {n} | {m} |" for (t, l, m), n in sorted(por.items())]
    s += ["", "Itens que se vestem ou empunham e não têm letras de boneco: " + (", ".join(f"{k} {len(v)}" for k, v in sorted(r["sem letras"].items())) or "nenhum"),
          "Alturas que repetem os bonecos de outra, byte a byte: " + (", ".join(f"{k} ({v})" for k, v in sorted(r["iguais"].items())) or "nenhuma"),
          "Corpos que o motor desenha sem equipamento (fora da conta): " + ", ".join(f"{k}: {v}" for k, v in sorted(r["fora"].items()))]
    return "\n".join(s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--ferramentas", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--originais", type=Path, nargs="+", default=[])
    ap.add_argument("--motivos", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    try:
        motivos = json.loads(o.motivos.read_text(encoding="utf-8")) if o.motivos else {}
        r = cobertura(Jogo(o.jogo, o.ferramentas))
        jogos = {p.name: Jogo(p, o.ferramentas) for p in o.originais}
        for x in jogos.values():
            x.nomes_bam = x.nomes(BAM)
        originais = {n: cobertura(x)["achados"] for n, x in jogos.items()}
        este = Jogo(o.jogo, o.ferramentas)
        prontos = {**reduzidos(r["achados"], este, bases(o.ferramentas)), **mesma_arte(r["achados"], este, jogos), **de_fabrica(r["achados"], originais, {**bases(o.ferramentas), **ANTIGAS})}
    except (OSError, ImportError, ValueError) as e:
        print(f"não deu para ler: {e}", file=sys.stderr)
        return 2
    if not r["conferidos"]:
        print("nenhum corpo ou boneco achado: a pasta é mesmo a do jogo?", file=sys.stderr)
        return 2
    aberto, explicado = separa(r["achados"], {**prontos, **motivos})
    txt = relatorio(r, aberto, explicado)
    print(txt)
    if o.json:
        o.json.write_text(json.dumps({**r, "aberto": aberto, "explicado": explicado}, ensure_ascii=False, indent=1), encoding="utf-8")
    if o.md:
        o.md.write_text("# Todo corpo mostra todo item? (P126, parte de dados do P147)\n\nGerado por `cobertura_bonecos.py`; não editar à mão.\n\n" + txt + "\n", encoding="utf-8")
    return int(bool(aberto))


if __name__ == "__main__":
    sys.exit(main())

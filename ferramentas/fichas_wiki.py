#!/usr/bin/env python3
"""fichas_wiki.py - P64: cada companheiro no jogo final contra a ficha dele na wiki de Baldur's Gate (Fandom) (24/12/2026).

Compara raca, classe, kit, sexo, tendencia e os seis atributos de TODAS as fichas dele (o BG2 tem uma por faixa de experiencia) com qualquer
das versoes que a wiki lista (BG1, Dragonspear, BG2). Divergencia so passa com motivo em docs/fichas-wiki-motivos.json.
Uso: python3 ferramentas/fichas_wiki.py --baixar                grava docs/fichas-wiki.json (so os dados, com o link)
     python3 ferramentas/fichas_wiki.py JOGO [--conferir] [--tabela docs/FICHAS-WIKI.md]
Saida 1 = divergencia sem motivo escrito.
"""
import argparse
import collections
import fnmatch
import json
import re
import struct
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
DADOS, MOTIVOS = RAIZ / "docs/fichas-wiki.json", RAIZ / "docs/fichas-wiki-motivos.json"
API = "https://baldursgate.fandom.com/api.php?"
ATRIB = {"strength": 0x238, "intelligence": 0x23A, "wisdom": 0x23B, "dexterity": 0x23C, "constitution": 0x23D, "charisma": 0x23E}
# pagina da wiki -> nome de roteiro no jogo
QUEM = {"Imoen": "imoen imoen2", "Khalid": "khalid", "Jaheira": "jaheira", "Montaron": "montaron", "Xzar": "xzar", "Minsc": "minsc", "Dynaheir": "dynaheir",
        "Edwin Odesseiron": "edwin", "Viconia DeVir": "viconia", "Kivan": "kivan", "Kagain": "kagain", "Ajantis Ilvastarr": "ajantis",
        "Branwen": "branwen", "Safana": "safana", "Coran": "coran", "Garrick": "garrick", "Eldoth Kron": "eldoth", "Skie Silvershield": "skie",
        "Shar-Teel Dosan": "sharteel", "Alora": "alora", "Faldorn": "faldorn", "Quayle": "quayle", "Tiax": "tiax", "Xan": "xan",
        "Yeslick Orothiar": "yeslick", "Neera": "neera", "Rasaad yn Bashir": "rasaad", "Dorn Il-Khan": "dorn", "Baeloth Barrityl": "baeloth",
        "Schael Corwin": "corwin", "M'Khiin Grubdoubler": "mkhiin", "Glint Gardnersonson": "glint", "Voghiln": "voghiln", "Caelar Argent": "bdcaelar",
        "Aerie": "aerie", "Anomen Delryn": "anomen", "Cernd": "cernd", "Haer'Dalis": "haerdalis", "Jan Jansen": "jan", "Keldorn Firecam": "keldorn",
        "Korgan Bloodaxe": "korgan", "Mazzy Fentan": "mazzy", "Nalia de'Arnise": "nalia", "Valygar Corthala": "valygar", "Yoshimo": "yoshimo",
        "Sarevok Anchev": "sarevok", "Hexxat": "hexxat", "Wilson": "wilson", "Clara": "bdclara"}


KITS = {"mageschool_": "", "feralan": "archer", "ohtempus": "priestoftempus"}  # nome no jogo -> nome na wiki
# pagina -> nome (em ingles) no jogo; destes basta UMA ficha bater em sexo, tendencia e atributos: os mods de dificuldade mexem nas outras
IMPORTANTES = {"baldursgate": {n: n for n in ("Bodhi", "Gorion", "Elminster", "Scar", "Tamoko", "Ellesime", "Adalon", "Firkraag", "Tazok", "Mulahey", "Davaeorn",
                                              "Hephernaan", "Aran Linvail", "Saemon Havarian", "Cespenar", "Balthazar", "Yaga-Shura", "Illasera", "Sendai",
                                              "Abazigal", "Demogorgon", "Najim")}
               | {"Jon Irenicus": "Jon Irenicus", "Drizzt Do'Urden": "Drizzt", "Rieltar Anchev": "Rieltar", "Angelo Dosan": "Angelo", "Volothamp Geddarm": "Volo"},
               "icewinddale": {n: n for n in ("Arundel", "Hrothgar", "Everard", "Belhifet", "Kresselack", "Yxunomei", "Larrel", "Marketh", "Icasaracht", "Wylfdene", "Nym")}}


def caixas(w):
    """[{campo: valor}] de cada {{infobox ...}} do texto, com chaves e colchetes aninhados."""
    out = []
    for m in re.finditer(r"\{\{\s*infobox", w, re.I):
        n, partes, i, ini = 0, [], m.start(), None
        while i < len(w):
            par = w[i:i + 2]
            if par in ("{{", "[["):
                n += 1
                i += 2
                continue
            if par in ("}}", "]]"):
                n -= 1
                if n == 0:
                    partes.append(w[ini:i] if ini else "")
                    break
                i += 2
                continue
            if w[i] == "|" and n == 1:
                if ini:
                    partes.append(w[ini:i])
                ini = i + 1
            i += 1
        d = {}
        for p in partes:
            k, s, v = p.partition("=")
            if s and v.strip():
                d[k.strip().lower()] = v.strip()
        out.append(d)
    return out


def limpo(v):
    v = re.sub(r"<!--.*?-->|<ref.*?</ref>|<[^>]*>", " ", v, flags=re.S)
    v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v)
    return re.sub(r"\s+", " ", re.sub(r"\{\{[^}]*\}\}|'{2,}", " ", v)).strip()


def dados(caixa):
    d = {k: limpo(caixa[k]) for k in ("gender", "race", "class", "kit", *ATRIB) if k in caixa and limpo(caixa[k])}
    t = re.findall(r"\|\s*(\w+)\s*=\s*yes", caixa.get("alignment", ""))
    if t:
        d["alignment"] = t
    return d


def baixar():
    def um(par):
        site, n = par
        u = API.replace("baldursgate", site) + urllib.parse.urlencode({"action": "parse", "page": n, "prop": "wikitext", "format": "json", "redirects": 1})
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
            w = json.load(r)["parse"]["wikitext"]["*"]
        return n, {"link": f"https://{site}.fandom.com/wiki/" + urllib.parse.quote(n.replace(" ", "_")), "versoes": [x for x in map(dados, caixas(w)) if x]}
    with ThreadPoolExecutor(3) as e:
        d = dict(e.map(um, [("baldursgate", n) for n in QUEM] + [(s, n) for s, x in IMPORTANTES.items() for n in x]))
    DADOS.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(d)} paginas em {DADOS}")


def norma(s):
    return re.sub(r"[^a-z]", "", str(s).lower())


def ids(l, nome):
    return {int(m[1], 0): m[2] for m in re.finditer(r"^\s*(0x[0-9a-fA-F]+|\d+)\s+(\S+)", l.ler(nome, "ids").decode("latin-1"), re.M)}


def nome_kit(d, kits):
    """'' = sem kit (classe pura ou mago generalista)"""
    a, b = struct.unpack_from("<HH", d, 0x244)
    v = a << 16 | b
    n = kits.get(v, "" if v in (0, 0x4000) else f"?{v:#x}")
    return "" if "TRUE" in n.upper() or "GENERALIST" in n.upper() else n


def kit_wiki(n):
    for a, b in KITS.items():
        n = n.lower().replace(a, b)
    return norma(n)


def sem_kit(v):
    return norma(v) in ("", "none", "trueclass", "generalist", "generalistmage")


def ficha(d, tab):
    g = {"gender": tab["gender"].get(d[0x275], "?").replace("NIETHER", "NEITHER"), "race": tab["race"].get(d[0x272], "?"), "class": tab["class"].get(d[0x273], "?"),
         "alignment": tab["align"].get(d[0x27B], "?"), "kit": nome_kit(d, tab["kit"])}
    g.update({k: d[p] for k, p in ATRIB.items()})
    return g


def divergencias(g, versoes, campos=("gender", "race", "class", "kit", "alignment", *ATRIB)):
    """[(campo, no jogo, [na wiki])]: o valor do jogo nao aparece em nenhuma versao da wiki"""
    out = []
    for c in campos:
        fonte = [v[c] for v in versoes if c in v]
        if c == "kit":
            fonte = [v.get("kit", "") for v in versoes if "class" in v or "kit" in v]
        if not fonte:
            continue
        if c == "kit":
            certo = any(sem_kit(v) or "none" in v.lower() for v in fonte) if not g[c] else any(kit_wiki(g[c]) in norma(v) for v in fonte)
        elif c in ATRIB:
            certo = any(int(x) == g[c] for v in fonte for x in re.findall(r"\b\d+", v)[:4])
            certo = certo or any(int(a) <= g[c] <= int(b) for v in fonte for a, b in re.findall(r"(\d+) *[-–] *(\d+)", v))
        elif c == "alignment":
            certo = any(norma(g[c]).replace("neutralneutral", "trueneutral") in (norma(x), norma(x).replace("true", "")) for v in fonte for x in v)
        elif c == "class":
            certo = any(sorted(re.findall("[a-z]+", g[c].lower())) == sorted(re.findall("[a-z]+", v.lower())) for v in fonte)
        else:
            certo = any(norma(g[c]) in norma(v) for v in fonte)
        if not certo:
            out.append((c, g[c], fonte))
    return out


def importantes(l, jogo, tab, wiki, motivos):
    """(linhas da tabela, [divergencia sem motivo])"""
    linguas = [C.ler(Path(jogo) / f"lang/{x}/dialog.tlk")[1] for x in ("en_US", "pt_BR")]  # os textos do IWD so existem no pt_BR
    porque = {jogo_: n for x in IMPORTANTES.values() for n, jogo_ in x.items()}
    fichas = collections.defaultdict(list)
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0":
            nomes = {txt[k][1].decode("utf-8", "replace").strip() for k in struct.unpack_from("<ii", d, 8) for txt in linguas if 0 < k < len(txt)}
            for n in {porque[x] for x in nomes if x in porque}:
                fichas[n].append((c, ficha(d, tab)))
    linhas, sem = [], []
    for n in porque.values():
        cada = sorted(((divergencias(g, wiki[n]["versoes"], ("gender", "alignment", *ATRIB)), c) for c, g in fichas[n]), key=lambda x: (len(x[0]), x[1]))
        pq = motivos.get(n, {}).get("importante", "")
        if not cada:
            res_ = "nenhuma ficha com esse nome"
        elif cada[0][0]:
            res_ = f"{cada[0][1]}: " + ", ".join(f"{a} jogo {b}, wiki {f}" for a, b, f in cada[0][0])
        else:
            res_ = f"igual ({cada[0][1]})"
        if not cada or cada[0][0]:
            sem += [] if pq else [f"{n} | {res_}"]
            res_ += f" ({pq or 'SEM MOTIVO'})"
        linhas.append(f"| {n} | {len(cada)} | {res_.replace('|', '/')} | [wiki]({wiki[n]['link']}) |")
    return linhas, sem


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?")
    ap.add_argument("--baixar", action="store_true")
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--tabela", type=Path)
    a = ap.parse_args(argv)
    if a.baixar:
        baixar()
    if not a.jogo:
        return 0 if a.baixar else 2
    wiki = json.loads(DADOS.read_text(encoding="utf-8"))
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.is_file() else {}
    l = Leitor(a.jogo)
    tab = {n: ids(l, n) for n in ("gender", "race", "class", "align", "kit")}
    dono = {r: n for n, rs in QUEM.items() for r in rs.split()}
    achadas, difs = collections.Counter(), collections.defaultdict(list)
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        n = dono.get(res(d[0x280:0x2A0])) if d[:8] == b"CRE V1.0" else None
        if n:
            achadas[n] += 1
            for campo, tem, fonte in divergencias(ficha(d, tab), wiki[n]["versoes"]):
                difs[n, campo, tem, str(fonte)].append(c)
    ruim = 0
    linhas_imp, sem = importantes(l, a.jogo, tab, wiki, motivos)
    for x in sem:
        print(x)
    linhas = [f"# Companheiros: jogo final x wiki ({len(QUEM)})\n", "Gerado por `ferramentas/fichas_wiki.py`. Fonte: baldursgate.fandom.com.\n",
              "| Companheiro | Fichas | Divergencias | Fonte |", "|---|---|---|---|"]
    for n in QUEM:
        cel = []
        for (q, campo, tem, fonte), arqs in sorted(difs.items(), key=str):
            if q != n:
                continue
            sem = [x for x in arqs if not any(fnmatch.fnmatch(x, p) for p in motivos.get(n, {}).get(campo, {}))]
            pq = "; ".join(sorted({m for p, m in motivos.get(n, {}).get(campo, {}).items() if any(fnmatch.fnmatch(x, p) for x in arqs)}))
            ruim += bool(sem)
            cel.append(f"{campo}: jogo {tem}, wiki {fonte} ({pq or 'SEM MOTIVO'})")
            if sem:
                print(f"{n} | {campo}: jogo {tem} | wiki {fonte} | {len(sem)}: {' '.join(sem[:8])}")
        if not achadas[n]:
            ruim += 1
            print(f"{n}: nenhuma ficha com o nome de roteiro {QUEM[n]}")
        linhas.append(f"| {n} | {achadas[n]} | {'<br>'.join(cel).replace('|', '/') or 'nenhuma'} | [wiki]({wiki[n]['link']}) |")
    linhas += ["\n## Personagens importantes\n", "Basta uma ficha igual a da wiki: os mods de dificuldade mexem nos atributos das outras.\n",
               "| Personagem | Fichas | Resultado | Fonte |", "|---|---|---|---|", *linhas_imp]
    ruim += len(sem)
    if a.tabela:
        a.tabela.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"[{'FAIL' if ruim else 'PASS'}] {len(QUEM)} companheiros e {len(linhas_imp)} personagens importantes, {sum(achadas.values())} fichas, {ruim} divergencias sem motivo")
    return 1 if ruim and a.conferir else 0


if __name__ == "__main__":
    sys.exit(main())

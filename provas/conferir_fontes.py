#!/usr/bin/env python3
"""conferir_fontes.py - as tabelas de fontes que o Duet entrega (FONTES-*.md): cada numero da linha esta na pagina que ela cita? (univo-core, 29/12/2026)
Baixa cada pagina uma vez (guardada em ~/.cache/nucleo-kits/fontes) e procura nela os numeros da coluna do texto, em algarismo ou por extenso em ingles. "idem" = o link da linha de cima.
Tabela com um link em cada coluna (sem link na ultima): cada trecho e conferido no link que vem logo depois dele, e conta como uma linha.
Trecho entre « » (citacao curta do original) tambem tem de estar na pagina, sem contar maiuscula, espaco e tipo de aspas.
O numero estar na pagina NAO prova que a frase esta certa; o que falta diz so onde olhar primeiro.
Uso: python3 conferir_fontes.py ARQUIVO.md [...] [--todas]      saida 0 = todos achados; 1 = ha numero fora da pagina ou pagina que nao abriu
"""
import concurrent.futures
import hashlib
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

GUARDA = Path.home() / ".cache/nucleo-kits/fontes"
EXTENSO = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
ORDINAL = "zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split()
OUTROS = {"1": ("once", "a ", "an "), "2": ("twice", "double", "half", "both", "pair"), "3": ("thrice", "triple"), "4": ("quarter",)}


LINK = re.compile(r"\[[^\]]*\]\((https?://[^\s|]+)\)|(https?://[^\s|>\]]+)")


def limpa(link):
    link = link.rstrip(";,.")
    while link.endswith(")") and link.count(")") > link.count("("):
        link = link[:-1]
    return link


def por_coluna(cel):
    """[(texto, link)]: numa linha com link no meio, cada trecho vai com o link que o segue na mesma coluna"""
    out = []
    for c in cel:
        antes = 0
        for m in LINK.finditer(c):
            out.append((c[antes:m.start()].strip(), limpa(m[1] or m[2])))
            antes = m.end()
    return out


def linhas(md):
    """[(numero da linha, texto, link)] das linhas de tabela com link ou idem"""
    out, link = [], None
    for n, l in enumerate(md.splitlines(), 1):
        if l.startswith("#"):
            link = None
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+$", l):
            continue
        cel = [c.strip() for c in l.strip().strip("|").split("|")]
        achado = re.search(r"https?://[^\s|>\]]+", cel[-1])
        if achado:
            link = limpa(achado[0])
        elif not cel[-1].lower().startswith("idem"):
            out += [(n, t, k) for t, k in por_coluna(cel)]
            continue
        if link and len(cel) >= 3:
            out.append((n, cel[2] if len(cel) >= 5 else " ".join(cel[1:-1]), link))
    return out


def iguala(t):
    """para comparar citacao: minuscula, um espaco so, aspas retas"""
    return re.sub(r"\s+", " ", t.translate(str.maketrans("\u2018\u2019\u201c\u201d", "''\"\""))).strip().lower()


def citacoes(t):
    return re.findall(r"«([^»]+)»", t)


def numeros(t):
    t = re.sub(r"«[^»]*»", " ", t)   # a citacao inteira ja e conferida a parte
    t = re.sub(r"\((?:p\.|pág|cap)[^)]*\)|\[[^\]]*\]\([^)]*\)", " ", t)
    return sorted(set(re.findall(r"\d+(?:[.,]\d+)*", t)))


def tem(num, pagina):
    p = pagina.lower()
    for x in {num, num.replace(".", ","), num.replace(",", "."), num.replace(".", "")}:
        if re.search(rf"(?<![\d]){re.escape(x)}(?!\d)", p):
            return True
    if num.isdigit() and int(num) <= 20 and re.search(rf"\b({EXTENSO[int(num)]}|{ORDINAL[int(num)]})\b", p):
        return True
    return any(w in p for w in OUTROS.get(num, ()))


def pagina(link):
    GUARDA.mkdir(parents=True, exist_ok=True)
    limpo = link.split("#")[0]
    arq = GUARDA / (hashlib.sha256(limpo.encode()).hexdigest()[:20] + ".txt")
    if arq.is_file():
        return arq.read_text(encoding="utf-8")
    u = urllib.parse.urlsplit(limpo)
    fandom = u.netloc.endswith("fandom.com") and "/wiki/" in u.path   # o Duet tambem cita a busca do wiki (api.php)
    if fandom:
        nome = urllib.parse.unquote(u.path.split("/wiki/", 1)[1])
        limpo = f"https://{u.netloc}/api.php?" + urllib.parse.urlencode({"action": "parse", "page": nome, "prop": "text", "format": "json", "redirects": 1})
    try:
        pede = urllib.request.Request(urllib.parse.quote(limpo, safe=":/?&=%+(),'!;#"), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(pede, timeout=25) as r:
            b = r.read(8_000_000).decode("utf-8", "replace")
        t = json.loads(b)["parse"]["text"]["*"] if fandom else b
    except Exception as e:  # noqa: BLE001
        return f"\0{type(e).__name__} {e}"
    t = html.unescape(re.sub(r"(?s)<(script|style)\b.*?</\1>|<[^>]+>", " ", t))
    arq.write_text(t, encoding="utf-8")
    return t


def conferir(md, paginas):
    """[(linha, motivo, texto, link)] do que nao bate"""
    out = []
    for n, texto, link in linhas(md):
        p = paginas[link]
        if p.startswith("\0"):
            out.append((n, "pagina nao abriu: " + p[1:80], texto, link))
        elif falta := [x for x in numeros(texto) if not tem(x, p)]:
            out.append((n, "fora da pagina: " + " ".join(falta), texto, link))
        elif falta := [c for c in citacoes(texto) if iguala(c) not in iguala(p)]:
            out.append((n, "citacao fora da pagina: " + " / ".join(falta), texto, link))
    return out


def main(argv):
    mds = {a: Path(a).read_text(encoding="utf-8") for a in argv if not a.startswith("--")}
    if not mds:
        print(__doc__)
        return 2
    links = {k for m in mds.values() for _, _, k in linhas(m)}
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        paginas = dict(zip(links, ex.map(pagina, links)))
    ruim = 0
    for a, m in mds.items():
        r, t = conferir(m, paginas), len(linhas(m))
        ruim += len(r)
        print(f"== {Path(a).name}: {t - len(r)} de {t} linhas com todos os numeros na pagina")
        for n, motivo, texto, link in r if "--todas" in argv else r[:14]:
            print(f"  {n}: {motivo} | {texto[:150]} | {link}")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""conferir_fontes.py - as tabelas de fontes que o Duet entrega (FONTES-*.md): cada numero da linha esta na pagina que ela cita? (univo-core, 29/12/2026)
Baixa cada pagina uma vez (guardada em ~/.cache/nucleo-kits/fontes) e procura nela os numeros da coluna do texto, em algarismo ou por extenso em ingles. "idem" ou "mesma" = o link da linha de cima.
Tabela com um link em cada coluna (sem link na ultima): cada trecho e conferido no link que vem logo depois dele, e conta como uma linha.
Trecho entre « » ou, na tabela com link na ultima coluna, entre aspas (citacao curta do original) tem de estar na pagina, contando so letras e algarismos; havendo citacao entre aspas, e ela que se confere.
Pagina do SRD que recusa programa (d20srd.org): a citacao e procurada numa copia aberta do mesmo SRD (COPIAS), e a linha final diz quantas foram assim.
O numero estar na pagina NAO prova que a frase esta certa; o que falta diz so onde olhar primeiro.
Lista numerada ("1. ... "citacao" link") tambem se le, so pelas citacoes; citacao em portugues ao lado de outra achada e traducao, e passa.
Uso: python3 conferir_fontes.py ARQUIVO.md [...] [--todas]      saida 0 = todos achados; 1 = ha numero fora da pagina ou pagina que nao abriu
"""
import concurrent.futures
import hashlib
import html
import json
import re
import subprocess
import sys
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

GUARDA = Path.home() / ".cache/nucleo-kits/fontes"
EXTENSO = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
ORDINAL = "zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split()
OUTROS = {"1": ("once", "a ", "an "), "2": ("twice", "double", "half", "both", "pair"), "3": ("thrice", "triple"), "4": ("quarter",)}


SRD35, SRD5 = "https://olimot.github.io/srd-v3.5/", "https://raw.githubusercontent.com/BTMorton/dnd-5e-srd/HEAD/5esrd.md"
MONSTROS = {"a": ("intro-a",), "bc": ("b-c",), "d": ("d-de", "di-do", "dr-dw"), "ef": ("e-f",), "g": ("g",), "hij": ("h-i",), "kl": ("k-l",), "mn": ("m-n",), "opqr": ("o-r",), "s": ("s",), "tuvwxyz": ("t-z",)}
COPIAS = {"races": "basic-rules-and-legal/races.html", "specialAbilities": "basic-rules-and-legal/special-abilities-and-conditions.html",
          "magicItems/magicItemBasics": "magic-items/magic-items-i-basics-and-creation.html"}


LINK = re.compile(r"\[[^\]]*\]\((https?://[^\s|]+)\)|(https?://[^\s|>\]]+)")


CODIGO = re.compile(r"\.(tph|tpa|tpp|tp2|tra|baf|2da|ids|py|lua|c|cpp|h)$", re.I)


def copias(link):
    """as paginas abertas com o mesmo texto do SRD; [] = nao ha"""
    m = re.match(r"https?://(5e\.|www\.)?d20srd\.org/srd/(.*)", link)
    if not m:
        return []
    if m[1] == "5e.":
        return [SRD5]
    cam = m[2].split("#")[0].removesuffix(".htm")
    if cam.startswith("monsters/"):
        return [f"{SRD35}monsters/monsters-{x}.html" for k, v in MONSTROS.items() if cam[9:10].lower() in k for x in v]
    if cam.startswith("classes/"):
        return [f"{SRD35}basic-rules-and-legal/character-classes-{x}.html" for x in ("i", "ii")]
    if cam.startswith("magicOverview/"):
        return [SRD35 + "spells/magic-overview.html"]
    return [SRD35 + COPIAS[cam]] if cam in COPIAS else []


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
        if re.match(r"\d+\. ", l) and (m := LINK.search(l)):   # lista numerada com o link na propria linha: so as citacoes
            out.append((n, " ".join(f"«{q}»" for q in re.findall(r'"([^"]*)"', l[:m.start()]) if len(q) >= 8 and iguala(q)), limpa(m[1] or m[2])))
            continue
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+$", l):
            continue
        cel = [c.strip() for c in l.strip().strip("|").split("|")]
        achado = re.search(r"https?://[^\s|>\]]+", cel[-1])
        if achado:
            link = limpa(achado[0])
        elif not cel[-1].lower().startswith(("idem", "mesma")):
            out += [(n, t, k) for t, k in por_coluna(cel)]
            continue
        if link and len(cel) >= 3:
            aspas = [q for c in cel[:-1] for q in re.findall(r'"([^"]*)"', c) if len(q) >= 8 and iguala(q) or re.search(r"\d", q)]   # le todas, para a aspa que fecha uma nao abrir a seguinte; a curta sem numero e so enfase
            out.append((n, " ".join(f"«{q}»" for q in aspas) or (cel[2] if len(cel) >= 5 else " ".join(cel[1:-1])), link))
    return out


def puladas(md):
    """numeros das linhas de tabela (fora cabecalho e risca) que linhas() nao le: sem link que se entenda"""
    ls, risca = md.splitlines(), re.compile(r"^\|[\s:|-]+$")
    lidas = {n for n, _, _ in linhas(md)}
    return [n for n, l in enumerate(ls, 1) if l.startswith("|") and not risca.match(l) and not (n < len(ls) and risca.match(ls[n])) and n not in lidas]


def iguala(t):
    """para comparar citacao: so letras e algarismos, em minuscula; ½ vale 1/2 e × vale x"""
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", t.replace("×", "x"))).lower()


def citada(c, pagina):
    """a citacao esta na pagina? A curta ("8 lb.") tem de ser palavra inteira: 8lb tambem mora em 18 lb"""
    if len(k := iguala(c)) >= 8:
        return k in iguala(pagina)
    return bool(re.search(r"(?<!\w)" + r"[\W_]*".join(map(re.escape, k)) + r"(?!\w)", unicodedata.normalize("NFKC", pagina.replace("×", "x")).lower()))


def citacoes(t):
    """as citacoes, partidas nas reticencias, que marcam corte"""
    return [p for q in re.findall(r"«([^»]+)»", t) for p in re.split(r"\[?(?:\.\.\.|…)\]?", re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", q.replace("\\|", "|"))) if iguala(p)]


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
    limpo = re.sub(r"^https://github\.com/([^/]+/[^/]+)/blob/", r"https://raw.githubusercontent.com/\1/", link.split("#")[0])   # a pagina do GitHub nao traz o texto do arquivo
    arq = GUARDA / (hashlib.sha256(limpo.encode()).hexdigest()[:20] + (".pdf.txt" if limpo.endswith(".pdf") else ".txt"))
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
            b = r.read(60_000_000 if limpo.endswith(".pdf") else 8_000_000)   # PDF cortado nao abre
        if b.startswith(b"%PDF-"):   # notas de versao da Beamdog; as linhas quebradas nao atrapalham, a citacao so compara letras e algarismos
            b = subprocess.run(["pdftotext", "-", "-"], input=b, capture_output=True, check=True, timeout=60).stdout
        b = b.decode("utf-8", "replace")
        t = json.loads(b)["parse"]["text"]["*"] if fandom else b
    except Exception as e:  # noqa: BLE001
        return f"\0{type(e).__name__} {e}"
    if not CODIGO.search(limpo):   # em codigo, "i < n ... >" nao e marcacao
        t = html.unescape(re.sub(r"(?s)<(script|style)\b.*?</\1>|<[^>]+>", " ", t))
    arq.write_text(t, encoding="utf-8")
    return t


def fora(cits, p):
    """as que nao estao na pagina; com outra achada na linha, a que tem acento do portugues e a traducao dela"""
    ruins = [c for c in cits if not citada(c, p)]
    return ruins if len(ruins) == len(cits) else [c for c in ruins if not re.search("[ãõçáéíóúâêô]", c.lower())]


def conferir(md, paginas):
    """[(linha, motivo, texto, link)] do que nao bate"""
    out = []
    for n, texto, link in linhas(md):
        p = paginas[link]
        if p.startswith("\0"):
            out.append((n, "pagina nao abriu: " + p[1:80], texto, link))
        elif falta := [x for x in numeros(texto) if not tem(x, p)]:
            out.append((n, "fora da pagina: " + " ".join(falta), texto, link))
        elif falta := fora(citacoes(texto), p):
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
    por_copia = set()
    for k in links:
        if paginas[k].startswith("\0") and (c := copias(k)):
            t = [pagina(x) for x in c]
            if not any(x.startswith("\0") for x in t):
                paginas[k] = "\n".join(t)
                por_copia.add(k)
    ruim = 0
    for a, m in mds.items():
        r, t = conferir(m, paginas), len(linhas(m))
        ruim += len(r)
        print(f"== {Path(a).name}: {t - len(r)} de {t} linhas com todos os numeros e citacoes na pagina" + (f" ({n} por copia aberta do SRD)" if (n := sum(k in por_copia for _, _, k in linhas(m))) else ""))
        if sem := puladas(m):
            print(f"  ATENCAO: {len(sem)} linhas de tabela SEM CONFERENCIA (link abreviado ou nenhum): {', '.join(map(str, sem[:40]))}")
        for n, motivo, texto, link in r if "--todas" in argv else r[:14]:
            print(f"  {n}: {motivo} | {texto[:150]} | {link}")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

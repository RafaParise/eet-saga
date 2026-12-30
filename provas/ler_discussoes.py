#!/usr/bin/env python3
"""ler_discussoes.py - baixa discussao de forum (uma por vez, com pausa, respeitando o robots.txt) e mostra so os trechos que interessam (univo-core, 30/12/2026)
Uso: python3 ler_discussoes.py baixar URL [URL...]                guarda em ~/.cache/nucleo-kits/equipe; o que ja tem nao baixa de novo
     python3 ler_discussoes.py trechos "EXPRESSAO" [--max 3] [PARTE_DO_NOME...]   a frase achada, a anterior e as duas seguintes
     python3 ler_discussoes.py repetidas                          paginas da MESMA discussao (contam uma vez so)
Sites diferentes podem ir em processos paralelos; o mesmo site, nunca. Saida 0 = tudo lido; 1 = alguma pagina recusou ou nada foi achado.
"""
import html
import re
import sys
import time
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path

GUARDA = Path.home() / ".cache/nucleo-kits/equipe"
PAUSA = 3
CABECA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en"}


def abre(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=CABECA), timeout=25) as r:
        return r.geturl(), r.read(8_000_000).decode("utf-8", "replace")


def texto(pagina):
    """uma linha por paragrafo, sem menu nem codigo"""
    t = re.sub(r"(?is)<(script|style|noscript|nav|header|footer)\b.*?</\1>", " ", pagina)
    t = re.sub(r"(?i)<(br|/p|/div|/li|/h\d)[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return "\n".join(x for x in (re.sub(r"\s+", " ", a).strip() for a in t.split("\n")) if x)


def discussao(url, pagina=""):
    """endereco da discussao sem o numero da pagina: o do Beamdog por comentario so se resolve pelo canonical"""
    m = re.search(r'<link rel="canonical" href="([^"]+)"', pagina)
    return re.sub(r"/(p|page)\d+/?$", "", (m[1] if m else url).split("?")[0].rstrip("/"))


def baixar(urls):
    GUARDA.mkdir(parents=True, exist_ok=True)
    regras, ruim = {}, 0
    for u in urls:
        arq = GUARDA / (re.sub(r"\W+", "_", u.split("//", 1)[1])[:120] + ".txt")
        if arq.is_file():
            print("ja tinha", arq.name)
            continue
        site = "https://" + urllib.parse.urlsplit(u).netloc
        if site not in regras:
            regras[site] = urllib.robotparser.RobotFileParser()
            try:
                regras[site].parse(abre(site + "/robots.txt")[1].splitlines())
            except OSError:
                regras[site].parse([])   # sem robots.txt: liberado
        if not regras[site].can_fetch("*", u):
            print("ROBOTS PROIBE", u)
            ruim += 1
            continue
        try:
            fim, p = abre(u)
            arq.write_text(f"URL {fim}\nDISCUSSAO {discussao(fim, p)}\n{texto(p)}", encoding="utf-8")
            print("baixou", arq.name)
        except OSError as e:
            print("RECUSOU", e, u)
            ruim += 1
        time.sleep(PAUSA)
    return int(bool(ruim))


def trechos(rx, nomes=(), maximo=3):
    rx, out = re.compile(rx, re.I), []
    for arq in sorted(GUARDA.glob("*.txt")):
        if nomes and not any(n in arq.name for n in nomes):
            continue
        vistos = set()   # citacao repetida de outra mensagem nao conta duas vezes
        for linha in arq.read_text(encoding="utf-8").split("\n")[1:]:
            fr = re.split(r"(?<=[.!?])\s+", linha)
            for i, f in enumerate(fr):
                if rx.search(f) and f[:80] not in vistos and len(vistos) < maximo:
                    vistos.add(f[:80])
                    out.append((arq.stem[-40:], " ".join(fr[max(0, i - 1):i + 3])[:500]))
    return out


def repetidas():
    por = {}
    for arq in sorted(GUARDA.glob("*.txt")):
        ls = arq.read_text(encoding="utf-8").split("\n", 2)
        if len(ls) > 1 and ls[1].startswith("DISCUSSAO "):
            por.setdefault(ls[1][10:], []).append(arq.name)
    return {k: v for k, v in por.items() if len(v) > 1}


def main(a):
    if a[:1] == ["baixar"] and len(a) > 1:
        return baixar(a[1:])
    if a[:1] == ["trechos"] and len(a) > 1:
        m = 3
        if "--max" in a:
            i = a.index("--max")
            m = int(a[i + 1])
            del a[i:i + 2]
        r = trechos(a[1], a[2:], m)
        for nome, t in r:
            print(f"[{nome}] {t}")
        return int(not r)
    if a == ["repetidas"]:
        for k, v in repetidas().items():
            print(k, "\n  " + "\n  ".join(v))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

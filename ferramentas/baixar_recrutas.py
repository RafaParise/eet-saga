#!/usr/bin/env python3
"""baixar_recrutas.py - baixa os mods de personagem marcados sim ou converter em recrutaveis.py (so mods publicos, dos autores). Nao instala nada.

  python3 ferramentas/baixar_recrutas.py            mostra o que baixaria
  python3 ferramentas/baixar_recrutas.py --aplicar  baixa para downloads/personagens/ (fora do git); retoma: o que ja veio inteiro nao baixa de novo
Resultado em downloads/personagens/INDICE.json: arquivo, endereco, SHA-256 e os .tp2 de cada mod, ou o erro. Desfazer: apagar downloads/personagens.
Saida 1 = algum nao veio.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lista_mods  # noqa: E402
import recrutaveis  # noqa: E402

DEST = Path(__file__).resolve().parent.parent / "downloads/personagens"
MAX = 1500 * 2**20  # por arquivo


def enderecos(urls):
    """do mais confiavel ao menos: arquivo direto, GitHub (ramo principal), pagina de download do Weasel Mods"""
    out = [u for u in urls if re.search(r"\.(zip|7z|rar|tar\.gz)$", u, re.I)]
    for u in urls:
        if m := re.match(r"https?://github\.com/([^/]+)/([^/#?]+)", u):
            if not re.search(r"\.(zip|7z|rar)$", u, re.I):
                out.append(f"https://codeload.github.com/{m[1]}/{m[2].removesuffix('.git')}/zip/HEAD")
    return out + [u for u in urls if "downloads.weaselmods.net/download/" in u]


def tp2_de(arq):
    r = subprocess.run(["bsdtar", "-tf", str(arq)], capture_output=True, timeout=120)
    nomes = r.stdout.decode("utf-8", "replace").splitlines()
    return None if r.returncode or not nomes else [n for n in nomes if n.lower().endswith(".tp2")]


def pegar(url, alvo, saltos=2):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        if "text/html" in r.headers.get("Content-Type", ""):
            pag = r.read(3 * 2**20).decode("utf-8", "replace")
            m = re.search(r"https?://downloads\.weaselmods\.net/[^\"'\s<>]*wpdmdl=\d+[^\"'\s<>]*", pag)
            if not m or not saltos:
                raise ValueError("a pagina nao da o arquivo direto")
            return pegar(m[0].replace("&amp;", "&"), alvo, saltos - 1)
        h, n, tmp = hashlib.sha256(), 0, alvo.with_suffix(".parte")
        with tmp.open("wb") as f:
            while b := r.read(2**20):
                n += len(b)
                if n > MAX:
                    raise ValueError("arquivo grande demais")
                h.update(b)
                f.write(b)
        tmp.rename(alvo)
        return h.hexdigest()


def nome(m):
    return f"{m['nome']} [{recrutaveis.onde(m)}]"


def baixar(m, pasta):
    alvo = pasta / (re.sub(r"[^A-Za-z0-9]+", "-", nome(m)).strip("-") + ".pacote")
    erros = []
    for url in enderecos(m["urls"]):
        try:
            sha = pegar(url, alvo)
            if (tp2 := tp2_de(alvo)) is None:
                raise ValueError("nao e um pacote que se abra")
            if not tp2:
                raise ValueError("pacote sem .tp2")
            return m, {"arquivo": alvo.name, "url": url, "sha256": sha, "bytes": alvo.stat().st_size, "tp2": tp2}
        except Exception as e:  # noqa: BLE001 - tenta o proximo endereco e registra o motivo
            erros.append(f"{url}: {e}")
            for f in (alvo, alvo.with_suffix(".parte")):
                f.unlink(missing_ok=True)
    return m, {"erro": erros or ["nenhum endereco de arquivo na lista"], "paginas": m["urls"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--html", type=Path)
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    if a.html:
        pagina = a.html.read_text(errors="replace")
    else:
        req = urllib.request.Request(lista_mods.URL, headers={"User-Agent": "Mozilla/5.0"})
        pagina = urllib.request.urlopen(req, timeout=60).read().decode()
    mods = recrutaveis.escolhidos(lista_mods.ler(pagina))
    print(len(mods), "mods;", sum(not enderecos(m["urls"]) for m in mods), "sem endereco de arquivo", flush=True)
    if not a.aplicar:
        return 0
    DEST.mkdir(parents=True, exist_ok=True)
    ind = DEST / "INDICE.json"
    feito = json.loads(ind.read_text()) if ind.exists() else {}
    falta = [m for m in mods if "sha256" not in feito.get(nome(m), {}) or not (DEST / feito[nome(m)]["arquivo"]).exists()]
    with ThreadPoolExecutor(3) as ex:
        for m, r in ex.map(lambda x: baixar(x, DEST), falta):
            feito[nome(m)] = r
            ind.write_text(json.dumps(feito, ensure_ascii=False, indent=1))
            print("ok  " if "sha256" in r else "ERRO", nome(m), r.get("bytes") or r["erro"], flush=True)
    ruins = [k for k, r in feito.items() if "erro" in r]
    print(f"fim: {len(feito) - len(ruins)} baixados, {len(ruins)} com erro")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())

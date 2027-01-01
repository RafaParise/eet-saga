#!/usr/bin/env python3
"""componentes_velhos.py - que componentes do univo_eet estao na copia com a fonte de ANTES? Diz o que a montagem tem de refazer, e depois dela tem de dar 0.

A hora da instalacao e a da pasta univo_eet/backup/N, que o WeiDU refaz a cada vez. A fonte de N = o bloco dele no .tp2, os arquivos que o bloco cita (e os que eles incluem) e o gerador
que o instalar_na_prova.sh chama. Compara a main daquela hora com a de agora; linha vazia ou so de comentario nao conta. So le.
Mudanca lida que nao altera o que se instala fica em docs/componentes-velhos-motivos.json: {"N": {"ate": hora do commit lido, "por": motivo}}; mudou de novo depois dessa hora, volta a contar.
Limite: nao ve mudanca nos modulos que o gerador importa, nem conserto instalado de um ramo antes de chegar na main (sai como velho, e refazer nao estraga).
Uso: python3 ferramentas/componentes_velhos.py COPIA [--arquivos]      ~10 s. Saida 0 = nenhum velho; 1 = ha velho ou falta componente da ORDEM
"""
import functools
import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parents[1]
MOD, TP2 = "mods/univo_eet", "mods/univo_eet/univo_eet.tp2"
NUCLEO = Path.home() / "Projetos/univo-core"


@functools.cache
def raiz(pasta):
    return Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=pasta, capture_output=True, text=True, check=True).stdout.strip())


@functools.cache
def na_hora(pasta, hora):
    """a main de primeira linha naquela hora"""
    return subprocess.run(["git", "rev-list", "-1", "--first-parent", f"--before=@{int(hora)}", "HEAD"], cwd=pasta, capture_output=True, text=True, check=True).stdout.strip()


@functools.cache
def mudou(pasta, hora):
    """os arquivos (caminho inteiro) que a main mudou de la para ca"""
    c = na_hora(pasta, hora)
    xs = subprocess.run(["git", "diff", "--name-only", "-z", c, "HEAD"], cwd=raiz(pasta), capture_output=True, text=True, check=True).stdout.split("\0")
    return {raiz(pasta) / x for x in xs if x}


@functools.cache
def antes(pasta, hora, arquivo):
    r = subprocess.run(["git", "show", f"{na_hora(pasta, hora)}:{arquivo.relative_to(raiz(pasta))}"], cwd=pasta, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def limpo(dados, nome):
    """sem comentario de linha inteira nem linha vazia; o que nao e texto fica como esta"""
    if dados is None or Path(nome).suffix.lower() not in (".tp2", ".tph", ".tpa", ".py", ".baf", ".d", ".lua", ".menu"):
        return dados
    marca = "#" if nome.endswith(".py") else "--" if nome.endswith((".lua", ".menu")) else "//"
    return "\n".join(x for x in (y.strip() for y in dados.decode("utf-8", "replace").splitlines()) if x and not x.startswith(marca))


def blocos(tp2):
    """{numero: texto do componente}"""
    return {int(m[1]): x for x in re.split(r"^(?=BEGIN )", tp2, flags=re.M) if (m := re.match(r"BEGIN .*?DESIGNATED (\d+)", x))}


def citados(texto, mod, visto=None):
    """os arquivos do mod que o texto cita, e os que eles citam; pasta citada vale por tudo o que ha nela"""
    visto = set() if visto is None else visto
    for c in re.findall(r"univo_eet/([^~\"%\s]*)", texto):
        p = mod / c
        for f in (p,) if p.is_file() else p.rglob("*") if c.strip("/") and p.is_dir() else ():
            if f.is_file() and f not in visto and f.suffix.lower() != ".tp2":
                visto.add(f)
                if f.suffix.lower() in (".tph", ".tpa"):
                    citados(f.read_text(encoding="utf-8", errors="replace"), mod, visto)
    return visto


def geradores(sh):
    """{numero: [(pasta do repositorio, arquivo)]} do que o instalar_na_prova.sh roda antes de cada um"""
    out, n = {}, None
    for x in sh.splitlines():
        if m := re.match(r"\s+(\d{3,4})\) ", x):
            n = int(m[1])
        if n:
            out.setdefault(n, []).extend([(AQUI, AQUI / p) for p in re.findall(r"\$AQUI/(ferramentas/\w+\.py)", x)] + [(NUCLEO, (NUCLEO / p).resolve()) for p in re.findall(r"univo-core/(entregas-eet/\w+\.py)", x)])
        if ";;" in x:
            n = None
    return out


def igual(la, ca, nome):
    """texto novo no .tra nao mexe em quem usa os de antes: so conta linha que mudou ou saiu"""
    if nome.lower().endswith(".tra") and la and ca:
        return set(la.splitlines()) <= set(ca.splitlines())
    return limpo(la, nome) == limpo(ca, nome)


def velhos(copia):
    """({numero: [o que mudou]}, [os da ORDEM que nao estao postos])"""
    tp2, sh = (AQUI / TP2).read_text(encoding="utf-8"), (AQUI / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8")
    postos = {int(x) for x in re.findall(r"^~univo_eet/univo_eet\.tp2~ #0 #(\d+)", (copia / "WeiDU.log").read_text(encoding="utf-8", errors="replace"), re.M | re.I)}
    motivos = json.loads((AQUI / "docs/componentes-velhos-motivos.json").read_text(encoding="utf-8"))
    agora, gera, out = blocos(tp2), geradores(sh), {}
    for n in sorted(postos & set(agora)):
        b = copia / f"univo_eet/backup/{n}"
        if not b.is_dir():
            out[n] = ["sem backup: nao da para saber a hora"]
            continue
        hora = max(int(b.stat().st_mtime), motivos.get(str(n), {}).get("ate", 0))
        la = antes(AQUI, hora, raiz(AQUI) / TP2)
        bloco = blocos(la.decode("utf-8", "replace")).get(n, "") if la else ""
        ruim = ["bloco do tp2"] if limpo(bloco.encode(), TP2) != limpo(agora[n].encode(), TP2) else []
        for pasta, f in [(AQUI, raiz(AQUI) / f.relative_to(AQUI)) for f in citados(agora[n], AQUI / MOD)] + [(p, raiz(AQUI) / f.relative_to(AQUI) if p == AQUI else f) for p, f in gera.get(n, [])]:
            if f in mudou(pasta, hora) and not igual(antes(pasta, hora, f), f.read_bytes(), f.name):
                ruim.append(f.name)
        if ruim:
            out[n] = ruim
    ordem = {int(x) for x in re.search(r'^ORDEM="([\d ]+)"', sh, re.M)[1].split()}
    return out, sorted(ordem - postos)


def main(argv):
    copia = Path(argv[0]).resolve()
    v, faltam = velhos(copia)
    for n, fs in v.items():
        print(n, ", ".join(sorted(fs) if "--arquivos" in argv else sorted(fs)[:4]), "..." if len(fs) > 4 and "--arquivos" not in argv else "")
    print(f"{len(v)} velho(s): {' '.join(map(str, v))}; da ORDEM sem estar posto: {faltam or 0}")
    return int(bool(v or faltam))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if sys.argv[1:] else print(__doc__) or 2)

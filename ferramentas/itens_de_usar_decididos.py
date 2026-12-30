#!/usr/bin/env python3
"""itens_de_usar_decididos.py - P338: todo item de usar (pocao, pergaminho, varinha, comida, objeto, poder de botao) faz algo, e o que o itens_de_usar.py (univo-core/entregas-eet) acusa tem decisao escrita (so le).

As decisoes ficam em docs/itens-de-usar-motivos.json: arquivo do item -> "ACHADO|motivo". Achado que mudou de tipo volta a contar como aberto; decisao que nao serve mais aparece, sem reprovar.
Uso: python3 ferramentas/itens_de_usar_decididos.py JOGO      (~10 s)     saida 0 = tudo certo ou decidido; 1 = ha achado sem decisao; 2 = nao deu para medir
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

PROGRAMA = Path.home() / "Projetos/univo-core/entregas-eet/itens_de_usar.py"
MOTIVOS = Path(__file__).resolve().parents[1] / "docs/itens-de-usar-motivos.json"
BONS = ("CERTO", "SO VISTA")


def abertos(itens, motivos):
    """(achados sem decisao, decisoes que nao servem mais); itens = [(arquivo, achado, nome)]"""
    ruins = {n.lower(): (a, nome) for n, a, nome in itens if a not in BONS}
    sem = [(n, a, nome) for n, (a, nome) in sorted(ruins.items()) if motivos.get(n, "|").split("|")[0] != a]
    return sem, sorted(n for n in motivos if n not in ruins)


def medir(jogo):
    """[(arquivo, achado, nome)]: um nome com varias copias acusa a primeira"""
    with tempfile.TemporaryDirectory() as t:
        s = Path(t) / "x.json"
        r = subprocess.run([sys.executable, str(PROGRAMA), jogo, "--json", str(s)], capture_output=True, text=True, cwd=PROGRAMA.parent)
        if r.returncode not in (0, 1) or not s.is_file():
            return None
        return [(x["copias"][0], x["decisao"], x["nome"]) for x in json.loads(s.read_text(encoding="utf-8")).values()]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    itens = medir(str(Path(sys.argv[1]).resolve()))
    if not itens:
        print("SEM PROVA: o itens_de_usar.py nao mediu")
        return 2
    sem, velhas = abertos(itens, json.loads(MOTIVOS.read_text(encoding="utf-8")))
    print(len(itens), "itens de usar;", len(sem), "sem decisao;", "decisoes sem uso:", velhas or "nenhuma")
    for n, a, nome in sem:
        print(f"  {a:10s} {n:9s} {nome}")
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())

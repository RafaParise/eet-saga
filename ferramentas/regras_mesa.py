#!/usr/bin/env python3
"""regras_mesa.py - P276: gera docs/LIVRO-DE-REGRAS.md e cobra que TODA pagina de regra do Player's Handbook tenha decisao (so le o projeto).

Dados: docs/regras-mesa.json (uma ou mais linhas por pagina do indice). Tabela numerica e com regras_livro.py.
Uso: python3 ferramentas/regras_mesa.py [--md]     saida 1 = pagina do indice sem linha, linha incompleta ou regra ainda por medir
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
DECISAO = {"igual": "igual ao livro", "tabela": "comparada casa por casa", "motor": "o motor não permite", "jogo": "fica como no jogo original", "mesa": "não se aplica ao jogo",
           "gosto": "**o Rafael decide**", "outro pedido": "coberta por outro pedido", "medir": "**por medir**"}
CAPITULOS = {1: "Atributos", 2: "Raças", 3: "Classes", 4: "Tendência", 5: "Perícias", 6: "Dinheiro e equipamento", 7: "Magia", 8: "Experiência", 9: "Combate", 10: "Tesouro", 11: "Encontros",
             12: "Personagens do mestre", 13: "Visão e luz", 14: "Tempo e movimento"}


def problemas(d):
    out = [(p, "pagina do indice sem linha") for p in d["indice"] if not d["paginas"].get(p)]
    out += [(p, "pagina que nao esta no indice") for p in d["paginas"] if p not in d["indice"]]
    for p, linhas in d["paginas"].items():
        for x in linhas:
            if x.get("decisao") not in DECISAO or not all(x.get(c) for c in ("regra", "livro", "jogo", "medida")):
                out.append((p, f"linha incompleta: {x.get('regra')}"))
            elif x["decisao"] == "outro pedido" and not re.search(r"\bP\d+|docs/|\.py", x["medida"]):
                out.append((p, f"diz outro pedido e nao diz qual: {x['regra']}"))
            elif x["decisao"] == "medir":
                out.append((p, f"por medir: {x['regra']} ({x['medida']})"))
    return out


def markdown(d):
    n = collections.Counter(x["decisao"] for v in d["paginas"].values() for x in v)
    out = ["# Livro de regras da saga (P276)", "", "Gerado por `python3 ferramentas/regras_mesa.py --md`; não editar à mão. Dados: `docs/regras-mesa.json`.", "",
           "Base: AD&D 2ª edição, Player's Handbook, escolha do Rafael (26/12/2026). O que nela não existe segue o livro mais novo que o traga (P200). O enredo original não muda.",
           "As tabelas do livro, casa por casa, estão em `docs/REGRAS-TABELAS.md`. O endereço de cada página é o da transcrição pública; o número da página impressa está por conferir.", "",
           f"{len(d['indice'])} páginas de regra no índice do livro, {sum(n.values())} regras: " + ", ".join(f"{n[k]} {re.sub('[*]', '', DECISAO[k])}" for k in DECISAO if n[k]) + ".", ""]
    por = collections.defaultdict(list)
    for p, c in d["indice"].items():
        por[c].append(p)
    for c in sorted(por):
        out += [f"## {c}. {CAPITULOS[c]}", "", "| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |", "|---|---|---|---|---|"]
        for p in por[c]:
            u = "https://adnd2e.fandom.com/wiki/" + p.replace(" ", "_").replace("(", "%28").replace(")", "%29")
            out += ["| " + " | ".join(str(v).replace("|", "/") for v in (f"[{x['regra']}]({u})", x["livro"], x["jogo"], DECISAO[x["decisao"]], x["medida"])) + " |" for x in d["paginas"].get(p, [])]
        out.append("")
    return "\n".join(out)


def principal(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--md", action="store_true")
    o = a.parse_args(argv)
    d = json.loads((DOCS / "regras-mesa.json").read_text())
    if o.md:
        (DOCS / "LIVRO-DE-REGRAS.md").write_text(markdown(d))
    ruim = problemas(d)
    for p, m in ruim:
        print(f"{p[:-6]}: {m}")
    print(f"{len(d['indice'])} paginas, {len(ruim)} pendencias")
    return 1 if ruim else 0


if __name__ == "__main__":
    sys.exit(principal())

#!/usr/bin/env python3
"""racas_tracos.py JOGO [--md] - P191: cada caracteristica de cada raca e sub-raca da criacao, contra docs/racas-tracos.json (valor, fonte e o que do livro nao cabe no motor). So le o jogo.

Reprova nos dois sentidos: traco no jogo que nao esta na tabela, traco da tabela que falta ou tem outro valor, e traco sem fonte. Os tracos saem do juiz_racas.py. --md escreve docs/RACAS-TRACOS.md. Saida 0 = nada disso.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
DOCS = Path(__file__).resolve().parents[1] / "docs"
RACA = {4: "anões", 6: "gnomos", 111: "hobgoblins", 112: "kobolds", 143: "orcs", 161: "goblins", 165: "bugbears"}


def arrumar(tracos):
    """os poderes por nivel do ogro mago vem do texto, um por linha: aqui contam juntos"""
    out = {}
    for raca, x in tracos.items():
        x = dict(x)
        nivel = [k for k in x if re.match(r"poder .*\(nível \d", k)]
        if nivel:
            x = {k: v for k, v in x.items() if k not in nivel and not k.startswith("poder UV")} | {"poderes por nível": len(nivel)}
        out[raca] = x
    return out


def nome_da_tabela(jogo, tabela, troca):
    """o poder que o 2750 juntou a um igual volta ao nome que a tabela de fontes diz (tiefling: SRBLIND saiu, ficou SPDM101)"""
    velhos = {}
    for velho, novo in troca.items():
        velhos.setdefault(f"poder {novo.upper()}", []).append(f"poder {velho.upper()}")
    out = {}
    for r, x in jogo.items():
        quer = tabela["tracos"].get(r, {})

        def nome(k):
            return k if k in quer else next((v for v in velhos.get(k, ()) if v in quer or v.startswith("poder UV")), k)
        out[r] = {nome(k): v for k, v in x.items()}
    return out


def comparar(jogo, tabela):
    """[o que esta errado]"""
    ruim = [f"{r}: raca do jogo fora da tabela" for r in jogo if r not in tabela["tracos"]] + [f"{r}: na tabela, e o jogo nao tem" for r in tabela["tracos"] if r not in jogo]
    for r in jogo.keys() & tabela["tracos"].keys():
        tem, quer = jogo[r], tabela["tracos"][r]
        ruim += [f"{r}: {k} = {v} no jogo, sem fonte na tabela" for k, v in tem.items() if k not in quer]
        ruim += [f"{r}: {k} = {tem.get(k, 'nada')} no jogo, a fonte da {v}" for k, (v, _) in quer.items() if tem.get(k) != v]
        ruim += [f"{r}: {k} = {v}, falta achar a fonte" for k, (v, f) in quer.items() if f not in tabela["fontes"]]
    return sorted(ruim + [f"{r}: '{o}' fora, sem fonte" for r, xs in tabela["nao_cabe"].items() for o, _, f in xs if f not in tabela["fontes"]])


def md(tabela):
    bonito = lambda k: re.sub(r"tipo (\d+)", lambda m: RACA.get(int(m[1]), f"a raça {m[1]} (aberração)"), k)  # noqa: E731
    out = ["# Características de cada raça e sub-raça (P191)\n", "Gerado por `ferramentas/racas_tracos.py`; a tabela mora em `docs/racas-tracos.json`. A sub-raça soma o que está aqui ao que a raça já dá.\n", "## Fontes\n"]
    out += [f"- **{k}**: {v}" for k, v in tabela["fontes"].items()]
    for r, x in tabela["tracos"].items():
        out += [f"\n## {r}\n", "| Característica | Valor | Fonte |", "|---|---|---|", *(f"| {bonito(k)} | {v:+d} | {f or '**falta achar**'} |" if isinstance(v, int) else f"| {k} | {v} | {f} |" for k, (v, f) in x.items())]
        out += [f"\nDo livro, e não cabe: {o} ({m}; {f})." for o, m, f in tabela["nao_cabe"].get(r, ())]
    return "\n".join(out) + "\n"


def main(argv=None):
    import juiz_racas
    a = argv if argv is not None else sys.argv[1:]
    jogo, tabela = {}, json.loads((DOCS / "racas-tracos.json").read_text(encoding="utf-8"))
    juiz_racas.ler_jogo(Path(a[0]), jogo)
    from enxuga import trocados
    ruim = comparar(arrumar(nome_da_tabela(jogo, tabela, trocados(a[0]))), tabela)
    if "--md" in a:
        (DOCS / "RACAS-TRACOS.md").write_text(md(tabela), encoding="utf-8")
    print(*ruim, f"{len(jogo)} racas e sub-racas, {sum(map(len, tabela['tracos'].values()))} tracos na tabela, {len(ruim)} por resolver", sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())

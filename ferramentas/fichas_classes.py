#!/usr/bin/env python3
"""fichas_classes.py - confere docs/fichas-classes.json e escreve docs/FICHAS-CLASSES.md. Pedidos P319, P322, P323, P325 (28/12/2026).

Reprova: poder sem fonte, sem conversao, sem efeito do motor, nivel fora de 1 a 40, edicao desconhecida, poder repetido; classe sem a linha do
Baldur's Gate 3 (P323: um poder com essa edicao, ou o campo "bg3" com o par de la, o que ele faz e por que nao entrou, com link); e lista a classe ou kit que ainda
nao tem ficha (a lista vem de docs/CLASSES-TABELA.md, que sai do jogo instalado).
Uso: python3 ferramentas/fichas_classes.py [--md]      sai 0 so quando 100% das classes e kits tiverem ficha sem defeito
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
EDICOES = {"2ª": "AD&D 2ª edição", "jogo": "jogo original", "3.5": "D&D 3.5 (SRD)", "Pathfinder": "Pathfinder", "BG3": "Baldur's Gate 3 (5ª edição)", "5ª": "D&D 5ª edição"}
CAMPOS = ("nome", "regra", "edicao", "fonte", "livro", "conversao", "motor", "hoje")


def defeitos(d):
    saida = []
    for kit, c in d["classes"].items():
        vistos = set()
        for i, p in enumerate(c.get("poderes", []), 1):
            onde = f"{kit} {p.get('nome') or i}"
            saida += [f"{onde}: falta {k}" for k in CAMPOS if not str(p.get(k, "")).strip()]
            if not 1 <= int(p.get("nivel", 0)) <= 40:
                saida.append(f"{onde}: nivel fora de 1 a 40")
            if p.get("edicao") not in EDICOES:
                saida.append(f"{onde}: edicao desconhecida")
            if not str(p.get("fonte", "")).startswith("https://"):
                saida.append(f"{onde}: fonte sem link")
            if p.get("hoje") not in ("sim", "parcial", "nao"):
                saida.append(f"{onde}: hoje tem de ser sim, parcial ou nao")
            saida += [f"{onde}: conversao {n} nao existe" for n in re.findall(r"\bC\d+\b", p.get("conversao", "")) if n not in d["conversoes"]]
            if p.get("nome") in vistos:
                saida.append(f"{onde}: repetido")
            vistos.add(p.get("nome"))
        if not vistos:
            saida.append(f"{kit}: ficha sem poder")
        b = c.get("bg3")
        if not b and not any(p.get("edicao") == "BG3" for p in c.get("poderes", [])):
            saida.append(f"{kit}: sem a linha do Baldur's Gate 3")
        if b:
            saida += [f"{kit}: a linha do Baldur's Gate 3 sem {k}" for k in ("par", "diz", "veredito") if not str(b.get(k, "")).strip()]
            if not str(b.get("fonte", "")).startswith("https://bg3.wiki/"):
                saida.append(f"{kit}: a linha do Baldur's Gate 3 sem link do bg3.wiki")
        if not c.get("desvantagens"):
            saida.append(f"{kit}: sem desvantagem escrita")
    return saida


def linha_bg3(c):
    """o que o Baldur's Gate 3 deu a esta classe, ou o motivo de nao dar (P323)"""
    ps = [p for p in c["poderes"] if p["edicao"] == "BG3"]
    b = c.get("bg3")
    entrou = "Entrou: " + "; ".join(f"{p['nome']} (nível {p['nivel']}; lá, {p['livro']})" for p in sorted(ps, key=lambda x: x["nivel"])) + ". Conta e link na tabela." if ps else ""
    return "**BG3 / 5ª edição.** " + " ".join(x for x in (entrou, f"Par de lá: [{b['par']}]({b['fonte']}). O que dá: {b['diz']}. {b['veredito']}" if b else "") if x)


def do_jogo(tabela):
    """Classes e kits da tabela medida no jogo: 'MAGE: DIVINER' vira DIVINER; a classe pura fica com o nome dela."""
    return list(dict.fromkeys(m.split(": ")[-1] for m in re.findall(r"^\| ([A-Z][A-Z_0-9]*(?:: [A-Z_0-9]+)?) \|", tabela, re.M)))


def md(d, faltam):
    s = ["# Fichas das classes e kits (P319, P322 a P325)", "",
         "Gerado por `python3 ferramentas/fichas_classes.py --md`; não editar à mão. Dados: `docs/fichas-classes.json`.",
         "**Proposta não é jogo:** só está no jogo o que diz *sim* na última coluna. Os livros foram lidos em cópia digital, que dá a seção e não a página impressa.", "",
         f"Com ficha: {len(d['classes'])}. Sem ficha: {len(faltam)}.", "", "## Como se converte de uma edição para a outra", ""]
    s += [f"- **{k}.** {v}" for k, v in d["conversoes"].items()]
    for kit, c in sorted(d["classes"].items(), key=lambda x: x[1]["nome"]):
        s += ["", f"## {c['nome']} (`{kit}`, {c['base']}): {c['estado']}", "", c["papel"], "", "Paga com: " + " ".join(c["desvantagens"]), "", linha_bg3(c), "",
              "| Nível | Poder | Regra | Fonte | O livro diz | Conversão | No motor | Hoje no jogo |", "|---|---|---|---|---|---|---|---|"]
        for p in sorted(c["poderes"], key=lambda x: x["nivel"]):
            s.append(f"| {p['nivel']} | {p['nome']} | {p['regra']} | [{EDICOES[p['edicao']]}]({p['fonte']}) | {p['livro']} | {p['conversao']} | {p['motor']} | {p['hoje'].replace('nao', 'não')} |")
        for titulo, linhas in (("Em aberto", [f"{p['nome']}: {p['em_aberto']}." for p in c["poderes"] if p.get("em_aberto")]), ("Ficou de fora", c.get("fora", []))):
            if linhas:
                s += ["", f"**{titulo}:**", *(f"- {x}" for x in linhas)]
    s += ["", "## Sem ficha ainda", "", ", ".join(f"`{x}`" for x in faltam) or "nenhuma", ""]
    return "\n".join(s)


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    d = json.loads((RAIZ / "docs/fichas-classes.json").read_text(encoding="utf-8"))
    ruins = defeitos(d)
    todas = do_jogo((RAIZ / "docs/CLASSES-TABELA.md").read_text(encoding="utf-8"))
    ruins += [f"{k}: nao existe no jogo" for k in d["classes"] if k not in todas]
    faltam = [k for k in todas if k not in d["classes"]]
    for x in ruins:
        print("DEFEITO", x)
    if "--md" in a and not ruins:
        (RAIZ / "docs/FICHAS-CLASSES.md").write_text(md(d, faltam), encoding="utf-8")
    ps = [p for c in d["classes"].values() for p in c["poderes"]]
    print(f"{len(d['classes'])} fichas, {len(ps)} poderes ({sum(p['hoje'] == 'sim' for p in ps)} ja no jogo), {len(ruins)} defeitos; sem ficha: {len(faltam)} de {len(todas)}")
    return 1 if ruins or faltam else 0


if __name__ == "__main__":
    sys.exit(main())

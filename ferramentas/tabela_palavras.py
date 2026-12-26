#!/usr/bin/env python3
"""tabela_palavras.py - P220: uma linha por som de conjuracao, com o que se ouve, como se achou e o grau de certeza.

Le o ouvido.json do palavras_feitico.py (dois modelos, sem dica). Pacote do jogo: as oito formulas publicadas; a do numero N e a que melhor casa com TODAS as vozes desse numero, nunca uma so.
Pacote de 2004: palavra so quando os dois modelos concordam; sem isso o som fica DUVIDOSO e vai ao Rafael. Nada se inventa.
Uso: python3 ferramentas/tabela_palavras.py [--ouvido ARQ] [--md docs/PALAVRAS-DE-FEITICO.md]     saida 0 = todo som tem linha e todo numero do pacote do jogo tem formula; 1 = falta
"""
import argparse
import json
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

PROJETO = Path(__file__).resolve().parent.parent
FONTE = "https://jefklakscodex.com/articles/bg2-magetalk/"
FORMULAS = {"Ilusão": "Veritas, credo, oculos", "Transmutação": "Praeses, alia, fero", "Necromancia": "Vita, mortis, careo", "Adivinhação": "Scio, didici, pecto",
            "Abjuração": "Manus, potentis, paro", "Evocação": "Incertus, pulcher, imperio", "Conjuração": "Facio, voco, ferre", "Encantamento": "Cupio, virtus, licet"}
CONCORDA, FALA = 0.7, re.compile(r"^(CHA_[FMS][MP]|CAS_P[MP])\d")


def letras(s):
    """so as letras, sem marca de ruido entre colchetes, parenteses, asteriscos ou notas"""
    s = re.sub(r"\[[^\]]*\]|\([^)]*\)|\*[^*]*\*|♪", " ", s)
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def perto(a, b):
    a, b = letras(a), letras(b)
    return SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0.0


def do_jogo(sons):
    """{som: (formula, escola, quanto casa)}: a formula sai da soma de todas as vozes do mesmo numero"""
    grupos = {}
    for n in sons:
        grupos.setdefault(n[-2:], []).append(n)
    out = {}
    for ns in grupos.values():
        nota = {e: sum(max(perto(sons[n][m], f) for m in ("medio", "grande")) for n in ns) for e, f in FORMULAS.items()}
        e = max(nota, key=nota.get)
        for n in ns:
            out[n] = (FORMULAS[e], e, max(perto(sons[n][m], FORMULAS[e]) for m in ("medio", "grande")))
    return out


def linhas(ouvido):
    """[(pacote, sons iguais, o que se ouve, como, grau)]"""
    out = []
    for n, (f, e, r) in sorted(do_jogo(ouvido["jogo"]).items()):
        out.append(("jogo", n, f"{f} ({e})", f"texto publicado; a transcrição cega desta voz casa {r:.0%}", "Certo" if r >= CONCORDA else "Provável"))
    iguais = {}
    for n, v in sorted(ouvido["dele"].items()):
        iguais.setdefault(v["som"], []).append(n)
    for ns in iguais.values():
        v = ouvido["dele"][ns[0]]
        r, nome = perto(v["medio"], v["grande"]), " = ".join(ns)
        if not any(FALA.match(n) for n in ns):
            out.append(("de 2004", nome, "sem fala: só efeito", "nome do som (efeito da escola) e os dois modelos", "Provável"))
        elif r >= CONCORDA:
            out.append(("de 2004", nome, f"{v['grande'].strip()} / {v['medio'].strip()}", f"os dois modelos concordam em {r:.0%}", "Provável"))
        else:
            out.append(("de 2004", nome, "DUVIDOSO", f"um ouviu {v['medio'].strip()!r}, o outro {v['grande'].strip()!r}", "ouvir"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ouvido", type=Path, default=Path.home() / "Jogos/_vozes-feitico/ouvido.json")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    o = json.loads(a.ouvido.read_text(encoding="utf-8"))
    ls = linhas(o)
    com = {n for x in ls for n in x[1].split(" = ")}
    falta = [n for p in o.values() for n in p if n not in com]
    formulas = {v[1] for v in do_jogo(o["jogo"]).values()}
    duvida = [x for x in ls if x[4] == "ouvir"]
    print(f"{sum(map(len, o.values()))} sons, {len(ls)} linhas, {len(formulas)} de {len(FORMULAS)} formulas do jogo, {len(duvida)} duvidosos para o Rafael ouvir, {len(falta)} sem linha")
    print(*falta, sep="\n", end="\n" if falta else "")
    if a.md:
        t = ["# Palavras dos sons de conjuração (P220)", "", "Gerado por `ferramentas/tabela_palavras.py`; não editar à mão.", "",
             f"- Pacote do jogo: as oito fórmulas publicadas ([fonte]({FONTE}); a mesma lista está nos fóruns da Beamdog e do Gibberlings 3), casadas com o som por transcrição cega.",
             "- Pacote de 2004: não achei texto publicado. Só tem palavra o som em que os dois modelos concordam. DUVIDOSO = ninguém sabe ainda; falta o ouvido do Rafael.", "",
             "| Pacote | Som | O que se ouve | Como | Grau |", "|---|---|---|---|---|", *(f"| {' | '.join(x.replace('|', '/') for x in l)} |" for l in ls)]
        a.md.write_text("\n".join(t) + "\n", encoding="utf-8")
    return int(bool(falta) or len(formulas) < len(FORMULAS))


if __name__ == "__main__":
    sys.exit(main())

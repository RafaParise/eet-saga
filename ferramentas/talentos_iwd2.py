#!/usr/bin/env python3
"""talentos_iwd2.py - P89: os 75 talentos do Icewind Dale 2, lidos do jogo comprado, com o destino de cada um na saga (25/12/2026).

A decisão de cada um fica em docs/talentos-iwd2.json: {numero: [destino, como ou por que]}. Nome, texto e requisito vêm sempre do jogo.
  python3 ferramentas/talentos_iwd2.py [--iwd2 PASTA] [--gravar | --conferir]
Saídas: 0 certo; 1 falta decisão, sobra número ou o documento não é o de hoje; 2 não deu para ler."""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
RAIZ = Path(__file__).resolve().parent.parent
DECISOES, DOC = RAIZ / "docs/talentos-iwd2.json", RAIZ / "docs/TALENTOS-IWD2.md"
DESTINOS = {"sim": "entra", "provar": "entra se a prova em jogo mostrar que o motor faz", "coberto": "a saga já tem a mesma coisa por outra regra",
            "pericia": "depende das perícias (P90)", "nao": "não entra"}


def ler_talentos(pasta):
    """[(numero, nome, texto)] da FEATS.2DA e do dialog.tlk"""
    from eet_ptbr import ler_tlk  # noqa: PLC0415
    from magias_iwd2 import JogoIwd2  # noqa: PLC0415
    tabela, tlk = JogoIwd2(pasta).conteudo("feats", 0x3F4).decode("latin-1"), ler_tlk(Path(pasta) / "dialog.tlk")
    return [(int(w[1]), tlk[int(w[2])].strip(), re.sub(r"\s+", " ", tlk[int(w[3])]).strip()) for w in map(str.split, tabela.splitlines()[3:]) if len(w) > 4]


def requisito(texto):
    m = re.search(r"Pr\w*quisites?:\s*(.*?)\s*(?:Note:|Benefits?:)", texto)
    return m[1].rstrip(".") if m else ""


def beneficio(texto):
    m = re.search(r"Benefits?:\s*(.*?)(?:\s*(?:Normal|Special|NOTE):|$)", texto)
    return m[1] if m else texto


def erros(talentos, decisoes):
    tem = {str(n) for n, _, _ in talentos}
    out = [f"sem decisão: {n}" for n in sorted(tem - set(decisoes), key=int)] + [f"número que não existe: {n}" for n in sorted(set(decisoes) - tem)]
    return out + [f"{n}: destino desconhecido ou sem motivo" for n, d in decisoes.items() if len(d) != 2 or d[0] not in DESTINOS or not d[1].strip()]


def documento(talentos, dados):
    dec = dados["talentos"]
    conta = collections.Counter(dec[str(n)][0] for n, _, _ in talentos)
    t = ["# Talentos do Icewind Dale 2 na saga (P89)", "", "Gerado por `ferramentas/talentos_iwd2.py --gravar`; não editar à mão. As decisões ficam em `docs/talentos-iwd2.json`.", ""]
    t += [f"**{len(talentos)} talentos:** " + "; ".join(f"{conta[d]} {d} ({x})" for d, x in DESTINOS.items() if conta[d]) + ".", ""]
    for titulo, linhas in dados["notas"].items():
        t += [f"## {titulo}", ""] + [f"- {x}" for x in linhas] + [""]
    for d, x in DESTINOS.items():
        if conta[d]:
            t += [f"## {d}: {x}", "", "| Nº | Talento | Requisito no IWD2 | O que faz no IWD2 | Na saga |", "|---|---|---|---|---|"]
            t += ["| " + " | ".join(str(c).replace("|", "/") for c in (n, nome, requisito(txt) or "nenhum", beneficio(txt)[:260], dec[str(n)][1])) + " |"
                  for n, nome, txt in talentos if dec[str(n)][0] == d] + [""]
    return "\n".join(t)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--iwd2", type=Path, default=RAIZ / "Icewind Dale 2")
    ap.add_argument("--gravar", action="store_true")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    try:
        talentos, dados = ler_talentos(a.iwd2), json.loads(DECISOES.read_text(encoding="utf-8"))
    except (OSError, StopIteration, ValueError) as e:
        print(f"não deu para ler: {e}")
        return 2
    ruins = erros(talentos, dados["talentos"])
    if not ruins:
        doc = documento(talentos, dados)
        if a.gravar:
            DOC.write_text(doc, encoding="utf-8")
        elif a.conferir and (not DOC.is_file() or DOC.read_text(encoding="utf-8") != doc):
            ruins = ["docs/TALENTOS-IWD2.md não é o de hoje: rodar com --gravar"]
    print(*(ruins or [f"{len(talentos)} talentos, todos com decisão"]), sep="\n")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())

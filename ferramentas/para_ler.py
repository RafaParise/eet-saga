#!/usr/bin/env python3
"""para_ler.py TEXTO.md "Nome" - todo documento que o Rafael precisa ler ou responder vai para ~/Documentos, em Word (pedido dele, 01/01/2027: "nao consigo achar ele assim")

Sai como "~/Documentos/EET - Nome.docx". Vai so o que esta antes da linha `<!-- so para nos -->`: dali em diante sao as nossas anotacoes.
Linhas aceitas: `# titulo`, `## parte`, `1. escolha`, paragrafo, `**negrito**`, `( ) caixa de marcar`.
Se ele ja mexeu no arquivo de la, NAO grava por cima: saida 1. Saida 0 = esta em Documentos e igual ao texto; 2 = nao deu.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt

CASA = Path.home() / "Documentos"
REGISTRO = Path.home() / ".cache/eet-para-ler.json"
CORTE = "<!-- so para nos -->"


def montar(texto):
    d = Document()
    d.styles["Normal"].font.name, d.styles["Normal"].font.size = "Liberation Sans", Pt(13)
    for bloco in texto.split(CORTE)[0].strip().splitlines():
        if not (x := bloco.strip()):
            continue
        if m := re.match(r"(#+) (.*)", x):
            d.add_heading(m[2], level=len(m[1]) - 1)
            continue
        p = d.add_paragraph()
        for i, parte in enumerate(x.split("**")):
            p.add_run(parte).bold = i % 2 == 1
    return d


def main(a=None):
    a = sys.argv[1:] if a is None else a
    if len(a) != 2 or not Path(a[0]).is_file() or "/" in a[1]:
        print(__doc__)
        return 2
    alvo = CASA / f"EET - {a[1]}.docx"
    sabidos = json.loads(REGISTRO.read_text()) if REGISTRO.is_file() else {}
    conta = lambda: hashlib.sha256(alvo.read_bytes()).hexdigest()  # noqa: E731
    if alvo.exists() and sabidos.get(alvo.name) != conta():
        print(f"NAO gravei: o Rafael ja mexeu em {alvo}. Ler a resposta dele antes")
        return 1
    if (alvo.parent / f".~lock.{alvo.name}#").exists():
        print(f"NAO gravei: {alvo} esta aberto")
        return 1
    montar(Path(a[0]).read_text("utf-8")).save(alvo)
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(json.dumps(sabidos | {alvo.name: conta()}, ensure_ascii=False, indent=1))
    print(alvo)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""gerar_perguntas.py - P430: as perguntas que faltam ao Rafael num Word so, com as fotos dentro e uma caixa para marcar em cada uma.

Uso: python3 ferramentas/gerar_perguntas.py PASTA_DAS_FOTOS SAIDA.docx [--de-novo]
O conteudo mora em docs/perguntas-2027-01-02.json. Documento que ja existe nao se sobrescreve: pode ter resposta dele dentro (--de-novo so antes de ele abrir).
"""
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

DADOS = Path(__file__).resolve().parent.parent / "docs/perguntas-2027-01-02.json"


def caixa(doc, opcoes):
    t = doc.add_table(1, 1, style="Table Grid")
    c = t.cell(0, 0)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    cor = OxmlElement("w:shd")
    for k, v in (("val", "clear"), ("color", "auto"), ("fill", "FFF6CC")):
        cor.set(qn(f"w:{k}"), v)
    c._tc.get_or_add_tcPr().append(cor)
    c.paragraphs[0].add_run("RESPOSTA").bold = True
    for o in opcoes:
        c.add_paragraph(f"(   ) {o}")
    c.add_paragraph("Se quiser mudar algo, escreva aqui: ")
    for p in c.paragraphs[:-1]:  # a caixa nao se parte entre duas paginas
        p.paragraph_format.keep_with_next = True
    doc.add_paragraph()


def montar(d, fotos):
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2)
    doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(12)
    for n in ("Title", "Heading 1", "Heading 2"):
        doc.styles[n].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    doc.add_heading(d["titulo"], 0)
    for x in d["abertura"]:
        doc.add_paragraph(x)
    caixa(doc, [d["tudo"]])
    n = 0
    for parte in d["partes"]:
        doc.add_heading(parte["nome"], 1)
        for q in parte["perguntas"]:
            n += 1
            doc.add_heading(f"{n}. {q['titulo']}", 2)
            for x in q["texto"]:
                if x.startswith("foto:"):
                    nome, _, legenda = x[5:].partition("|")
                    doc.add_picture(str(fotos / nome), width=Cm(float(q.get("largura", 16.5))))
                    p = doc.paragraphs[-1]
                    p.alignment, p.paragraph_format.keep_with_next = WD_ALIGN_PARAGRAPH.CENTER, True
                    p = doc.add_paragraph()
                    p.add_run(legenda).italic = True
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                elif x.startswith(">"):
                    p = doc.add_paragraph(x[1:].strip())
                    p.paragraph_format.left_indent = Cm(1)
                else:
                    p = doc.add_paragraph()
                    if x.startswith("Recomendo"):
                        p.add_run("Recomendo").bold = True
                        x = x[len("Recomendo"):]
                    p.add_run(x)
                p.paragraph_format.keep_with_next = True
            caixa(doc, q["opcoes"])
    doc.add_heading("Nada a responder agora", 1)
    for x in d["depois"]:
        doc.add_paragraph(x, style="List Bullet")
    return doc, n


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    saida = Path(argv[1]).expanduser()
    if saida.exists() and "--de-novo" not in argv:
        print(f"{saida} ja existe e pode ter resposta dele: nao mexi")
        return 1
    doc, n = montar(json.loads(DADOS.read_text(encoding="utf-8")), Path(argv[0]))
    doc.save(saida)
    print(f"{n} perguntas em {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

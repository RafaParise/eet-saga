"""gerar_perguntas.py: toda pergunta tem caixa, e documento que ja existe nao se sobrescreve"""
import json

import gerar_perguntas as g
from PIL import Image


def test_uma_caixa_por_pergunta_e_nao_apaga_resposta(tmp_path):
    d = json.loads(g.DADOS.read_text(encoding="utf-8"))
    qs = [q for p in d["partes"] for q in p["perguntas"]]
    for q in qs:
        for x in q["texto"]:
            if x.startswith("foto:"):
                Image.new("RGB", (40, 30)).save(tmp_path / x[5:].partition("|")[0])
    saida = tmp_path / "p.docx"
    assert g.main([str(tmp_path), str(saida)]) == 0
    doc = g.Document(saida)
    assert len(doc.tables) == len(qs) + 1 and all("RESPOSTA" in t.cell(0, 0).text for t in doc.tables)
    antes = saida.read_bytes()
    assert g.main([str(tmp_path), str(saida)]) == 1 and saida.read_bytes() == antes

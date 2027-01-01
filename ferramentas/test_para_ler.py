from docx import Document

import para_ler as p


def test_vai_sem_as_notas_e_nunca_por_cima_da_resposta(tmp_path, monkeypatch):
    monkeypatch.setattr(p, "CASA", tmp_path)
    monkeypatch.setattr(p, "REGISTRO", tmp_path / "r.json")
    t = tmp_path / "t.md"
    t.write_text(f"# Título\n\n**Oswald:** Ah!\n(   )  Sim\n{p.CORTE}\nnota nossa\n")
    assert p.main([str(t), "Fala"]) == 0 and p.main([str(t), "Fala"]) == 0
    alvo = tmp_path / "EET - Fala.docx"
    d = Document(alvo)
    assert [x.text for x in d.paragraphs] == ["Título", "Oswald: Ah!", "(   )  Sim"] and d.paragraphs[1].runs[1].bold
    d.add_paragraph("resposta dele")
    d.save(alvo)
    dele = alvo.read_bytes()
    assert p.main([str(t), "Fala"]) == 1 and alvo.read_bytes() == dele

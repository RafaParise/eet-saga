"""textos_da_base.py --voltar ingles: so volta o que esta em ingles na copia e em portugues na base (01/01/2027)"""
import consertar_tlk_eet as C
import textos_da_base as m

EN = "Nheero told us that many wyverns infest the caves of Olho do Dragão, and that they were the kin of a beast"
PT = "Nheero nos contou que muitos wyverns vivem nas cavernas do Olho do Dragão, e que eram da família de uma fera"


def test_sobrou_ingles():
    assert m.sobrou_ingles(EN) and not m.sobrou_ingles(PT)
    assert not m.sobrou_ingles("") and not m.sobrou_ingles("Espada Longa +1")


def test_voltar_ingles(tmp_path, monkeypatch):
    base, copia = tmp_path / "leva", tmp_path / "_prova-x"
    lidos = {base: [PT, "a nossa espada", EN], copia: [EN, "outra espada", EN + " again"]}
    gravado = {}
    monkeypatch.setattr(C, "ler", lambda p: (0, [(b"", t.encode()) for t in lidos[p.parents[2]]]))
    monkeypatch.setattr(C, "gravar", lambda p, lingua, e: gravado.update({p.name: [m.texto(x) for x in e]}))
    assert m.main([str(base), str(copia), "--voltar", "ingles", "--aplicar"]) == 0
    assert gravado == {n: [PT, "outra espada", EN + " again"] for n in ("dialog.tlk", "dialogf.tlk")}

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C
import repor_misturados as R

EN, PT = "Ghost of Mother Egenia is here", "O fantasma da Mãe Egenia está aqui"


def e(*textos):
    return [(b"\0" * 18, t.encode()) for t in textos]


def trad(s):
    return {EN: PT, "Help Zack": "Ajude o Zack.", "Cat's Grace Wand": "Varinha da Graça Felina",
            "The old mithril hammer was made by dwarves": "O velho martelo foi feito por anões"}.get(s)


def test_so_o_misturado():
    origem = e(EN, EN, EN, "Sem tradução guardada", "Help Zack", "Cat's Grace Wand",
               "The old mithril hammer was made by dwarves")
    hoje = e("Ghost of Madre Egenia is here", EN, PT.replace("Mãe", "Madre"), "Outro texto qualquer", "Ajudar Zack", "Graça Felina Wand",
             "O velho martelo de mithril foi feito por anões")
    # o intacto, o ja traduzido, o sem traducao e o traduzido a mao (Zack) e o nome proprio (mithril) ficam; o curto com metade trocada (Wand) entra
    assert R.misturados(origem, hoje, trad, range(0, 9)) == [0, 5]


def test_o_possessivo_denuncia():
    pt = {"Belib's Multiple Tool": "Ferramenta Múltipla de Belib"}.get
    assert R.misturados(e("Belib's Multiple Tool"), e("Belib's Ferramenta Múltipla"), pt, range(1)) == [0]


@pytest.fixture
def copia(tmp_path, monkeypatch):
    lang = tmp_path / "_prova-x/lang/pt_BR"
    lang.mkdir(parents=True)
    for n in ("dialog.tlk", "dialogf.tlk"):
        (lang / n).write_bytes(b"hoje")
        (lang / (n + R.ORIGEM)).write_bytes(b"origem")
    dados = {"hoje": e("Ghost of Madre Egenia is here"), "origem": e(EN)}
    monkeypatch.setattr(R.C, "ler", lambda p: (0, list(dados[Path(p).read_bytes().decode()])))
    monkeypatch.setattr(R.C, "gravar", lambda p, lingua, ent: Path(p).write_bytes(b"origem" if ent == dados["origem"] else b"errado"))
    monkeypatch.setattr(R, "tradutor", lambda: trad)
    monkeypatch.setattr(R.T, "faltam_no_jogo", lambda *a: [])
    monkeypatch.setattr(R.T, "ler_cache", dict)
    monkeypatch.setattr(R.T, "FAIXA", range(0, 1))
    monkeypatch.setattr(R.misturados, "__defaults__", (range(0, 1),))
    monkeypatch.setattr(R.I, "weidu_na_base", lambda p: False)
    return tmp_path / "_prova-x"


def test_simula_aplica_repete_e_desfaz(copia):
    lang = copia / "lang/pt_BR"
    assert R.main([str(copia)]) == 1 and (lang / "dialog.tlk").read_bytes() == b"hoje"
    assert R.main([str(copia), "--aplicar"]) == 0 and (lang / "dialog.tlk").read_bytes() == b"origem"
    assert R.main([str(copia), "--aplicar"]) == 0 and (lang / ("dialog.tlk" + R.COPIA)).read_bytes() == b"hoje"
    assert R.main([str(copia), "--desfazer"]) == 0 and (lang / "dialogf.tlk").read_bytes() == b"hoje"


def test_recusa_lista_que_a_regra_nao_acha(copia, tmp_path):
    lista = tmp_path / "l.json"
    lista.write_text("[0, 7]")
    assert R.main([str(copia), "--aplicar", "--lista", str(lista)]) == 2
    assert (copia / "lang/pt_BR/dialog.tlk").read_bytes() == b"hoje"

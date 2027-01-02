"""nomes_trocados_nas_provas.py: acha o nome velho em texto e em bytes, e ignora a explicacao longa"""
import nomes_trocados_nas_provas as n


def test_citados():
    nomes = {"b1-20m4": "elair", "uvma02": "uvje05"}
    assert n.citados('a = ("UVMA02", b"B1-20M4")', nomes) == ["b1-20m4", "uvma02"]
    assert n.citados(f'"""{"x " * 250} uvma02"""\nb = "uvma03"', nomes) == []

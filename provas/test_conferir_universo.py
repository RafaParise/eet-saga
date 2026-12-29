"""conferir_universo.py: cada jeito de perder ou de levar aparece"""
import copy
from collections import Counter as C

import conferir_universo as u

VARA, FLECHA, BOLSA = ("WAND02", 3, 0, 0), ("AROW02", 40, 0, 0), ("BAG02", 0, 0, 0)


def cena(itens, bau=(), conteudo=20):
    return {"gente": {"EQUIPE 0": {"itens": C(itens), "xp": 100, "feitos": ((1, 9), (0, 5, 0, 2)), "area": "BG1001"}}, "diario": C([7, 8]),
            "baus": {"BG1001.ARE": {"BAU": C(bau)}}, "bolsas": {"BAG02.STO": C({("MISC18", conteudo, 0, 0, 1): 1})}}


def tres():
    return [cena([VARA, FLECHA, BOLSA]), cena([("CLUB01", 0, 0, 0)], [VARA, FLECHA, BOLSA]), cena([VARA, FLECHA, BOLSA, ("UVLIVR6", 0, 0, 0)])]


def test_inteiro():
    assert u.julgar(*tres()) == []


def test_cada_perda_aparece():
    casos = {
        "chegada: nem nas maos": lambda a, c, v: c["baus"]["BG1001.ARE"]["BAU"].pop(FLECHA),
        "foi junto em vez": lambda a, c, v: (c["baus"]["BG1001.ARE"]["BAU"].pop(VARA), c["gente"]["EQUIPE 0"]["itens"].update([VARA])),
        "volta: nao voltou igual": lambda a, c, v: (v["gente"]["EQUIPE 0"]["itens"].pop(VARA), v["gente"]["EQUIPE 0"]["itens"].update([("WAND02", 1, 0, 0)])),
        "volta: a bolsa BAG02 mudou": lambda a, c, v: v["bolsas"].update({"BAG02.STO": C()}),
        "volta: 1 pagina(s) do diario": lambda a, c, v: v["diario"].pop(7),
        "chegada: EQUIPE 0: derrotas": lambda a, c, v: c["gente"]["EQUIPE 0"].update(feitos=((1, 9), (0, 0, 0, 0))),
        "chegada: EQUIPE 0: experiencia": lambda a, c, v: c["gente"]["EQUIPE 0"].update(xp=99),
        "volta: EQUIPE 0: experiencia": lambda a, c, v: v["gente"]["EQUIPE 0"].update(xp=99),
        "SEM PROVA: faltou gente": lambda a, c, v: v["gente"].update({}) or a["gente"].update(MINSC=copy.deepcopy(a["gente"]["EQUIPE 0"]) | {"itens": C()}),
    }
    for diz, muda in casos.items():
        x = tres()
        muda(*x)
        assert any(diz in z for z in u.julgar(*x)), diz


def test_so_a_carga_que_volta_todo_dia_e_ignorada(monkeypatch):
    import struct
    monkeypatch.setattr(u, "do_dia", lambda n: (False, True, True) if n == "ULRING" else (False,) * 3)
    b = lambda nome, *k: nome.encode().ljust(8, b"\0") + b"\0\0" + struct.pack("<3HI", *k, 0)  # noqa: E731
    assert u.item(b("ULRING", 3, 2, 1)) == u.item(b("ULRING", 3, 3, 3)) != u.item(b("ULRING", 2, 3, 3))
    assert u.item(b("WANDFRE", 5, 4, 3)) != u.item(b("WANDFRE", 5, 5, 3))

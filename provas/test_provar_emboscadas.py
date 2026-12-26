from collections import Counter

import provar_emboscadas as p

BAF = 'IF\n  True()\n  Global("UVFORCA","MYAREA",2)\nTHEN\n  RESPONSE #50\n    CreateCreature("a",[1.2],S)\n    CreateCreature("a",[1.2],S)\n  RESPONSE #25\n    CreateCreature("b",[1.2],S)\nEND\n'


def cre(c):
    d = bytearray(0x300)
    d[0x14], d[0x26] = {"a": (10, 5), "b": (90, 40)}[c]
    return bytes(d)


def test_so_vale_um_bando_previsto_inteiro():
    op = {"x": p.previstos(BAF, cre, 6)}
    assert len(op["x"]) == 2 and p.previstos(BAF, cre, 18) == {}
    assert p.julgar({"x": Counter({(10, 5): 2})}, op)[1] == []
    assert p.julgar({"x": Counter({(10, 5): 1})}, op)[1] and p.julgar({"x": Counter({(10, 5): 2, (90, 40): 1})}, op)[1] and p.julgar({}, op)[1]


def test_o_clone_pode_ser_salvo():
    class L:
        def ler(self, nome, ext):
            return b"\0" * 0x14 + b"\x05" + b"\0" * 0x20 if ext == "are" else b"x" if ext == "bmp" else None
    r = p.clonar(L(), ["bg5600", "bg6100"])
    assert r["uve0.are"][0x14] == 4 and set(r) == {f"uve{i}{f}" for i in (0, 1) for f in (".are", "sr.bmp", "lm.bmp", "ht.bmp")}


def test_mais_de_um_bando_so_vale_com_alguem_preso():
    op = {"x": p.previstos(BAF, cre, 6)}
    dois = {"x": Counter({(10, 5): 2, (90, 40): 1})}
    assert p.julgar(dois, op, {"x"})[1] == [] and "2 bandos" in p.julgar(dois, op, {"x"})[0][0]
    assert p.julgar(dois, op, {"y"})[1] and p.julgar({"x": Counter({(10, 5): 3})}, op, {"x"})[1]

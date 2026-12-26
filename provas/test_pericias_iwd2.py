import struct

import pericias_iwd2 as p


def dlg(estado, resposta):
    b, fim = bytearray(0x34), []
    b[:8] = b"DLG V1.0"
    textos = [x.encode() for x in (*estado, *resposta)]
    o = 0x34 + 8 * len(textos)
    for t in textos:
        fim.append((o, len(t)))
        o += len(t)
    struct.pack_into("<8I", b, 8, 0, 0, 0, 0, 0x34, len(estado), 0x34 + 8 * len(estado), len(resposta))
    return bytes(b) + b"".join(struct.pack("<II", *x) for x in fim) + b"".join(textos)


class Falso:
    def __init__(s, d):
        s.d, s.r = d, {(n, p.DLG): 0 for n in d}

    def ler(s, n, t):
        return s.d[n]


def test_casa_cada_fala_pela_ordem(tmp_path):
    ov = tmp_path / "override"
    ov.mkdir()
    (ov / "a.dlg").write_bytes(dlg([], ["CheckStatGT(LastTalkedToBy,13,INT)", "CheckStatLT(LastTalkedToBy,9,CHR)", "Class(LastTalkedToBy,DRUID)"]))
    (ov / "c.dlg").write_bytes(dlg(["CheckSkillGT(Protagonist,1,Bluff)"], []))
    o = Falso({"A": dlg([], ["CheckSkillGT(Protagonist, 0, Diplomacy)", "!CheckSkillGT(Protagonist, 7, Intimidate )", "CheckSkillGT(Protagonist,5,Wilderness_Lore)"]),
               "B": dlg([], ["CheckSkillGT(Protagonist, Bluff, 6)"]), "C": dlg(["CheckSkillGT(Protagonist,1,Bluff)"], []), "D": dlg(["True()"], [])})
    troca, onde, sem, sobra = p.falas(o, tmp_path)
    assert troca["DIPLOMACY"] == {"INT": 1} and troca["INTIMIDATE"] == {"CHR": 1} and troca["WILDERNESS_LORE"] == {"outro requisito (classe)": 1}
    assert onde["INTIMIDATE"] == {("A", "não GT 7")} and ("B", "GT 6") in onde["BLUFF"]
    assert sem == ["B"] and sobra == ["C"]

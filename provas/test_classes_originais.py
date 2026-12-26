import classes_originais as c

T = "2DA V1.0\n0\n       HUMAN ELF\nMAGE   1     1\nPALADIN 1    0\nMONK   2     1\n"


def test_abertas_e_faltas():
    a = c.abertas(T)
    assert a == {("MAGE", "HUMAN"), ("MAGE", "ELF"), ("PALADIN", "HUMAN"), ("MONK", "ELF")}
    assert c.faltas({"BG1": a, "BG2": a}, a) == {}
    assert c.faltas({"BG1": a, "BG2": a}, a - {("MAGE", "ELF")}) == {("MAGE", "ELF"): ["BG1", "BG2"]}

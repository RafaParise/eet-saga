import struct

import conferir_save_na_nova as c

KIT = "2DA V1.0\n*\nROWNAME LOWER CLASS KITIDS\n0 RESERVE * * *\n1 BERSERKER 25152 2 0x4001\n2 WIZARD_SLAYER 25153 2 0x4002\n"


def test_textos():
    ts = [b"um", b"", b"tres"]
    corpo, tab = b"".join(ts), b""
    o = 0
    for t in ts:
        tab += struct.pack("<H8sIIII", 1 if t else 0, b"", 0, 0, o, len(t))
        o += len(t)
    assert c.textos(b"TLK V1  " + struct.pack("<HII", 0, 3, 18 + len(tab)) + tab + corpo) == ts


def test_julgar():
    t = [str(i).encode() for i in range(1000)]
    k = c.kits(KIT)
    assert k["1"] == ("BERSERKER", "0x4001")
    assert c.julgar(t, t[:5] + [b"traduzido"] + t[6:] + [b"novo"], k, k) == (1, [])
    assert "deslocaram" in c.julgar(t, [b"x"] + t, k, k)[1][0]
    assert "a menos" in c.julgar(t, t[:-3], k, k)[1][0]
    assert "kit 1" in c.julgar(t, t, k, {**k, "1": k["2"]})[1][0]

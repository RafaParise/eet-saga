import struct

import provar_bhaal as b


def lidas(**muda):
    d = {n: (sorted(b.PODERES), "X") for n in b.PARADAS}
    d["spellhold"] = (["SPIN822"], "X")
    return {**d, **muda}


def test_le_os_poderes_com_repeticao():
    nomes = [b"SPIN101", b"SPWI112", b"SPIN101"]
    cre = bytearray(0x2B8)
    struct.pack_into("<II", cre, 0x2B0, len(cre), len(nomes))
    assert b.poderes(bytes(cre) + b"".join(struct.pack("<8sI", n, i % 2) for i, n in enumerate(nomes))) == ["SPIN101", "SPIN101"]


def test_compara():
    assert b.comparar(lidas()) == []
    assert "SPIN103" in b.comparar(lidas(blackpits2=([x for x in b.PODERES if x != "SPIN103"], "X")))[0]
    assert b.comparar(lidas(antes=([], "X")))[0].startswith("sem prova")
    assert "historia" in b.comparar(lidas(spellhold=(sorted(b.PODERES), "X")))[0]

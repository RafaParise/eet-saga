import struct

import conferir_colchetes as c


def test_so_reprova_a_fala_que_some_inteira():
    assert c.em_branco("[De fato, eu sou muito pequeno.]") and c.em_branco(" [Risos] [Pausa] ")
    assert not any(map(c.em_branco, ("[Resolved.]A morte chega.", "Um[a] druida", "Olá.", "", "[no text]", "[DEBUG]Avançar", "[NULL NODE]")))


def test_le_o_tlk(tmp_path):
    a, b = "Olá, é você?".encode(), "[Só isso]".encode()
    d = b"TLK V1  " + struct.pack("<HII", 0, 2, 18 + 52)
    for o, t in ((0, a), (len(a), b)):
        d += struct.pack("<H8sIIII", 1, b"", 0, 0, o, len(t))
    f = tmp_path / "dialog.tlk"
    f.write_bytes(d + a + b)
    txt = c.textos(f)
    assert (txt(0), txt(1), txt(2), txt(-1)) == ("Olá, é você?", "[Só isso]", "", "")

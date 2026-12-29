import struct

import menus_e_icones as t


def spl(nome=5, desenho="SPCL907B", menu=""):
    b = bytearray(0x72)
    b[:8] = b"SPL V1  "
    struct.pack_into("<i", b, 8, nome)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 40)
    h = bytearray(40)
    h[4:12] = desenho.encode().ljust(8, b"\0")
    e = bytearray(48)
    struct.pack_into("<H", e, 0, 214 if menu else 0)
    e[20:28] = menu.encode().ljust(8, b"\0")
    return bytes(b + h + e)


def test_menu_e_desenho():
    ha = {("SPCL907B", "bam"): b"x", ("BOA", "spl"): spl(), ("MUDA", "spl"): spl(nome=-1), ("FEIA", "spl"): spl(desenho="SPCL907"),
          ("CERTO", "2da"): b"2DA V1.0\n****\n ResRef Type\n0 BOA 3\n", ("RUIM", "2da"): b"2DA V1.0\r\n****\r\n ResRef Type\r\n0 BOA 3\r\n1 BOA 3\r\n2 MUDA 3\r\n3 FEIA 3\r\n4 NADA 3\r\n"}
    ler = lambda n, x: ha.get((n, x), b"")  # noqa: E731
    assert list(t.defeitos("A", spl(menu="CERTO"), ler)) == []
    assert list(t.defeitos("A", spl(menu="FALTA"), ler)) == ["A: menu FALTA sem tabela ou vazio"]
    assert list(t.defeitos("A", spl(menu="RUIM"), ler)) == ["A: menu RUIM repete BOA", "A: menu RUIM oferece MUDA, sem nome", "FEIA: botao sem desenho (SPCL907)", "A: menu RUIM oferece NADA, que nao existe"]
    assert list(t.defeitos("A", spl(desenho="SPCL907"), ler)) == ["A: botao sem desenho (SPCL907)"]
    assert list(t.defeitos("A", spl(nome=-1, desenho="SPCL907"), ler)) == []

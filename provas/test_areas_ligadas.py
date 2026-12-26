import struct

import areas_ligadas as a


def area(regioes, ent=()):
    b = bytearray(0x11C)
    b[:8] = b"AREAV1.0"
    struct.pack_into("<HI", b, 0x5A, len(regioes), len(b))
    for nome, tipo, para, onde, sinal in regioes:
        r = bytearray(0xC4)
        r[:len(nome)] = nome.encode()
        struct.pack_into("<H", r, 0x20, tipo)
        r[0x38:0x38 + len(para)], r[0x40:0x40 + len(onde)] = para.encode(), onde.encode()
        struct.pack_into("<I", r, 0x60, sinal)
        b += r
    struct.pack_into("<II", b, 0x68, len(b), len(ent))
    for e in ent:
        b += e.encode().ljust(104, b"\0")
    return bytes(b)


def test_saidas_so_de_viagem_e_diz_a_desligada():
    d = area([("Porta", 2, "BG0002", "Exit1", 0x800), ("Placa", 1, "", "", 0), ("Fantasma", 2, "BG01xx", "x", 0x900)], ["Entra", "Sai"])
    assert a.saidas(d) == [("porta", "bg0002", "exit1", False), ("fantasma", "bg01xx", "x", True)]
    assert a.entradas(d) == {"entra", "sai"}


def test_alcanca_pelas_portas_e_pelas_soltas():
    vai = {"a": {"b"}, "b": {"c"}, "x": {"y"}}
    assert a.alcanca("a", vai, set()) == {"a", "b", "c"} and "y" in a.alcanca("a", vai, {"x"})


def test_obrigatorias_na_ordem_com_o_nome_da_saga():
    md = "| Nº | x |\n| 1 | sai de AR2600 / BG2600 | [F](http://x/AR9999) |\n| 2 | vai a AR2700 |\ntexto AR1111\n"
    assert a.obrigatorias(md, "1") == ["bg2600", "bg2700"] and a.obrigatorias("| E1 | AR1004 / ID1004 |", "5") == ["id1004"]


def test_nome_depois_de_outro_curto_nao_some():
    d = b'0 0 0"to"ob\r\nob\r\n0 0 0 0"to5020"ob\r\n1 0 0 0 0"" "" ac\r\n'
    assert b"to5020" in a.entre_aspas(d)

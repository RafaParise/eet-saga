import struct

import missoes_por_objeto as m


def area(cre, item):
    d = bytearray(0x400)
    struct.pack_into("<IH", d, 0x54, 0x100, 1)
    struct.pack_into("<H", d, 0x76, 1)
    struct.pack_into("<I", d, 0x78, 0x300)
    d[0x180:0x188] = cre.encode().ljust(8, b"\0")
    d[0x300:0x308] = item.encode().ljust(8, b"\0")
    return bytes(d)


def test_prova_tem_de_estar_na_area():
    ler = lambda n, t: area("GENIO", "CHAVE1") if (n, t) == ("ar0001", "are") else None
    x = {"nome": "x", "area": "ar0001", "criatura": "genio", "prova": "chave1", "guia": "x"}
    assert [f for _, f in m.conferir(ler, [x, {**x, "prova": "chave2"}, {**x, "criatura": ""}, {**x, "area": "ar9999"}])] == ["", "chave2", "", "a area nao existe"]


def test_lista_sem_repeticao_e_inteira():
    t = m.itens()
    assert len(t) == len({x["guia"] for x in t}) == len({x["nome"] for x in t}) and all(len(x) == 5 and x["prova"] for x in t)

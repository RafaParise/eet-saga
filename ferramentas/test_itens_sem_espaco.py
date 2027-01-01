import struct

import itens_sem_espaco as m


def ficha(itens, espacos):
    """itens = [(nome, bits)]; espacos = {espaco: lugar na lista}"""
    d = bytearray(0x2d4)
    d[:8] = b"CRE V1.0"
    its = len(d)
    for n, b in itens:
        d += n.encode().ljust(8, b"\0") + bytes(8) + struct.pack("<I", b)
    struct.pack_into("<III", d, 0x2b8, len(d), its, len(itens))
    return bytes(d + struct.pack("<40h", *[espacos.get(i, -1) for i in range(40)]))


def test_acha_o_que_nenhum_espaco_aponta():
    assert m.soltos(ficha([("MISC83", 0), ("SW1H04", 0)], {9: 1})) == [("MISC83", 0, 0)]
    assert m.soltos(b"outra coisa") == []


def test_so_acusa_o_que_mudou():
    nosso = ficha([("MISC83", 0), ("SHLD13A", 0)], {})
    assert m.julga("MISC83", 0, [ficha([("MISC83", 0)], {20: 0})], nosso) == "perdeu"
    assert m.julga("MISC83", 0, [ficha([("SW1H04", 0)], {9: 0})], nosso) == "posto sem espaco"
    assert m.julga("SHLD13A", 1, [ficha([("SW1H04", 0), ("SHLD13", 0)], {9: 0})], nosso) is None  # o EET so trocou o nome
    assert m.julga("MISC83", 0, [], nosso) == "ficha nova"


def test_outro_igual_num_espaco_cai():
    assert m.julga("POTN08", 0, [], ficha([("POTN08", 0), ("POTN08", 0)], {18: 1})) is None


def test_bit_de_nao_cair_nao_e_falta():
    item = bytes(0x18) + struct.pack("<I", 4)
    assert m.faz_falta(item, 0) and not m.faz_falta(item, 8) and not m.faz_falta(b"", 0) and not m.faz_falta(bytes(0x1c), 0)

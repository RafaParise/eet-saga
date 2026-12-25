"""a leitura dos efeitos no save, sem jogo"""
import struct

import provar_paladino as p


def test_so_conta_o_efeito_da_magia():
    ficha = bytearray(0x2D4)
    ficha[0x33] = 1
    struct.pack_into("<II", ficha, 0x2C4, 0x2D4, 2)
    for op, magia in ((100, b"SPCL213"), (7, b"SPWI102")):
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        e[0x8C:0x8C + len(magia)] = magia
        ficha += e
    assert p.efeitos(bytes(ficha)) == [100]

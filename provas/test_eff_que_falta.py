import struct

import eff_que_falta as t


def spl(*efs):
    b = bytearray(0x72)
    b[:8] = b"SPL V1  "
    struct.pack_into("<I", b, 0x6A, 0x72)
    for op, p2, res in efs:
        e = bytearray(48)
        struct.pack_into("<HB", e, 0, op, 2)
        struct.pack_into("<i", e, 8, p2)
        e[20:28] = res.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def test_golpe_que_cita_eff_inexistente():
    b = spl((248, 4, "SPCL811"), (248, 4, "UVMO06A"), (249, 1, "OHSTORY"), (318, 4, "UVMO06A"), (248, 0, ""))
    achou = [(x[1], x[2], x[3]) for x in t.faltas("a.spl", b, {"spcl811"}.__contains__)]
    assert achou == [(248, "uvmo06a", 4), (249, "ohstory", 1), (248, "", 0)]


def test_arquivo_que_nao_e_feitico_nem_item():
    assert list(t.efeitos(b"CRE V1.0" + bytes(300))) == []

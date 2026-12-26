"""casas_da_saga.py: quem entra e quem fica fora, com areas de mentira"""
import struct

import casas_da_saga as c


def area(tipo, leva=(), gente=0, bau=None):
    """bau = (tipo, trancado?, armadilha?)"""
    a = bytearray(0x100)
    struct.pack_into("<H", a, 0x48, tipo)
    struct.pack_into("<H", a, 0x58, gente)
    struct.pack_into("<H", a, 0x5A, len(leva))
    struct.pack_into("<I", a, 0x5C, 0x100)
    struct.pack_into("<IH", a, 0x70, 0x100 + 0xC4 * len(leva), int(bool(bau)))
    for x in leva:
        r = bytearray(0xC4)
        r[0x20], r[0x38:0x38 + len(x)] = 2, x.upper().encode()
        a += r
    if bau:
        k = bytearray(0xC0)
        k[:3], k[0x24], k[0x28], k[0x30] = b"Bau", *bau
        a += k
    return bytes(a)


def test_vazias():
    fora = ("serve", "gente", "tranca", "armada", "semcama", "sembau")
    r = c.vazias({"rua": area(0x47, fora), "serve": area(0x80, ("rua", "porao"), bau=(2, 0, 0)), "gente": area(0x80, ("rua",), 1, (2, 0, 0)), "tranca": area(0x80, bau=(2, 1, 0)), "armada": area(0x80, bau=(2, 0, 1)),
                  "semcama": area(0x08, bau=(2, 0, 0)), "sembau": area(0x80), "porao": area(0x80, ("serve",), bau=(2, 0, 0))})
    assert r == {"serve": (["rua"], [("Bau", "bau")], ["porao"])}

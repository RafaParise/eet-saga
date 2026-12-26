import struct

import provar_encontros as t


def area(*pts):
    a = bytearray(0x11C)
    a[:8] = b"AREAV1.0"
    struct.pack_into("<II", a, 0x60, 0x11C, len(pts))
    for quem, base, mx in pts:
        z = bytearray(200)
        for j, c in enumerate(quem):
            z[0x24 + 8 * j:0x2C + 8 * j] = c.encode().ljust(8, b"\0")
        struct.pack_into("<HH", z, 0x74, len(quem), base)
        struct.pack_into("<HHIHH", z, 0x84, mx, 1, 0x1F, 85, 85)
        a += z
    return bytes(a)


class L:
    def ler(self, nome, tipo):
        return b"CRE V1.0" + bytes(0x10) + struct.pack("<I", 4) + bytes(0x300)


def test_o_clone_so_muda_o_nome_da_criatura():
    d = area((["WOLF", "XVART"], 200, 6))
    a, fichas = t.clone(d, L(), False)
    z, y = t.pontos(d)[0], t.pontos(a)[0]
    assert y.pop("quem") == ["uve000", "uve001"] and z.pop("quem") == ["wolf", "xvart"] and y == z
    assert fichas["uve001.cre"][0x280:0x287] == b"UVE001\0" and fichas["uve001.cre"][:0x280] == L().ler("", "")[:0x280]


def test_a_area_da_conta_tem_base_crescente_e_sem_sorteio():
    a, _ = t.clone(area((["WOLF", "XVART"], 200, 6), (["WOLF"], 1, 2)), L(), True)
    assert [(x["base"], x["max"], len(x["quem"]), x["dia"], x["hora"]) for x in t.pontos(a)] == [(b, 20, 1, 100, 0xFFFFFFFF) for b in t.BASES[:2]]


def test_le_o_caso():
    assert t.ler_caso("6n1") == (6, 0, 1, 1) and t.ler_caso("6+2n1c20") == (6, 2, 1, 20)

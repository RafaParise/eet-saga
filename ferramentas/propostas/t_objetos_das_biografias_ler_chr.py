from funcao import ler_chr


class FichaObj:
    def __init__(self, cab_bytes, efeitos_list):
        self.cab = cab_bytes
        self.efeitos = efeitos_list


def make_ficha_factory(cab_bytes, efeitos_list):
    def factory(_slice):
        return FichaObj(cab_bytes, efeitos_list)
    return factory


def make_cab(classe=1, raca=2, kit_id=3, forca=4):
    cab = bytearray(0x300)
    cab[0x273] = classe
    cab[0x272] = raca
    kit_val = (kit_id & 0xFFF) << 16
    cab[0x244] = kit_val & 0xFF
    cab[0x245] = (kit_val >> 8) & 0xFF
    cab[0x246] = (kit_val >> 16) & 0xFF
    cab[0x247] = (kit_val >> 24) & 0xFF
    cab[0x238] = forca
    return bytes(cab)


def make_efeito(opcode, qual=0, pontos=0):
    e = bytearray(0x30)
    e[8] = opcode & 0xFF
    e[9] = (opcode >> 8) & 0xFF
    e[10] = (opcode >> 16) & 0xFF
    e[11] = (opcode >> 24) & 0xFF
    e[0x14] = pontos & 0xFF
    e[0x15] = (pontos >> 8) & 0xFF
    e[0x16] = (pontos >> 16) & 0xFF
    e[0x17] = (pontos >> 24) & 0xFF
    e[0x18] = qual & 0xFF
    e[0x19] = (qual >> 8) & 0xFF
    e[0x1A] = (qual >> 16) & 0xFF
    e[0x1B] = (qual >> 24) & 0xFF
    return bytes(e)


d_base = bytearray(0x100)
d_base[0x28] = 0
d_base[0x29] = 0
d_base[0x2A] = 0
d_base[0x2B] = 0
d_base = bytes(d_base)

kits = {3: 99}

ficha = make_ficha_factory(make_cab(), [])
assert ler_chr(d_base, ficha, kits) == (1, 2, 99, {}, 4)

ficha = make_ficha_factory(make_cab(), [make_efeito(232)])
assert ler_chr(d_base, ficha, kits) == (1, 2, 99, {}, 4)

ficha = make_ficha_factory(make_cab(), [make_efeito(233, qual=5, pontos=10)])
assert ler_chr(d_base, ficha, kits) == (1, 2, 99, {5: 10}, 4)

ficha = make_ficha_factory(make_cab(), [make_efeito(233, qual=5, pontos=10), make_efeito(233, qual=6, pontos=20)])
assert ler_chr(d_base, ficha, kits) == (1, 2, 99, {5: 10, 6: 20}, 4)

ficha = make_ficha_factory(make_cab(classe=0), [])
assert ler_chr(d_base, ficha, kits) == (0, 2, 99, {}, 4)

ficha = make_ficha_factory(make_cab(classe=255), [])
assert ler_chr(d_base, ficha, kits) == (255, 2, 99, {}, 4)

ficha = make_ficha_factory(make_cab(raca=0), [])
assert ler_chr(d_base, ficha, kits) == (1, 0, 99, {}, 4)

ficha = make_ficha_factory(make_cab(raca=255), [])
assert ler_chr(d_base, ficha, kits) == (1, 255, 99, {}, 4)

ficha = make_ficha_factory(make_cab(kit_id=0), [])
assert ler_chr(d_base, ficha, {}) == (1, 2, 0, {}, 4)

ficha = make_ficha_factory(make_cab(kit_id=4095), [])
assert ler_chr(d_base, ficha, {4095: 7}) == (1, 2, 7, {}, 4)

ficha = make_ficha_factory(make_cab(forca=0), [])
assert ler_chr(d_base, ficha, kits) == (1, 2, 99, {}, 0)

ficha = make_ficha_factory(make_cab(forca=255), [])
assert ler_chr(d_base, ficha, kits) == (1, 2, 99, {}, 255)

ficha = make_ficha_factory(make_cab(), [make_efeito(233, qual=0, pontos=0)])
assert ler_chr(d_base, ficha, kits) == (1, 2, 99, {0: 0}, 4)

ficha = make_ficha_factory(make_cab(), [make_efeito(233, qual=65535, pontos=4294967295)])
assert ler_chr(d_base, ficha, kits) == (1, 2, 99, {65535: 4294967295}, 4)

print("CERTO")

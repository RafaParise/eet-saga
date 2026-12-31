from funcao import ficha_do_inimigo


class MockLer:
    def __init__(self, data_map):
        self.data_map = data_map

    def ler(self, nome, tipo):
        return self.data_map.get(nome, b"")


def make_cre(xp, hp, saves, byte_270=200, header=b"CRE V1.0"):
    d = bytearray(0x600)
    d[:8] = header
    d[0x14] = xp & 0xFF
    d[0x15] = (xp >> 8) & 0xFF
    d[0x16] = (xp >> 16) & 0xFF
    d[0x17] = (xp >> 24) & 0xFF
    d[0x26] = hp & 0xFF
    d[0x27] = (hp >> 8) & 0xFF
    d[0x270] = byte_270
    for i, s in enumerate(saves):
        d[0x54 + i] = s
    return bytes(d)


# Caso comum: 3 criaturas válidas, pega o terço mais forte (1)
l = MockLer({
    "a": make_cre(100, 50, [1, 2, 3, 4, 5]),
    "b": make_cre(200, 60, [2, 3, 4, 5, 6]),
    "c": make_cre(300, 70, [3, 4, 5, 6, 7]),
})
hp, saves = ficha_do_inimigo(l, ["a", "b", "c"])
assert hp == 70
assert saves == [3, 4, 5, 6, 7]

# Lista vazia -> ValueError do statistics.mean
l = MockLer({})
try:
    ficha_do_inimigo(l, [])
    assert False
except ValueError:
    pass
assert True

# Texto vazio (criaturas com string vazia) -> v fica vazio -> ValueError
l = MockLer({"": b""})
try:
    ficha_do_inimigo(l, [""])
    assert False
except ValueError:
    pass
assert True

# Limite byte 0x270 = 199 (falha), 200 (passa), 201 (passa)
l = MockLer({
    "fraco": make_cre(100, 10, [1]*5, byte_270=199),
    "forte": make_cre(200, 20, [2]*5, byte_270=200),
    "mais_forte": make_cre(300, 30, [3]*5, byte_270=201),
})
hp, saves = ficha_do_inimigo(l, ["fraco", "forte", "mais_forte"])
assert hp == 30
assert saves == [3]*5

# Limite XP = 0 (falha), XP = 1 (passa)
l = MockLer({
    "zero_xp": make_cre(0, 10, [1]*5),
    "um_xp": make_cre(1, 20, [2]*5),
    "dois_xp": make_cre(2, 30, [3]*5),
})
hp, saves = ficha_do_inimigo(l, ["zero_xp", "um_xp", "dois_xp"])
assert hp == 30
assert saves == [3]*5

# Header errado -> excluído
l = MockLer({
    "errado": make_cre(100, 10, [1]*5, header=b"CRE V2.0"),
    "certo": make_cre(200, 20, [2]*5),
})
hp, saves = ficha_do_inimigo(l, ["errado", "certo"])
assert hp == 20
assert saves == [2]*5

# 6 criaturas -> terço mais forte = 2 (6*2//3 = 4, pega índices 4 e 5)
l = MockLer({
    f"c{i}": make_cre(i*100, i*10, [i]*5) for i in range(1, 7)
})
hp, saves = ficha_do_inimigo(l, [f"c{i}" for i in range(1, 7)])
assert hp == 55
assert saves == [5.5]*5

print("CERTO")

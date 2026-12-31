from funcao import moradas


class MockL:
    def __init__(self, areas):
        self._areas = areas

    def nomes(self, tipo):
        return list(self._areas.keys())

    def ler(self, nome, tipo):
        return self._areas[nome]


# struct.pack("<IH", 0x80, n) little-endian: offset (4 bytes) + n (2 bytes)
PACK_80_0 = b"\x80\x00\x00\x00\x00\x00"
PACK_80_1 = b"\x80\x00\x00\x00\x01\x00"
PACK_80_2 = b"\x80\x00\x00\x00\x02\x00"


def make_area(n, creatures, signature=b"AREAV1.0"):
    """Constrói dados de área com n criaturas nos offsets corretos."""
    data = signature + b"\x00" * 0x4C
    if n == 0:
        data += PACK_80_0
    elif n == 1:
        data += PACK_80_1
    else:
        data += PACK_80_2
    data += b"\x00" * (0x100 - len(data))
    for i, name in enumerate(creatures):
        target = 0x100 + i * 0x110
        data += b"\x00" * (target - len(data))
        data += name.ljust(8, b"\x00")[:8]
    return data


# Caso comum: duas áreas válidas com criaturas
areas_comum = {
    "id0101.are": make_area(2, [b"GOBLIN", b"ORC"]),
    "iw0202.are": make_area(1, [b"TROLL"]),
}
resultado = moradas(MockL(areas_comum))
assert resultado == {"goblin": ["id0101.are"], "orc": ["id0101.are"], "troll": ["iw0202.are"]}

# Lista vazia: nenhuma área
assert moradas(MockL({})) == {}

# Área com nome que não começa com "id" nem "iw" (deve ser ignorada)
areas_nome_invalido = {
    "ar0101.are": make_area(1, [b"GOBLIN"]),
}
assert moradas(MockL(areas_nome_invalido)) == {}

# Área com assinatura inválida (não é AREAV1.0)
areas_assinatura_invalida = {
    "id0101.are": make_area(1, [b"GOBLIN"], signature=b"AREAV2.0"),
}
assert moradas(MockL(areas_assinatura_invalida)) == {}

# Limite: n = 0 (nenhuma criatura na área)
areas_n_zero = {
    "id0101.are": make_area(0, []),
}
assert moradas(MockL(areas_n_zero)) == {}

# Limite: n = 1 (uma criatura)
areas_n_um = {
    "id0101.are": make_area(1, [b"GOBLIN"]),
}
assert moradas(MockL(areas_n_um)) == {"goblin": ["id0101.are"]}

# Múltiplas áreas com a mesma criatura
areas_multiplas_mesma = {
    "id0101.are": make_area(1, [b"GOBLIN"]),
    "id0102.are": make_area(1, [b"GOBLIN"]),
}
resultado = moradas(MockL(areas_multiplas_mesma))
assert resultado == {"goblin": ["id0101.are", "id0102.are"]}

# Criatura com nome que tem null no meio (split pega só até o primeiro null)
areas_null_meio = {
    "id0101.are": make_area(1, [b"GOB\0LIN"]),
}
assert moradas(MockL(areas_null_meio)) == {"gob": ["id0101.are"]}

print("CERTO")

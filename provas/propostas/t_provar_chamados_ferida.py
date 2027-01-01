from funcao import ferida


class MockL:
    def __init__(self, spl_data, spp_data):
        self._spl = spl_data
        self._spp = spp_data

    def ler(self, nome, tipo):
        if nome == "SPPR101":
            return self._spp
        return self._spl


class MockJ:
    def __init__(self, alvo, proj):
        self._alvo = alvo
        self._proj = proj

    def forma(self, spl, raio):
        return (self._alvo, self._proj)


spl_base = bytes([0] * (0x72 + 40))
spp_base = bytes([0] * 8) + (0xDEADBEEF).to_bytes(4, "little") + bytes([0] * 100)

l = MockL(spl_base, spp_base)
j = MockJ(5, 7)

resultado = ferida(l, j, "TESTE", 42)
tamanho_esperado = (0x72 + 40) + 48
assert len(resultado) == tamanho_esperado
assert resultado[0x72 + 12] == 5
assert int.from_bytes(resultado[0x72 + 16:0x72 + 18], "little") == 1
assert int.from_bytes(resultado[0x72 + 0x1E:0x72 + 0x20], "little") == 1
assert int.from_bytes(resultado[0x72 + 0x20:0x72 + 0x22], "little") == 0
assert int.from_bytes(resultado[0x72 + 0x26:0x72 + 0x28], "little") == 7
assert int.from_bytes(resultado[8:12], "little") == 0xDEADBEEF
assert int.from_bytes(resultado[0x6A:0x6E], "little") == 0x72 + 40
assert int.from_bytes(resultado[0x6E:0x70], "little") == 0
assert int.from_bytes(resultado[0x70:0x72], "little") == 0
assert int.from_bytes(resultado[0x68:0x6A], "little") == 1

l2 = MockL(bytes([0xFF] * (0x72 + 40)), spp_base)
j2 = MockJ(0, 0)
r2 = ferida(l2, j2, "X", 0)
assert r2[0x72 + 12] == 0
assert int.from_bytes(r2[0x72 + 0x26:0x72 + 0x28], "little") == 0

l3 = MockL(spl_base, spp_base)
j3 = MockJ(255, 65535)
r3 = ferida(l3, j3, "Y", -1)
assert r3[0x72 + 12] == 255
assert int.from_bytes(r3[0x72 + 0x26:0x72 + 0x28], "little") == 65535
offset = (0x72 + 40) + 4
assert int.from_bytes(r3[offset:offset + 4], "little", signed=True) == -1

l4 = MockL(spl_base, spp_base)
j4 = MockJ(1, 1)
r4 = ferida(l4, j4, "Z", 2147483647)
assert int.from_bytes(r4[offset:offset + 4], "little", signed=True) == 2147483647

l5 = MockL(spl_base, spp_base)
j5 = MockJ(1, 1)
r5 = ferida(l5, j5, "W", -2147483648)
assert int.from_bytes(r5[offset:offset + 4], "little", signed=True) == -2147483648

print("CERTO")

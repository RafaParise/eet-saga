from funcao import citados


class MockL:
    def __init__(self, arquivos):
        self.arquivos = arquivos

    def nomes(self, tipo):
        return [n for n, t in self.arquivos.keys() if t == tipo]

    def ler(self, nome, tipo):
        return self.arquivos[(nome, tipo)]


def u32_le(v):
    return v.to_bytes(4, "little")


def u16_le(v):
    return v.to_bytes(2, "little")


def i32_le(v):
    return v.to_bytes(4, "little", signed=True)


# Caso comum: spl/itm com efeitos 83 e 197, eff com 83 e 197
dados_spl = bytearray(300)
dados_spl[0x6A:0x6E] = u32_le(0x6E)  # offset do array de efeitos
dados_spl[0x6E:0x70] = u16_le(83)    # efeito 83 no offset 0x6E
dados_spl[0x76:0x7A] = i32_le(1001)  # projétil 1001 em p+8 = 0x76
dados_spl[0x9E:0xA0] = u16_le(197)   # efeito 197 no offset 0x9E (0x6E + 48)
dados_spl[0xA6:0xAA] = i32_le(2002)  # projétil 2002 em p+8 = 0xA6
dados_eff = b"x" * 16 + u32_le(83) + b"x" * 12 + i32_le(3003) + b"x" * 236
l = MockL({
    ("test.spl", "spl"): bytes(dados_spl),
    ("test.itm", "itm"): bytes(dados_spl),
    ("test.eff", "eff"): dados_eff,
})
assert citados(l) == {1001, 2002, 3003}

# Lista vazia
l = MockL({})
assert citados(l) == set()

# spl/itm: len(d) == 0x71 (um a menos que 0x72) -> não entra no loop
dados_curto = bytearray(0x71)
l = MockL({("curto.spl", "spl"): bytes(dados_curto)})
assert citados(l) == set()

# spl/itm: len(d) == 0x72 (exato) -> entra, mas range vazio se count=0
dados_exato = bytearray(0x72)
dados_exato[0x6A:0x6E] = u32_le(0)
l = MockL({("exato.spl", "spl"): bytes(dados_exato)})
assert citados(l) == set()

# spl/itm: count = 1 (um efeito), offset aponta para dentro do buffer
dados_um = bytearray(300)
dados_um[0x6A:0x6E] = u32_le(0x6E)
dados_um[0x6E:0x70] = u16_le(83)
dados_um[0x76:0x7A] = i32_le(4001)
l = MockL({("um.spl", "spl"): bytes(dados_um)})
assert citados(l) == {4001}

# spl/itm: efeito 82 (um a menos que 83) -> não adiciona
dados_82 = bytearray(300)
dados_82[0x6A:0x6E] = u32_le(0x6E)
dados_82[0x6E:0x70] = u16_le(82)
dados_82[0x76:0x7A] = i32_le(5001)
l = MockL({("e82.spl", "spl"): bytes(dados_82)})
assert citados(l) == set()

# spl/itm: efeito 84 (um a mais que 83) -> não adiciona
dados_84 = bytearray(300)
dados_84[0x6A:0x6E] = u32_le(0x6E)
dados_84[0x6E:0x70] = u16_le(84)
dados_84[0x76:0x7A] = i32_le(5002)
l = MockL({("e84.spl", "spl"): bytes(dados_84)})
assert citados(l) == set()

# spl/itm: efeito 196 (um a menos que 197) -> não adiciona
dados_196 = bytearray(300)
dados_196[0x6A:0x6E] = u32_le(0x6E)
dados_196[0x6E:0x70] = u16_le(196)
dados_196[0x76:0x7A] = i32_le(5003)
l = MockL({("e196.spl", "spl"): bytes(dados_196)})
assert citados(l) == set()

# spl/itm: efeito 198 (um a mais que 197) -> não adiciona
dados_198 = bytearray(300)
dados_198[0x6A:0x6E] = u32_le(0x6E)
dados_198[0x6E:0x70] = u16_le(198)
dados_198[0x76:0x7A] = i32_le(5004)
l = MockL({("e198.spl", "spl"): bytes(dados_198)})
assert citados(l) == set()

# eff: len(d) == 271 (um a menos que 272) -> não entra
dados_eff_curto = bytearray(271)
l = MockL({("curto.eff", "eff"): bytes(dados_eff_curto)})
assert citados(l) == set()

# eff: len(d) == 273 (um a mais que 272) -> não entra
dados_eff_longo = bytearray(273)
l = MockL({("longo.eff", "eff"): bytes(dados_eff_longo)})
assert citados(l) == set()

# eff: len(d) == 272, opcode 82 (um a menos que 83) -> não adiciona
dados_eff_82 = bytearray(272)
dados_eff_82[0x10:0x14] = u32_le(82)
dados_eff_82[0x20:0x24] = i32_le(6001)
l = MockL({("eff82.eff", "eff"): bytes(dados_eff_82)})
assert citados(l) == set()

# eff: len(d) == 272, opcode 84 (um a mais que 83) -> não adiciona
dados_eff_84 = bytearray(272)
dados_eff_84[0x10:0x14] = u32_le(84)
dados_eff_84[0x20:0x24] = i32_le(6002)
l = MockL({("eff84.eff", "eff"): bytes(dados_eff_84)})
assert citados(l) == set()

# eff: len(d) == 272, opcode 196 (um a menos que 197) -> não adiciona
dados_eff_196 = bytearray(272)
dados_eff_196[0x10:0x14] = u32_le(196)
dados_eff_196[0x20:0x24] = i32_le(6003)
l = MockL({("eff196.eff", "eff"): bytes(dados_eff_196)})
assert citados(l) == set()

# eff: len(d) == 272, opcode 198 (um a mais que 197) -> não adiciona
dados_eff_198 = bytearray(272)
dados_eff_198[0x10:0x14] = u32_le(198)
dados_eff_198[0x20:0x24] = i32_le(6004)
l = MockL({("eff198.eff", "eff"): bytes(dados_eff_198)})
assert citados(l) == set()

# eff: opcode 83 válido
dados_eff_83 = bytearray(272)
dados_eff_83[0x10:0x14] = u32_le(83)
dados_eff_83[0x20:0x24] = i32_le(7001)
l = MockL({("eff83.eff", "eff"): bytes(dados_eff_83)})
assert citados(l) == {7001}

# eff: opcode 197 válido
dados_eff_197 = bytearray(272)
dados_eff_197[0x10:0x14] = u32_le(197)
dados_eff_197[0x20:0x24] = i32_le(7002)
l = MockL({("eff197.eff", "eff"): bytes(dados_eff_197)})
assert citados(l) == {7002}

print("CERTO")

from funcao import raio


class MockLer:
    def __init__(self, data):
        self.data = data

    def ler(self, _, __):
        return self.data


class MockIds:
    def __init__(self, mapping):
        self.mapping = mapping

    def get(self, key, default=""):
        return self.mapping.get(key, default)


# Caso comum: proj > 1, dados válidos, tipo 0 (string vazia)
dados_validos_tipo0 = bytearray(0x300)
dados_validos_tipo0[8:10] = (3).to_bytes(2, "little")
dados_validos_tipo0[0x200:0x204] = (0).to_bytes(4, "little")
dados_validos_tipo0[0x206:0x208] = (15).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_validos_tipo0)), MockIds({0: "proj1"}), 2) == (15, "")

# Caso comum: tipo 1 (só inimigos)
dados_validos_tipo1 = bytearray(0x300)
dados_validos_tipo1[8:10] = (3).to_bytes(2, "little")
dados_validos_tipo1[0x200:0x204] = (1 << 6).to_bytes(4, "little")
dados_validos_tipo1[0x206:0x208] = (20).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_validos_tipo1)), MockIds({0: "proj1"}), 2) == (20, "só inimigos")

# Caso comum: tipo 2 (string vazia)
dados_validos_tipo2 = bytearray(0x300)
dados_validos_tipo2[8:10] = (3).to_bytes(2, "little")
dados_validos_tipo2[0x200:0x204] = (2 << 6).to_bytes(4, "little")
dados_validos_tipo2[0x206:0x208] = (25).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_validos_tipo2)), MockIds({0: "proj1"}), 2) == (25, "")

# Caso comum: tipo 3 (só aliados)
dados_validos_tipo3 = bytearray(0x300)
dados_validos_tipo3[8:10] = (3).to_bytes(2, "little")
dados_validos_tipo3[0x200:0x204] = (3 << 6).to_bytes(4, "little")
dados_validos_tipo3[0x206:0x208] = (30).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_validos_tipo3)), MockIds({0: "proj1"}), 2) == (30, "só aliados")

# proj == 1: retorna (0, "") sem ler
assert raio(MockLer(b"x" * 1000), MockIds({}), 1) == (0, "")

# proj == 0: retorna (0, "") sem ler
assert raio(MockLer(b"x" * 1000), MockIds({}), 0) == (0, "")

# ids.get retorna vazio (proj > 1 mas id não existe): d = b"", len < 0x300
assert raio(MockLer(b"x" * 1000), MockIds({}), 2) == (0, "")

# Limite: len(d) == 0x2FF (um a menos que 0x300) -> retorna (0, "")
dados_curto = bytearray(0x2FF)
dados_curto[8:10] = (3).to_bytes(2, "little")
dados_curto[0x200:0x204] = (0).to_bytes(4, "little")
dados_curto[0x206:0x208] = (10).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_curto)), MockIds({0: "proj1"}), 2) == (0, "")

# Limite: len(d) == 0x300 (exato) e tipo 3 -> passa
dados_exato = bytearray(0x300)
dados_exato[8:10] = (3).to_bytes(2, "little")
dados_exato[0x200:0x204] = (3 << 6).to_bytes(4, "little")
dados_exato[0x206:0x208] = (10).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_exato)), MockIds({0: "proj1"}), 2) == (10, "só aliados")

# Limite: len(d) == 0x301 (um a mais) -> passa
dados_longo = bytearray(0x301)
dados_longo[8:10] = (3).to_bytes(2, "little")
dados_longo[0x200:0x204] = (0).to_bytes(4, "little")
dados_longo[0x206:0x208] = (10).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_longo)), MockIds({0: "proj1"}), 2) == (10, "")

# Limite: valor no offset 8 == 2 (um a menos que 3) -> retorna (0, "")
dados_tipo2 = bytearray(0x300)
dados_tipo2[8:10] = (2).to_bytes(2, "little")
dados_tipo2[0x200:0x204] = (0).to_bytes(4, "little")
dados_tipo2[0x206:0x208] = (10).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_tipo2)), MockIds({0: "proj1"}), 2) == (0, "")

# Limite: valor no offset 8 == 3 (exato) -> passa
dados_tipo3_exato = bytearray(0x300)
dados_tipo3_exato[8:10] = (3).to_bytes(2, "little")
dados_tipo3_exato[0x200:0x204] = (0).to_bytes(4, "little")
dados_tipo3_exato[0x206:0x208] = (10).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_tipo3_exato)), MockIds({0: "proj1"}), 2) == (10, "")

# Limite: valor no offset 8 == 4 (um a mais que 3) -> retorna (0, "")
dados_tipo4 = bytearray(0x300)
dados_tipo4[8:10] = (4).to_bytes(2, "little")
dados_tipo4[0x200:0x204] = (0).to_bytes(4, "little")
dados_tipo4[0x206:0x208] = (10).to_bytes(2, "little")
assert raio(MockLer(bytes(dados_tipo4)), MockIds({0: "proj1"}), 2) == (0, "")

print("CERTO")

from funcao import chamada

class MockLer:
    def __init__(self, eff_data=b""):
        self.eff_data = eff_data
    def ler(self, r, tipo):
        return self.eff_data

# Caso comum: op == 67
x67 = (67).to_bytes(2, "little") + b"\0" * 18 + b"CREATURE\0" + b"\0" * 8
assert chamada(MockLer(), x67) == "creature"

# op == 67 com r vazio
x67_empty = (67).to_bytes(2, "little") + b"\0" * 26 + b"\0" * 8
assert chamada(MockLer(), x67_empty) == ""

# op == 177 com eff válido (len > 0x38, opcode 67)
eff_valido = b"\0" * 0x10 + (67).to_bytes(4, "little") + b"\0" * 0x1c + b"SUMMON\0" + b"\0" * 8
x177_ok = (177).to_bytes(2, "little") + b"\0" * 18 + b"EFFFILE\0" + b"\0" * 8
assert chamada(MockLer(eff_valido), x177_ok) == "summon"

# op == 177: eff muito curto (len == 0x38, limite exato -> falha no >)
eff_curto = b"\0" * 0x38
x177_curto = (177).to_bytes(2, "little") + b"\0" * 18 + b"EFFFILE\0" + b"\0" * 8
assert chamada(MockLer(eff_curto), x177_curto) is None

# op == 177: eff um a mais no tamanho (len == 0x39, passa no >), mas opcode errado
eff_tam_ok_opcode_errado = b"\0" * 0x10 + (66).to_bytes(4, "little") + b"\0" * 0x24
x177_opcode66 = (177).to_bytes(2, "little") + b"\0" * 18 + b"EFFFILE\0" + b"\0" * 8
assert chamada(MockLer(eff_tam_ok_opcode_errado), x177_opcode66) is None

# op == 177: eff tamanho ok, opcode 68 (um a mais que 67)
eff_opcode68 = b"\0" * 0x10 + (68).to_bytes(4, "little") + b"\0" * 0x24
x177_opcode68 = (177).to_bytes(2, "little") + b"\0" * 18 + b"EFFFILE\0" + b"\0" * 8
assert chamada(MockLer(eff_opcode68), x177_opcode68) is None

# op == 177: eff tamanho ok, opcode 67, mas r vazio
eff_ok_r_vazio = b"\0" * 0x10 + (67).to_bytes(4, "little") + b"\0" * 0x1c + b"SUMMON\0" + b"\0" * 8
x177_r_vazio = (177).to_bytes(2, "little") + b"\0" * 18 + b"\0" * 8
assert chamada(MockLer(eff_ok_r_vazio), x177_r_vazio) == "summon"

# op diferente de 67 e 177
x99 = (99).to_bytes(2, "little") + b"\0" * 18 + b"CREATURE\0" + b"\0" * 8
assert chamada(MockLer(), x99) is None

# op == 177 mas ler devolve vazio
x177_ler_vazio = (177).to_bytes(2, "little") + b"\0" * 18 + b"EFFFILE\0" + b"\0" * 8
assert chamada(MockLer(b""), x177_ler_vazio) is None

print("CERTO")

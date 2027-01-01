from funcao import falta

# Teste 1: lista vazia (n=0) -> out vazio
f = bytearray(0x2C4 + 8)
f[0x2C4:0x2CC] = (100).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert falta(f, 10) == {}

# Teste 2: uma entrada, modo=1 (bit 0xFF=1) -> None
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (42).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (1).to_bytes(4, "little") + (0).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 10) == {42: None}

# Teste 3: uma entrada, modo=9 (bit 0xFF=9) -> None
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (43).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (9).to_bytes(4, "little") + (0).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 10) == {43: None}

# Teste 4: uma entrada, modo=0 -> round(fim/15 - agora)
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (44).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (300).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 10) == {44: round(300 / 15 - 10)}

# Teste 5: limite modo & 0xFF = 0 (nao 1 nem 9) -> calcula
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (45).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (150).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 5) == {45: round(150 / 15 - 5)}

# Teste 6: limite modo & 0xFF = 8 (nao 1 nem 9) -> calcula
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (46).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (8).to_bytes(4, "little") + (150).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 5) == {46: round(150 / 15 - 5)}

# Teste 7: limite modo & 0xFF = 10 (nao 1 nem 9) -> calcula
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (47).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (10).to_bytes(4, "little") + (150).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 5) == {47: round(150 / 15 - 5)}

# Teste 8: limite modo & 0xFF = 255 (nao 1 nem 9) -> calcula
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (48).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (255).to_bytes(4, "little") + (150).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 5) == {48: round(150 / 15 - 5)}

# Teste 9: filtro ops - op nao esta em ops -> nao entra
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (99).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (300).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 10, ops={42}) == {}

# Teste 10: filtro ops - op esta em ops -> entra
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (42).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (300).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 10, ops={42}) == {42: round(300 / 15 - 10)}

# Teste 11: filtro origem - origem nao confere -> nao entra
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (42).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (300).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"outro\0\0\0"
assert falta(f, 10, origem="teste") == {}

# Teste 12: filtro origem - origem confere (case-insensitive) -> entra
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (42).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (300).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"TESTE\0\0\0"
assert falta(f, 10, origem="teste") == {42: round(300 / 15 - 10)}

# Teste 13: duas entradas, so uma passa nos filtros
f = bytearray(0x2C4 + 8 + 264 * 2)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (2).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (10).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (300).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
f[0x2CC + 264 + 8:0x2CC + 264 + 12] = (20).to_bytes(4, "little")
f[0x2CC + 264 + 0x1C:0x2CC + 264 + 0x24] = (1).to_bytes(4, "little") + (0).to_bytes(4, "little")
f[0x2CC + 264 + 0x8C:0x2CC + 264 + 0x94] = b"teste\0\0\0"
assert falta(f, 10, ops={10}) == {10: round(300 / 15 - 10)}

# Teste 14: fim negativo apos divisao -> round negativo
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (42).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"teste\0\0\0"
assert falta(f, 10) == {42: round(0 / 15 - 10)}

# Teste 15: origem None ignora filtro de origem
f = bytearray(0x2C4 + 8 + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2CC + 8:0x2CC + 12] = (42).to_bytes(4, "little")
f[0x2CC + 0x1C:0x2CC + 0x24] = (0).to_bytes(4, "little") + (300).to_bytes(4, "little")
f[0x2CC + 0x8C:0x2CC + 0x94] = b"qualquer\0\0\0"
assert falta(f, 10, origem=None) == {42: round(300 / 15 - 10)}

print("CERTO")

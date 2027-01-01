from funcao import resumo

# 1. Caso comum
b = bytearray(2048)
res = resumo(b)
assert res["raca"] == 0
assert res["classe"] == 0

# 2. Caso b[0x33] = 1
b = bytearray(2048)
b[0x33] = 1
res = resumo(b)
assert res["efeitos"] == []

# 3. Caso inatas
b = bytearray(2048)
b[0x2A0:0x2A4] = (0x400).to_bytes(4, 'little')
b[0x2A4:0x2A8] = (1).to_bytes(4, 'little')
b[0x400:0x408] = b"TESTE\0\0\0"
res = resumo(b)
assert res["inatas"] == ["TESTE"]

# 4. Caso itens
b = bytearray(2048)
b[0x2BC:0x2C0] = (0x500).to_bytes(4, 'little')
b[0x2C0:0x2C4] = (1).to_bytes(4, 'little')
b[0x500:0x508] = b"ITEM\0\0\0\0"
res = resumo(b)
assert res["itens"] == ["ITEM"]

# 5. Caso prontas (f=0)
b = bytearray(2048)
b[0x2B0:0x2B4] = (0x600).to_bytes(4, 'little')
b[0x2B4:0x2B8] = (1).to_bytes(4, 'little')
b[0x600:0x608] = b"UVTESTE\0"
b[0x608] = 0
res = resumo(b)
assert res["prontas"] == []

# 6. Caso prontas (f=1)
b = bytearray(2048)
b[0x2B0:0x2B4] = (0x600).to_bytes(4, 'little')
b[0x2B4:0x2B8] = (1).to_bytes(4, 'little')
b[0x600:0x608] = b"UVTESTE\0"
b[0x608] = 1
res = resumo(b)
assert res["prontas"] == ["UVTESTE"]

# 7. Caso efeitos (d[0] == 7)
b = bytearray(2048)
b[0x33] = 1
b[0x2C4:0x2C8] = (0x300).to_bytes(4, 'little')
b[0x2C8:0x2CC] = (1).to_bytes(4, 'little')
b[0x300 + 8:0x300 + 12] = (7).to_bytes(4, 'little')
res = resumo(b)
assert res["efeitos"] == []

# 8. Caso efeitos (d[0] == 337)
b = bytearray(2048)
b[0x33] = 1
b[0x2C4:0x2C8] = (0x300).to_bytes(4, 'little')
b[0x2C8:0x2CC] = (1).to_bytes(4, 'little')
b[0x300 + 8:0x300 + 12] = (337).to_bytes(4, 'little')
res = resumo(b)
assert res["efeitos"] == []

# 9. Caso efeitos (d[0] == 8)
b = bytearray(2048)
b[0x33] = 1
b[0x2C4:0x2C8] = (0x300).to_bytes(4, 'little')
b[0x2C8:0x2CC] = (1).to_bytes(4, 'little')
b[0x300 + 8:0x300 + 12] = (8).to_bytes(4, 'little')
b[0x300 + 0x28:0x300 + 0x30] = b"EF\0\0\0\0\0\0"
res = resumo(b)
assert res["efeitos"][0][0] == 8
assert res["efeitos"][0][3] == "EF"

# 10. Caso inatas (m=2)
b = bytearray(2048)
b[0x2A0:0x2A4] = (0x400).to_bytes(4, 'little')
b[0x2A4:0x2A8] = (2).to_bytes(4, 'little')
b[0x400:0x408] = b"TESTE1\0\0"
b[0x40C:0x414] = b"TESTE2\0\0"
res = resumo(b)
assert len(res["inatas"]) == 2
assert res["inatas"] == ["TESTE1", "TESTE2"]

# 11. Caso itens (im=2)
b = bytearray(2048)
b[0x2BC:0x2C0] = (0x500).to_bytes(4, 'little')
b[0x2C0:0x2C4] = (2).to_bytes(4, 'little')
b[0x500:0x508] = b"ITEM1\0\0\0"
b[0x514:0x51C] = b"ITEM2\0\0\0"
res = resumo(b)
assert res["itens"] == ["ITEM1", "ITEM2"]

# 12. Caso prontas (mn=2)
b = bytearray(2048)
b[0x2B0:0x2B4] = (0x600).to_bytes(4, 'little')
b[0x2B4:0x2B8] = (2).to_bytes(4, 'little')
b[0x600:0x608] = b"UVT1\0\0\0\0"
b[0x608] = 1
b[0x60C:0x614] = b"UVT2\0\0\0\0"
b[0x614] = 1
res = resumo(b)
assert res["prontas"] == ["UVT1", "UVT2"]

print("CERTO")

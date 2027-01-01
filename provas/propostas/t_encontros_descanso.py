from funcao import descanso

# Caso comum: dados válidos com criaturas
o = 0x100
d = bytearray(500)
d[0xC0:0xC4] = (o).to_bytes(4, "little")
d[o+0x98:o+0x9C] = (3).to_bytes(2, "little") + (5).to_bytes(2, "little")  # k=3, dif=5
d[o+0xA4:o+0xAC] = (10).to_bytes(2, "little") + (1).to_bytes(2, "little") + (50).to_bytes(2, "little") + (30).to_bytes(2, "little")
d[o+0x48:o+0x50] = b"goblin\0\0"
d[o+0x50:o+0x58] = b"orc\0\0\0\0\0"
d[o+0x58:o+0x60] = b"troll\0\0\0"
r = descanso(bytes(d))
assert r == (["goblin", "orc", "troll"], 5, 10, 1, 50, 30)

# o == 0 -> None
d2 = bytearray(500)
d2[0xC0:0xC4] = (0).to_bytes(4, "little")
assert descanso(bytes(d2)) is None

# o + 0xAC > len(d) -> None
d3 = bytearray(400)
d3[0xC0:0xC4] = (0x100).to_bytes(4, "little")
assert descanso(bytes(d3)) is None

# Limite: o + 0xAC == len(d) (exato) -> funciona
d4 = bytearray(0x1AC)
d4[0xC0:0xC4] = (0x100).to_bytes(4, "little")
d4[0x198:0x19C] = (1).to_bytes(2, "little") + (2).to_bytes(2, "little")
d4[0x1A4:0x1AC] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little") + (6).to_bytes(2, "little")
d4[0x148:0x150] = b"bat\0\0\0\0\0"
assert descanso(bytes(d4)) == (["bat"], 2, 3, 4, 5, 6)

# Limite: o + 0xAC == len(d) - 1 (um a menos) -> None
d5 = bytearray(0x1AB)
d5[0xC0:0xC4] = (0x100).to_bytes(4, "little")
assert descanso(bytes(d5)) is None

# k == 0 -> None (lista vazia)
d6 = bytearray(500)
d6[0xC0:0xC4] = (0x100).to_bytes(4, "little")
d6[0x198:0x19C] = (0).to_bytes(2, "little") + (7).to_bytes(2, "little")
d6[0x1A4:0x1AC] = (8).to_bytes(2, "little") + (9).to_bytes(2, "little") + (10).to_bytes(2, "little") + (11).to_bytes(2, "little")
assert descanso(bytes(d6)) is None

# k > 10 -> lê só 10
d7 = bytearray(500)
d7[0xC0:0xC4] = (0x100).to_bytes(4, "little")
d7[0x198:0x19C] = (15).to_bytes(2, "little") + (12).to_bytes(2, "little")
d7[0x1A4:0x1AC] = (13).to_bytes(2, "little") + (14).to_bytes(2, "little") + (15).to_bytes(2, "little") + (16).to_bytes(2, "little")
for i in range(10):
    d7[0x148+8*i:0x150+8*i] = f"c{i}\0\0\0\0\0\0".encode()
r7 = descanso(bytes(d7))
assert r7 is not None and r7[0] == [f"c{i}" for i in range(10)]

# Nomes vazios -> filtrados
d8 = bytearray(500)
d8[0xC0:0xC4] = (0x100).to_bytes(4, "little")
d8[0x198:0x19C] = (3).to_bytes(2, "little") + (17).to_bytes(2, "little")
d8[0x1A4:0x1AC] = (18).to_bytes(2, "little") + (19).to_bytes(2, "little") + (20).to_bytes(2, "little") + (21).to_bytes(2, "little")
d8[0x148:0x150] = b"\0\0\0\0\0\0\0\0"
d8[0x150:0x158] = b"wolf\0\0\0\0"
d8[0x158:0x160] = b"\0\0\0\0\0\0\0\0"
assert descanso(bytes(d8)) == (["wolf"], 17, 18, 19, 20, 21)

# Todos filtrados -> None
d9 = bytearray(500)
d9[0xC0:0xC4] = (0x100).to_bytes(4, "little")
d9[0x198:0x19C] = (2).to_bytes(2, "little") + (22).to_bytes(2, "little")
d9[0x1A4:0x1AC] = (23).to_bytes(2, "little") + (24).to_bytes(2, "little") + (25).to_bytes(2, "little") + (26).to_bytes(2, "little")
d9[0x148:0x150] = b"\0\0\0\0\0\0\0\0"
d9[0x150:0x158] = b"\0\0\0\0\0\0\0\0"
assert descanso(bytes(d9)) is None

# Valores nos limites de 16 bits (65535)
d10 = bytearray(500)
d10[0xC0:0xC4] = (0x100).to_bytes(4, "little")
d10[0x198:0x19C] = (1).to_bytes(2, "little") + (65535).to_bytes(2, "little")
d10[0x1A4:0x1AC] = (65535).to_bytes(2, "little") + (65535).to_bytes(2, "little") + (65535).to_bytes(2, "little") + (65535).to_bytes(2, "little")
d10[0x148:0x150] = b"max\0\0\0\0\0"
assert descanso(bytes(d10)) == (["max"], 65535, 65535, 65535, 65535, 65535)

print("CERTO")

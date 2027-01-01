from funcao import viagens

# Caso comum: 1 mapa, 1 zona, chance > 0, 1 área
d = bytearray(600)
d[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")  # n=1, om=0x100
d[0x128:0x130] = (0x200).to_bytes(4, "little") + (1).to_bytes(4, "little")  # ol=0x200, nl=1
d[0x254:0x258] = (50).to_bytes(4, "little")  # chance=50
d[0x22C:0x234] = b"AR0100\0\0"  # área 1
r = viagens(d)
assert r["ar0100"][50] == 1

# Chance zero: não entra no if chance
d2 = bytearray(600)
d2[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
d2[0x128:0x130] = (0x200).to_bytes(4, "little") + (1).to_bytes(4, "little")
d2[0x254:0x258] = (0).to_bytes(4, "little")  # chance=0
d2[0x22C:0x234] = b"AR0200\0\0"
r2 = viagens(d2)
assert "ar0200" not in r2

# Área vazia: filtrada pelo set - {""}
d3 = bytearray(600)
d3[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
d3[0x128:0x130] = (0x200).to_bytes(4, "little") + (1).to_bytes(4, "little")
d3[0x254:0x258] = (25).to_bytes(4, "little")
d3[0x22C:0x234] = b"\0\0\0\0\0\0\0\0"  # área vazia
r3 = viagens(d3)
assert r3 == {}

# Duas áreas na mesma zona
d4 = bytearray(600)
d4[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
d4[0x128:0x130] = (0x200).to_bytes(4, "little") + (1).to_bytes(4, "little")
d4[0x254:0x258] = (10).to_bytes(4, "little")
d4[0x22C:0x234] = b"AR0300\0\0"
d4[0x234:0x23C] = b"AR0400\0\0"
r4 = viagens(d4)
assert r4["ar0300"][10] == 1
assert r4["ar0400"][10] == 1

# Duas zonas no mesmo mapa
d5 = bytearray(900)
d5[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
d5[0x128:0x130] = (0x200).to_bytes(4, "little") + (2).to_bytes(4, "little")  # nl=2
# Zona 0 em 0x200
d5[0x254:0x258] = (5).to_bytes(4, "little")
d5[0x22C:0x234] = b"AR0500\0\0"
# Zona 1 em 0x200 + 0xD8 = 0x2D8
d5[0x32C:0x330] = (15).to_bytes(4, "little")  # 0x2D8 + 0x54 = 0x32C
d5[0x304:0x30C] = b"AR0600\0\0"  # 0x2D8 + 0x2C = 0x304
r5 = viagens(d5)
assert r5["ar0500"][5] == 1
assert r5["ar0600"][15] == 1

# Dois mapas (n=2)
d6 = bytearray(1200)
d6[8:16] = (2).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
# Mapa 0
d6[0x128:0x130] = (0x200).to_bytes(4, "little") + (1).to_bytes(4, "little")
d6[0x254:0x258] = (20).to_bytes(4, "little")
d6[0x22C:0x234] = b"AR0700\0\0"
# Mapa 1 em om + 0xB8 = 0x1B8
d6[0x1E0:0x1E8] = (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little")  # 0x1B8 + 0x28 = 0x1E0
d6[0x454:0x458] = (30).to_bytes(4, "little")
d6[0x42C:0x434] = b"AR0800\0\0"
r6 = viagens(d6)
assert r6["ar0700"][20] == 1
assert r6["ar0800"][30] == 1

# Limite: chance = 1 (mínimo não-zero)
d7 = bytearray(600)
d7[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
d7[0x128:0x130] = (0x200).to_bytes(4, "little") + (1).to_bytes(4, "little")
d7[0x254:0x258] = (1).to_bytes(4, "little")
d7[0x22C:0x234] = b"AR0900\0\0"
r7 = viagens(d7)
assert r7["ar0900"][1] == 1

# Limite: chance = 0xFFFFFFFF (máximo uint32)
d8 = bytearray(600)
d8[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
d8[0x128:0x130] = (0x200).to_bytes(4, "little") + (1).to_bytes(4, "little")
d8[0x254:0x258] = (0xFFFFFFFF).to_bytes(4, "little")
d8[0x22C:0x234] = b"AR1000\0\0"
r8 = viagens(d8)
assert r8["ar1000"][0xFFFFFFFF] == 1

# n=0: retorna defaultdict vazio
d9 = bytearray(16)
d9[8:16] = (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
r9 = viagens(d9)
assert r9 == {}

print("CERTO")

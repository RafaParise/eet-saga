from funcao import ler_itm

# Caso comum: dados válidos com ataques 1 e 2 presentes
d = bytearray(0x70 + 0x38 * 3)
d[8:16] = (10).to_bytes(4, "little") + (20).to_bytes(4, "little")
d[0x18:0x1C] = (2).to_bytes(4, "little") + (5).to_bytes(2, "little")
d[0x64:0x68] = (0x70).to_bytes(4, "little") + (3).to_bytes(2, "little")
d[0x60:0x64] = (99).to_bytes(4, "little")
d[0x70] = 1
d[0x70 + 0x38] = 2
d[0x70 + 0x38 * 2] = 3
r = ler_itm(d)
assert r["geral"] == 10
assert r["ident"] == 20
assert r["flags"] == 2
assert r["cat"] == 5
assert r["enc"] == 99
assert r["duas_maos"] is True
assert r["arremesso"] is True
assert r["corpo"] is True

# n = 0 (lista vazia de ataques)
d2 = bytearray(200)
d2[8:16] = (1).to_bytes(4, "little") + (2).to_bytes(4, "little")
d2[0x18:0x1C] = (0).to_bytes(4, "little") + (3).to_bytes(2, "little")
d2[0x64:0x68] = (0x70).to_bytes(4, "little") + (0).to_bytes(2, "little")
d2[0x60:0x64] = (7).to_bytes(4, "little")
r2 = ler_itm(d2)
assert r2["geral"] == 1
assert r2["ident"] == 2
assert r2["flags"] == 0
assert r2["cat"] == 3
assert r2["enc"] == 7
assert r2["duas_maos"] is False
assert r2["arremesso"] is False
assert r2["corpo"] is False

# Limite: o + 0x38 * i == len(d) - 1 (último byte válido)
d3 = bytearray(0x70 + 0x38 * 2 + 1)
d3[8:16] = (5).to_bytes(4, "little") + (6).to_bytes(4, "little")
d3[0x18:0x1C] = (4).to_bytes(4, "little") + (7).to_bytes(2, "little")
d3[0x64:0x68] = (0x70).to_bytes(4, "little") + (2).to_bytes(2, "little")
d3[0x60:0x64] = (8).to_bytes(4, "little")
d3[0x70] = 1
d3[0x70 + 0x38] = 2
r3 = ler_itm(d3)
assert r3["arremesso"] is True
assert r3["corpo"] is True

# Limite: o + 0x38 * i == len(d) (fora do limite, deve ser ignorado)
d4 = bytearray(0x70 + 0x38)
d4[8:16] = (5).to_bytes(4, "little") + (6).to_bytes(4, "little")
d4[0x18:0x1C] = (4).to_bytes(4, "little") + (7).to_bytes(2, "little")
d4[0x64:0x68] = (0x70).to_bytes(4, "little") + (2).to_bytes(2, "little")
d4[0x60:0x64] = (8).to_bytes(4, "little")
d4[0x70] = 1
r4 = ler_itm(d4)
assert r4["arremesso"] is False
assert r4["corpo"] is True

# duas_maos = False (flags & 2 == 0)
d5 = bytearray(200)
d5[8:16] = (11).to_bytes(4, "little") + (12).to_bytes(4, "little")
d5[0x18:0x1C] = (1).to_bytes(4, "little") + (8).to_bytes(2, "little")
d5[0x64:0x68] = (0x70).to_bytes(4, "little") + (1).to_bytes(2, "little")
d5[0x60:0x64] = (13).to_bytes(4, "little")
d5[0x70] = 1
r5 = ler_itm(d5)
assert r5["duas_maos"] is False

# arremesso = False (2 não está em ataques)
d6 = bytearray(200)
d6[8:16] = (13).to_bytes(4, "little") + (14).to_bytes(4, "little")
d6[0x18:0x1C] = (2).to_bytes(4, "little") + (9).to_bytes(2, "little")
d6[0x64:0x68] = (0x70).to_bytes(4, "little") + (2).to_bytes(2, "little")
d6[0x60:0x64] = (15).to_bytes(4, "little")
d6[0x70] = 1
d6[0x70 + 0x38] = 3
r6 = ler_itm(d6)
assert r6["arremesso"] is False
assert r6["corpo"] is True

# corpo = False (1 não está em ataques)
d7 = bytearray(200)
d7[8:16] = (15).to_bytes(4, "little") + (16).to_bytes(4, "little")
d7[0x18:0x1C] = (2).to_bytes(4, "little") + (10).to_bytes(2, "little")
d7[0x64:0x68] = (0x70).to_bytes(4, "little") + (2).to_bytes(2, "little")
d7[0x60:0x64] = (17).to_bytes(4, "little")
d7[0x70] = 2
d7[0x70 + 0x38] = 3
r7 = ler_itm(d7)
assert r7["arremesso"] is True
assert r7["corpo"] is False

print("CERTO")

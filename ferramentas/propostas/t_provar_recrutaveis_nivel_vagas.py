from funcao import vagas

# Caso comum: n=1, tipo=0, circ=0, base=100
f = bytearray(0x2B0)
f[0x2A8:0x2B0] = (0x2B0).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2B0:0x2C0] = (0).to_bytes(2, "little") + (100).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
r = vagas(f)
assert r[0][0] == 100

# tipo=1 (limite tipo < 2)
f = bytearray(0x2B0)
f[0x2A8:0x2B0] = (0x2B0).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2B0:0x2C0] = (5).to_bytes(2, "little") + (200).to_bytes(2, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
r = vagas(f)
assert r[1][5] == 200

# tipo=2 (fora do if tipo < 2) -> nao entra
f = bytearray(0x2B0)
f[0x2A8:0x2B0] = (0x2B0).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2B0:0x2C0] = (0).to_bytes(2, "little") + (300).to_bytes(2, "little") + (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
r = vagas(f)
assert r[2][0] == 0

# circ=8 (limite circ < 9)
f = bytearray(0x2B0)
f[0x2A8:0x2B0] = (0x2B0).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2B0:0x2C0] = (8).to_bytes(2, "little") + (400).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
r = vagas(f)
assert r[0][8] == 400

# circ=9 (fora do if circ < 9) -> nao entra, lista so tem 0..8
f = bytearray(0x2B0)
f[0x2A8:0x2B0] = (0x2B0).to_bytes(4, "little") + (1).to_bytes(4, "little")
f[0x2B0:0x2C0] = (9).to_bytes(2, "little") + (500).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
r = vagas(f)
assert r[0][8] == 0

# n=0 (lista vazia) -> defaultdict so com zeros
f = bytearray(0x2B0)
f[0x2A8:0x2B0] = (0x2B0).to_bytes(4, "little") + (0).to_bytes(4, "little")
r = vagas(f)
assert r[0][0] == 0 and r[1][8] == 0

# Multiplas entradas: ultima vence
f = bytearray(0x2D0)
f[0x2A8:0x2B0] = (0x2B0).to_bytes(4, "little") + (2).to_bytes(4, "little")
f[0x2B0:0x2C0] = (1).to_bytes(2, "little") + (10).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
f[0x2C0:0x2D0] = (1).to_bytes(2, "little") + (99).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
r = vagas(f)
assert r[0][1] == 99

# tipo=0 e tipo=1 no mesmo arquivo
f = bytearray(0x2D0)
f[0x2A8:0x2B0] = (0x2B0).to_bytes(4, "little") + (2).to_bytes(4, "little")
f[0x2B0:0x2C0] = (2).to_bytes(2, "little") + (111).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
f[0x2C0:0x2D0] = (3).to_bytes(2, "little") + (222).to_bytes(2, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
r = vagas(f)
assert r[0][2] == 111 and r[1][3] == 222

print("CERTO")

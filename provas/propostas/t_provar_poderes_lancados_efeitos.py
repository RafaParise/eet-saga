from funcao import efeitos

# Caso comum: n=1, valores normais
f = bytearray(0x2CC + 264)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")  # o=0x2CC, n=1
z = 0x2CC
f[z+8:z+12] = (10).to_bytes(4, "little")           # op
f[z+0x14:z+0x1C] = (100).to_bytes(4, "little", signed=True) + (-50).to_bytes(4, "little", signed=True)  # p1, p2
f[z+0x1C:z+0x20] = (2).to_bytes(4, "little")        # modo
f[z+0x20:z+0x24] = (3).to_bytes(4, "little")        # fim
f[z+0x8C:z+0x94] = b"TESTE\0\0\0"                   # fonte (8 bytes)
assert efeitos(f) == [(10, 100, -50, 2, 3, "TESTE")]

# Lista vazia: n=0
f = bytearray(0x2CC)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert efeitos(f) == []

# Dois efeitos
f = bytearray(0x2CC + 264 * 2)
f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (2).to_bytes(4, "little")
for i, (op, p1, p2, modo, fim, fonte) in enumerate([
    (1, 0, 0, 0, 0, "A"),
    (4294967295, -2147483648, 2147483647, 4294967295, 4294967295, "MAX"),
]):
    z = 0x2CC + i * 264
    f[z+8:z+12] = op.to_bytes(4, "little")
    f[z+0x14:z+0x1C] = p1.to_bytes(4, "little", signed=True) + p2.to_bytes(4, "little", signed=True)
    f[z+0x1C:z+0x20] = modo.to_bytes(4, "little")
    f[z+0x20:z+0x24] = fim.to_bytes(4, "little")
    f[z+0x8C:z+0x94] = (fonte + "\0" * (8 - len(fonte))).encode("latin1")
assert efeitos(f) == [
    (1, 0, 0, 0, 0, "A"),
    (4294967295, -2147483648, 2147483647, 4294967295, 4294967295, "MAX"),
]

# Limites de comparação: op=0, op=1, op=4294967295
for op in (0, 1, 4294967295):
    f = bytearray(0x2CC + 264)
    f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
    z = 0x2CC
    f[z+8:z+12] = op.to_bytes(4, "little")
    f[z+0x14:z+0x1C] = (0).to_bytes(4, "little", signed=True) * 2
    f[z+0x1C:z+0x24] = b"\0" * 8
    f[z+0x8C:z+0x94] = b"X\0\0\0\0\0\0\0"
    assert efeitos(f) == [(op, 0, 0, 0, 0, "X")]

# Limites signed: p1/p2 = -2147483648, -1, 0, 1, 2147483647
for p1 in (-2147483648, -1, 0, 1, 2147483647):
    f = bytearray(0x2CC + 264)
    f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
    z = 0x2CC
    f[z+8:z+12] = (5).to_bytes(4, "little")
    f[z+0x14:z+0x1C] = p1.to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
    f[z+0x1C:z+0x24] = b"\0" * 8
    f[z+0x8C:z+0x94] = b"P1\0\0\0\0\0\0"
    assert efeitos(f) == [(5, p1, 0, 0, 0, "P1")]

# Fonte: string vazia, com null no meio, latin1
for fonte_bytes, esperado in [
    (b"\0\0\0\0\0\0\0\0", ""),
    (b"ABC\0DEF\0", "ABC"),
    (b"OL\xc1\0\0\0\0\0", "OLÁ"),
]:
    f = bytearray(0x2CC + 264)
    f[0x2C4:0x2CC] = (0x2CC).to_bytes(4, "little") + (1).to_bytes(4, "little")
    z = 0x2CC
    f[z+8:z+0x24] = b"\0" * 28
    f[z+0x8C:z+0x94] = fonte_bytes
    assert efeitos(f) == [(0, 0, 0, 0, 0, esperado)]

print("CERTO")

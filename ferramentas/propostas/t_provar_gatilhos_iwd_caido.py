from funcao import caido

# Caso comum: inconsciente (tem efeito opcode 39)
c = bytearray(2000)
c[0x33] = 1
o = 800
n = 2
c[0x2C4:0x2CC] = o.to_bytes(4, "little") + n.to_bytes(4, "little")
# efeito 0: opcode 10 (nao 39)
c[o + 264 * 0 + 8:o + 264 * 0 + 12] = (10).to_bytes(4, "little")
# efeito 1: opcode 39 (inconsciente)
c[o + 264 * 1 + 8:o + 264 * 1 + 12] = (39).to_bytes(4, "little")
assert caido(c) is True

# Caso comum: nao inconsciente (tem efeitos mas nenhum opcode 39)
c = bytearray(2000)
c[0x33] = 1
o = 800
n = 2
c[0x2C4:0x2CC] = o.to_bytes(4, "little") + n.to_bytes(4, "little")
c[o + 264 * 0 + 8:o + 264 * 0 + 12] = (10).to_bytes(4, "little")
c[o + 264 * 1 + 8:o + 264 * 1 + 12] = (40).to_bytes(4, "little")
assert caido(c) is False

# Limite c[0x33]: 0 -> False (if c[0x33] != 1)
c = bytearray(2000)
c[0x33] = 0
assert caido(c) is False

# Limite c[0x33]: 2 -> False (if c[0x33] != 1)
c = bytearray(2000)
c[0x33] = 2
assert caido(c) is False

# Lista de efeitos vazia: n == 0
c = bytearray(2000)
c[0x33] = 1
o = 800
n = 0
c[0x2C4:0x2CC] = o.to_bytes(4, "little") + n.to_bytes(4, "little")
assert caido(c) is False

# Limite opcode: 38 -> False
c = bytearray(2000)
c[0x33] = 1
o = 800
n = 1
c[0x2C4:0x2CC] = o.to_bytes(4, "little") + n.to_bytes(4, "little")
c[o + 264 * 0 + 8:o + 264 * 0 + 12] = (38).to_bytes(4, "little")
assert caido(c) is False

# Limite opcode: 39 -> True (o valor exato que procura)
c = bytearray(2000)
c[0x33] = 1
o = 800
n = 1
c[0x2C4:0x2CC] = o.to_bytes(4, "little") + n.to_bytes(4, "little")
c[o + 264 * 0 + 8:o + 264 * 0 + 12] = (39).to_bytes(4, "little")
assert caido(c) is True

# Limite opcode: 40 -> False
c = bytearray(2000)
c[0x33] = 1
o = 800
n = 1
c[0x2C4:0x2CC] = o.to_bytes(4, "little") + n.to_bytes(4, "little")
c[o + 264 * 0 + 8:o + 264 * 0 + 12] = (40).to_bytes(4, "little")
assert caido(c) is False

# Multiplos efeitos, o 39 esta no meio
c = bytearray(2000)
c[0x33] = 1
o = 800
n = 5
c[0x2C4:0x2CC] = o.to_bytes(4, "little") + n.to_bytes(4, "little")
for i, op in enumerate([10, 20, 39, 30, 40]):
    c[o + 264 * i + 8:o + 264 * i + 12] = op.to_bytes(4, "little")
assert caido(c) is True

# Multiplos efeitos, o 39 esta no ultimo
c = bytearray(2000)
c[0x33] = 1
o = 800
n = 3
c[0x2C4:0x2CC] = o.to_bytes(4, "little") + n.to_bytes(4, "little")
c[o + 264 * 0 + 8:o + 264 * 0 + 12] = (10).to_bytes(4, "little")
c[o + 264 * 1 + 8:o + 264 * 1 + 12] = (20).to_bytes(4, "little")
c[o + 264 * 2 + 8:o + 264 * 2 + 12] = (39).to_bytes(4, "little")
assert caido(c) is True

print("CERTO")

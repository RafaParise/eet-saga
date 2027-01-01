from funcao import pericias

# Non-EE format (t=48): f[0x33] == 0
# Empty effects list
f = bytearray(0x2C8)
f[0x33] = 0
f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (0).to_bytes(4, 'little')
assert pericias(bytes(f)) == {}

# Non-EE: one effect, opcode != 233 (should be skipped)
f = bytearray(0x2C8 + 48)
f[0x33] = 0
f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (1).to_bytes(4, 'little')
# effect at 0x100: opcode at offset 0 (uint16)
f[0x100:0x102] = (123).to_bytes(2, 'little')
assert pericias(bytes(f)) == {}

# Non-EE: one effect, opcode == 233, params at offset 4
f = bytearray(0x2C8 + 48)
f[0x33] = 0
f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (1).to_bytes(4, 'little')
f[0x100:0x102] = (233).to_bytes(2, 'little')
# a (int32) at offset 4, b (uint32) at offset 8
f[0x104:0x108] = (5).to_bytes(4, 'little', signed=True)
f[0x108:0x10C] = (10).to_bytes(4, 'little')
assert pericias(bytes(f)) == {10: 5}

# Non-EE: boundary a & 7 (0..7)
for a_val, expected in [(0, 0), (1, 1), (7, 7), (8, 0), (15, 7), (-1, 7), (-8, 0)]:
    f = bytearray(0x2C8 + 48)
    f[0x33] = 0
    f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (1).to_bytes(4, 'little')
    f[0x100:0x102] = (233).to_bytes(2, 'little')
    f[0x104:0x108] = (a_val).to_bytes(4, 'little', signed=True)
    f[0x108:0x10C] = (42).to_bytes(4, 'little')
    assert pericias(bytes(f)) == {42: expected}, f"a={a_val}"

# Non-EE: multiple effects, only opcode 233 counted
f = bytearray(0x2C8 + 48 * 3)
f[0x33] = 0
f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (3).to_bytes(4, 'little')
# effect 0: opcode 233
f[0x100:0x102] = (233).to_bytes(2, 'little')
f[0x104:0x108] = (3).to_bytes(4, 'little', signed=True)
f[0x108:0x10C] = (100).to_bytes(4, 'little')
# effect 1: opcode 999 (ignored)
f[0x130:0x132] = (999).to_bytes(2, 'little')
# effect 2: opcode 233
f[0x160:0x162] = (233).to_bytes(2, 'little')
f[0x164:0x168] = (6).to_bytes(4, 'little', signed=True)
f[0x168:0x16C] = (200).to_bytes(4, 'little')
assert pericias(bytes(f)) == {100: 3, 200: 6}

# EE format (t=264): f[0x33] != 0
# Empty effects list
f = bytearray(0x2C8)
f[0x33] = 1
f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (0).to_bytes(4, 'little')
assert pericias(bytes(f)) == {}

# EE: one effect, opcode != 233
f = bytearray(0x2C8 + 264)
f[0x33] = 1
f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (1).to_bytes(4, 'little')
# effect at 0x100: opcode at offset 8 (uint32)
f[0x108:0x10C] = (456).to_bytes(4, 'little')
assert pericias(bytes(f)) == {}

# EE: one effect, opcode == 233, params at offset 0x14
f = bytearray(0x2C8 + 264)
f[0x33] = 1
f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (1).to_bytes(4, 'little')
f[0x108:0x10C] = (233).to_bytes(4, 'little')
# a (int32) at 0x14, b (uint32) at 0x18
f[0x114:0x118] = (2).to_bytes(4, 'little', signed=True)
f[0x118:0x11C] = (99).to_bytes(4, 'little')
assert pericias(bytes(f)) == {99: 2}

# EE: boundary a & 7
for a_val, expected in [(0, 0), (1, 1), (7, 7), (8, 0), (15, 7), (-1, 7), (-8, 0)]:
    f = bytearray(0x2C8 + 264)
    f[0x33] = 1
    f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (1).to_bytes(4, 'little')
    f[0x108:0x10C] = (233).to_bytes(4, 'little')
    f[0x114:0x118] = (a_val).to_bytes(4, 'little', signed=True)
    f[0x118:0x11C] = (77).to_bytes(4, 'little')
    assert pericias(bytes(f)) == {77: expected}, f"EE a={a_val}"

# EE: multiple effects
f = bytearray(0x2C8 + 264 * 2)
f[0x33] = 1
f[0x2C4:0x2CC] = (0x100).to_bytes(4, 'little') + (2).to_bytes(4, 'little')
# effect 0: opcode 233 at offset 8
f[0x108:0x10C] = (233).to_bytes(4, 'little')
# params at offset 0x14
f[0x114:0x118] = (4).to_bytes(4, 'little', signed=True)
f[0x118:0x11C] = (111).to_bytes(4, 'little')
# effect 1: at 0x100 + 264 = 0x208, opcode at +8 = 0x210
f[0x210:0x214] = (233).to_bytes(4, 'little')
# params at +0x14 = 0x21C, 0x220
f[0x21C:0x220] = (5).to_bytes(4, 'little', signed=True)
f[0x220:0x224] = (222).to_bytes(4, 'little')
assert pericias(bytes(f)) == {111: 4, 222: 5}

print("CERTO")

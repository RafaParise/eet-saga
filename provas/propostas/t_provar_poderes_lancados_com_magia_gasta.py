from funcao import com_magia_gasta

def p32(v):
    return v.to_bytes(4, "little")

def p16(v):
    return v.to_bytes(2, "little")

# Caso comum: sacerdote (tipo=0), uma magia nivel 0 do tipo certo
f = bytearray(0x300)
f[0x2A8:0x2B0] = p32(0x2C0) + p32(1)
f[0x2C0:0x2C8] = p16(0) + p16(0) + p16(0) + p16(0)
r = com_magia_gasta(f, 0)
assert r[0x2B0:0x2B8] == p32(0x300) + b"\x01\x00\x00\x00"
# struct.pack_into("<HHHHII", nivel, meu, meu, t, 0, meu)
# nivel=0, meu=1, t=0 -> 00 00 01 00 01 00 00 00 00 00 00 00 01 00 00 00
assert r[0x2C0:0x2D0] == b"\x00\x00\x01\x00\x01\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00"
# retorno: f (768) + spell.ljust(8) (8) + bytes(4) (4) = 780 bytes
# ultimos 12: spell.ljust(8) + bytes(4) = SPPR101\0 + \0\0\0\0 = SPPR101\0\0\0\0\0 (12 bytes)
assert r[-12:] == b"SPPR101\x00\x00\x00\x00\x00"

# Caso comum: mago (tipo=1), uma magia nivel 0 do tipo certo
f = bytearray(0x300)
f[0x2A8:0x2B0] = p32(0x2C0) + p32(1)
f[0x2C0:0x2C8] = p16(0) + p16(0) + p16(0) + p16(1)
r = com_magia_gasta(f, 1)
assert r[0x2B0:0x2B8] == p32(0x300) + b"\x01\x00\x00\x00"
# nivel=0, meu=1, t=1 -> 00 00 01 00 01 00 01 00 00 00 00 00 01 00 00 00
assert r[0x2C0:0x2D0] == b"\x00\x00\x01\x00\x01\x00\x01\x00\x00\x00\x00\x00\x01\x00\x00\x00"
assert r[-12:] == b"SPWI112\x00\x00\x00\x00\x00"

# Limite: nivel 1 (nao casa com nivel 0)
f = bytearray(0x300)
f[0x2A8:0x2B0] = p32(0x2C0) + p32(1)
f[0x2C0:0x2C8] = p16(1) + p16(0) + p16(0) + p16(0)
r = com_magia_gasta(f, 0)
# meu=False -> 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
assert r[0x2C0:0x2D0] == b"\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"

# Limite: tipo 1 com tipo=0 (nao casa)
f = bytearray(0x300)
f[0x2A8:0x2B0] = p32(0x2C0) + p32(1)
f[0x2C0:0x2C8] = p16(0) + p16(0) + p16(0) + p16(1)
r = com_magia_gasta(f, 0)
# meu=False -> nivel=0, meu=0, meu=0, t=1, 0=0, meu=0
# 00 00 | 00 00 | 00 00 | 01 00 | 00 00 00 00 | 00 00 00 00
assert r[0x2C0:0x2D0] == b"\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00"

# Lista vazia: n = 0
f = bytearray(0x300)
f[0x2A8:0x2B0] = p32(0x2C0) + p32(0)
r = com_magia_gasta(f, 0)
assert r[0x2B0:0x2B8] == p32(0x300) + b"\x01\x00\x00\x00"
assert r[-12:] == b"SPPR101\x00\x00\x00\x00\x00"

# Multiplas magias: so a que casa (nivel=0, tipo=tipo) e marcada
f = bytearray(0x300)
f[0x2A8:0x2B0] = p32(0x2C0) + p32(3)
f[0x2C0:0x2C8] = p16(0) + p16(0) + p16(0) + p16(0)  # casa
f[0x2D0:0x2D8] = p16(0) + p16(0) + p16(0) + p16(1)  # tipo errado
f[0x2E0:0x2E8] = p16(1) + p16(0) + p16(0) + p16(0)  # nivel errado
r = com_magia_gasta(f, 0)
assert r[0x2C0:0x2D0] == b"\x00\x00\x01\x00\x01\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00"
assert r[0x2D0:0x2E0] == b"\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00"
assert r[0x2E0:0x2F0] == b"\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"

# Entrada com nivel=0, tipo=tipo mas outros campos nao-zero (so nivel e tipo importam)
f = bytearray(0x300)
f[0x2A8:0x2B0] = p32(0x2C0) + p32(1)
f[0x2C0:0x2C8] = p16(0) + p16(99) + p16(99) + p16(0)
r = com_magia_gasta(f, 0)
assert r[0x2C0:0x2D0] == b"\x00\x00\x01\x00\x01\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00"

# Retorno e bytes (nao bytearray)
f = bytearray(0x300)
f[0x2A8:0x2B0] = p32(0x2C0) + p32(1)
f[0x2C0:0x2C8] = p16(0) + p16(0) + p16(0) + p16(0)
r = com_magia_gasta(f, 0)
assert isinstance(r, bytes)

print("CERTO")

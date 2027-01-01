from funcao import itens

def u32(x):
    return x.to_bytes(4, "little")

def u16(x):
    return x.to_bytes(2, "little")

def z(n):
    return bytes([0] * n)

# Caso comum: 3 itens no total, alguns vestidos, alguns na mochila
f = bytearray(0x34C)
f[0x2B8:0x2C4] = u32(0x300) + u32(0x2C4) + u32(3)  # lug=0x300, o=0x2C4, n=3
# Itens em o=0x2C4 (3 itens de 20 bytes)
f[0x2C4:0x2CC] = b"ESPADA" + z(2) + z(2) + u16(10)  # item 0, cargas=10
f[0x2D8:0x2EC] = b"ESCUDO" + z(2) + z(2) + u16(5)   # item 1, cargas=5
f[0x2EC:0x300] = b"POCAO" + z(3) + z(2) + u16(20)   # item 2, cargas=20
# v em lug=0x300 (38 uint16)
for k in range(38):
    f[0x300 + 2 * k:0x300 + 2 * k + 2] = u16(0xFFFF)
f[0x300 + 0:0x302] = u16(0)     # slot 0 -> item 0 (vestido)
f[0x300 + 10:0x30C] = u16(1)    # slot 5 -> item 1 (vestido)
f[0x300 + 36:0x326] = u16(2)    # slot 18 -> item 2 (mochila)
f[0x300 + 74:0x34C] = u16(0)    # slot 37 -> item 0 (vestido)
vestidos, mochila = itens(bytes(f))
assert vestidos == [("ESPADA", 10), ("ESCUDO", 5), ("ESPADA", 10)]
assert mochila == [("POCAO", 20)]

# Lista vazia: n=0
f = bytearray(0x34C)
f[0x2B8:0x2C4] = u32(0x300) + u32(0x2C4) + u32(0)
for k in range(38):
    f[0x300 + 2 * k:0x300 + 2 * k + 2] = u16(0)
vestidos, mochila = itens(bytes(f))
assert vestidos == []
assert mochila == []

# Texto vazio no nome do item
f = bytearray(0x34C)
f[0x2B8:0x2C4] = u32(0x300) + u32(0x2C4) + u32(1)
f[0x2C4:0x2D8] = z(8) + z(2) + u16(1)
for k in range(38):
    f[0x300 + 2 * k:0x300 + 2 * k + 2] = u16(0xFFFF)
f[0x300 + 0:0x302] = u16(0)
vestidos, mochila = itens(bytes(f))
assert vestidos == [("", 1)]
assert mochila == []

# Limite v[k] == n (excluido), v[k] == n-1 (incluido), v[k] == n+1 (excluido)
f = bytearray(0x34C)
f[0x2B8:0x2C4] = u32(0x300) + u32(0x2C4) + u32(2)  # n=2
f[0x2C4:0x2D8] = b"ITEM0" + z(3) + z(2) + u16(1)
f[0x2D8:0x2EC] = b"ITEM1" + z(3) + z(2) + u16(2)
for k in range(38):
    f[0x300 + 2 * k:0x300 + 2 * k + 2] = u16(0xFFFF)
f[0x300 + 0:0x302] = u16(1)   # v[0]=1 < 2 -> incluido (n-1)
f[0x300 + 2:0x304] = u16(2)   # v[1]=2 == n -> excluido
f[0x300 + 4:0x306] = u16(3)   # v[2]=3 > n -> excluido
vestidos, mochila = itens(bytes(f))
assert vestidos == [("ITEM1", 2)]
assert mochila == []

# Slot 37 (ultimo vestido) e slot 18 (primeiro mochila)
f = bytearray(0x34C)
f[0x2B8:0x2C4] = u32(0x300) + u32(0x2C4) + u32(1)
f[0x2C4:0x2D8] = b"ANEL" + z(4) + z(2) + u16(99)
for k in range(38):
    f[0x300 + 2 * k:0x300 + 2 * k + 2] = u16(0xFFFF)
f[0x300 + 36:0x326] = u16(0)  # slot 18 -> mochila
f[0x300 + 74:0x34C] = u16(0)  # slot 37 -> vestido
vestidos, mochila = itens(bytes(f))
assert vestidos == [("ANEL", 99)]
assert mochila == [("ANEL", 99)]

# Cargas zero e maximo uint16
f = bytearray(0x34C)
f[0x2B8:0x2C4] = u32(0x300) + u32(0x2C4) + u32(2)
f[0x2C4:0x2D8] = b"ZERO" + z(4) + z(2) + u16(0)
f[0x2D8:0x2EC] = b"MAX" + z(5) + z(2) + u16(65535)
for k in range(38):
    f[0x300 + 2 * k:0x300 + 2 * k + 2] = u16(0xFFFF)
f[0x300 + 0:0x302] = u16(0)
f[0x300 + 36:0x326] = u16(1)
vestidos, mochila = itens(bytes(f))
assert vestidos == [("ZERO", 0)]
assert mochila == [("MAX", 65535)]

print("CERTO")

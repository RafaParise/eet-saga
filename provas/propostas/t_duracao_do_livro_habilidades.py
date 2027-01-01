from funcao import habilidades, struct

# Caso comum: n=2, q>0
b = bytearray(1000)
struct.pack_into("<IHI", b, 0x64, 0x100, 2, 0x200)
struct.pack_into("<H", b, 0x110, 5)
struct.pack_into("<HH", b, 0x11E, 3, 2)
struct.pack_into("<H", b, 0x138, 10)
struct.pack_into("<HH", b, 0x146, 1, 0)
assert habilidades(bytes(b)) == [(5, [608, 656, 704]), (10, [512])]

# n=0: lista vazia
b = bytearray(1000)
struct.pack_into("<IHI", b, 0x64, 0x100, 0, 0x200)
assert habilidades(bytes(b)) == []

# q=0: posicoes vazias
b = bytearray(1000)
struct.pack_into("<IHI", b, 0x64, 0x100, 1, 0x200)
struct.pack_into("<H", b, 0x110, 7)
struct.pack_into("<HH", b, 0x11E, 0, 5)
assert habilidades(bytes(b)) == [(7, [])]

# Limites de level (uint16): 0, 1, 65535
for lvl in (0, 1, 65535):
    b = bytearray(1000)
    struct.pack_into("<IHI", b, 0x64, 0x100, 1, 0x200)
    struct.pack_into("<H", b, 0x110, lvl)
    struct.pack_into("<HH", b, 0x11E, 1, 0)
    assert habilidades(bytes(b)) == [(lvl, [512])]

# Limites de q (uint16): 0, 1, 65535 (q=65535 seria enorme, testamos 1 e 2)
for q in (1, 2):
    b = bytearray(1000)
    struct.pack_into("<IHI", b, 0x64, 0x100, 1, 0x200)
    struct.pack_into("<H", b, 0x110, 3)
    struct.pack_into("<HH", b, 0x11E, q, 0)
    expected = [(3, [512 + 48 * e for e in range(q)])]
    assert habilidades(bytes(b)) == expected

# Limites de i (uint16): 0, 1, 65535
for i in (0, 1, 65535):
    b = bytearray(1000)
    struct.pack_into("<IHI", b, 0x64, 0x100, 1, 0x200)
    struct.pack_into("<H", b, 0x110, 4)
    struct.pack_into("<HH", b, 0x11E, 1, i)
    assert habilidades(bytes(b)) == [(4, [512 + 48 * i])]

# n>1: multiplas entradas
b = bytearray(1000)
struct.pack_into("<IHI", b, 0x64, 0x100, 3, 0x200)
struct.pack_into("<H", b, 0x110, 1)
struct.pack_into("<HH", b, 0x11E, 1, 0)
struct.pack_into("<H", b, 0x138, 2)
struct.pack_into("<HH", b, 0x146, 1, 1)
struct.pack_into("<H", b, 0x160, 3)
struct.pack_into("<HH", b, 0x16E, 1, 2)
assert habilidades(bytes(b)) == [(1, [512]), (2, [560]), (3, [608])]

# f (base efeitos) variando
for f in (0, 1, 1000, 65535):
    b = bytearray(1000)
    struct.pack_into("<IHI", b, 0x64, 0x100, 1, f)
    struct.pack_into("<H", b, 0x110, 9)
    struct.pack_into("<HH", b, 0x11E, 1, 0)
    assert habilidades(bytes(b)) == [(9, [f])]

# o (offset entradas) variando
for o in (0x64, 0x100, 0x200):
    b = bytearray(2000)
    struct.pack_into("<IHI", b, 0x64, o, 1, 0x200)
    struct.pack_into("<H", b, o + 0x10, 8)
    struct.pack_into("<HH", b, o + 0x1E, 1, 0)
    assert habilidades(bytes(b)) == [(8, [512])]

print("CERTO")

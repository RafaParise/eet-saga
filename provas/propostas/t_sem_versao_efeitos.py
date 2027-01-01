from funcao import efeitos

# Caso comum: item com 1 header, 1 efeito global e 1 efeito no header
d = bytearray(0x200)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x6A:0x6E] = (0x180).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
d[0x100 + 0 * 0x38 + 0x1E:0x100 + 0 * 0x38 + 0x22] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
d[0x180 + 48 * 0:0x180 + 48 * 0 + 2] = (1).to_bytes(2, "little")
d[0x180 + 48 * 0 + 8:0x180 + 48 * 0 + 12] = (100).to_bytes(4, "little")
d[0x180 + 48 * 0 + 0x14:0x180 + 48 * 0 + 0x1C] = b"spell1\0\0"
d[0x180 + 48 * 1:0x180 + 48 * 1 + 2] = (2).to_bytes(2, "little")
d[0x180 + 48 * 1 + 8:0x180 + 48 * 1 + 12] = (200).to_bytes(4, "little")
d[0x180 + 48 * 1 + 0x14:0x180 + 48 * 1 + 0x1C] = b"spell2\0\0"
r = efeitos(bytes(d), "itm")
assert r == [(0, 1, 100, "spell1"), (1, 2, 200, "spell2")]

# Caso comum: magia (spl) com 2 headers, sem efeitos globais
d = bytearray(0x200)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (2).to_bytes(2, "little")
d[0x6A:0x6E] = (0x180).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x100 + 0 * 0x28 + 0x1E:0x100 + 0 * 0x28 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x100 + 1 * 0x28 + 0x1E:0x100 + 1 * 0x28 + 0x22] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
d[0x180 + 48 * 0:0x180 + 48 * 0 + 2] = (10).to_bytes(2, "little")
d[0x180 + 48 * 0 + 8:0x180 + 48 * 0 + 12] = (1000).to_bytes(4, "little")
d[0x180 + 48 * 0 + 0x14:0x180 + 48 * 0 + 0x1C] = b"fire\0\0\0\0"
d[0x180 + 48 * 1:0x180 + 48 * 1 + 2] = (20).to_bytes(2, "little")
d[0x180 + 48 * 1 + 8:0x180 + 48 * 1 + 12] = (2000).to_bytes(4, "little")
d[0x180 + 48 * 1 + 0x14:0x180 + 48 * 1 + 0x1C] = b"ice\0\0\0\0\0"
r = efeitos(bytes(d), "spl")
assert r == [(1, 10, 1000, "fire"), (2, 20, 2000, "ice")]

# Lista vazia: n=0, q=0
d = bytearray(0x200)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (0).to_bytes(2, "little")
d[0x6A:0x6E] = (0x180).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
r = efeitos(bytes(d), "itm")
assert r == []

# Limite: n=1 (exato), q=1 (exato) no header
d = bytearray(0x200)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x6A:0x6E] = (0x180).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x100 + 0 * 0x38 + 0x1E:0x100 + 0 * 0x38 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x180 + 48 * 0:0x180 + 48 * 0 + 2] = (5).to_bytes(2, "little")
d[0x180 + 48 * 0 + 8:0x180 + 48 * 0 + 12] = (500).to_bytes(4, "little")
d[0x180 + 48 * 0 + 0x14:0x180 + 48 * 0 + 0x1C] = b"test\0\0\0\0"
r = efeitos(bytes(d), "itm")
assert r == [(1, 5, 500, "test")]

# Limite: n=65535 (max uint16), mas so testa 1 header valido
d = bytearray(0x200)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x6A:0x6E] = (0x180).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x100 + 0 * 0x38 + 0x1E:0x100 + 0 * 0x38 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x180 + 48 * 0:0x180 + 48 * 0 + 2] = (99).to_bytes(2, "little")
d[0x180 + 48 * 0 + 8:0x180 + 48 * 0 + 12] = (999).to_bytes(4, "little")
d[0x180 + 48 * 0 + 0x14:0x180 + 48 * 0 + 0x1C] = b"max\0\0\0\0\0"
r = efeitos(bytes(d), "itm")
assert r == [(1, 99, 999, "max")]

# Limite: opcode 65535 (max uint16), param2 4294967295 (max uint32)
d = bytearray(0x200)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x6A:0x6E] = (0x180).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x100 + 0 * 0x38 + 0x1E:0x100 + 0 * 0x38 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x180 + 48 * 0:0x180 + 48 * 0 + 2] = (65535).to_bytes(2, "little")
d[0x180 + 48 * 0 + 8:0x180 + 48 * 0 + 12] = (4294967295).to_bytes(4, "little")
d[0x180 + 48 * 0 + 0x14:0x180 + 48 * 0 + 0x1C] = b"maxv\0\0\0\0"
r = efeitos(bytes(d), "itm")
assert r == [(1, 65535, 4294967295, "maxv")]

# Magia vazia (so \0) vira string vazia
d = bytearray(0x200)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x6A:0x6E] = (0x180).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x100 + 0 * 0x38 + 0x1E:0x100 + 0 * 0x38 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0x180 + 48 * 0:0x180 + 48 * 0 + 2] = (7).to_bytes(2, "little")
d[0x180 + 48 * 0 + 8:0x180 + 48 * 0 + 12] = (77).to_bytes(4, "little")
d[0x180 + 48 * 0 + 0x14:0x180 + 48 * 0 + 0x1C] = b"\0\0\0\0\0\0\0\0"
r = efeitos(bytes(d), "itm")
assert r == [(1, 7, 77, "")]

# Multiplos efeitos globais (q=2) e multiplo header
d = bytearray(0x300)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (2).to_bytes(2, "little")
d[0x6A:0x6E] = (0x180).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
d[0x100 + 0 * 0x38 + 0x1E:0x100 + 0 * 0x38 + 0x22] = (1).to_bytes(2, "little") + (2).to_bytes(2, "little")
d[0x100 + 1 * 0x38 + 0x1E:0x100 + 1 * 0x38 + 0x22] = (1).to_bytes(2, "little") + (3).to_bytes(2, "little")
d[0x180 + 48 * 0:0x180 + 48 * 0 + 2] = (11).to_bytes(2, "little")
d[0x180 + 48 * 0 + 8:0x180 + 48 * 0 + 12] = (110).to_bytes(4, "little")
d[0x180 + 48 * 0 + 0x14:0x180 + 48 * 0 + 0x1C] = b"g1\0\0\0\0\0\0"
d[0x180 + 48 * 1:0x180 + 48 * 1 + 2] = (12).to_bytes(2, "little")
d[0x180 + 48 * 1 + 8:0x180 + 48 * 1 + 12] = (120).to_bytes(4, "little")
d[0x180 + 48 * 1 + 0x14:0x180 + 48 * 1 + 0x1C] = b"g2\0\0\0\0\0\0"
d[0x180 + 48 * 2:0x180 + 48 * 2 + 2] = (13).to_bytes(2, "little")
d[0x180 + 48 * 2 + 8:0x180 + 48 * 2 + 12] = (130).to_bytes(4, "little")
d[0x180 + 48 * 2 + 0x14:0x180 + 48 * 2 + 0x1C] = b"h1\0\0\0\0\0\0"
d[0x180 + 48 * 3:0x180 + 48 * 3 + 2] = (14).to_bytes(2, "little")
d[0x180 + 48 * 3 + 8:0x180 + 48 * 3 + 12] = (140).to_bytes(4, "little")
d[0x180 + 48 * 3 + 0x14:0x180 + 48 * 3 + 0x1C] = b"h2\0\0\0\0\0\0"
r = efeitos(bytes(d), "itm")
assert r == [(0, 11, 110, "g1"), (0, 12, 120, "g2"), (1, 13, 130, "h1"), (2, 14, 140, "h2")]

print("CERTO")

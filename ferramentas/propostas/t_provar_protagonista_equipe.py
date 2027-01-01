from funcao import equipe, struct

# Caso comum: duas entradas válidas
g = bytearray(500)
g[0x20:0x28] = (64).to_bytes(4, "little") + (2).to_bytes(4, "little")
g[0x42:0x4C] = (1).to_bytes(2, "little") + (256).to_bytes(4, "little") + (10).to_bytes(4, "little")
g[0x100:0x10A] = b"dados_um__"
g[0x1A2:0x1AC] = (2).to_bytes(2, "little") + (272).to_bytes(4, "little") + (5).to_bytes(4, "little")
g[0x110:0x115] = b"dois_"
assert equipe(g) == {1: bytearray(b"dados_um__"), 2: bytearray(b"dois_")}

# Lista vazia: n=0
g = bytearray(100)
g[0x20:0x28] = (64).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert equipe(g) == {}

# Uma entrada (limite inferior do loop)
g = bytearray(300)
g[0x20:0x28] = (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
g[0x32:0x3C] = (5).to_bytes(2, "little") + (128).to_bytes(4, "little") + (3).to_bytes(4, "little")
g[0x80:0x83] = b"abc"
assert equipe(g) == {5: bytearray(b"abc")}

# Lugar = 0 (valor exato do unsigned short)
g = bytearray(200)
g[0x20:0x28] = (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
g[0x32:0x3C] = (0).to_bytes(2, "little") + (80).to_bytes(4, "little") + (4).to_bytes(4, "little")
g[0x50:0x54] = b"zero"
assert equipe(g) == {0: bytearray(b"zero")}

# Lugar = 65535 (máximo do unsigned short)
g = bytearray(200)
g[0x20:0x28] = (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
g[0x32:0x3C] = (65535).to_bytes(2, "little") + (80).to_bytes(4, "little") + (4).to_bytes(4, "little")
g[0x50:0x54] = b"max_"
assert equipe(g) == {65535: bytearray(b"max_")}

# t = 0 (fatia vazia)
g = bytearray(200)
g[0x20:0x28] = (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
g[0x32:0x3C] = (10).to_bytes(2, "little") + (96).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert equipe(g) == {10: bytearray(b"")}

# c+t exatamente no fim do buffer (limite da fatia)
g = bytearray(0x100)
g[0x20:0x28] = (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
g[0x32:0x3C] = (1).to_bytes(2, "little") + (240).to_bytes(4, "little") + (16).to_bytes(4, "little")
g[0xF0:0x100] = b"x" * 16
assert equipe(g) == {1: bytearray(b"x" * 16)}

# Buffer curto para o unpack inicial (struct.error)
try:
    equipe(b"curto")
except struct.error:
    pass
else:
    assert False, "esperava struct.error"

# Buffer curto para o unpack da entrada (struct.error)
g = bytearray(70)
g[0x20:0x28] = (64).to_bytes(4, "little") + (1).to_bytes(4, "little")
try:
    equipe(g)
except struct.error:
    pass
else:
    assert False, "esperava struct.error"

# Fatia além do buffer (não levanta erro em Python, fatia trunca no fim do buffer)
g = bytearray(0x100)
g[0x20:0x28] = (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
g[0x32:0x3C] = (1).to_bytes(2, "little") + (240).to_bytes(4, "little") + (32).to_bytes(4, "little")
g[0xF0:0x100] = b"y" * 16
# g[240:272] trunca em 256 -> só 16 bytes (bytearray)
assert equipe(g) == {1: bytearray(b"y" * 16)}

print("CERTO")

from funcao import barrados

# Caso comum: arquivo válido com um efeito 324
b = bytearray(200)
b[0x6A:0x6E] = (0x72).to_bytes(4, "little")  # oe = 114
b[0x72:0x74] = b"\x44\x01"  # tipo 324
b[0x72+20:0x72+28] = b"spell1\0\0"
assert barrados(bytes(b)) == [(0x72, "spell1")]

# Dois efeitos 324 consecutivos
b2 = bytearray(300)
b2[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b2[0x72:0x74] = b"\x44\x01"
b2[0x72+20:0x72+28] = b"spell1\0\0"
b2[0xA2:0xA4] = b"\x44\x01"  # 0x72 + 48 = 0xA2
b2[0xA2+20:0xA2+28] = b"spell2\0\0"
assert barrados(bytes(b2)) == [(0x72, "spell1"), (0xA2, "spell2")]

# Limite: len(b) == 0x72 (mínimo para não retornar vazio)
b3 = bytearray(0x72)
b3[0x6A:0x6E] = (0x72).to_bytes(4, "little")  # oe = 0x72, mas len(b) - 47 = 0x72 - 47 = 0x43, range vazio
assert barrados(bytes(b3)) == []

# Limite: len(b) == 0x71 (um a menos que 0x72) -> retorna []
b4 = bytearray(0x71)
assert barrados(bytes(b4)) == []

# Limite: oe no último efeito possível (oe < len(b) - 47, ou seja, oe <= len(b) - 48)
b5 = bytearray(250)
b5[0x6A:0x6E] = (153).to_bytes(4, "little")  # oe = 153, len(b) - 47 = 203, 153 < 203
b5[153:155] = b"\x44\x01"
b5[153+20:153+28] = b"last\0\0\0"
assert barrados(bytes(b5)) == [(153, "last")]

# Limite: oe um a mais que o último possível (range vazio)
b6 = bytearray(200)
b6[0x6A:0x6E] = (200 - 46).to_bytes(4, "little")  # oe = 154 > 153
assert barrados(bytes(b6)) == []

# Efeito com tipo diferente (não 324) -> não entra na lista
b7 = bytearray(200)
b7[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b7[0x72:0x74] = b"\x45\x01"  # tipo 0x0145 != 324
assert barrados(bytes(b7)) == []

# Nome do feitiço sem terminador nulo (8 bytes completos)
b8 = bytearray(200)
b8[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b8[0x72:0x74] = b"\x44\x01"
b8[0x72+20:0x72+28] = b"spellnam"  # 8 chars, sem \0
assert barrados(bytes(b8)) == [(0x72, "spellnam")]

# Nome com terminador nulo no meio
b9 = bytearray(200)
b9[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b9[0x72:0x74] = b"\x44\x01"
b9[0x72+20:0x72+28] = b"sp\0llname"
assert barrados(bytes(b9)) == [(0x72, "sp")]

# Vários efeitos, só alguns são 324
b10 = bytearray(300)
b10[0x6A:0x6E] = (0x72).to_bytes(4, "little")
b10[0x72:0x74] = b"\x44\x01"
b10[0x72+20:0x72+28] = b"barrier\0\0"
b10[0xA2:0xA4] = b"\x00\x00"  # tipo 0
b10[0xD2:0xD4] = b"\x44\x01"  # 0x72 + 96 = 0xD2
b10[0xD2+20:0xD2+28] = b"wall\0\0\0\0"
assert barrados(bytes(b10)) == [(0x72, "barrier"), (0xD2, "wall")]

# oe aponta para fora do arquivo (mas len(b) >= 0x72)
b11 = bytearray(150)
b11[0x6A:0x6E] = (200).to_bytes(4, "little")  # oe > len(b)
assert barrados(bytes(b11)) == []

# bytes vazio
assert barrados(b"") == []

# bytes com len < 0x72 mas oe válido (não importa, retorna [] antes)
b12 = bytearray(100)
b12[0x6A:0x6E] = (50).to_bytes(4, "little")
assert barrados(bytes(b12)) == []

print("CERTO")

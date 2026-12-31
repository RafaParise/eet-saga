from funcao import dedos

d = dedos()

# Tamanho total do buffer: 0x72 + 0x28 + 0x30 = 202
assert len(d) == 202

# Assinatura "SPL V1  " no offset 0
assert d[0:8] == b"SPL V1  "

# Dois int32 -1 no offset 8 (little endian)
assert int.from_bytes(d[8:12], "little", signed=True) == -1
assert int.from_bytes(d[12:16], "little", signed=True) == -1

# Offset 0x1C: uint16=2, uint32=0
assert int.from_bytes(d[0x1C:0x1E], "little") == 2
assert int.from_bytes(d[0x1E:0x22], "little") == 0

# Offset 0x34: uint32=1
assert int.from_bytes(d[0x34:0x38], "little") == 1

# Offset 0x64: uint32=0x72, uint16=1, uint32=0x9A
assert int.from_bytes(d[0x64:0x68], "little") == 0x72
assert int.from_bytes(d[0x68:0x6A], "little") == 1
assert int.from_bytes(d[0x6A:0x6E], "little") == 0x9A

# Offset 0x72: uint8=1, uint8=0, uint16=2
assert d[0x72] == 1
assert d[0x73] == 0
assert int.from_bytes(d[0x74:0x76], "little") == 2

# Offset 0x7E (0x72+0xC): uint8=5, uint8=1, uint16=20, uint16=1, uint16=0
assert d[0x7E] == 5
assert d[0x7F] == 1
assert int.from_bytes(d[0x80:0x82], "little") == 20
assert int.from_bytes(d[0x82:0x84], "little") == 1
assert int.from_bytes(d[0x84:0x86], "little") == 0

# Offset 0x90 (0x72+0x1E): uint16=1, uint16=0
assert int.from_bytes(d[0x90:0x92], "little") == 1
assert int.from_bytes(d[0x92:0x94], "little") == 0

# Offset 0x98 (0x72+0x26): uint16=1
assert int.from_bytes(d[0x98:0x9A], "little") == 1

# Offset 0x9A: struct "<HBBiiBBiBB" = 91,1,0,200,0,0,0,600,100,0
assert int.from_bytes(d[0x9A:0x9C], "little") == 91
assert d[0x9C] == 1
assert d[0x9D] == 0
assert int.from_bytes(d[0x9E:0xA2], "little", signed=True) == 200
assert int.from_bytes(d[0xA2:0xA6], "little", signed=True) == 0
assert d[0xA6] == 0
assert d[0xA7] == 0
assert int.from_bytes(d[0xA8:0xAC], "little", signed=True) == 600
assert d[0xAC] == 100
assert d[0xAD] == 0

print("CERTO")

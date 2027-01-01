from funcao import do_mapa

# Caso comum: n=2, cada um com q=1, textos válidos
wmp = bytearray(1024)
wmp[8:16] = (2).to_bytes(4, "little") + (0x100).to_bytes(4, "little")  # n=2, o=0x100
# i=0: q=1, a=0x200
wmp[0x100 + 0x20:0x100 + 0x28] = (1).to_bytes(4, "little") + (0x200).to_bytes(4, "little")
wmp[0x200:0x208] = b"AR0100\0\0"
# i=1: q=1, a=0x300
wmp[0x100 + 184 + 0x20:0x100 + 184 + 0x28] = (1).to_bytes(4, "little") + (0x300).to_bytes(4, "little")
wmp[0x300:0x308] = b"AR0200\0\0"
assert do_mapa(wmp) == {"ar0100", "ar0200"}

# n=0 (lista vazia)
wmp = bytearray(1024)
wmp[8:16] = (0).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
assert do_mapa(wmp) == set()

# q=0 (texto vazio interno)
wmp = bytearray(1024)
wmp[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
wmp[0x100 + 0x20:0x100 + 0x28] = (0).to_bytes(4, "little") + (0x200).to_bytes(4, "little")
assert do_mapa(wmp) == set()

# Limite n: n=1 (exato)
wmp = bytearray(1024)
wmp[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
wmp[0x100 + 0x20:0x100 + 0x28] = (1).to_bytes(4, "little") + (0x200).to_bytes(4, "little")
wmp[0x200:0x208] = b"AR0100\0\0"
assert do_mapa(wmp) == {"ar0100"}

# Limite q: q=2 (um a mais que 1)
wmp = bytearray(1024)
wmp[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
wmp[0x100 + 0x20:0x100 + 0x28] = (2).to_bytes(4, "little") + (0x200).to_bytes(4, "little")
wmp[0x200:0x208] = b"AR0100\0\0"
wmp[0x2F0:0x2F8] = b"AR0101\0\0"  # a + 240*1 = 0x200 + 240 = 0x2F0
assert do_mapa(wmp) == {"ar0100", "ar0101"}

# Texto com null no meio (para na primeira ocorrência)
wmp = bytearray(1024)
wmp[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
wmp[0x100 + 0x20:0x100 + 0x28] = (1).to_bytes(4, "little") + (0x200).to_bytes(4, "little")
wmp[0x200:0x208] = b"AR\x00100\x00\x00"
assert do_mapa(wmp) == {"ar"}

# Texto com espaços e maiúsculas (strip + lower)
wmp = bytearray(1024)
wmp[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
wmp[0x100 + 0x20:0x100 + 0x28] = (1).to_bytes(4, "little") + (0x200).to_bytes(4, "little")
wmp[0x200:0x208] = b"  AR0100  \0"
assert do_mapa(wmp) == {"ar0100"}

# Múltiplas áreas no mesmo mapa (q=3)
wmp = bytearray(1024)
wmp[8:16] = (1).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
wmp[0x100 + 0x20:0x100 + 0x28] = (3).to_bytes(4, "little") + (0x200).to_bytes(4, "little")
wmp[0x200:0x208] = b"AR0100\0\0"
wmp[0x2F0:0x2F8] = b"AR0101\0\0"
wmp[0x3E0:0x3E8] = b"AR0102\0\0"
assert do_mapa(wmp) == {"ar0100", "ar0101", "ar0102"}

print("CERTO")

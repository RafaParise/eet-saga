from funcao import emboscadas

def p2(b, off, a, b2):
    b[off:off+8] = a.to_bytes(4, "little") + b2.to_bytes(4, "little")

def p8(b, off, s):
    b[off:off+8] = s[:8].ljust(8, b"\0")

# Caso comum: n=1, lq=1, 5 nomes válidos
wmp = bytearray(1024)
p2(wmp, 8, 1, 0x100)
p2(wmp, 0x100 + 0x28, 0x200, 1)
for z in range(5):
    p8(wmp, 0x200 + 0x2C + 8 * z, f"AMB{z}".encode("latin-1"))
assert emboscadas(wmp) == {"AMB0", "AMB1", "AMB2", "AMB3", "AMB4"}

# n=0 (lista vazia)
wmp = bytearray(16)
p2(wmp, 8, 0, 0)
assert emboscadas(wmp) == set()

# lq=0 (texto vazio dentro do loop)
wmp = bytearray(1024)
p2(wmp, 8, 1, 0x100)
p2(wmp, 0x100 + 0x28, 0x200, 0)
assert emboscadas(wmp) == set()

# Limite: n=1 (valor exato), n=2 (um a mais)
wmp = bytearray(1024)
p2(wmp, 8, 2, 0x100)
p2(wmp, 0x100 + 0x28, 0x200, 1)
p2(wmp, 0x100 + 0xB8 + 0x28, 0x300, 1)
for z in range(5):
    p8(wmp, 0x200 + 0x2C + 8 * z, b"AAA")
    p8(wmp, 0x300 + 0x2C + 8 * z, b"BBB")
assert emboscadas(wmp) == {"AAA", "BBB"}

# Limite: lq=1 (exato), lq=2 (um a mais)
wmp = bytearray(1024)
p2(wmp, 8, 1, 0x100)
p2(wmp, 0x100 + 0x28, 0x200, 2)
for z in range(5):
    p8(wmp, 0x200 + 0x2C + 8 * z, b"ONE")
    p8(wmp, 0x200 + 0xD8 + 0x2C + 8 * z, b"TWO")
assert emboscadas(wmp) == {"ONE", "TWO"}

# Filtro: remove "" e "NONE"
wmp = bytearray(1024)
p2(wmp, 8, 1, 0x100)
p2(wmp, 0x100 + 0x28, 0x200, 1)
p8(wmp, 0x200 + 0x2C + 0, b"")
p8(wmp, 0x200 + 0x2C + 8, b"NONE")
p8(wmp, 0x200 + 0x2C + 16, b"VALID")
p8(wmp, 0x200 + 0x2C + 24, b"")
p8(wmp, 0x200 + 0x2C + 32, b"NONE")
assert emboscadas(wmp) == {"VALID"}

# Múltiplos m com lq variados
wmp = bytearray(2048)
p2(wmp, 8, 3, 0x100)
p2(wmp, 0x100 + 0x28, 0x200, 1)
p2(wmp, 0x100 + 0xB8 + 0x28, 0x300, 0)
p2(wmp, 0x100 + 2 * 0xB8 + 0x28, 0x400, 2)
for z in range(5):
    p8(wmp, 0x200 + 0x2C + 8 * z, f"M0_{z}".encode("latin-1"))
    p8(wmp, 0x400 + 0x2C + 8 * z, f"M2a_{z}".encode("latin-1"))
    p8(wmp, 0x400 + 0xD8 + 0x2C + 8 * z, f"M2b_{z}".encode("latin-1"))
resultado = emboscadas(wmp)
assert "M0_0" in resultado and "M2A_0" in resultado and "M2B_0" in resultado
assert len(resultado) == 15

print("CERTO")

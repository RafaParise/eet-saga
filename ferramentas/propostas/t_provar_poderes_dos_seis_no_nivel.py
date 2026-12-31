from funcao import no_nivel, struct

def p32(v, buf, off):
    buf[off:off+4] = v.to_bytes(4, "little")

# Caso comum: gam válido com 2 entradas
gam = bytearray(0x1000)
p32(0x100, gam, 0x20)   # o
p32(2, gam, 0x24)       # n
p32(0x50, gam, 0x100 + 0x160 * 0 + 4)
p32(0x80, gam, 0x100 + 0x160 * 1 + 4)
resultado = no_nivel(bytes(gam), 5)
assert resultado[0x50 + 0x234] == 5
assert resultado[0x80 + 0x234] == 5

# n = 0 (lista vazia): loop não executa, retorna bytes original
gam_vazio = bytearray(0x1000)
p32(0x100, gam_vazio, 0x20)
p32(0, gam_vazio, 0x24)
resultado = no_nivel(bytes(gam_vazio), 99)
assert resultado == bytes(gam_vazio)

# Limite inferior do nivel (0)
gam = bytearray(0x1000)
p32(0x100, gam, 0x20)
p32(1, gam, 0x24)
p32(0x50, gam, 0x100 + 4)
resultado = no_nivel(bytes(gam), 0)
assert resultado[0x50 + 0x234] == 0

# Limite superior do nivel (255, cabe em 1 byte)
gam = bytearray(0x1000)
p32(0x100, gam, 0x20)
p32(1, gam, 0x24)
p32(0x50, gam, 0x100 + 4)
resultado = no_nivel(bytes(gam), 255)
assert resultado[0x50 + 0x234] == 255

# gam muito curto: struct.unpack_from levanta struct.error
try:
    no_nivel(b"curto", 1)
    assert False, "deveria ter levantado erro"
except struct.error:
    pass

# n = 1 (limite do loop: uma iteração)
gam = bytearray(0x1000)
p32(0x100, gam, 0x20)
p32(1, gam, 0x24)
p32(0x50, gam, 0x100 + 4)
resultado = no_nivel(bytes(gam), 10)
assert resultado[0x50 + 0x234] == 10

# Múltiplas entradas: n = 3
gam = bytearray(0x1000)
p32(0x100, gam, 0x20)
p32(3, gam, 0x24)
p32(0x10, gam, 0x100 + 0x160 * 0 + 4)
p32(0x20, gam, 0x100 + 0x160 * 1 + 4)
p32(0x30, gam, 0x100 + 0x160 * 2 + 4)
resultado = no_nivel(bytes(gam), 7)
assert resultado[0x10 + 0x234] == 7
assert resultado[0x20 + 0x234] == 7
assert resultado[0x30 + 0x234] == 7

# Entrada com offset 0 (válido)
gam = bytearray(0x1000)
p32(0x100, gam, 0x20)
p32(1, gam, 0x24)
p32(0, gam, 0x100 + 4)
resultado = no_nivel(bytes(gam), 42)
assert resultado[0x234] == 42

print("CERTO")

from funcao import sem_forca

# Helper para montar bytes sem struct
def u32(x): return x.to_bytes(4, "little")
def u16(x): return x.to_bytes(2, "little")

# Caso comum: dois itens tipo 2 sem flags 1 e 4, sem efeito vigia
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(2) + u32(0xC0) + u16(0) + u16(0)  # o=0x80, n=2, e=0xC0, i=0, q=0
# Item 0: tipo 2, flags=0 (sem 1 e 4)
b[0x80] = 2
b[0x80 + 0x26:0x80 + 0x26 + 4] = u32(0)
# Item 1: tipo 2, flags=0
b[0x80 + 56] = 2
b[0x80 + 56 + 0x26:0x80 + 56 + 0x26 + 4] = u32(0)
assert sem_forca(bytes(b)) == [0, 1]

# Lista vazia (n=0)
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(0) + u32(0xC0) + u16(0) + u16(0)
assert sem_forca(bytes(b)) == []

# Limite tipo: 1 (nao entra), 2 (entra), 3 (nao entra)
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(3) + u32(0xC0) + u16(0) + u16(0)
b[0x80] = 1
b[0x80 + 0x26:0x80 + 0x26 + 4] = u32(0)
b[0x80 + 56] = 2
b[0x80 + 56 + 0x26:0x80 + 56 + 0x26 + 4] = u32(0)
b[0x80 + 112] = 3
b[0x80 + 112 + 0x26:0x80 + 112 + 0x26 + 4] = u32(0)
assert sem_forca(bytes(b)) == [1]

# Limite flags: &5 == 0 entra; 1, 4, 5 nao entram
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(4) + u32(0xC0) + u16(0) + u16(0)
for idx, flags in enumerate((0, 1, 4, 5)):
    b[0x80 + 56 * idx] = 2
    b[0x80 + 56 * idx + 0x26:0x80 + 56 * idx + 0x26 + 4] = u32(flags)
assert sem_forca(bytes(b)) == [0]

# Efeito vigia presente (marca 0x10 0x01 + nome uvflvd) -> retorna []
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(1) + u32(0xC0) + u16(0) + u16(1)  # q=1
b[0x80] = 2
b[0x80 + 0x26:0x80 + 0x26 + 4] = u32(0)
# Efeito em e=0xC0, i=0, q=1 -> p=0xC0
b[0xC0:0xC0+2] = b"\x10\x01"
b[0xC0+20:0xC0+28] = b"uvflvd\0\0"
assert sem_forca(bytes(b)) == []

# Efeito vigia com uvflvq -> retorna []
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(1) + u32(0xC0) + u16(0) + u16(1)
b[0x80] = 2
b[0x80 + 0x26:0x80 + 0x26 + 4] = u32(0)
b[0xC0:0xC0+2] = b"\x10\x01"
b[0xC0+20:0xC0+28] = b"uvflvq\0\0"
assert sem_forca(bytes(b)) == []

# Efeito sem marca 0x10 0x01 -> nao dispara vigia
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(1) + u32(0xC0) + u16(0) + u16(1)
b[0x80] = 2
b[0x80 + 0x26:0x80 + 0x26 + 4] = u32(0)
b[0xC0:0xC0+2] = b"\x00\x00"
b[0xC0+20:0xC0+28] = b"uvflvd\0\0"
assert sem_forca(bytes(b)) == [0]

# Efeito com marca mas nome diferente -> nao dispara vigia
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(1) + u32(0xC0) + u16(0) + u16(1)
b[0x80] = 2
b[0x80 + 0x26:0x80 + 0x26 + 4] = u32(0)
b[0xC0:0xC0+2] = b"\x10\x01"
b[0xC0+20:0xC0+28] = b"uvflvx\0\0"
assert sem_forca(bytes(b)) == [0]

# q=0 (sem efeitos) -> nao dispara vigia
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(1) + u32(0xC0) + u16(0) + u16(0)
b[0x80] = 2
b[0x80 + 0x26:0x80 + 0x26 + 4] = u32(0)
assert sem_forca(bytes(b)) == [0]

# Multiplos efeitos: so um vigia basta para retornar []
b = bytearray(500)
b[0x64:0x64+10] = u32(0x80) + u16(1) + u32(0xC0) + u16(0) + u16(2)  # q=2
b[0x80] = 2
b[0x80 + 0x26:0x80 + 0x26 + 4] = u32(0)
# Primeiro efeito normal
b[0xC0:0xC0+2] = b"\x00\x00"
b[0xC0+20:0xC0+28] = b"normal\0\0"
# Segundo efeito vigia
b[0xC0+48:0xC0+50] = b"\x10\x01"
b[0xC0+48+20:0xC0+48+28] = b"uvflvd\0\0"
assert sem_forca(bytes(b)) == []

print("CERTO")

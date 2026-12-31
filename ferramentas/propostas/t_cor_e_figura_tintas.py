from funcao import tintas, struct

# Helper: little-endian bytes
def u16(v): return bytes([v & 0xFF, (v >> 8) & 0xFF])
def u32(v): return bytes([v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF, (v >> 24) & 0xFF])
def i32(v): return u32(v & 0xFFFFFFFF)

# Caso comum: duas entradas efeito 7 válidas
b = bytearray(200)
b[0x6A:0x72] = u32(0x10) + u16(0) + u16(2)  # of=16, ini=0, n=2
# Entrada 0: p=16, efeito=7, cor=10, lugar=1
b[16:18] = u16(7)
b[20:28] = i32(10) + u32(1)
# Entrada 1: p=64, efeito=7, cor=20, lugar=2
b[64:66] = u16(7)
b[68:76] = i32(20) + u32(2)
assert tintas(b) == {1: 10, 2: 20}

# Lista vazia (n=0)
b = bytearray(200)
b[0x6A:0x72] = u32(0x10) + u16(5) + u16(0)
assert tintas(b) == {}

# Limite p + 48 == len(b) (exato)
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(0) + u16(1)
b[0:2] = u16(7)
b[4:12] = i32(5) + u32(3)
assert tintas(b) == {3: 5}

# Limite p + 48 > len(b) (um a mais: fora do buffer)
b = bytearray(200)
b[0x6A:0x72] = u32(160) + u16(0) + u16(1)  # of=160, p=160, p+48=208 > 200
b[160:162] = u16(7)
b[164:172] = i32(5) + u32(3)
assert tintas(b) == {}

# Efeito exato 7
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(0) + u16(1)
b[0:2] = u16(7)
b[4:12] = i32(99) + u32(4)
assert tintas(b) == {4: 99}

# Efeito 6 (um a menos: não entra)
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(0) + u16(1)
b[0:2] = u16(6)
b[4:12] = i32(99) + u32(4)
assert tintas(b) == {}

# Efeito 8 (um a mais: não entra)
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(0) + u16(1)
b[0:2] = u16(8)
b[4:12] = i32(99) + u32(4)
assert tintas(b) == {}

# Máscara lugar & 0xFF (valor > 255)
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(0) + u16(1)
b[0:2] = u16(7)
b[4:12] = i32(10) + u32(300)  # lugar=300 -> 300 & 0xFF = 44
assert tintas(b) == {44: 10}

# Máscara cor & 0xFF (valor > 255)
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(0) + u16(1)
b[0:2] = u16(7)
b[4:12] = i32(300) + u32(5)  # cor=300 -> 300 & 0xFF = 44
assert tintas(b) == {5: 44}

# Cor negativa (máscara mantém byte baixo)
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(0) + u16(1)
b[0:2] = u16(7)
b[4:12] = i32(-1) + u32(6)  # -1 & 0xFF = 255
assert tintas(b) == {6: 255}

# Múltiplas entradas, só algumas com efeito 7
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(0) + u16(3)
b[0:2] = u16(7)
b[4:12] = i32(1) + u32(10)
b[48:50] = u16(5)
b[52:60] = i32(2) + u32(20)
b[96:98] = u16(7)
b[100:108] = i32(3) + u32(30)
assert tintas(b) == {10: 1, 30: 3}

# ini > 0 (não começa do zero)
b = bytearray(200)
b[0x6A:0x72] = u32(0) + u16(2) + u16(1)
b[96:98] = u16(7)
b[100:108] = i32(7) + u32(8)
assert tintas(b) == {8: 7}

# Erro de unpack (buffer curto no cabeçalho)
try:
    tintas(b"curto")
except struct.error:
    pass
else:
    assert False, "esperava struct.error"

print("CERTO")

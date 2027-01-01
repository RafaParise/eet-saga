from funcao import converter

# Helper functions using to_bytes/from_bytes instead of struct
def p32(buf, offset, val):
    buf[offset:offset+4] = val.to_bytes(4, 'little')

def u32(buf, offset):
    return int.from_bytes(buf[offset:offset+4], 'little')

def p16(buf, offset, val):
    buf[offset:offset+2] = val.to_bytes(2, 'little')

def u16(buf, offset):
    return int.from_bytes(buf[offset:offset+2], 'little')

# Caso comum: en=1, c[0x33]=1 (entry size 264), op=PERICIA, onde = p+0x14 = 0x414
c = bytearray(1400)
p32(c, 0x10, 0x1F8)  # MARCAS setadas
p32(c, 0x18, 100)    # valor para dobrar
p32(c, 0x2C4, 0x400)  # eo
p32(c, 0x2C8, 1)      # en=1
c[0x33] = 1  # entry size 264
p32(c, 0x408, 233)   # op=PERICIA em p+8
p32(c, 0x414, 0x2B)  # onde=0x414 (p+0x14), valor: bits 0-2=3, 3-5=5 -> max=5
r = converter(c)
assert u32(r, 0x10) == 0  # MARCAS limpas
assert u32(r, 0x18) == 200  # dobrado
assert u32(r, 0x414) == 5  # max(3,5)=5 nos bits 0-2, resto 0

# Limite MARCAS: valor sem MARCAS (0) -> continua 0
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 0)
c[0x33] = 1
r = converter(c)
assert u32(r, 0x10) == 0

# Limite MARCAS: valor com MARCAS (0x1F8) -> vira 0
c = bytearray(1400)
p32(c, 0x10, 0x1F8)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 0)
c[0x33] = 1
r = converter(c)
assert u32(r, 0x10) == 0

# Limite MARCAS: valor com bits fora de MARCAS (0xFFFFFFFF) -> mantém bits fora
c = bytearray(1400)
p32(c, 0x10, 0xFFFFFFFF)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 0)
c[0x33] = 1
r = converter(c)
assert u32(r, 0x10) == 0xFFFFFE07  # ~0x1F8 = 0xFFFFFE07

# Limite dobro 0x18: valor 0 -> 0
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 0)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 0)
c[0x33] = 1
r = converter(c)
assert u32(r, 0x18) == 0

# Limite dobro 0x18: valor 0x3FFFFFFF -> 0x7FFFFFFE (não estoura)
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 0x3FFFFFFF)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 0)
c[0x33] = 1
r = converter(c)
assert u32(r, 0x18) == 0x7FFFFFFE

# Limite dobro 0x18: valor 0x40000000 -> 0x7FFFFFFF (teto)
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 0x40000000)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 0)
c[0x33] = 1
r = converter(c)
assert u32(r, 0x18) == 0x7FFFFFFF

# Limite dobro 0x18: valor 0x40000001 -> 0x7FFFFFFF (teto, um a mais)
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 0x40000001)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 0)
c[0x33] = 1
r = converter(c)
assert u32(r, 0x18) == 0x7FFFFFFF

# c[0x33]=0 (falsy): entry size 48, op em p (uint16), onde em p+4 (valor direto em p+4)
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 1)
c[0x33] = 0
p16(c, 0x400, 233)   # op=PERICIA em p (uint16)
p32(c, 0x404, 0x16)  # onde=0x404 (p+4), valor: bits 0-2=6, 3-5=2 -> max=6
r = converter(c)
assert u32(r, 0x404) == 6

# op != PERICIA: não mexe no valor
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 1)
c[0x33] = 1
p32(c, 0x408, 999)   # op != PERICIA
p32(c, 0x414, 0xFF)  # onde=0x414, valor=0xFF
r = converter(c)
assert u32(r, 0x414) == 0xFF

# en=0: loop não executa
c = bytearray(1400)
p32(c, 0x10, 0x1F8)
p32(c, 0x18, 100)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 0)
c[0x33] = 1
r = converter(c)
assert u32(r, 0x10) == 0
assert u32(r, 0x18) == 200

# PERICIA com bits iguais: max(3,3)=3
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 1)
c[0x33] = 1
p32(c, 0x408, 233)
p32(c, 0x414, 0x1B)  # onde=0x414, valor: bits 0-2=3, 3-5=3
r = converter(c)
assert u32(r, 0x414) == 3

# PERICIA com bit 5 setado (valor 7 em bits 3-5, bits 0-2=0) -> max(0,7)=7
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 1)
c[0x33] = 1
p32(c, 0x408, 233)
p32(c, 0x414, 0x38)  # onde=0x414, bits 3-5=7 (0b111 << 3 = 0x38), bits 0-2=0
r = converter(c)
assert u32(r, 0x414) == 7

# PERICIA com bits 0-2=0, bits 3-5=4 (0x20) -> max(0,4)=4, mantém bits superiores
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 1)
c[0x33] = 1
p32(c, 0x408, 233)
p32(c, 0x414, 0x20)  # 0x20 = 0b00100000, v&7=0, v>>3&7=4, max=4, v&~0x3F=0, result=4
r = converter(c)
assert u32(r, 0x414) == 4

# Múltiplas entradas en=2, ambas PERICIA
c = bytearray(1400)
p32(c, 0x10, 0)
p32(c, 0x18, 10)
p32(c, 0x2C4, 0x400)
p32(c, 0x2C8, 2)
c[0x33] = 1
# entrada 0: p = 0x400
p32(c, 0x408, 233)
p32(c, 0x414, 0x05)  # onde=0x414, max(5,0)=5
# entrada 1: p = 0x400 + 264 = 0x508
p32(c, 0x508 + 8, 233)
p32(c, 0x508 + 0x14, 0x38)  # onde=0x51C, bits 0-2=0, 3-5=7 -> max=7
r = converter(c)
assert u32(r, 0x414) == 5
assert u32(r, 0x51C) == 7

print("CERTO")

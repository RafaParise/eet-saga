from funcao import ensina_ou_lanca

def u16(v):
    return v.to_bytes(2, "little")

def u32(v):
    return v.to_bytes(4, "little")

# Caso comum: tem efeito 146 (aprende magia)
d = bytearray(200)
d[0x64:0x6C] = u32(0x80) + u16(1) + u32(0xC0)  # o=128, n=1, fx=192
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)        # q=1, i=0
d[0xC0+48*0:0xC0+48*0+2] = u16(146)              # efeito 146
assert ensina_ou_lanca(bytes(d)) is True

# Caso comum: tem efeito 147 (lança magia)
d = bytearray(200)
d[0x64:0x6C] = u32(0x80) + u16(1) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)
d[0xC0+48*0:0xC0+48*0+2] = u16(147)
assert ensina_ou_lanca(bytes(d)) is True

# Caso comum: tem efeito 148 (pergaminho de missão)
d = bytearray(200)
d[0x64:0x6C] = u32(0x80) + u16(1) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)
d[0xC0+48*0:0xC0+48*0+2] = u16(148)
assert ensina_ou_lanca(bytes(d)) is True

# Limite: efeito 145 (um a menos que 146) -> False
d = bytearray(200)
d[0x64:0x6C] = u32(0x80) + u16(1) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)
d[0xC0+48*0:0xC0+48*0+2] = u16(145)
assert ensina_ou_lanca(bytes(d)) is False

# Limite: efeito 149 (um a mais que 148) -> False
d = bytearray(200)
d[0x64:0x6C] = u32(0x80) + u16(1) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)
d[0xC0+48*0:0xC0+48*0+2] = u16(149)
assert ensina_ou_lanca(bytes(d)) is False

# Lista vazia: n=0 -> False
d = bytearray(200)
d[0x64:0x6C] = u32(0x80) + u16(0) + u32(0xC0)
assert ensina_ou_lanca(bytes(d)) is False

# Múltiplos efeitos: o segundo tem 147
d = bytearray(300)
d[0x64:0x6C] = u32(0x80) + u16(2) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)        # primeiro: q=1, i=0
d[0x80+56+0x1E:0x80+56+0x22] = u16(1) + u16(1)  # segundo: q=1, i=1
d[0xC0+48*0:0xC0+48*0+2] = u16(100)              # efeito 0: 100
d[0xC0+48*1:0xC0+48*1+2] = u16(147)              # efeito 1: 147
assert ensina_ou_lanca(bytes(d)) is True

# Múltiplos efeitos por entrada: q=2, o segundo é 148
d = bytearray(300)
d[0x64:0x6C] = u32(0x80) + u16(1) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(2) + u16(0)        # q=2, i=0
d[0xC0+48*0:0xC0+48*0+2] = u16(100)              # efeito 0: 100
d[0xC0+48*1:0xC0+48*1+2] = u16(148)              # efeito 1: 148
assert ensina_ou_lanca(bytes(d)) is True

# Primeira entrada sem efeito mágico, segunda tem
d = bytearray(300)
d[0x64:0x6C] = u32(0x80) + u16(2) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)        # primeira: q=1, i=0
d[0x80+56+0x1E:0x80+56+0x22] = u16(1) + u16(1)  # segunda: q=1, i=1
d[0xC0+48*0:0xC0+48*0+2] = u16(10)               # efeito 0: 10
d[0xC0+48*1:0xC0+48*1+2] = u16(146)              # efeito 1: 146
assert ensina_ou_lanca(bytes(d)) is True

# Efeito 0 (zero) -> False
d = bytearray(200)
d[0x64:0x6C] = u32(0x80) + u16(1) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)
d[0xC0+48*0:0xC0+48*0+2] = u16(0)
assert ensina_ou_lanca(bytes(d)) is False

# Efeito 65535 (max uint16) -> False
d = bytearray(200)
d[0x64:0x6C] = u32(0x80) + u16(1) + u32(0xC0)
d[0x80+0x1E:0x80+0x22] = u16(1) + u16(0)
d[0xC0+48*0:0xC0+48*0+2] = u16(65535)
assert ensina_ou_lanca(bytes(d)) is False

print("CERTO")

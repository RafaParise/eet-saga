from funcao import efeitos

def u32(x): return x.to_bytes(4, "little")
def u16(x): return x.to_bytes(2, "little")
def i32(x): return x.to_bytes(4, "little", signed=True)

# Caso comum: formato 1 (ficha[0x33] != 0), 1 efeito
ficha1 = bytearray(1000)
ficha1[0x33] = 1
ficha1[0x2C4:0x2CC] = u32(800) + u32(1)  # o=800, n=1
ficha1[800+0x8C:800+0x8C+8] = b"FIREBALL\0"
ficha1[800+8:800+10] = u16(123)  # opcode
ficha1[800+0x14:800+0x1C] = i32(10) + i32(20)  # param1, param2
assert efeitos(ficha1) == [("FIREBALL", 123, 10, 20)]

# Caso comum: formato 2 (ficha[0x33] == 0), 1 efeito
ficha2 = bytearray(1000)
ficha2[0x33] = 0
ficha2[0x2C4:0x2CC] = u32(800) + u32(1)
ficha2[800+0x14:800+0x1C] = b"ICE\0\0\0\0\0"
ficha2[800+0:800+2] = u16(456)
ficha2[800+4:800+12] = i32(-5) + i32(999)
assert efeitos(ficha2) == [("ICE", 456, -5, 999)]

# Lista vazia: n=0 (formato 1)
ficha3 = bytearray(1000)
ficha3[0x33] = 1
ficha3[0x2C4:0x2CC] = u32(800) + u32(0)
assert efeitos(ficha3) == []

# Lista vazia: n=0 (formato 2)
ficha4 = bytearray(1000)
ficha4[0x33] = 0
ficha4[0x2C4:0x2CC] = u32(800) + u32(0)
assert efeitos(ficha4) == []

# Texto vazio: nome da magia vazio (formato 1)
ficha5 = bytearray(1000)
ficha5[0x33] = 1
ficha5[0x2C4:0x2CC] = u32(800) + u32(1)
ficha5[800+0x8C:800+0x8C+8] = b"\0\0\0\0\0\0\0\0"
ficha5[800+8:800+10] = u16(1)
ficha5[800+0x14:800+0x1C] = i32(0) + i32(0)
assert efeitos(ficha5) == [("", 1, 0, 0)]

# Texto vazio: nome da magia vazio (formato 2)
ficha6 = bytearray(1000)
ficha6[0x33] = 0
ficha6[0x2C4:0x2CC] = u32(800) + u32(1)
ficha6[800+0x14:800+0x1C] = b"\0\0\0\0\0\0\0\0"
ficha6[800+0:800+2] = u16(2)
ficha6[800+4:800+12] = i32(0) + i32(0)
assert efeitos(ficha6) == [("", 2, 0, 0)]

# Limite opcode: 0, 65535 (formato 1)
ficha7 = bytearray(2000)
ficha7[0x33] = 1
ficha7[0x2C4:0x2CC] = u32(800) + u32(2)
ficha7[800+0x8C:800+0x8C+8] = b"OP0\0\0\0\0\0"
ficha7[800+8:800+10] = u16(0)
ficha7[800+0x14:800+0x1C] = i32(0) + i32(0)
ficha7[1064+0x8C:1064+0x8C+8] = b"OPMAX\0\0\0"
ficha7[1064+8:1064+10] = u16(65535)
ficha7[1064+0x14:1064+0x1C] = i32(0) + i32(0)
assert efeitos(ficha7) == [("OP0", 0, 0, 0), ("OPMAX", 65535, 0, 0)]

# Limite param: -2147483648, 2147483647 (formato 2)
ficha8 = bytearray(1000)
ficha8[0x33] = 0
ficha8[0x2C4:0x2CC] = u32(800) + u32(2)
ficha8[800+0x14:800+0x1C] = b"MIN\0\0\0\0\0"
ficha8[800+0:800+2] = u16(1)
ficha8[800+4:800+12] = i32(-2147483648) + i32(0)
ficha8[848+0x14:848+0x1C] = b"MAX\0\0\0\0\0"
ficha8[848+0:848+2] = u16(1)
ficha8[848+4:848+12] = i32(2147483647) + i32(0)
assert efeitos(ficha8) == [("MIN", 1, -2147483648, 0), ("MAX", 1, 2147483647, 0)]

# Múltiplos efeitos (formato 1)
ficha9 = bytearray(1500)
ficha9[0x33] = 1
ficha9[0x2C4:0x2CC] = u32(800) + u32(3)
for idx, (nome, opc, p1, p2) in enumerate([("A", 1, 1, 1), ("B", 2, 2, 2), ("C", 3, 3, 3)]):
    base = 800 + idx * 264
    ficha9[base+0x8C:base+0x8C+8] = (nome + "\0" * 7).encode()[:8]
    ficha9[base+8:base+10] = u16(opc)
    ficha9[base+0x14:base+0x1C] = i32(p1) + i32(p2)
assert efeitos(ficha9) == [("A", 1, 1, 1), ("B", 2, 2, 2), ("C", 3, 3, 3)]

# Múltiplos efeitos (formato 2)
ficha10 = bytearray(1500)
ficha10[0x33] = 0
ficha10[0x2C4:0x2CC] = u32(800) + u32(3)
for idx, (nome, opc, p1, p2) in enumerate([("X", 10, -1, -1), ("Y", 20, -2, -2), ("Z", 30, -3, -3)]):
    base = 800 + idx * 48
    ficha10[base+0x14:base+0x1C] = (nome + "\0" * 7).encode()[:8]
    ficha10[base+0:base+2] = u16(opc)
    ficha10[base+4:base+12] = i32(p1) + i32(p2)
assert efeitos(ficha10) == [("X", 10, -1, -1), ("Y", 20, -2, -2), ("Z", 30, -3, -3)]

# Nome com 8 chars (sem null no meio) - formato 1
ficha11 = bytearray(1000)
ficha11[0x33] = 1
ficha11[0x2C4:0x2CC] = u32(800) + u32(1)
ficha11[800+0x8C:800+0x8C+8] = b"ABCDEFGH"
ficha11[800+8:800+10] = u16(99)
ficha11[800+0x14:800+0x1C] = i32(5) + i32(5)
assert efeitos(ficha11) == [("ABCDEFGH", 99, 5, 5)]

# Nome com 8 chars - formato 2
ficha12 = bytearray(1000)
ficha12[0x33] = 0
ficha12[0x2C4:0x2CC] = u32(800) + u32(1)
ficha12[800+0x14:800+0x1C] = b"12345678"
ficha12[800+0:800+2] = u16(88)
ficha12[800+4:800+12] = i32(6) + i32(6)
assert efeitos(ficha12) == [("12345678", 88, 6, 6)]

print("CERTO")

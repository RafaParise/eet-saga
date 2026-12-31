from funcao import encantado

# Helpers para pack/unpack sem importar struct
def p32(v): return v.to_bytes(4, "little")
def p16(v): return v.to_bytes(2, "little", signed=True)
def u16(v): return v.to_bytes(2, "little", signed=False)
def p32s(v): return v.to_bytes(4, "little", signed=True)
def u32(b, o): return int.from_bytes(b[o:o+4], "little")
def u16u(b, o): return int.from_bytes(b[o:o+2], "little")
def u16s(b, o): return int.from_bytes(b[o:o+2], "little", signed=True)
def u32s(b, o): return int.from_bytes(b[o:o+4], "little", signed=True)

# Caso comum: n > 0 (loop principal executa)
b_comum = bytearray(0x200)
b_comum[0x64:0x68] = p32(0x100)  # o
b_comum[0x68:0x6A] = u16(2)      # n
b_comum[0x100+0x14:0x100+0x16] = p16(10)
b_comum[0x100+0x1A:0x100+0x1C] = p16(20)
b_comum[0x138+0x14:0x138+0x16] = p16(30)
b_comum[0x138+0x1A:0x138+0x1C] = p16(40)
r = encantado(bytes(b_comum), 5)
assert r[0x60:0x64] == p32(5)
assert r[0x18] & 0x40 == 0x40
assert r[0x1E:0x22] == bytes(4)
assert u16s(r, 0x100+0x14) == 15
assert u16s(r, 0x100+0x1A) == 25
assert u16s(r, 0x138+0x14) == 35
assert u16s(r, 0x138+0x1A) == 45

# Limite: n = 1
b_n1 = bytearray(0x200)
b_n1[0x64:0x68] = p32(0x100)
b_n1[0x68:0x6A] = u16(1)
b_n1[0x100+0x14:0x100+0x16] = p16(100)
b_n1[0x100+0x1A:0x100+0x1C] = p16(200)
r = encantado(bytes(b_n1), 10)
assert u16s(r, 0x100+0x14) == 110
assert u16s(r, 0x100+0x1A) == 210

# Caso n = 0: branch do if not n
b_n0 = bytearray(0x300)
b_n0[0x64:0x68] = p32(0x100)
b_n0[0x68:0x6A] = u16(0)
b_n0[0x6A:0x6E] = p32(0x200)  # e
b_n0[0x6E:0x70] = u16(0)      # i
b_n0[0x70:0x72] = u16(3)      # m
# Entrada 0: ushort=1
b_n0[0x200+48*0:0x200+48*0+2] = u16(1)
b_n0[0x200+48*0+8:0x200+48*0+12] = p32s(0)
# Entrada 1: ushort=0, int=0 -> z = 0x200 + 48*1 = 0x230
b_n0[0x200+48*1:0x200+48*1+2] = u16(0)
b_n0[0x200+48*1+8:0x200+48*1+12] = p32s(0)
b_n0[0x200+48*1+4:0x200+48*1+8] = p32s(999)
# Entrada 2: ushort=0, int=1
b_n0[0x200+48*2:0x200+48*2+2] = u16(0)
b_n0[0x200+48*2+8:0x200+48*2+12] = p32s(1)
r = encantado(bytes(b_n0), 7)
assert u32s(r, 0x230+4) == 1006

# Limite n=0 com i > 0
b_n0_i = bytearray(0x300)
b_n0_i[0x64:0x68] = p32(0x100)
b_n0_i[0x68:0x6A] = u16(0)
b_n0_i[0x6A:0x6E] = p32(0x200)
b_n0_i[0x6E:0x70] = u16(1)   # i=1
b_n0_i[0x70:0x72] = u16(2)   # m=2
b_n0_i[0x200+48*1:0x200+48*1+2] = u16(0)
b_n0_i[0x200+48*1+8:0x200+48*1+12] = p32s(0)
b_n0_i[0x200+48*1+4:0x200+48*1+8] = p32s(50)
b_n0_i[0x200+48*2:0x200+48*2+2] = u16(1)
r = encantado(bytes(b_n0_i), 3)
assert u32s(r, 0x200+48*1+4) == 53

# Limite: enc zero
b_zero = bytearray(0x200)
b_zero[0x64:0x68] = p32(0x100)
b_zero[0x68:0x6A] = u16(1)
b_zero[0x100+0x14:0x100+0x16] = p16(42)
b_zero[0x100+0x1A:0x100+0x1C] = p16(84)
r = encantado(bytes(b_zero), 0)
assert u16s(r, 0x100+0x14) == 42
assert u16s(r, 0x100+0x1A) == 84
assert r[0x60:0x64] == p32(0)

print("CERTO")

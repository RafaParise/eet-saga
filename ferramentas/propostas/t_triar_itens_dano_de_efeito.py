from funcao import dano_de_efeito

# Caso comum: 1 hit, 1 efeito tipo 12
# oh=0x80, nh=1, oe=0x90 em 0x64
# n=1, i=0 em 0x80+0x1E=0x9E
# efeito em 0x90: tipo=12, q=10, l=20, valor=30
b = bytearray(200)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x01\x00\x90\x00'  # <IHI: oh=0x80, nh=1, oe=0x90
b[0x9E:0x9E+4] = b'\x01\x00\x00\x00'  # <HH: n=1, i=0
b[0x90:0x90+2] = b'\x0c\x00'  # <H: tipo=12
b[0xAC:0xAC+8] = b'\x0a\x00\x00\x00\x14\x00\x00\x00'  # <II: q=10, l=20
b[0x94:0x94+4] = b'\x1e\x00\x00\x00'  # <i: valor=30
assert dano_de_efeito(bytes(b)) == [(10, 20, 30)]

# nh=0: sem hits
b = bytearray(200)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x00\x00\x90\x00'
assert dano_de_efeito(bytes(b)) == []

# oe=0: sem efeitos
b = bytearray(200)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x01\x00\x00\x00'
b[0x9E:0x9E+4] = b'\x01\x00\x00\x00'
assert dano_de_efeito(bytes(b)) == []

# Efeito tipo diferente de 12 (não entra no if)
b = bytearray(200)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x01\x00\x90\x00'
b[0x9E:0x9E+4] = b'\x01\x00\x00\x00'
b[0x90:0x90+2] = b'\x0b\x00'  # tipo=11
assert dano_de_efeito(bytes(b)) == []

# Limite do range: efeito exatamente no fim (oe + 48*(i+n) - 48)
b = bytearray(300)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x01\x00\x90\x00'
b[0x9E:0x9E+4] = b'\x02\x00\x00\x00'  # n=2, i=0
# primeiro efeito (e=0x90)
b[0x90:0x90+2] = b'\x0c\x00'
b[0xAC:0xAC+8] = b'\x01\x00\x00\x00\x02\x00\x00\x00'
b[0x94:0x94+4] = b'\x03\x00\x00\x00'
# segundo efeito (e=0xC0) - no limite
b[0xC0:0xC0+2] = b'\x0c\x00'
b[0xDC:0xDC+8] = b'\x04\x00\x00\x00\x05\x00\x00\x00'
b[0xC4:0xC4+4] = b'\x06\x00\x00\x00'
assert dano_de_efeito(bytes(b)) == [(1, 2, 3), (4, 5, 6)]

# Um a mais que o limite: efeito em oe + 48*(i+n) (fora do range)
b = bytearray(300)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x01\x00\x90\x00'
b[0x9E:0x9E+4] = b'\x01\x00\x00\x00'  # n=1, i=0
# efeito em 0x90 (dentro)
b[0x90:0x90+2] = b'\x0c\x00'
b[0xAC:0xAC+8] = b'\x0a\x00\x00\x00\x14\x00\x00\x00'
b[0x94:0x94+4] = b'\x1e\x00\x00\x00'
# efeito em 0xC0 (fora, pois n=1 -> max e = 0x90)
b[0xC0:0xC0+2] = b'\x0c\x00'
b[0xDC:0xDC+8] = b'\x63\x00\x00\x00\x63\x00\x00\x00'
b[0xC4:0xC4+4] = b'\x63\x00\x00\x00'
assert dano_de_efeito(bytes(b)) == [(10, 20, 30)]

# Múltiplos hits
b = bytearray(400)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x02\x00\x00\x01'  # nh=2, oe=0x100
# hit 0: n=1, i=0 em 0x9E
b[0x9E:0x9E+4] = b'\x01\x00\x00\x00'
# hit 1: n=1, i=1 em 0x80+56+0x1E=0xD6
b[0xD6:0xD6+4] = b'\x01\x00\x01\x00'
# efeito do hit 0 em 0x100
b[0x100:0x100+2] = b'\x0c\x00'
b[0x11C:0x11C+8] = b'\x64\x00\x00\x00\xc8\x00\x00\x00'
b[0x104:0x104+4] = b'\x2c\x01\x00\x00'
# efeito do hit 1 em 0x130
b[0x130:0x130+2] = b'\x0c\x00'
b[0x14C:0x14C+8] = b'\x90\x01\x00\x00\xf4\x01\x00\x00'
b[0x134:0x134+4] = b'\x58\x02\x00\x00'
assert dano_de_efeito(bytes(b)) == [(100, 200, 300), (400, 500, 600)]

# Limite len(b) - 47: efeito no último byte válido
b = bytearray(200)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x01\x00\x90\x00'
b[0x9E:0x9E+4] = b'\x01\x00\x00\x00'
b[0x90:0x90+2] = b'\x0c\x00'
b[0xAC:0xAC+8] = b'\x07\x00\x00\x00\x08\x00\x00\x00'
b[0x94:0x94+4] = b'\x09\x00\x00\x00'
assert dano_de_efeito(bytes(b)) == [(7, 8, 9)]

# Valor negativo no campo signed int
b = bytearray(200)
b[0x64:0x64+8] = b'\x80\x00\x00\x00\x01\x00\x90\x00'
b[0x9E:0x9E+4] = b'\x01\x00\x00\x00'
b[0x90:0x90+2] = b'\x0c\x00'
b[0xAC:0xAC+8] = b'\x05\x00\x00\x00\x05\x00\x00\x00'
b[0x94:0x94+4] = b'\xd6\xff\xff\xff'  # -42 em little endian
assert dano_de_efeito(bytes(b)) == [(5, 5, -42)]

print("CERTO")

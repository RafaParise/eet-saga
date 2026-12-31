from funcao import cab

# Caso comum: 2 habilidades, cada uma com efeitos
d = bytearray(512)
# Header em 0x64: o=0x80, n=2, f=0x100 (little endian)
d[0x64:0x64+4] = b'\x80\x00\x00\x00'  # o=0x80
d[0x68:0x68+2] = b'\x02\x00'          # n=2
d[0x6A:0x6A+4] = b'\x00\x01\x00\x00'  # f=0x100
# Habilidade 1 em 0x80: nivel=1 em 0x90, q=1, i=0 em 0x9E
d[0x90:0x90+2] = b'\x01\x00'          # nivel=1
d[0x9E:0x9E+2] = b'\x01\x00'          # q=1
d[0xA0:0xA0+2] = b'\x00\x00'          # i=0
# Habilidade 2 em 0xA8: nivel=5 em 0xB8, q=2, i=1 em 0xC6
d[0xB8:0xB8+2] = b'\x05\x00'          # nivel=5
d[0xC6:0xC6+2] = b'\x02\x00'          # q=2
d[0xC8:0xC8+2] = b'\x01\x00'          # i=1
# Efeitos em 0x100: 3 efeitos de 48 bytes cada
for e in range(3):
    d[0x100 + 48*e:0x100 + 48*e + 48] = bytes([e+10]) * 48

r = cab(d)
assert r == [(1, [bytearray(bytes([10])*48)]), (5, [bytearray(bytes([11])*48), bytearray(bytes([12])*48)])]

# Lista vazia: n=0
d2 = bytearray(512)
d2[0x64:0x64+4] = b'\x80\x00\x00\x00'
d2[0x68:0x68+2] = b'\x00\x00'
d2[0x6A:0x6A+4] = b'\x00\x01\x00\x00'
assert cab(d2) == []

# Limite: n=1 (uma habilidade)
d3 = bytearray(512)
d3[0x64:0x64+4] = b'\x80\x00\x00\x00'
d3[0x68:0x68+2] = b'\x01\x00'
d3[0x6A:0x6A+4] = b'\x00\x01\x00\x00'
d3[0x90:0x90+2] = b'\x03\x00'
d3[0x9E:0x9E+2] = b'\x01\x00'
d3[0xA0:0xA0+2] = b'\x00\x00'
d3[0x100:0x130] = bytes([20])*48
assert cab(d3) == [(3, [bytearray(bytes([20])*48)])]

# Limite: q=0 (sem efeitos na habilidade)
d4 = bytearray(512)
d4[0x64:0x64+4] = b'\x80\x00\x00\x00'
d4[0x68:0x68+2] = b'\x01\x00'
d4[0x6A:0x6A+4] = b'\x00\x01\x00\x00'
d4[0x90:0x90+2] = b'\x07\x00'
d4[0x9E:0x9E+2] = b'\x00\x00'
d4[0xA0:0xA0+2] = b'\x05\x00'
assert cab(d4) == [(7, [])]

# Limite: i > 0 (efeitos não começam no zero)
d5 = bytearray(512)
d5[0x64:0x64+4] = b'\x80\x00\x00\x00'
d5[0x68:0x68+2] = b'\x01\x00'
d5[0x6A:0x6A+4] = b'\x00\x01\x00\x00'
d5[0x90:0x90+2] = b'\x02\x00'
d5[0x9E:0x9E+2] = b'\x01\x00'
d5[0xA0:0xA0+2] = b'\x02\x00'
d5[0x100 + 48*2:0x100 + 48*3] = bytes([30])*48
assert cab(d5) == [(2, [bytearray(bytes([30])*48)])]

# Valor exato: o=0x100 (offset alinhado), n=1, f=0x200
d6 = bytearray(512)
d6[0x64:0x64+4] = b'\x00\x01\x00\x00'  # o=0x100
d6[0x68:0x68+2] = b'\x01\x00'
d6[0x6A:0x6A+4] = b'\x00\x02\x00\x00'  # f=0x200
d6[0x110:0x110+2] = b'\x09\x00'        # nivel em h+0x10 = 0x100+0x10
d6[0x11E:0x11E+2] = b'\x01\x00'        # q=1
d6[0x120:0x120+2] = b'\x00\x00'        # i=0
d6[0x200:0x230] = bytes([40])*48
assert cab(d6) == [(9, [bytearray(bytes([40])*48)])]

# Um a mais no offset o (o=0x101)
d7 = bytearray(512)
d7[0x64:0x64+4] = b'\x01\x01\x00\x00'  # o=0x101
d7[0x68:0x68+2] = b'\x01\x00'
d7[0x6A:0x6A+4] = b'\x00\x02\x00\x00'  # f=0x200
d7[0x111:0x111+2] = b'\x04\x00'        # nivel em h+0x10 = 0x101+0x10
d7[0x11F:0x11F+2] = b'\x01\x00'        # q=1
d7[0x121:0x121+2] = b'\x00\x00'        # i=0
d7[0x200:0x230] = bytes([50])*48
assert cab(d7) == [(4, [bytearray(bytes([50])*48)])]

# Um a menos no offset f (f=0x1FF)
d8 = bytearray(512)
d8[0x64:0x64+4] = b'\x80\x00\x00\x00'
d8[0x68:0x68+2] = b'\x01\x00'
d8[0x6A:0x6A+4] = b'\xFF\x01\x00\x00'  # f=0x1FF
d8[0x90:0x90+2] = b'\x06\x00'
d8[0x9E:0x9E+2] = b'\x01\x00'
d8[0xA0:0xA0+2] = b'\x00\x00'
d8[0x1FF:0x1FF+48] = bytes([60])*48
assert cab(d8) == [(6, [bytearray(bytes([60])*48)])]

# Limite: q=1, i=0 (um efeito no inicio)
d9 = bytearray(512)
d9[0x64:0x64+4] = b'\x80\x00\x00\x00'
d9[0x68:0x68+2] = b'\x01\x00'
d9[0x6A:0x6A+4] = b'\x00\x01\x00\x00'
d9[0x90:0x90+2] = b'\x08\x00'
d9[0x9E:0x9E+2] = b'\x01\x00'
d9[0xA0:0xA0+2] = b'\x00\x00'
d9[0x100:0x130] = bytes([70])*48
assert cab(d9) == [(8, [bytearray(bytes([70])*48)])]

# Limite: n=2, segunda habilidade com q=1, i=1 (pega o segundo efeito)
d10 = bytearray(512)
d10[0x64:0x64+4] = b'\x80\x00\x00\x00'
d10[0x68:0x68+2] = b'\x02\x00'
d10[0x6A:0x6A+4] = b'\x00\x01\x00\x00'
# Habilidade 1 em 0x80
d10[0x90:0x90+2] = b'\x01\x00'
d10[0x9E:0x9E+2] = b'\x01\x00'
d10[0xA0:0xA0+2] = b'\x00\x00'
# Habilidade 2 em 0xA8 (0x80 + 40)
d10[0xB8:0xB8+2] = b'\x09\x00'        # nivel em 0xA8+0x10 = 0xB8
d10[0xC6:0xC6+2] = b'\x01\x00'        # q em 0xA8+0x1E = 0xC6
d10[0xC8:0xC8+2] = b'\x01\x00'        # i=1 em 0xA8+0x20 = 0xC8
d10[0x100:0x130] = bytes([80])*48
d10[0x130:0x160] = bytes([90])*48
assert cab(d10) == [(1, [bytearray(bytes([80])*48)]), (9, [bytearray(bytes([90])*48)])]

print("CERTO")

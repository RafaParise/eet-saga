from funcao import habilidades

# Caso comum: n=2, cada um com q=1 efeito
b = bytearray(0x200)
b[0x64:0x64+8] = b'\x00\x01\x00\x00\x02\x00\x80\x01'  # o=0x100, n=2, f=0x180 (little endian)
# Entrada 1 em p=0x100
b[0x110:0x112] = b'\x05\x00'      # nivel=5
b[0x126:0x128] = b'\x0a\x00'      # projetil=10 (retorna 9)
b[0x11e:0x122] = b'\x01\x00\x00\x00'  # q=1, i=0
b[0x180:0x1b0] = bytes([1])*0x30  # efeito 1
# Entrada 2 em p=0x128
b[0x138:0x13a] = b'\x0a\x00'      # nivel=10
b[0x14e:0x150] = b'\x14\x00'      # projetil=20 (retorna 19)
b[0x146:0x14a] = b'\x01\x00\x01\x00'  # q=1, i=1
b[0x1b0:0x1e0] = bytes([2])*0x30  # efeito 2
r = habilidades(bytes(b))
assert r == [(5, 9, [bytes([1])*0x30]), (10, 19, [bytes([2])*0x30])]

# Lista vazia: n=0
b2 = bytearray(0x200)
b2[0x64:0x6c] = b'\x00\x01\x00\x00\x00\x00\x80\x01'
assert habilidades(bytes(b2)) == []

# Limite q=0 (sem efeitos)
b3 = bytearray(0x200)
b3[0x64:0x6c] = b'\x00\x01\x00\x00\x01\x00\x80\x01'
b3[0x110:0x112] = b'\x01\x00'
b3[0x126:0x128] = b'\x01\x00'
b3[0x11e:0x122] = b'\x00\x00\x00\x00'
assert habilidades(bytes(b3)) == [(1, 0, [])]

# Limite q=1 (um efeito)
b4 = bytearray(0x200)
b4[0x64:0x6c] = b'\x00\x01\x00\x00\x01\x00\x80\x01'
b4[0x110:0x112] = b'\x02\x00'
b4[0x126:0x128] = b'\x02\x00'
b4[0x11e:0x122] = b'\x01\x00\x00\x00'
b4[0x180:0x1b0] = bytes([3])*0x30
assert habilidades(bytes(b4)) == [(2, 1, [bytes([3])*0x30])]

# Limite q=2 (dois efeitos)
b5 = bytearray(0x200)
b5[0x64:0x6c] = b'\x00\x01\x00\x00\x01\x00\x80\x01'
b5[0x110:0x112] = b'\x03\x00'
b5[0x126:0x128] = b'\x03\x00'
b5[0x11e:0x122] = b'\x02\x00\x00\x00'
b5[0x180:0x1b0] = bytes([4])*0x30
b5[0x1b0:0x1e0] = bytes([5])*0x30
assert habilidades(bytes(b5)) == [(3, 2, [bytes([4])*0x30, bytes([5])*0x30])]

# Limite i=1 (indice de efeito nao-zero)
b6 = bytearray(0x200)
b6[0x64:0x6c] = b'\x00\x01\x00\x00\x01\x00\x80\x01'
b6[0x110:0x112] = b'\x04\x00'
b6[0x126:0x128] = b'\x04\x00'
b6[0x11e:0x122] = b'\x01\x00\x01\x00'
b6[0x1b0:0x1e0] = bytes([6])*0x30
assert habilidades(bytes(b6)) == [(4, 3, [bytes([6])*0x30])]

# Projetil 1 (gravado como 1, retorna 0)
b7 = bytearray(0x200)
b7[0x64:0x6c] = b'\x00\x01\x00\x00\x01\x00\x80\x01'
b7[0x110:0x112] = b'\x06\x00'
b7[0x126:0x128] = b'\x01\x00'
b7[0x11e:0x122] = b'\x01\x00\x00\x00'
b7[0x180:0x1b0] = bytes([7])*0x30
assert habilidades(bytes(b7)) == [(6, 0, [bytes([7])*0x30])]

# Nivel 0 e 65535 (limites uint16)
b8 = bytearray(0x200)
b8[0x64:0x6c] = b'\x00\x01\x00\x00\x02\x00\x80\x01'
b8[0x110:0x112] = b'\x00\x00'
b8[0x126:0x128] = b'\x05\x00'
b8[0x11e:0x122] = b'\x01\x00\x00\x00'
b8[0x180:0x1b0] = bytes([8])*0x30
b8[0x138:0x13a] = b'\xff\xff'
b8[0x14e:0x150] = b'\x06\x00'
b8[0x146:0x14a] = b'\x01\x00\x01\x00'
b8[0x1b0:0x1e0] = bytes([9])*0x30
assert habilidades(bytes(b8)) == [(0, 4, [bytes([8])*0x30]), (65535, 5, [bytes([9])*0x30])]

print("CERTO")

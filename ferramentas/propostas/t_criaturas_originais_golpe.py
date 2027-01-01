from funcao import golpe

# Caso comum: arma com 2 ataques
b = bytearray(512)
# Magia da arma no offset 0x60
b[0x60:0x64] = (0x12345678).to_bytes(4, "little")
# Offset das entradas (0x100) e quantidade (2) no offset 0x64
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (2).to_bytes(2, "little")
# Entrada 0 no offset 0x100
b[0x100 + 0x14:0x100 + 0x16] = (-5).to_bytes(2, "little", signed=True)   # THAC0
b[0x100 + 0x16] = 6                                                      # dado
b[0x100 + 0x18] = 1                                                      # magia
b[0x100 + 0x1A:0x100 + 0x1C] = (3).to_bytes(2, "little", signed=True)    # bonus
b[0x100 + 0x1C] = 4                                                      # tipo de dano
# Entrada 1 no offset 0x100 + 56
b[0x100 + 56 + 0x14:0x100 + 56 + 0x16] = (0).to_bytes(2, "little", signed=True)
b[0x100 + 56 + 0x16] = 8
b[0x100 + 56 + 0x18] = 2
b[0x100 + 56 + 0x1A:0x100 + 56 + 0x1C] = (-2).to_bytes(2, "little", signed=True)
b[0x100 + 56 + 0x1C] = 1
assert golpe(bytes(b)) == (0x12345678, [(1, 6, 3, -5, 4), (2, 8, -2, 0, 1)])

# Lista vazia (n=0) -> None
b2 = bytearray(512)
b2[0x60:0x64] = (0xABCDEF00).to_bytes(4, "little")
b2[0x64:0x68] = (0x200).to_bytes(4, "little")
b2[0x68:0x6A] = (0).to_bytes(2, "little")
assert golpe(bytes(b2)) is None

# Limite: n=1 (um ataque só)
b3 = bytearray(512)
b3[0x60:0x64] = (0x11111111).to_bytes(4, "little")
b3[0x64:0x68] = (0x100).to_bytes(4, "little")
b3[0x68:0x6A] = (1).to_bytes(2, "little")
b3[0x100 + 0x14:0x100 + 0x16] = (10).to_bytes(2, "little", signed=True)
b3[0x100 + 0x16] = 10
b3[0x100 + 0x18] = 255
b3[0x100 + 0x1A:0x100 + 0x1C] = (32767).to_bytes(2, "little", signed=True)
b3[0x100 + 0x1C] = 255
assert golpe(bytes(b3)) == (0x11111111, [(255, 10, 32767, 10, 255)])

# Limite: THAC0 no extremo negativo (-32768) e positivo (32767)
b4 = bytearray(512)
b4[0x60:0x64] = (0x22222222).to_bytes(4, "little")
b4[0x64:0x68] = (0x100).to_bytes(4, "little")
b4[0x68:0x6A] = (1).to_bytes(2, "little")
b4[0x100 + 0x14:0x100 + 0x16] = (-32768).to_bytes(2, "little", signed=True)
b4[0x100 + 0x16] = 1
b4[0x100 + 0x18] = 0
b4[0x100 + 0x1A:0x100 + 0x1C] = (0).to_bytes(2, "little", signed=True)
b4[0x100 + 0x1C] = 0
assert golpe(bytes(b4)) == (0x22222222, [(0, 1, 0, -32768, 0)])

# Limite: bonus no extremo
b5 = bytearray(512)
b5[0x60:0x64] = (0x33333333).to_bytes(4, "little")
b5[0x64:0x68] = (0x100).to_bytes(4, "little")
b5[0x68:0x6A] = (1).to_bytes(2, "little")
b5[0x100 + 0x14:0x100 + 0x16] = (0).to_bytes(2, "little", signed=True)
b5[0x100 + 0x16] = 1
b5[0x100 + 0x18] = 0
b5[0x100 + 0x1A:0x100 + 0x1C] = (-32768).to_bytes(2, "little", signed=True)
b5[0x100 + 0x1C] = 0
assert golpe(bytes(b5)) == (0x33333333, [(0, 1, -32768, 0, 0)])

# Limite: dado e tipo de dano em 0 e 255
b6 = bytearray(512)
b6[0x60:0x64] = (0x44444444).to_bytes(4, "little")
b6[0x64:0x68] = (0x100).to_bytes(4, "little")
b6[0x68:0x6A] = (1).to_bytes(2, "little")
b6[0x100 + 0x14:0x100 + 0x16] = (0).to_bytes(2, "little", signed=True)
b6[0x100 + 0x16] = 0
b6[0x100 + 0x18] = 0
b6[0x100 + 0x1A:0x100 + 0x1C] = (0).to_bytes(2, "little", signed=True)
b6[0x100 + 0x1C] = 0
assert golpe(bytes(b6)) == (0x44444444, [(0, 0, 0, 0, 0)])

b7 = bytearray(512)
b7[0x60:0x64] = (0x55555555).to_bytes(4, "little")
b7[0x64:0x68] = (0x100).to_bytes(4, "little")
b7[0x68:0x6A] = (1).to_bytes(2, "little")
b7[0x100 + 0x14:0x100 + 0x16] = (0).to_bytes(2, "little", signed=True)
b7[0x100 + 0x16] = 255
b7[0x100 + 0x18] = 255
b7[0x100 + 0x1A:0x100 + 0x1C] = (0).to_bytes(2, "little", signed=True)
b7[0x100 + 0x1C] = 255
assert golpe(bytes(b7)) == (0x55555555, [(255, 255, 0, 0, 255)])

# Magia da arma em 0 e no maximo
b8 = bytearray(512)
b8[0x60:0x64] = (0).to_bytes(4, "little")
b8[0x64:0x68] = (0x100).to_bytes(4, "little")
b8[0x68:0x6A] = (1).to_bytes(2, "little")
b8[0x100 + 0x14:0x100 + 0x16] = (0).to_bytes(2, "little", signed=True)
b8[0x100 + 0x16] = 1
b8[0x100 + 0x18] = 1
b8[0x100 + 0x1A:0x100 + 0x1C] = (1).to_bytes(2, "little", signed=True)
b8[0x100 + 0x1C] = 1
assert golpe(bytes(b8)) == (0, [(1, 1, 1, 0, 1)])

b9 = bytearray(512)
b9[0x60:0x64] = (0xFFFFFFFF).to_bytes(4, "little")
b9[0x64:0x68] = (0x100).to_bytes(4, "little")
b9[0x68:0x6A] = (1).to_bytes(2, "little")
b9[0x100 + 0x14:0x100 + 0x16] = (0).to_bytes(2, "little", signed=True)
b9[0x100 + 0x16] = 1
b9[0x100 + 0x18] = 1
b9[0x100 + 0x1A:0x100 + 0x1C] = (1).to_bytes(2, "little", signed=True)
b9[0x100 + 0x1C] = 1
assert golpe(bytes(b9)) == (0xFFFFFFFF, [(1, 1, 1, 0, 1)])

# Offset das entradas em 0 (aponta pro inicio do buffer)
b10 = bytearray(512)
b10[0x60:0x64] = (0x66666666).to_bytes(4, "little")
b10[0x64:0x68] = (0).to_bytes(4, "little")
b10[0x68:0x6A] = (1).to_bytes(2, "little")
b10[0x00 + 0x14:0x00 + 0x16] = (5).to_bytes(2, "little", signed=True)
b10[0x00 + 0x16] = 4
b10[0x00 + 0x18] = 3
b10[0x00 + 0x1A:0x00 + 0x1C] = (2).to_bytes(2, "little", signed=True)
b10[0x00 + 0x1C] = 1
assert golpe(bytes(b10)) == (0x66666666, [(3, 4, 2, 5, 1)])

# Varios ataques (n=5)
b11 = bytearray(512)
b11[0x60:0x64] = (0x77777777).to_bytes(4, "little")
b11[0x64:0x68] = (0x100).to_bytes(4, "little")
b11[0x68:0x6A] = (5).to_bytes(2, "little")
for i in range(5):
    base = 0x100 + 56 * i
    b11[base + 0x14:base + 0x16] = (i - 2).to_bytes(2, "little", signed=True)
    b11[base + 0x16] = i + 1
    b11[base + 0x18] = i + 10
    b11[base + 0x1A:base + 0x1C] = (i * 10).to_bytes(2, "little", signed=True)
    b11[base + 0x1C] = i + 20
esperado = [(10, 1, 0, -2, 20), (11, 2, 10, -1, 21), (12, 3, 20, 0, 22), (13, 4, 30, 1, 23), (14, 5, 40, 2, 24)]
assert golpe(bytes(b11)) == (0x77777777, esperado)

print("CERTO")

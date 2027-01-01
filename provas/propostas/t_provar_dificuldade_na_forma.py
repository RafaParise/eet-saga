from funcao import na_forma

# Caso comum: 3 formas, nivel 10 -> serve formas 0 (nv5) e 1 (nv10), melhor = forma 1 (nv10)
# Header: onde=0x80, n=3 (em 0x64)
# Forma 0 em 0x80: level 5 em 0x10
# Forma 1 em 0xA8: level 10 em 0x10
# Forma 2 em 0xD0: level 15 em 0x10
b = bytearray(0x80 + 3 * 40)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6A] = (3).to_bytes(2, "little")
# Forma 0
b[0x80 + 0x10:0x80 + 0x12] = (5).to_bytes(2, "little")
# Forma 1
b[0xA8 + 0x10:0xA8 + 0x12] = (10).to_bytes(2, "little")
# Forma 2
b[0xD0 + 0x10:0xD0 + 0x12] = (15).to_bytes(2, "little")
# Marcar bytes distintos no header (0x00-0x0F) e no resto (0x12+) de cada forma
for i, base in enumerate((0x80, 0xA8, 0xD0)):
    for j in range(0x10):
        b[base + j] = 0x10 + i  # header distinto por forma
    for j in range(0x12, 40):
        b[base + j] = 0x20 + i  # resto distinto por forma

out = na_forma(bytes(b), 10)
# Forma 0 e 1 devem ter header da forma 1 (0x11), level original, resto da forma 1 (0x21)
# resto = 40 - 0x12 = 22 bytes = 0x16
assert out[0x80:0x80+0x10] == bytes([0x11]*0x10)
assert out[0x80+0x10:0x80+0x12] == (5).to_bytes(2, "little")
assert out[0x80+0x12:0x80+40] == bytes([0x21]*0x16)
assert out[0xA8:0xA8+0x10] == bytes([0x11]*0x10)
assert out[0xA8+0x10:0xA8+0x12] == (10).to_bytes(2, "little")
assert out[0xA8+0x12:0xA8+40] == bytes([0x21]*0x16)
# Forma 2 (nv15 > 10) tambem e substituida pela melhor que serve (forma 1)
assert out[0xD0:0xD0+0x10] == bytes([0x11]*0x10)
assert out[0xD0+0x10:0xD0+0x12] == (15).to_bytes(2, "little")
assert out[0xD0+0x12:0xD0+40] == bytes([0x21]*0x16)

# Limite: nivel exato da forma 1 (10) -> serve
out = na_forma(bytes(b), 10)
assert out[0xA8+0x10:0xA8+0x12] == (10).to_bytes(2, "little")

# Limite: um a menos (9) -> so forma 0 serve, melhor = forma 0
out = na_forma(bytes(b), 9)
assert out[0x80:0x80+0x10] == bytes([0x10]*0x10)
assert out[0x80+0x10:0x80+0x12] == (5).to_bytes(2, "little")
assert out[0x80+0x12:0x80+40] == bytes([0x20]*0x16)

# Limite: um a mais (11) -> formas 0 e 1 servem, melhor = forma 1
out = na_forma(bytes(b), 11)
assert out[0xA8+0x10:0xA8+0x12] == (10).to_bytes(2, "little")

# Lista vazia: n=0
b2 = bytearray(0x6A)
b2[0x64:0x68] = (0x80).to_bytes(4, "little")
b2[0x68:0x6A] = (0).to_bytes(2, "little")
out = na_forma(bytes(b2), 10)
assert out == bytes(b2)

# serve vazio: nivel menor que todas (nivel=3, formas 5,10,15)
out = na_forma(bytes(b), 3)
assert out == bytes(b)

# Uma forma so, serve
b3 = bytearray(0x80 + 40)
b3[0x64:0x68] = (0x80).to_bytes(4, "little")
b3[0x68:0x6A] = (1).to_bytes(2, "little")
b3[0x80+0x10:0x80+0x12] = (7).to_bytes(2, "little")
for j in range(0x10):
    b3[0x80+j] = 0x30
for j in range(0x12, 40):
    b3[0x80+j] = 0x40
out = na_forma(bytes(b3), 10)
assert out[0x80:0x80+0x10] == bytes([0x30]*0x10)
assert out[0x80+0x10:0x80+0x12] == (7).to_bytes(2, "little")
assert out[0x80+0x12:0x80+40] == bytes([0x40]*0x16)

# Uma forma so, nao serve (nivel 5 < 7)
out = na_forma(bytes(b3), 5)
assert out == bytes(b3)

# Duas formas mesmo nivel, pega a primeira (max mantem a primeira em empate)
b4 = bytearray(0x80 + 2*40)
b4[0x64:0x68] = (0x80).to_bytes(4, "little")
b4[0x68:0x6A] = (2).to_bytes(2, "little")
b4[0x80+0x10:0x80+0x12] = (8).to_bytes(2, "little")
b4[0xA8+0x10:0xA8+0x12] = (8).to_bytes(2, "little")
for j in range(0x10):
    b4[0x80+j] = 0x50
    b4[0xA8+j] = 0x60
for j in range(0x12, 40):
    b4[0x80+j] = 0x70
    b4[0xA8+j] = 0x80
out = na_forma(bytes(b4), 10)
# max com key retorna a primeira em empate -> forma 0 (header 0x50)
assert out[0x80:0x80+0x10] == bytes([0x50]*0x10)
assert out[0xA8:0xA8+0x10] == bytes([0x50]*0x10)

print("CERTO")

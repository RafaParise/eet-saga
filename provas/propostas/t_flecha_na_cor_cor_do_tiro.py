from funcao import cor_do_tiro

# Caso comum: ARARROW com c[2] e c[4] verdadeiros
b = bytearray(0x130)
b[0x104:0x10C] = b"ARARROW\0"
b[0x124] = 10
b[0x126] = 20
b[0x128] = 30
assert cor_do_tiro(bytes(b)) == (30, 20)

# Caso comum: BOLT com c[2] e c[4] verdadeiros
b = bytearray(0x130)
b[0x104:0x10C] = b"BOLT\0\0\0\0"
b[0x124] = 5
b[0x126] = 15
b[0x128] = 25
assert cor_do_tiro(bytes(b)) == (25, 15)

# Caso comum: SPFLMARR com c[0] e c[1] verdadeiros
b = bytearray(0x130)
b[0x104:0x10C] = b"SPFLMARR"
b[0x124] = 7
b[0x125] = 14
assert cor_do_tiro(bytes(b)) == (14, 7)

# Limite: tamanho exato 0x130 (304) - deve funcionar
b = bytearray(0x130)
b[0x104:0x10C] = b"ARARROW\0"
b[0x124] = 1
b[0x126] = 2
b[0x128] = 3
assert cor_do_tiro(bytes(b)) == (3, 2)

# Limite: tamanho 0x12F (303) - um a menos, deve retornar None
b = bytearray(0x12F)
b[0x104:0x10C] = b"ARARROW\0"
b[0x124] = 1
b[0x126] = 2
b[0x128] = 3
assert cor_do_tiro(bytes(b)) is None

# Entrada vazia - deve retornar None
assert cor_do_tiro(b"") is None
assert cor_do_tiro(None) is None

# ARARROW com c[2] = 0 (falso) - deve retornar None
b = bytearray(0x130)
b[0x104:0x10C] = b"ARARROW\0"
b[0x124] = 10
b[0x126] = 0
b[0x128] = 30
assert cor_do_tiro(bytes(b)) is None

# ARARROW com c[4] = 0 (falso) - deve retornar None
b = bytearray(0x130)
b[0x104:0x10C] = b"ARARROW\0"
b[0x124] = 10
b[0x126] = 20
b[0x128] = 0
assert cor_do_tiro(bytes(b)) is None

# SPFLMARR com c[0] = 0 (falso) - deve retornar None
b = bytearray(0x130)
b[0x104:0x10C] = b"SPFLMARR"
b[0x124] = 0
b[0x125] = 14
assert cor_do_tiro(bytes(b)) is None

# SPFLMARR com c[1] = 0 (falso) - deve retornar None
b = bytearray(0x130)
b[0x104:0x10C] = b"SPFLMARR"
b[0x124] = 7
b[0x125] = 0
assert cor_do_tiro(bytes(b)) is None

# Desenho desconhecido - deve retornar None
b = bytearray(0x130)
b[0x104:0x10C] = b"OUTRO\0\0\0"
b[0x124] = 1
b[0x125] = 2
b[0x126] = 3
b[0x128] = 4
assert cor_do_tiro(bytes(b)) is None

# ARARROW em minusculas - deve funcionar (upper())
b = bytearray(0x130)
b[0x104:0x10C] = b"ararrow\0"
b[0x124] = 10
b[0x126] = 20
b[0x128] = 30
assert cor_do_tiro(bytes(b)) == (30, 20)

print("CERTO")

from funcao import efeitos

# len(d) < 0x72: retorna []
assert efeitos(b"") == []
assert efeitos(b"x" * 0x71) == []  # 113 = 0x72 - 1
assert efeitos(b"x" * 0x72) == []  # 114 = 0x72: passa no if, mas offset aponta alem -> vazio

# Caso comum: um efeito valido
# Offset o = 110 (>= 110 para nao sobrepor o offset em 0x6A-0x6D). len = 158.
# range(110, 158-47=111, 48) -> [110]
d = bytearray(158)
d[0x6A:0x6E] = (110).to_bytes(4, "little")  # offset o = 110
d[110:112] = (123).to_bytes(2, "little")    # opcode = 123
d[130:138] = b"RECURSO\0"                    # recurso em k+20=130..138
assert efeitos(bytes(d)) == [(123, "RECURSO")]

# Limite do loop: o < len(d) - 47 para ter iteracao
# len = 158, o = 110 -> range(110, 111, 48) = [110] (uma iteracao)
d2 = bytearray(158)
d2[0x6A:0x6E] = (110).to_bytes(4, "little")
d2[110:112] = (1).to_bytes(2, "little")
d2[130:138] = b"A\0\0\0\0\0\0\0"
assert efeitos(bytes(d2)) == [(1, "A")]

# Duas iteracoes: o=110, len=253. range(110, 206, 48) -> [110, 158]
# Pre-allocate larger then slice to exact length
d3 = bytearray(300)
d3[0x6A:0x6E] = (110).to_bytes(4, "little")
d3[110:112] = (10).to_bytes(2, "little")
d3[130:138] = b"UM\0\0\0\0\0\0"
d3[158:160] = (20).to_bytes(2, "little")
d3[178:186] = b"DOIS\0\0\0\0\0"
d3 = d3[:253]
assert efeitos(bytes(d3)) == [(10, "UM"), (20, "DOIS")]

# Recurso com \0 no meio: so pega ate o primeiro \0
d4 = bytearray(158)
d4[0x6A:0x6E] = (110).to_bytes(4, "little")
d4[110:112] = (99).to_bytes(2, "little")
d4[130:138] = b"ABC\0DEF\0"
assert efeitos(bytes(d4)) == [(99, "ABC")]

# Recurso vazio (so \0): split devolve ['', ''], pega [0] = '', upper = ''
d5 = bytearray(158)
d5[0x6A:0x6E] = (110).to_bytes(4, "little")
d5[110:112] = (5).to_bytes(2, "little")
d5[130:138] = b"\0\0\0\0\0\0\0\0"
assert efeitos(bytes(d5)) == [(5, "")]

# Offset o aponta alem do fim do loop (o > len-47): retorna []
d6 = bytearray(158)
d6[0x6A:0x6E] = (200).to_bytes(4, "little")  # o=200, len-47=111, 200>111
assert efeitos(bytes(d6)) == []

# Offset o = len(d) - 47 exatamente: range(o, o, 48) vazio
d7 = bytearray(158)
d7[0x6A:0x6E] = (111).to_bytes(4, "little")  # o=111, len-47=111
assert efeitos(bytes(d7)) == []

# Offset o = len(d) - 48: range(o, o+1, 48) -> [o] (uma iteracao)
d8 = bytearray(158)
d8[0x6A:0x6E] = (110).to_bytes(4, "little")  # o=110, len-47=111
d8[110:112] = (7).to_bytes(2, "little")
d8[130:138] = b"X\0\0\0\0\0\0\0"
assert efeitos(bytes(d8)) == [(7, "X")]

# Opcode 0 e recurso vazio
d9 = bytearray(158)
d9[0x6A:0x6E] = (110).to_bytes(4, "little")
d9[110:112] = (0).to_bytes(2, "little")
d9[130:138] = b"\0\0\0\0\0\0\0\0"
assert efeitos(bytes(d9)) == [(0, "")]

# Opcode maximo 16 bits (65535)
d10 = bytearray(158)
d10[0x6A:0x6E] = (110).to_bytes(4, "little")
d10[110:112] = (65535).to_bytes(2, "little")
d10[130:138] = b"MAX\0\0\0\0\0"
assert efeitos(bytes(d10)) == [(65535, "MAX")]

# Offset o = 0 (inicio do arquivo) - com len >= 114 da duas iteracoes (0 e 48)
d11 = bytearray(114)
d11[0x6A:0x6E] = (0).to_bytes(4, "little")
d11[0:2] = (42).to_bytes(2, "little")
d11[20:28] = b"INICIO\0\0"
d11[48:50] = (99).to_bytes(2, "little")
d11[68:76] = b"SEGUNDO\0"
assert efeitos(bytes(d11)) == [(42, "INICIO"), (99, "SEGUNDO")]

print("CERTO")

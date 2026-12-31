from funcao import barreira_muda

# Caso comum: opcode 324 (0x44 0x01) no offset correto vira 318 (0x3E 0x01)
b = bytearray(200)
b[0x6A:0x6E] = (120).to_bytes(4, "little")  # oe = 120
b[120:122] = b"\x44\x01"
assert barreira_muda(bytes(b))[120:122] == b"\x3E\x01"

# Limite: oe exatamente no final (len - 47), loop nao roda
b = bytearray(200)
b[0x6A:0x6E] = (153).to_bytes(4, "little")  # 200 - 47 = 153
assert barreira_muda(bytes(b)) == bytes(b)

# Limite: oe um a mais (154), loop nao roda
b = bytearray(200)
b[0x6A:0x6E] = (154).to_bytes(4, "little")
assert barreira_muda(bytes(b)) == bytes(b)

# Limite: oe um a menos (152), loop roda uma vez
b = bytearray(200)
b[0x6A:0x6E] = (152).to_bytes(4, "little")
b[152:154] = b"\x44\x01"
assert barreira_muda(bytes(b))[152:154] == b"\x3E\x01"

# If verdadeiro: opcode 324 encontrado e alterado
b = bytearray(200)
b[0x6A:0x6E] = (100).to_bytes(4, "little")
b[100:102] = b"\x44\x01"
assert barreira_muda(bytes(b))[100:102] == b"\x3E\x01"

# If falso: opcode diferente (0x44 0x02) nao altera
b = bytearray(200)
b[0x6A:0x6E] = (100).to_bytes(4, "little")
b[100:102] = b"\x44\x02"
assert barreira_muda(bytes(b))[100:102] == b"\x44\x02"

# If falso: primeiro byte diferente (0x45 0x01) nao altera
b = bytearray(200)
b[0x6A:0x6E] = (100).to_bytes(4, "little")
b[100:102] = b"\x45\x01"
assert barreira_muda(bytes(b))[100:102] == b"\x45\x01"

# If falso: segundo byte diferente (0x44 0x00) nao altera
b = bytearray(200)
b[0x6A:0x6E] = (100).to_bytes(4, "little")
b[100:102] = b"\x44\x00"
assert barreira_muda(bytes(b))[100:102] == b"\x44\x00"

# Multiplas ocorrencias: so a que casa com 0x44 0x01 muda
b = bytearray(300)
b[0x6A:0x6E] = (100).to_bytes(4, "little")
b[100:102] = b"\x44\x01"
b[148:150] = b"\x44\x01"  # 100 + 48
b[196:198] = b"\x44\x02"  # nao muda
r = barreira_muda(bytes(b))
assert r[100:102] == b"\x3E\x01"
assert r[148:150] == b"\x3E\x01"
assert r[196:198] == b"\x44\x02"

# oe aponta para meio do arquivo, mas padrao so aparece fora do step 48
b = bytearray(200)
b[0x6A:0x6E] = (100).to_bytes(4, "little")
b[102:104] = b"\x44\x01"  # offset 102 nao e multiplo de 48 a partir de 100
assert barreira_muda(bytes(b))[102:104] == b"\x44\x01"

print("CERTO")

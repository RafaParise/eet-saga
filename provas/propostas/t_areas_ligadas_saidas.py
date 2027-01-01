from funcao import saidas

# Caso comum: uma entrada com tipo 2, strings preenchidas, flag true
are = bytearray(200)
are[0x5A:0x5C] = (1).to_bytes(2, "little")  # n=1
are[0x5C:0x60] = (0x60).to_bytes(4, "little")  # o=0x60
p = 0x60
are[p:p + 32] = b"passagem\0" + b"\0" * 24  # 32 bytes
are[p + 0x38:p + 0x40] = b"destino\0" + b"\0" * 1  # 8 bytes
are[p + 0x40:p + 0x60] = b"entrada\0" + b"\0" * 25  # 32 bytes
are[p + 0x61] = 1  # flag bit 0 = 1
are[p + 0x20:p + 0x22] = (2).to_bytes(2, "little")  # tipo=2 (DEPOIS das strings)
assert saidas(are) == [("passagem", "destino", "entrada", True)]

# Lista vazia: n=0
are = bytearray(200)
are[0x5A:0x5C] = (0).to_bytes(2, "little")
are[0x5C:0x60] = (0x60).to_bytes(4, "little")
assert saidas(are) == []

# Entrada com tipo != 2 (deve ser ignorada)
are = bytearray(200)
are[0x5A:0x5C] = (1).to_bytes(2, "little")
are[0x5C:0x60] = (0x60).to_bytes(4, "little")
p = 0x60
are[p:p + 32] = b"passagem\0" + b"\0" * 24
are[p + 0x38:p + 0x40] = b"destino\0" + b"\0" * 1
are[p + 0x40:p + 0x60] = b"entrada\0" + b"\0" * 25
are[p + 0x61] = 1
are[p + 0x20:p + 0x22] = (3).to_bytes(2, "little")  # tipo=3
assert saidas(are) == []

# Duas entradas: primeira tipo 2, segunda tipo 2
are = bytearray(400)
are[0x5A:0x5C] = (2).to_bytes(2, "little")
are[0x5C:0x60] = (0x60).to_bytes(4, "little")
p = 0x60
are[p:p + 32] = b"p1\0" + b"\0" * 29  # 32 bytes
are[p + 0x38:p + 0x40] = b"d1\0" + b"\0" * 5  # 8 bytes
are[p + 0x40:p + 0x60] = b"e1\0" + b"\0" * 29  # 32 bytes
are[p + 0x61] = 0
are[p + 0x20:p + 0x22] = (2).to_bytes(2, "little")  # tipo=2
p2 = 0x60 + 0xC4
are[p2:p2 + 32] = b"p2\0" + b"\0" * 29
are[p2 + 0x38:p2 + 0x40] = b"d2\0" + b"\0" * 5
are[p2 + 0x40:p2 + 0x60] = b"e2\0" + b"\0" * 29
are[p2 + 0x61] = 1
are[p2 + 0x20:p2 + 0x22] = (2).to_bytes(2, "little")  # tipo=2
assert saidas(are) == [("p1", "d1", "e1", False), ("p2", "d2", "e2", True)]

# Strings vazias (so null bytes)
are = bytearray(200)
are[0x5A:0x5C] = (1).to_bytes(2, "little")
are[0x5C:0x60] = (0x60).to_bytes(4, "little")
p = 0x60
are[p:p + 32] = b"\0" * 32
are[p + 0x38:p + 0x40] = b"\0" * 8
are[p + 0x40:p + 0x60] = b"\0" * 32
are[p + 0x61] = 0
are[p + 0x20:p + 0x22] = (2).to_bytes(2, "little")
assert saidas(are) == [("", "", "", False)]

# Limite: n=1 (valor exato)
are = bytearray(200)
are[0x5A:0x5C] = (1).to_bytes(2, "little")
are[0x5C:0x60] = (0x60).to_bytes(4, "little")
p = 0x60
are[p:p + 32] = b"a\0" + b"\0" * 30
are[p + 0x38:p + 0x40] = b"b\0" + b"\0" * 6
are[p + 0x40:p + 0x60] = b"c\0" + b"\0" * 30
are[p + 0x61] = 1
are[p + 0x20:p + 0x22] = (2).to_bytes(2, "little")
assert saidas(are) == [("a", "b", "c", True)]

# Flag false (bit 0 = 0)
are = bytearray(200)
are[0x5A:0x5C] = (1).to_bytes(2, "little")
are[0x5C:0x60] = (0x60).to_bytes(4, "little")
p = 0x60
are[p:p + 32] = b"x\0" + b"\0" * 30
are[p + 0x38:p + 0x40] = b"y\0" + b"\0" * 6
are[p + 0x40:p + 0x60] = b"z\0" + b"\0" * 30
are[p + 0x61] = 0
are[p + 0x20:p + 0x22] = (2).to_bytes(2, "little")
assert saidas(are) == [("x", "y", "z", False)]

# Flag true com outros bits setados (so bit 0 importa)
are = bytearray(200)
are[0x5A:0x5C] = (1).to_bytes(2, "little")
are[0x5C:0x60] = (0x60).to_bytes(4, "little")
p = 0x60
are[p:p + 32] = b"x\0" + b"\0" * 30
are[p + 0x38:p + 0x40] = b"y\0" + b"\0" * 6
are[p + 0x40:p + 0x60] = b"z\0" + b"\0" * 30
are[p + 0x61] = 5  # 0b0101, bit 0 = 1
are[p + 0x20:p + 0x22] = (2).to_bytes(2, "little")
assert saidas(are) == [("x", "y", "z", True)]

# Entrada com tipo 2 mas strings com null no meio (txt pega so ate o primeiro null)
are = bytearray(200)
are[0x5A:0x5C] = (1).to_bytes(2, "little")
are[0x5C:0x60] = (0x60).to_bytes(4, "little")
p = 0x60
are[p:p + 32] = b"pas\0sagem\0" + b"\0" * 20
are[p + 0x38:p + 0x40] = b"des\0tino\0" + b"\0" * 1
are[p + 0x40:p + 0x60] = b"ent\0rada\0" + b"\0" * 21
are[p + 0x61] = 1
are[p + 0x20:p + 0x22] = (2).to_bytes(2, "little")
assert saidas(are) == [("pas", "des", "ent", True)]

print("CERTO")

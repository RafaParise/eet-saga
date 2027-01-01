from funcao import pergaminhos

# Caso comum: pergaminho válido que conta (bit 18=0, bit 22=0)
b = bytearray(200)
b[0:4] = b"ITM "
b[0x1C:0x1E] = (11).to_bytes(2, "little")
b[0x1E:0x22] = (0).to_bytes(4, "little")  # quem = 0 (bit 18=0, bit 22=0)
b[0x72:0x76] = b"SPWI"
assert pergaminhos({"SCRL01": bytes(b)}) == (0, 1)

# Pergaminho válido que proíbe ladrão (bit 18=0, bit 22=1)
b2 = bytearray(200)
b2[0:4] = b"ITM "
b2[0x1C:0x1E] = (11).to_bytes(2, "little")
b2[0x1E:0x22] = (1 << 22).to_bytes(4, "little")  # bit 22 = 1
b2[0x72:0x76] = b"SPWI"
assert pergaminhos({"SCRL02": bytes(b2)}) == (1, 1)

# Pergaminho válido mas bit 18=1 (não conta em 'todos')
b3 = bytearray(200)
b3[0:4] = b"ITM "
b3[0x1C:0x1E] = (11).to_bytes(2, "little")
b3[0x1E:0x22] = (1 << 18).to_bytes(4, "little")  # bit 18 = 1
b3[0x72:0x76] = b"SPWI"
assert pergaminhos({"SCRL03": bytes(b3)}) == (0, 0)

# Dicionário vazio
assert pergaminhos({}) == (0, 0)

# Nome não começa com SCRL
b4 = bytearray(200)
b4[0:4] = b"ITM "
b4[0x1C:0x1E] = (11).to_bytes(2, "little")
b4[0x1E:0x22] = (0).to_bytes(4, "little")
b4[0x72:0x76] = b"SPWI"
assert pergaminhos({"POTN01": bytes(b4)}) == (0, 0)

# Nome exatamente "SCRL" (limite inferior)
b5 = bytearray(200)
b5[0:4] = b"ITM "
b5[0x1C:0x1E] = (11).to_bytes(2, "little")
b5[0x1E:0x22] = (0).to_bytes(4, "little")
b5[0x72:0x76] = b"SPWI"
assert pergaminhos({"SCRL": bytes(b5)}) == (0, 1)

# Nome "SCR" (um a menos que "SCRL")
b6 = bytearray(200)
b6[0:4] = b"ITM "
b6[0x1C:0x1E] = (11).to_bytes(2, "little")
b6[0x1E:0x22] = (0).to_bytes(4, "little")
b6[0x72:0x76] = b"SPWI"
assert pergaminhos({"SCR": bytes(b6)}) == (0, 0)

# Primeiros 4 bytes diferentes de "ITM "
b7 = bytearray(200)
b7[0:4] = b"XXX "
b7[0x1C:0x1E] = (11).to_bytes(2, "little")
b7[0x1E:0x22] = (0).to_bytes(4, "little")
b7[0x72:0x76] = b"SPWI"
assert pergaminhos({"SCRL04": bytes(b7)}) == (0, 0)

# Tipo em 0x1C = 10 (um a menos que 11)
b8 = bytearray(200)
b8[0:4] = b"ITM "
b8[0x1C:0x1E] = (10).to_bytes(2, "little")
b8[0x1E:0x22] = (0).to_bytes(4, "little")
b8[0x72:0x76] = b"SPWI"
assert pergaminhos({"SCRL05": bytes(b8)}) == (0, 0)

# Tipo em 0x1C = 12 (um a mais que 11)
b9 = bytearray(200)
b9[0:4] = b"ITM "
b9[0x1C:0x1E] = (12).to_bytes(2, "little")
b9[0x1E:0x22] = (0).to_bytes(4, "little")
b9[0x72:0x76] = b"SPWI"
assert pergaminhos({"SCRL06": bytes(b9)}) == (0, 0)

# SPWI ausente a partir de 0x72
b10 = bytearray(200)
b10[0:4] = b"ITM "
b10[0x1C:0x1E] = (11).to_bytes(2, "little")
b10[0x1E:0x22] = (0).to_bytes(4, "little")
# não põe SPWI em 0x72
assert pergaminhos({"SCRL07": bytes(b10)}) == (0, 0)

# SPWI em minúsculas (testa .upper())
b11 = bytearray(200)
b11[0:4] = b"ITM "
b11[0x1C:0x1E] = (11).to_bytes(2, "little")
b11[0x1E:0x22] = (0).to_bytes(4, "little")
b11[0x72:0x76] = b"spwi"
assert pergaminhos({"SCRL08": bytes(b11)}) == (0, 1)

# Nome em minúsculas (testa .upper())
b12 = bytearray(200)
b12[0:4] = b"ITM "
b12[0x1C:0x1E] = (11).to_bytes(2, "little")
b12[0x1E:0x22] = (0).to_bytes(4, "little")
b12[0x72:0x76] = b"SPWI"
assert pergaminhos({"scrl09": bytes(b12)}) == (0, 1)

# Múltiplos itens: um conta, outro proíbe, outro não conta (bit 18=1)
b13 = bytearray(200)
b13[0:4] = b"ITM "
b13[0x1C:0x1E] = (11).to_bytes(2, "little")
b13[0x1E:0x22] = (0).to_bytes(4, "little")
b13[0x72:0x76] = b"SPWI"

b14 = bytearray(200)
b14[0:4] = b"ITM "
b14[0x1C:0x1E] = (11).to_bytes(2, "little")
b14[0x1E:0x22] = (1 << 22).to_bytes(4, "little")
b14[0x72:0x76] = b"SPWI"

b15 = bytearray(200)
b15[0:4] = b"ITM "
b15[0x1C:0x1E] = (11).to_bytes(2, "little")
b15[0x1E:0x22] = (1 << 18).to_bytes(4, "little")
b15[0x72:0x76] = b"SPWI"

assert pergaminhos({"SCRL13": bytes(b13), "SCRL14": bytes(b14), "SCRL15": bytes(b15)}) == (1, 2)

print("CERTO")

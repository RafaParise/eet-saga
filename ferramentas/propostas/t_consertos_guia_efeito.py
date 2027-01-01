from funcao import efeito

# Caso comum: efeito encontrado
d = bytearray(200)
d[0x6A:0x6A+4] = (100).to_bytes(4, 'little')
d[100:102] = (123).to_bytes(2, 'little')
d[114:118] = (1000).to_bytes(4, 'little')
d[136:140] = (42).to_bytes(4, 'little')
d[140:144] = (5).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 123) == (1000, 42, 5)

# Offset aponta além dos dados (sem iteração)
d = bytearray(200)
d[0x6A:0x6A+4] = (500).to_bytes(4, 'little')
assert efeito(bytes(d), 123) is None

# Efeito não encontrado
d = bytearray(200)
d[0x6A:0x6A+4] = (100).to_bytes(4, 'little')
d[100:102] = (999).to_bytes(2, 'little')
assert efeito(bytes(d), 123) is None

# Limite: offset exatamente no último possível (len(d) - 48)
d = bytearray(200)
d[0x6A:0x6A+4] = (152).to_bytes(4, 'little')
d[152:154] = (123).to_bytes(2, 'little')
d[166:170] = (1000).to_bytes(4, 'little')
d[188:192] = (42).to_bytes(4, 'little')
d[192:196] = (5).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 123) == (1000, 42, 5)

# Limite: offset um a mais que o último possível (sem iteração)
d = bytearray(200)
d[0x6A:0x6A+4] = (153).to_bytes(4, 'little')
assert efeito(bytes(d), 123) is None

# Limite: offset um a menos que o último possível
d = bytearray(200)
d[0x6A:0x6A+4] = (151).to_bytes(4, 'little')
d[151:153] = (123).to_bytes(2, 'little')
d[165:169] = (1000).to_bytes(4, 'little')
d[187:191] = (42).to_bytes(4, 'little')
d[191:195] = (5).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 123) == (1000, 42, 5)

# Múltiplos efeitos, o primeiro casa
d = bytearray(300)
d[0x6A:0x6A+4] = (100).to_bytes(4, 'little')
d[100:102] = (123).to_bytes(2, 'little')
d[114:118] = (1000).to_bytes(4, 'little')
d[136:140] = (42).to_bytes(4, 'little')
d[140:144] = (5).to_bytes(4, 'little', signed=True)
d[148:150] = (123).to_bytes(2, 'little')
d[162:166] = (2000).to_bytes(4, 'little')
d[184:188] = (99).to_bytes(4, 'little')
d[188:192] = (10).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 123) == (1000, 42, 5)

# Múltiplos efeitos, o segundo casa
d = bytearray(300)
d[0x6A:0x6A+4] = (100).to_bytes(4, 'little')
d[100:102] = (999).to_bytes(2, 'little')
d[148:150] = (123).to_bytes(2, 'little')
d[162:166] = (2000).to_bytes(4, 'little')
d[184:188] = (99).to_bytes(4, 'little')
d[188:192] = (10).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 123) == (2000, 99, 10)

# Opcode 0 (limite inferior unsigned short)
d = bytearray(200)
d[0x6A:0x6A+4] = (100).to_bytes(4, 'little')
d[100:102] = (0).to_bytes(2, 'little')
d[114:118] = (1000).to_bytes(4, 'little')
d[136:140] = (42).to_bytes(4, 'little')
d[140:144] = (5).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 0) == (1000, 42, 5)

# Opcode 65535 (limite superior unsigned short)
d = bytearray(200)
d[0x6A:0x6A+4] = (100).to_bytes(4, 'little')
d[100:102] = (65535).to_bytes(2, 'little')
d[114:118] = (1000).to_bytes(4, 'little')
d[136:140] = (42).to_bytes(4, 'little')
d[140:144] = (5).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 65535) == (1000, 42, 5)

# Bonus negativo
d = bytearray(200)
d[0x6A:0x6A+4] = (100).to_bytes(4, 'little')
d[100:102] = (123).to_bytes(2, 'little')
d[114:118] = (1000).to_bytes(4, 'little')
d[136:140] = (42).to_bytes(4, 'little')
d[140:144] = (-5).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 123) == (1000, 42, -5)

# Tamanho mínimo para uma iteração (110 + 48 = 158 bytes)
d = bytearray(158)
d[0x6A:0x6A+4] = (110).to_bytes(4, 'little')
d[110:112] = (123).to_bytes(2, 'little')
d[124:128] = (1000).to_bytes(4, 'little')
d[146:150] = (42).to_bytes(4, 'little')
d[150:154] = (5).to_bytes(4, 'little', signed=True)
assert efeito(bytes(d), 123) == (1000, 42, 5)

print("CERTO")

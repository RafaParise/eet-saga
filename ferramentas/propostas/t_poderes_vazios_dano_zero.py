from funcao import dano_zero

# Caso comum: tem efeito vazio (0x0c00) com tipo sem cheio correspondente
b = bytearray(200)
b[0x6A:0x6E] = (120).to_bytes(4, "little")  # oe = 120
b[120:122] = b"\x0c\0"
b[124:128] = (0).to_bytes(4, "little")   # fixo = 0
b[128:132] = (0x10000).to_bytes(4, "little")  # tipo = 0x10000 (upper=1, lower=0)
b[148:152] = (0).to_bytes(4, "little")   # n = 0
b[152:156] = (0).to_bytes(4, "little")   # lados = 0
assert dano_zero(bytes(b)) is True

# Limite: len == 0x72 (114) - passa no check de tamanho, mas oe=0 fora do range
b = bytearray(114)
b[0x6A:0x6E] = (0).to_bytes(4, "little")
assert dano_zero(bytes(b)) is False

# Limite: len == 0x71 (113) - falha no check de tamanho
b = bytearray(113)
assert dano_zero(bytes(b)) is False

# Lista vazia: oe aponta para fim, nenhum efeito 0x0c00
b = bytearray(200)
b[0x6A:0x6E] = (180).to_bytes(4, "little")  # oe = 180
assert dano_zero(bytes(b)) is False

# Efeito 0x0c00 mas com fixo != 0 (entra em cheio)
b = bytearray(200)
b[0x6A:0x6E] = (120).to_bytes(4, "little")
b[120:122] = b"\x0c\0"
b[124:128] = (1).to_bytes(4, "little")   # fixo = 1
b[128:132] = (0x10000).to_bytes(4, "little")
b[148:152] = (0).to_bytes(4, "little")
b[152:156] = (0).to_bytes(4, "little")
assert dano_zero(bytes(b)) is False

# Efeito 0x0c00 com n e lados != 0 (entra em cheio)
b = bytearray(200)
b[0x6A:0x6E] = (120).to_bytes(4, "little")
b[120:122] = b"\x0c\0"
b[124:128] = (0).to_bytes(4, "little")
b[128:132] = (0x10000).to_bytes(4, "little")
b[148:152] = (5).to_bytes(4, "little")   # n = 5
b[152:156] = (6).to_bytes(4, "little")   # lados = 6
assert dano_zero(bytes(b)) is False

# Efeito 0x0c00 com tipo & 0xFFFF != 0 (entra em cheio)
b = bytearray(200)
b[0x6A:0x6E] = (120).to_bytes(4, "little")
b[120:122] = b"\x0c\0"
b[124:128] = (0).to_bytes(4, "little")
b[128:132] = (0x10001).to_bytes(4, "little")  # tipo lower 16 bits = 1
b[148:152] = (0).to_bytes(4, "little")
b[152:156] = (0).to_bytes(4, "little")
assert dano_zero(bytes(b)) is False

# Dois efeitos: um cheio (tipo 0x10000), um vazio (tipo 0x20000) -> True
b = bytearray(300)
b[0x6A:0x6E] = (120).to_bytes(4, "little")
# Efeito 1: cheio (fixo=1)
b[120:122] = b"\x0c\0"
b[124:128] = (1).to_bytes(4, "little")
b[128:132] = (0x10000).to_bytes(4, "little")
b[148:152] = (0).to_bytes(4, "little")
b[152:156] = (0).to_bytes(4, "little")
# Efeito 2: vazio (tipo 0x20000)
b[168:170] = b"\x0c\0"
b[172:176] = (0).to_bytes(4, "little")
b[176:180] = (0x20000).to_bytes(4, "little")
b[196:200] = (0).to_bytes(4, "little")
b[200:204] = (0).to_bytes(4, "little")
assert dano_zero(bytes(b)) is True

# Dois efeitos mesmo tipo upper: um cheio, um vazio -> False (cheio cobre)
b = bytearray(300)
b[0x6A:0x6E] = (120).to_bytes(4, "little")
# Efeito 1: cheio (tipo 0x10000, fixo=1)
b[120:122] = b"\x0c\0"
b[124:128] = (1).to_bytes(4, "little")
b[128:132] = (0x10000).to_bytes(4, "little")
b[148:152] = (0).to_bytes(4, "little")
b[152:156] = (0).to_bytes(4, "little")
# Efeito 2: vazio (tipo 0x10000 tambem)
b[168:170] = b"\x0c\0"
b[172:176] = (0).to_bytes(4, "little")
b[176:180] = (0x10000).to_bytes(4, "little")
b[196:200] = (0).to_bytes(4, "little")
b[200:204] = (0).to_bytes(4, "little")
assert dano_zero(bytes(b)) is False

# Efeito nao-0x0c00 e ignorado
b = bytearray(200)
b[0x6A:0x6E] = (120).to_bytes(4, "little")
b[120:122] = b"\x0d\0"  # nao e 0x0c00
b[124:128] = (0).to_bytes(4, "little")
b[128:132] = (0x10000).to_bytes(4, "little")
b[148:152] = (0).to_bytes(4, "little")
b[152:156] = (0).to_bytes(4, "little")
assert dano_zero(bytes(b)) is False

# oe no limite superior do range (len(b) - 48 = 152 para len=200)
b = bytearray(200)
b[0x6A:0x6E] = (152).to_bytes(4, "little")
b[152:154] = b"\x0c\0"
b[156:160] = (0).to_bytes(4, "little")
b[160:164] = (0x10000).to_bytes(4, "little")
b[180:184] = (0).to_bytes(4, "little")
b[184:188] = (0).to_bytes(4, "little")
assert dano_zero(bytes(b)) is True

# oe um a mais que o limite (loop nao roda)
b = bytearray(200)
b[0x6A:0x6E] = (153).to_bytes(4, "little")
b[153:155] = b"\x0c\0"
assert dano_zero(bytes(b)) is False

# Dois efeitos no range: oe=104 (104 e 152)
b = bytearray(200)
b[0x6A:0x6E] = (104).to_bytes(4, "little")
b[104:106] = b"\x0c\0"
b[108:112] = (0).to_bytes(4, "little")
b[112:116] = (0x10000).to_bytes(4, "little")
b[132:136] = (0).to_bytes(4, "little")
b[136:140] = (0).to_bytes(4, "little")
b[152:154] = b"\x0c\0"
b[156:160] = (0).to_bytes(4, "little")
b[160:164] = (0x20000).to_bytes(4, "little")
b[180:184] = (0).to_bytes(4, "little")
b[184:188] = (0).to_bytes(4, "little")
assert dano_zero(bytes(b)) is True

print("CERTO")

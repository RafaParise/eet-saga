from funcao import sem_desenho

# Caso comum: tamanho >= 0x300, verifica mascara e zeros nos intervalos
b = bytearray(0x300)
b[0x200:0x202] = b'\x30\x04'  # 0x0430 -> apos mascara ~0x430 = 0x0000
b[0x208:0x210] = b'\x11' * 8
b[0x212:0x216] = b'\x22' * 4
b[0x217:0x224] = b'\x33' * 13
r = sem_desenho(b)
assert r[0x200:0x202] == b'\x00\x00'
assert r[0x208:0x210] == b'\x00' * 8
assert r[0x212:0x216] == b'\x00' * 4
assert r[0x217:0x224] == b'\x00' * 13

# Limite exato: len == 0x300 (entra no if)
b = bytearray(0x300)
b[0x200:0x202] = b'\x30\x04'
r = sem_desenho(b)
assert r[0x200:0x202] == b'\x00\x00'

# Um a menos: len == 0x2FF (nao entra no if, retorna igual)
b = bytearray(0x2FF)
b[0x200:0x202] = b'\x30\x04'
r = sem_desenho(b)
assert r[0x200:0x202] == b'\x30\x04'

# Um a mais: len == 0x301 (entra no if)
b = bytearray(0x301)
b[0x200:0x202] = b'\x30\x04'
r = sem_desenho(b)
assert r[0x200:0x202] == b'\x00\x00'

# Bytes vazio
assert sem_desenho(b'') == b''

# Lista vazia (bytearray vazio)
assert sem_desenho(bytearray()) == b''

# Mascara so limpa bits 0x400, 0x20, 0x10; outros bits ficam
b = bytearray(0x300)
b[0x200:0x202] = b'\xFF\x0F'  # 0x0FFF -> apos ~0x430 = 0x0BCF
r = sem_desenho(b)
assert r[0x200:0x202] == b'\xCF\x0B'

# Fora dos intervalos nao muda
b = bytearray(0x300)
b[0x100:0x110] = b'\xAA' * 16
r = sem_desenho(b)
assert r[0x100:0x110] == b'\xAA' * 16

print("CERTO")

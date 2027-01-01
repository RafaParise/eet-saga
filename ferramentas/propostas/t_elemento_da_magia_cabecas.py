from funcao import cabecas

# Caso comum: dados válidos com 2 cabeçalhos
# o=0x72 (114), n=2, f=0x100 (256)
# Cabeçalho 1 em 0x72: q=1, i=0, valor em 0x26=10
# Cabeçalho 2 em 0x9A: q=2, i=1, valor em 0x26=20
# Dados em f=0x100: 3 blocos de 48 bytes
d = bytearray(0x100 + 3 * 48)
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (2).to_bytes(2, 'little') + (0x100).to_bytes(4, 'little')
# Cabeçalho 1 (offset 0x72)
d[0x72+0x1E:0x72+0x20] = (1).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d[0x72+0x26:0x72+0x28] = (10).to_bytes(2, 'little')
# Cabeçalho 2 (offset 0x9A = 0x72 + 40)
d[0x9A+0x1E:0x9A+0x20] = (2).to_bytes(2, 'little') + (1).to_bytes(2, 'little')
d[0x9A+0x26:0x9A+0x28] = (20).to_bytes(2, 'little')
# Dados: 3 blocos de 48 bytes
for k in range(3):
    d[0x100 + 48*k:0x100 + 48*k + 48] = bytes([k]) * 48
r = cabecas(bytes(d))
assert r == [(10, [bytes([0])*48]), (20, [bytes([1])*48, bytes([2])*48])]

# Lista vazia: len < 0x72
assert cabecas(b"") == []
assert cabecas(b"x" * 0x71) == []

# Limite exato: len == 0x72 (114) - deve ler o cabeçalho principal
d = bytearray(0x72)
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (0).to_bytes(4, 'little')
assert cabecas(bytes(d)) == []

# Um a menos que o limite: len == 0x71
assert cabecas(b"x" * 0x71) == []

# Um a mais que o limite: len == 0x73 com n=0
d = bytearray(0x73)
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (0).to_bytes(4, 'little')
assert cabecas(bytes(d)) == []

# n=0 (sem cabeçalhos)
d = bytearray(0x72)
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (0x100).to_bytes(4, 'little')
assert cabecas(bytes(d)) == []

# n=1, mas o cabeçalho não cabe (h+40 > len)
d = bytearray(0x72 + 20)  # só 20 bytes do cabeçalho
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x100).to_bytes(4, 'little')
assert cabecas(bytes(d)) == []

# n=1, cabeçalho cabe exatamente (h+40 == len)
# f deve estar dentro do buffer
d = bytearray(0x100 + 48)  # buffer grande o suficiente para f=0x100 + 48
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x100).to_bytes(4, 'little')
d[0x72+0x1E:0x72+0x20] = (1).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d[0x72+0x26:0x72+0x28] = (5).to_bytes(2, 'little')
d[0x100:0x100+48] = b"X" * 48
r = cabecas(bytes(d))
assert r == [(5, [b"X" * 48])]

# q=0 (sem blocos de dados)
d = bytearray(0x100 + 48)
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x100).to_bytes(4, 'little')
d[0x72+0x1E:0x72+0x20] = (0).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d[0x72+0x26:0x72+0x28] = (7).to_bytes(2, 'little')
r = cabecas(bytes(d))
assert r == [(7, [])]

# i > 0 (índice inicial não zero)
d = bytearray(0x100 + 48 * 2)
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x100).to_bytes(4, 'little')
d[0x72+0x1E:0x72+0x20] = (1).to_bytes(2, 'little') + (1).to_bytes(2, 'little')
d[0x72+0x26:0x72+0x28] = (9).to_bytes(2, 'little')
d[0x100:0x100+48] = b"IGNORADO" + b"\x00" * 40
d[0x100+48:0x100+96] = b"BLOCO1" + b"\x00" * 42
r = cabecas(bytes(d))
assert r == [(9, [b"BLOCO1" + b"\x00" * 42])]

# Múltiplos cabeçalhos com q e i variados
d = bytearray(0x100 + 48 * 4)
d[0x64:0x64+8] = (0x72).to_bytes(4, 'little') + (2).to_bytes(2, 'little') + (0x100).to_bytes(4, 'little')
# Cabeçalho 1
d[0x72+0x1E:0x72+0x20] = (2).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d[0x72+0x26:0x72+0x28] = (11).to_bytes(2, 'little')
# Cabeçalho 2
d[0x9A+0x1E:0x9A+0x20] = (2).to_bytes(2, 'little') + (2).to_bytes(2, 'little')
d[0x9A+0x26:0x9A+0x28] = (22).to_bytes(2, 'little')
for k in range(4):
    d[0x100 + 48*k:0x100 + 48*k + 48] = bytes([k+10]) * 48
r = cabecas(bytes(d))
assert r == [(11, [bytes([10])*48, bytes([11])*48]), (22, [bytes([12])*48, bytes([13])*48])]

print("CERTO")

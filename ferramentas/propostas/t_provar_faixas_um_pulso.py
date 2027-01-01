from funcao import um_pulso

# Caso comum: 3 entradas, h aponta logo após o cabeçalho
d = bytearray(300)
d[0x64:0x68] = (0x6A).to_bytes(4, "little")
d[0x68:0x6A] = (3).to_bytes(2, "little")
r = um_pulso(d)
assert r[0x6A + 0x0C] == 1
assert r[0x6A + 0x26:0x6A + 0x28] == b"\x01\x00"
assert r[0x6A + 40 + 0x0C] == 1
assert r[0x6A + 40 + 0x26:0x6A + 40 + 0x28] == b"\x01\x00"
assert r[0x6A + 80 + 0x0C] == 1
assert r[0x6A + 80 + 0x26:0x6A + 80 + 0x28] == b"\x01\x00"

# Lista vazia: n = 0, nada muda
d = bytearray(200)
d[0x64:0x68] = (0x6A).to_bytes(4, "little")
d[0x68:0x6A] = (0).to_bytes(2, "little")
r = um_pulso(d)
assert r[0x6A + 0x0C] == 0
assert r[0x6A + 0x26:0x6A + 0x28] == b"\x00\x00"

# Limite inferior de n: n = 1 (um a mais que vazio)
d = bytearray(200)
d[0x64:0x68] = (0x6A).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
r = um_pulso(d)
assert r[0x6A + 0x0C] == 1
assert r[0x6A + 0x26:0x6A + 0x28] == b"\x01\x00"

# Limite de h no início do buffer: h = 0x64 (mesmo offset do cabeçalho)
d = bytearray(200)
d[0x64:0x68] = (0x64).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
r = um_pulso(d)
assert r[0x64 + 0x0C] == 1
assert r[0x64 + 0x26:0x64 + 0x28] == b"\x01\x00"

# h aponta para o último byte possível antes do fim (h + 0x26 + 2 == len)
d = bytearray(150)
h_val = 150 - 0x26 - 2
d[0x64:0x68] = (h_val).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
r = um_pulso(d)
assert r[h_val + 0x0C] == 1
assert r[h_val + 0x26:h_val + 0x28] == b"\x01\x00"

# Entrada única no meio do buffer
d = bytearray(200)
d[0x64:0x68] = (100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
r = um_pulso(d)
assert r[100 + 0x0C] == 1
assert r[100 + 0x26:100 + 0x28] == b"\x01\x00"

print("CERTO")

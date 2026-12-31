from funcao import demorada

# Caso comum: n=1, demora no meio do range
d = bytearray(300)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
r = demorada(bytes(d), 1000)
assert r[0x112:0x114] == (1000).to_bytes(2, "little")
assert r[0x11E:0x120] == (0).to_bytes(2, "little")
assert r[0x126:0x128] == (1).to_bytes(2, "little")

# n=0: lista vazia, loop não roda, retorna bytes original
d = bytearray(300)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (0).to_bytes(2, "little")
r = demorada(bytes(d), 999)
assert r == bytes(d)

# n=2: múltiplas iterações
d = bytearray(350)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (2).to_bytes(2, "little")
r = demorada(bytes(d), 500)
assert r[0x112:0x114] == (500).to_bytes(2, "little")
assert r[0x11E:0x120] == (0).to_bytes(2, "little")
assert r[0x126:0x128] == (1).to_bytes(2, "little")
assert r[0x13A:0x13C] == (500).to_bytes(2, "little")  # 0x100 + 40*1 + 0x12
assert r[0x146:0x148] == (0).to_bytes(2, "little")    # 0x100 + 40*1 + 0x1E
assert r[0x14E:0x150] == (1).to_bytes(2, "little")    # 0x100 + 40*1 + 0x26

# Limite inferior de demora: 0
d = bytearray(300)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
r = demorada(bytes(d), 0)
assert r[0x112:0x114] == (0).to_bytes(2, "little")

# Limite superior de demora: 65535 (max uint16)
d = bytearray(300)
d[0x64:0x68] = (0x100).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
r = demorada(bytes(d), 65535)
assert r[0x112:0x114] == (65535).to_bytes(2, "little")

# Offset o diferente de 0x100
d = bytearray(600)
d[0x64:0x68] = (0x200).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
r = demorada(bytes(d), 123)
assert r[0x212:0x214] == (123).to_bytes(2, "little")
assert r[0x21E:0x220] == (0).to_bytes(2, "little")
assert r[0x226:0x228] == (1).to_bytes(2, "little")

# n no limite do uint16: 65535 (só testa que não estoura o loop; usa buffer grande)
# Comentado: buffer precisaria de ~2.6 MB; o teste de n=2 já cobre o loop

print("CERTO")

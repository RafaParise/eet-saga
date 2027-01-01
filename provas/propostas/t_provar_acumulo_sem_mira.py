from funcao import sem_mira

# Caso comum: n=3, o=0x100, buffer grande o suficiente
buf = bytearray(400)
buf[0x64:0x64+4] = (0x100).to_bytes(4, "little")
buf[0x68:0x68+2] = (3).to_bytes(2, "little")
r = sem_mira(bytes(buf))
assert r[0x100+0x26:0x100+0x26+2] == (1).to_bytes(2, "little")
assert r[0x100+40+0x26:0x100+40+0x26+2] == (1).to_bytes(2, "little")
assert r[0x100+80+0x26:0x100+80+0x26+2] == (1).to_bytes(2, "little")

# Lista vazia: n=0, nada escrito
buf2 = bytearray(200)
buf2[0x64:0x64+4] = (50).to_bytes(4, "little")
buf2[0x68:0x68+2] = (0).to_bytes(2, "little")
r2 = sem_mira(bytes(buf2))
assert r2 == bytes(buf2)

# Limite n=1 (um a menos que 2)
buf3 = bytearray(300)
buf3[0x64:0x64+4] = (200).to_bytes(4, "little")
buf3[0x68:0x68+2] = (1).to_bytes(2, "little")
r3 = sem_mira(bytes(buf3))
assert r3[200+0x26:200+0x26+2] == (1).to_bytes(2, "little")

# Limite n=2 (um a mais que 1)
buf4 = bytearray(350)
buf4[0x64:0x64+4] = (200).to_bytes(4, "little")
buf4[0x68:0x68+2] = (2).to_bytes(2, "little")
r4 = sem_mira(bytes(buf4))
assert r4[200+0x26:200+0x26+2] == (1).to_bytes(2, "little")
assert r4[200+40+0x26:200+40+0x26+2] == (1).to_bytes(2, "little")

# o=0 (escrita no início do buffer)
buf5 = bytearray(200)
buf5[0x64:0x64+4] = (0).to_bytes(4, "little")
buf5[0x68:0x68+2] = (2).to_bytes(2, "little")
r5 = sem_mira(bytes(buf5))
assert r5[0x26:0x26+2] == (1).to_bytes(2, "little")
assert r5[40+0x26:40+0x26+2] == (1).to_bytes(2, "little")

# Retorna bytes, não bytearray
assert isinstance(r, bytes)

# Original não modificado (bytearray cria cópia)
orig = bytes(buf)
assert buf == orig

print("CERTO")

from funcao import magia_de_um_efeito

# molde minimo valido: 112 bytes, h=0x20 (32) em 0x64, o=0x40 (64) em 0x6A
molde = bytearray(112)
molde[0x64:0x68] = (0x20).to_bytes(4, "little")
molde[0x6A:0x6E] = (0x40).to_bytes(4, "little")

# caso comum: prazo None
r = magia_de_um_efeito(molde, 1, 2, 3)
assert len(r) == 0x40 + 48
assert r[0x20 + 0x1E:0x20 + 0x20] == b"\x01\x00"
assert r[0x40:0x42] == (1).to_bytes(2, "little")  # op
assert r[0x42] == 1
assert r[0x43] == 0
assert r[0x44:0x48] == (2).to_bytes(4, "little", signed=True)  # p1
assert r[0x48:0x4C] == (3).to_bytes(4, "little")  # p2
assert r[0x4C] == 1  # prazo None -> 1
assert r[0x4D] == 0
assert r[0x4E:0x52] == (0).to_bytes(4, "little")  # prazo or 0
assert r[0x52] == 100
assert r[0x53] == 0

# prazo = 0 (falso, mas nao None)
r = magia_de_um_efeito(molde, 5, 10, 20, prazo=0)
assert r[0x4C] == 0  # prazo nao None -> 0
assert r[0x4E:0x52] == (0).to_bytes(4, "little")

# prazo positivo
r = magia_de_um_efeito(molde, 9, -5, 100, prazo=12345)
assert r[0x4C] == 0
assert r[0x4E:0x52] == (12345).to_bytes(4, "little")

# limites de p1 (signed 32-bit)
r = magia_de_um_efeito(molde, 1, -2147483648, 0)
assert r[0x44:0x48] == (-2147483648).to_bytes(4, "little", signed=True)
r = magia_de_um_efeito(molde, 1, 2147483647, 0)
assert r[0x44:0x48] == (2147483647).to_bytes(4, "little", signed=True)

# limites de p2 (unsigned 32-bit)
r = magia_de_um_efeito(molde, 1, 0, 0)
assert r[0x48:0x4C] == (0).to_bytes(4, "little")
r = magia_de_um_efeito(molde, 1, 0, 4294967295)
assert r[0x48:0x4C] == (4294967295).to_bytes(4, "little")

# op limites (unsigned 16-bit)
r = magia_de_um_efeito(molde, 0, 0, 0)
assert r[0x40:0x42] == (0).to_bytes(2, "little")
r = magia_de_um_efeito(molde, 65535, 0, 0)
assert r[0x40:0x42] == (65535).to_bytes(2, "little")

print("CERTO")

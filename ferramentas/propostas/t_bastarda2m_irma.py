from funcao import irma

# Caso comum: golpes com n=2, b[h]==1, velocidade no meio (8 -> 10)
b = bytearray(400)
b[0x64:0x68] = (0x100).to_bytes(4, "little")  # offset
b[0x68:0x6A] = (2).to_bytes(2, "little")      # count
b[0x18:0x1C] = (0).to_bytes(4, "little")      # flag inicial
b[0x100] = 1                                   # golpe 1: b[h]==1
b[0x100 + 0x12] = 8                            # velocidade 8
b[0x100 + 0x38] = 1                            # golpe 2: b[h]==1
b[0x100 + 0x38 + 0x12] = 5                     # velocidade 5
r = irma(bytes(b))
assert r[0x18:0x1C] == (2).to_bytes(4, "little")  # flag | 2
assert r[0x22:0x24] == b"S2"                      # marca S2
assert r[0x100 + 0x12] == 10                      # 8+2=10 (teto)
assert r[0x100 + 0x2C:0x100 + 0x32] == b"\x30\x00\x20\x00\x14\x00"  # GOLPES
assert r[0x100 + 0x38 + 0x12] == 7                # 5+2=7
assert r[0x100 + 0x38 + 0x2C:0x100 + 0x38 + 0x32] == b"\x30\x00\x20\x00\x14\x00"

# Lista vazia: n=0 em golpes -> loop nao executa
b = bytearray(200)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (0).to_bytes(2, "little")
b[0x18:0x1C] = (5).to_bytes(4, "little")
r = irma(bytes(b))
assert r[0x18:0x1C] == (7).to_bytes(4, "little")  # 5|2=7
assert r[0x22:0x24] == b"S2"

# b[h] != 1: if nao entra, velocidade e GOLPES nao mudam
b = bytearray(400)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x18:0x1C] = (0).to_bytes(4, "little")
b[0x100] = 2                                   # b[h] != 1
b[0x100 + 0x12] = 3
r = irma(bytes(b))
assert r[0x100 + 0x12] == 3                    # inalterado
assert r[0x100 + 0x2C:0x100 + 0x32] == b"\x00\x00\x00\x00\x00\x00"  # GOLPES nao escrito

# Limite velocidade: 8 -> 10 (exato no teto)
b = bytearray(400)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x18:0x1C] = (0).to_bytes(4, "little")
b[0x100] = 1
b[0x100 + 0x12] = 8
r = irma(bytes(b))
assert r[0x100 + 0x12] == 10

# Limite velocidade: 9 -> 10 (um a mais, teto)
b = bytearray(400)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x18:0x1C] = (0).to_bytes(4, "little")
b[0x100] = 1
b[0x100 + 0x12] = 9
r = irma(bytes(b))
assert r[0x100 + 0x12] == 10

# Limite velocidade: 7 -> 9 (um a menos do teto)
b = bytearray(400)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x18:0x1C] = (0).to_bytes(4, "little")
b[0x100] = 1
b[0x100 + 0x12] = 7
r = irma(bytes(b))
assert r[0x100 + 0x12] == 9

# Flag ja tem bit 2: OR nao dobra
b = bytearray(200)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (0).to_bytes(2, "little")
b[0x18:0x1C] = (2).to_bytes(4, "little")  # ja tem bit 2
r = irma(bytes(b))
assert r[0x18:0x1C] == (2).to_bytes(4, "little")

# Varios golpes: so os com b[h]==1 recebem bonus e GOLPES
b = bytearray(500)
b[0x64:0x68] = (0x100).to_bytes(4, "little")
b[0x68:0x6A] = (3).to_bytes(2, "little")
b[0x18:0x1C] = (0).to_bytes(4, "little")
b[0x100] = 1; b[0x100 + 0x12] = 1
b[0x100 + 0x38] = 0; b[0x100 + 0x38 + 0x12] = 1  # nao entra
b[0x100 + 0x70] = 1; b[0x100 + 0x70 + 0x12] = 2
r = irma(bytes(b))
assert r[0x100 + 0x12] == 3
assert r[0x100 + 0x2C:0x100 + 0x32] == b"\x30\x00\x20\x00\x14\x00"
assert r[0x100 + 0x38 + 0x12] == 1  # inalterado
assert r[0x100 + 0x70 + 0x12] == 4
assert r[0x100 + 0x70 + 0x2C:0x100 + 0x70 + 0x32] == b"\x30\x00\x20\x00\x14\x00"

print("CERTO")

from funcao import conversa

# Caso comum: valor padrão
r = conversa()
assert len(r) == 116
assert r[:8] == b"DLG V1.0"
# Verifica os 11 primeiros uint32 (após header) - little endian
# 1, 0x34, 1, 0x44, 0x64, 1, 0x6C, 0, 0x6C, 0, 0
assert r[8:12] == (1).to_bytes(4, "little")
assert r[12:16] == (0x34).to_bytes(4, "little")
assert r[16:20] == (1).to_bytes(4, "little")
assert r[20:24] == (0x44).to_bytes(4, "little")
assert r[24:28] == (0x64).to_bytes(4, "little")
assert r[28:32] == (1).to_bytes(4, "little")
assert r[32:36] == (0x6C).to_bytes(4, "little")
assert r[36:40] == (0).to_bytes(4, "little")
assert r[40:44] == (0x6C).to_bytes(4, "little")
assert r[44:48] == (0).to_bytes(4, "little")
assert r[48:52] == (0).to_bytes(4, "little")
# Verifica os 4 uint32 seguintes (fala, 0, 1, 0)
assert r[52:56] == (220543).to_bytes(4, "little")
assert r[56:60] == (0).to_bytes(4, "little")
assert r[60:64] == (1).to_bytes(4, "little")
assert r[64:68] == (0).to_bytes(4, "little")
# Verifica os 5 uint32 + 8s + uint32
# 1|8 (tem texto e encerra), a propria fala como resposta, 0xFFFFFFFF, 0, 0, 8s (zeros), 0
assert r[68:72] == (9).to_bytes(4, "little")
assert r[72:76] == (220543).to_bytes(4, "little")
assert r[76:80] == (0xFFFFFFFF).to_bytes(4, "little", signed=False)
assert r[80:84] == (0).to_bytes(4, "little")
assert r[84:88] == (0).to_bytes(4, "little")
assert r[88:96] == b"\x00" * 8
assert r[96:100] == (0).to_bytes(4, "little")
# Verifica os 2 uint32 finais + se
assert r[100:104] == (0x6C).to_bytes(4, "little")
assert r[104:108] == (8).to_bytes(4, "little")
assert r[108:] == b"True()\r\n"

# fala = 0
r = conversa(0)
assert r[52:56] == (0).to_bytes(4, "little")

# fala = 1
r = conversa(1)
assert r[52:56] == (1).to_bytes(4, "little")

# fala = 2**32 - 1 (max uint32)
r = conversa(0xFFFFFFFF)
assert r[52:56] == (0xFFFFFFFF).to_bytes(4, "little", signed=False)

# fala = 2**31 (limite signed)
r = conversa(0x80000000)
assert r[52:56] == (0x80000000).to_bytes(4, "little", signed=False)

# fala = 220542 (um a menos que padrão)
r = conversa(220542)
assert r[52:56] == (220542).to_bytes(4, "little")

# fala = 220544 (um a mais que padrão)
r = conversa(220544)
assert r[52:56] == (220544).to_bytes(4, "little")

# fala = 0x34 (igual a estado)
r = conversa(0x34)
assert r[52:56] == (0x34).to_bytes(4, "little")

# fala = 0x44 (igual a saida)
r = conversa(0x44)
assert r[52:56] == (0x44).to_bytes(4, "little")

# fala = 0x64 (igual a gatilho)
r = conversa(0x64)
assert r[52:56] == (0x64).to_bytes(4, "little")

# fala = 0x6C (igual a texto)
r = conversa(0x6C)
assert r[52:56] == (0x6C).to_bytes(4, "little")

print("CERTO")

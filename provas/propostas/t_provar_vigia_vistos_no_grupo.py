from funcao import vistos_no_grupo

# Caso comum: n=2, primeiro heroi, segundo com nome (sem overlap)
# o=0x1000, n=2. Entradas em 0x1000 e 0x1000+352=0x1160. Headers em 0x1004 e 0x1164.
# Dados do primeiro em 0x2000, do segundo em 0x3000.
gam = bytearray(0x4000)
gam[0x20:0x28] = (0x1000).to_bytes(4, "little") + (2).to_bytes(4, "little")
gam[0x1004:0x100C] = (0x2000).to_bytes(4, "little") + (0x300).to_bytes(4, "little")
gam[0x2000:0x2300] = b"H" * 0x300
gam[0x1164:0x116C] = (0x3000).to_bytes(4, "little") + (0x2A0 + 32).to_bytes(4, "little")
gam[0x3000+0x280:0x3000+0x2A0] = b"Minsc\0" + b"\0" * 27
gam[0x1000 + 0x24:0x1000 + 0x28] = (10).to_bytes(2, "little") + (20).to_bytes(2, "little")
gam[0x1000 + 0x20:0x1000 + 0x24] = (30).to_bytes(2, "little") + (40).to_bytes(2, "little")
out, canto, lugar = vistos_no_grupo(bytes(gam))
assert out["heroi"] == b"H" * 0x300
assert out["minsc"] == gam[0x3000:0x3000+0x2A0+32]
assert canto == (10, 20)
assert lugar == (30, 40)

# n=1: so o heroi
gam = bytearray(0x2000)
gam[0x20:0x28] = (0x1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
gam[0x1004:0x100C] = (0x2000).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
gam[0x2000:0x2100] = b"SOLO"
gam[0x1000 + 0x24:0x1000 + 0x28] = (5).to_bytes(2, "little") + (6).to_bytes(2, "little")
gam[0x1000 + 0x20:0x1000 + 0x24] = (7).to_bytes(2, "little") + (8).to_bytes(2, "little")
out, canto, lugar = vistos_no_grupo(bytes(gam))
assert list(out.keys()) == ["heroi"]
assert out["heroi"] == b"SOLO"
assert canto == (5, 6)
assert lugar == (7, 8)

# n=0: dicionario vazio, mas offsets lidos
gam = bytearray(0x2000)
gam[0x20:0x28] = (0x1000).to_bytes(4, "little") + (0).to_bytes(4, "little")
gam[0x1000 + 0x24:0x1000 + 0x28] = (1).to_bytes(2, "little") + (2).to_bytes(2, "little")
gam[0x1000 + 0x20:0x1000 + 0x24] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little")
out, canto, lugar = vistos_no_grupo(bytes(gam))
assert out == {}
assert canto == (1, 2)
assert lugar == (3, 4)

# Limite: nome exatamente 32 bytes (sem \0 no meio)
gam = bytearray(0x4000)
gam[0x20:0x28] = (0x1000).to_bytes(4, "little") + (2).to_bytes(4, "little")
gam[0x1004:0x100C] = (0x2000).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
gam[0x2000:0x2100] = b"H"
gam[0x1164:0x116C] = (0x3000).to_bytes(4, "little") + (0x2A0 + 32).to_bytes(4, "little")
gam[0x3000+0x280:0x3000+0x2A0] = b"ABCDEFGHIJKLMNOPABCDEFGHIJKLMNOP"
gam[0x1000 + 0x24:0x1000 + 0x28] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
gam[0x1000 + 0x20:0x1000 + 0x24] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
out, _, _ = vistos_no_grupo(bytes(gam))
assert "abcdefghijklmnopabcdefghijklmnop" in out

# Limite: nome com \0 no byte 16 (corta no primeiro \0)
gam = bytearray(0x4000)
gam[0x20:0x28] = (0x1000).to_bytes(4, "little") + (2).to_bytes(4, "little")
gam[0x1004:0x100C] = (0x2000).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
gam[0x2000:0x2100] = b"H"
gam[0x1164:0x116C] = (0x3000).to_bytes(4, "little") + (0x2A0 + 32).to_bytes(4, "little")
gam[0x3000+0x280:0x3000+0x2A0] = b"Jaheira\0resto\0" + b"\0" * 22
gam[0x1000 + 0x24:0x1000 + 0x28] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
gam[0x1000 + 0x20:0x1000 + 0x24] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
out, _, _ = vistos_no_grupo(bytes(gam))
assert "jaheira" in out
assert out["jaheira"] == gam[0x3000:0x3000+0x2A0+32]

# tam < 0x2A0: fatia 0x280:0x2A0 volta vazio -> chave "" (comportamento atual)
gam = bytearray(0x4000)
gam[0x20:0x28] = (0x1000).to_bytes(4, "little") + (2).to_bytes(4, "little")
gam[0x1004:0x100C] = (0x2000).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
gam[0x2000:0x2100] = b"H"
gam[0x1164:0x116C] = (0x3000).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
gam[0x3000:0x3100] = b"Y" * 0x100
gam[0x1000 + 0x24:0x1000 + 0x28] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
gam[0x1000 + 0x20:0x1000 + 0x24] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
out, _, _ = vistos_no_grupo(bytes(gam))
assert "" in out
assert out[""] == b"Y" * 0x100

# n=3: tres entradas, chaves distintas
gam = bytearray(0x5000)
gam[0x20:0x28] = (0x1000).to_bytes(4, "little") + (3).to_bytes(4, "little")
gam[0x1004:0x100C] = (0x2000).to_bytes(4, "little") + (0x100).to_bytes(4, "little")
gam[0x2000:0x2100] = b"H"
gam[0x1164:0x116C] = (0x3000).to_bytes(4, "little") + (0x2A0 + 32).to_bytes(4, "little")
gam[0x3000+0x280:0x3000+0x2A0] = b"Khalid\0" + b"\0" * 26
gam[0x12C4:0x12CC] = (0x4000).to_bytes(4, "little") + (0x2A0 + 32).to_bytes(4, "little")
gam[0x4000+0x280:0x4000+0x2A0] = b"Dynaheir\0" + b"\0" * 24
gam[0x1000 + 0x24:0x1000 + 0x28] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
gam[0x1000 + 0x20:0x1000 + 0x24] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
out, _, _ = vistos_no_grupo(bytes(gam))
assert set(out.keys()) == {"heroi", "khalid", "dynaheir"}

print("CERTO")

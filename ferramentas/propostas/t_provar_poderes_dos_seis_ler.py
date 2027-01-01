from funcao import ler

# Caso comum: uma ficha válida com 1 efeito, 1 magia conhecida, 1 magia pronta
buf = bytearray(1300)
# 0x2C4: offset efeitos (o=0x300), quantidade (n=1)
buf[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
buf[0x2C8:0x2CC] = (1).to_bytes(4, "little")
# Efeito em 0x300 (264 bytes)
# z+8: uint32 (op)
buf[0x308:0x30C] = (123).to_bytes(4, "little")
# z+0x14: int32 (p1), uint32 (p2)
buf[0x314:0x318] = (10).to_bytes(4, "little", signed=True)
buf[0x318:0x31C] = (20).to_bytes(4, "little")
# z+0x28: 8 bytes recurso
buf[0x328:0x330] = b"RECURSO\0"
# z+0x8C: 8 bytes fonte
buf[0x38C:0x394] = b"FONTE\0\0\0"
# z+0xA0: 32 bytes (nome do efeito)
buf[0x3A0:0x3C0] = b"EFEITO_TESTE\0" + b"\0" * 18
# 0x2A0: ko, kn, _, _, mo, mn
buf[0x2A0:0x2A4] = (0x400).to_bytes(4, "little")  # ko
buf[0x2A4:0x2A8] = (1).to_bytes(4, "little")       # kn
buf[0x2A8:0x2B0] = b"\0" * 8                        # _, _
buf[0x2B0:0x2B4] = (0x500).to_bytes(4, "little")  # mo
buf[0x2B4:0x2B8] = (1).to_bytes(4, "little")       # mn
# Magia conhecida em 0x400: 8 bytes nome
buf[0x400:0x408] = b"MAGIA_1\0"
# Magia pronta em 0x500: 8 bytes nome + uint32 flags (bit 0 = 1)
buf[0x500:0x508] = b"PRONTA_1\0"
buf[0x508:0x50C] = (1).to_bytes(4, "little")
# 0x24: vida (int16)
buf[0x24:0x26] = (50).to_bytes(2, "little", signed=True)
# 0x274: spec (byte)
buf[0x274] = 5
# 0x234: nivel (byte)
buf[0x234] = 10
# 0x20: estado (uint32)
buf[0x20:0x24] = (0x80000000).to_bytes(4, "little")
# 0x23D: con (byte)
buf[0x23D] = 16
# 0x273: classe (byte)
buf[0x273] = 3

r = ler(bytes(buf))
assert r["efs"] == [(123, 10, 20, "RECURSO", "FONTE", "EFEITO_TESTE")]
assert r["vida"] == 50
assert r["sabe"] == ["MAGIA_1"]
assert r["pronto"] == ["PRONTA_1"]
assert r["spec"] == 5
assert r["nivel"] == 10
assert r["estado"] == 0x80000000
assert r["con"] == 16
assert r["classe"] == 3

# Lista vazia de efeitos (n=0)
buf2 = bytearray(800)
buf2[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
buf2[0x2C8:0x2CC] = (0).to_bytes(4, "little")
buf2[0x2A0:0x2A4] = (0x400).to_bytes(4, "little")
buf2[0x2A4:0x2A8] = (0).to_bytes(4, "little")
buf2[0x2B0:0x2B4] = (0x500).to_bytes(4, "little")
buf2[0x2B4:0x2B8] = (0).to_bytes(4, "little")
buf2[0x24:0x26] = (0).to_bytes(2, "little", signed=True)
buf2[0x274] = 0
buf2[0x234] = 1
buf2[0x20:0x24] = (0).to_bytes(4, "little")
buf2[0x23D] = 10
buf2[0x273] = 1
r2 = ler(bytes(buf2))
assert r2["efs"] == []
assert r2["sabe"] == []
assert r2["pronto"] == []

# Texto vazio nas strings (apenas \0)
buf3 = bytearray(1300)
buf3[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
buf3[0x2C8:0x2CC] = (1).to_bytes(4, "little")
buf3[0x308:0x30C] = (1).to_bytes(4, "little")
buf3[0x314:0x318] = (0).to_bytes(4, "little", signed=True)
buf3[0x318:0x31C] = (0).to_bytes(4, "little")
buf3[0x328:0x330] = b"\0" * 8
buf3[0x38C:0x394] = b"\0" * 8
buf3[0x3A0:0x3C0] = b"\0" * 32
buf3[0x2A0:0x2A4] = (0x400).to_bytes(4, "little")
buf3[0x2A4:0x2A8] = (1).to_bytes(4, "little")
buf3[0x2B0:0x2B4] = (0x500).to_bytes(4, "little")
buf3[0x2B4:0x2B8] = (1).to_bytes(4, "little")
buf3[0x400:0x408] = b"\0" * 8
buf3[0x500:0x508] = b"\0" * 8
buf3[0x508:0x50C] = (1).to_bytes(4, "little")
buf3[0x24:0x26] = (1).to_bytes(2, "little", signed=True)
buf3[0x274] = 1
buf3[0x234] = 1
buf3[0x20:0x24] = (1).to_bytes(4, "little")
buf3[0x23D] = 1
buf3[0x273] = 1
r3 = ler(bytes(buf3))
assert r3["efs"] == [(1, 0, 0, "", "", "")]
assert r3["sabe"] == [""]
assert r3["pronto"] == [""]

# Limite: vida no máximo int16 (32767) e mínimo (-32768)
buf4 = bytearray(800)
buf4[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
buf4[0x2C8:0x2CC] = (0).to_bytes(4, "little")
buf4[0x2A0:0x2A4] = (0x400).to_bytes(4, "little")
buf4[0x2A4:0x2A8] = (0).to_bytes(4, "little")
buf4[0x2B0:0x2B4] = (0x500).to_bytes(4, "little")
buf4[0x2B4:0x2B8] = (0).to_bytes(4, "little")
buf4[0x24:0x26] = (32767).to_bytes(2, "little", signed=True)
buf4[0x274] = 0
buf4[0x234] = 1
buf4[0x20:0x24] = (0).to_bytes(4, "little")
buf4[0x23D] = 1
buf4[0x273] = 1
r4 = ler(bytes(buf4))
assert r4["vida"] == 32767
buf4[0x24:0x26] = (-32768).to_bytes(2, "little", signed=True)
r4b = ler(bytes(buf4))
assert r4b["vida"] == -32768

# Limite: nivel e spec como byte (0 e 255)
buf5 = bytearray(800)
buf5[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
buf5[0x2C8:0x2CC] = (0).to_bytes(4, "little")
buf5[0x2A0:0x2A4] = (0x400).to_bytes(4, "little")
buf5[0x2A4:0x2A8] = (0).to_bytes(4, "little")
buf5[0x2B0:0x2B4] = (0x500).to_bytes(4, "little")
buf5[0x2B4:0x2B8] = (0).to_bytes(4, "little")
buf5[0x24:0x26] = (10).to_bytes(2, "little", signed=True)
buf5[0x274] = 255
buf5[0x234] = 255
buf5[0x20:0x24] = (0).to_bytes(4, "little")
buf5[0x23D] = 255
buf5[0x273] = 255
r5 = ler(bytes(buf5))
assert r5["spec"] == 255
assert r5["nivel"] == 255
assert r5["con"] == 255
assert r5["classe"] == 255
buf5[0x274] = 0
buf5[0x234] = 0
buf5[0x23D] = 0
buf5[0x273] = 0
r5b = ler(bytes(buf5))
assert r5b["spec"] == 0
assert r5b["nivel"] == 0
assert r5b["con"] == 0
assert r5b["classe"] == 0

# Magia pronta só entra se flag & 1 == 1
buf6 = bytearray(1300)
buf6[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
buf6[0x2C8:0x2CC] = (0).to_bytes(4, "little")
buf6[0x2A0:0x2A4] = (0x400).to_bytes(4, "little")
buf6[0x2A4:0x2A8] = (0).to_bytes(4, "little")
buf6[0x2B0:0x2B4] = (0x500).to_bytes(4, "little")
buf6[0x2B4:0x2B8] = (2).to_bytes(4, "little")  # mn=2
buf6[0x500:0x508] = b"COM_FLAG\0"
buf6[0x508:0x50C] = (1).to_bytes(4, "little")   # flag & 1 == 1 -> entra
buf6[0x50C:0x514] = b"SEM_FLAG\0"
buf6[0x514:0x518] = (0).to_bytes(4, "little")   # flag & 1 == 0 -> não entra
buf6[0x24:0x26] = (1).to_bytes(2, "little", signed=True)
buf6[0x274] = 1
buf6[0x234] = 1
buf6[0x20:0x24] = (0).to_bytes(4, "little")
buf6[0x23D] = 1
buf6[0x273] = 1
r6 = ler(bytes(buf6))
assert r6["pronto"] == ["COM_FLAG"]

print("CERTO")

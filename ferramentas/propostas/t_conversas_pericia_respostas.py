from funcao import respostas

# Caso comum: 1 estado, 1 resposta com fl&2, 1 gatilho
b = bytearray(200)
b[8:40] = (1).to_bytes(4, "little") + (40).to_bytes(4, "little") + (0).to_bytes(4, "little") + (56).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (88).to_bytes(4, "little") + (1).to_bytes(4, "little")
b[40:56] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
b[56:88] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (42).to_bytes(4, "little")
b[88:96] = (120).to_bytes(4, "little") + (3).to_bytes(4, "little")
b[120:123] = b"ola"
r, gat = respostas(bytes(b))
assert r == {(0, 0): 42}
assert gat == ["ola"]

# Gatilhos vazios (ng=0)
b2 = bytearray(200)
b2[8:40] = (1).to_bytes(4, "little") + (40).to_bytes(4, "little") + (0).to_bytes(4, "little") + (56).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (88).to_bytes(4, "little") + (0).to_bytes(4, "little")
b2[40:56] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
b2[56:88] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (99).to_bytes(4, "little")
r2, gat2 = respostas(bytes(b2))
assert r2 == {(0, 0): 99}
assert gat2 == []

# Respostas vazias (quantas=0)
b3 = bytearray(200)
b3[8:40] = (1).to_bytes(4, "little") + (40).to_bytes(4, "little") + (0).to_bytes(4, "little") + (56).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (88).to_bytes(4, "little") + (1).to_bytes(4, "little")
b3[40:56] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
b3[88:96] = (120).to_bytes(4, "little") + (2).to_bytes(4, "little")
b3[120:122] = b"oi"
r3, gat3 = respostas(bytes(b3))
assert r3 == {}
assert gat3 == ["oi"]

# fl & 2 == 0 -> None
b4 = bytearray(200)
b4[8:40] = (1).to_bytes(4, "little") + (40).to_bytes(4, "little") + (0).to_bytes(4, "little") + (56).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (88).to_bytes(4, "little") + (1).to_bytes(4, "little")
b4[40:56] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
b4[56:88] = (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (77).to_bytes(4, "little")
b4[88:96] = (120).to_bytes(4, "little") + (4).to_bytes(4, "little")
b4[120:124] = b"test"
r4, gat4 = respostas(bytes(b4))
assert r4 == {(0, 0): None}
assert gat4 == ["test"]

# Limite fl: 1 (sem bit 2), 2 (com bit 2), 3 (com bit 2)
b5 = bytearray(300)
b5[8:40] = (1).to_bytes(4, "little") + (40).to_bytes(4, "little") + (0).to_bytes(4, "little") + (56).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (152).to_bytes(4, "little") + (1).to_bytes(4, "little")
b5[40:56] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
b5[56:88] = (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (10).to_bytes(4, "little")
b5[88:120] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (20).to_bytes(4, "little")
b5[120:152] = (3).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (30).to_bytes(4, "little")
b5[180:183] = b"gat"
b5[152:160] = (180).to_bytes(4, "little") + (3).to_bytes(4, "little")
r5, gat5 = respostas(bytes(b5))
assert r5 == {(0, 0): None, (0, 1): 20, (0, 2): 30}
assert gat5 == ["gat"]

# Múltiplos estados (ns=2)
b6 = bytearray(300)
b6[8:40] = (2).to_bytes(4, "little") + (40).to_bytes(4, "little") + (0).to_bytes(4, "little") + (72).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (136).to_bytes(4, "little") + (1).to_bytes(4, "little")
b6[40:72] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
b6[72:104] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (111).to_bytes(4, "little")
b6[104:136] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (222).to_bytes(4, "little")
b6[160:163] = b"gat"
b6[136:144] = (160).to_bytes(4, "little") + (3).to_bytes(4, "little")
r6, gat6 = respostas(bytes(b6))
assert r6 == {(0, 0): 111, (1, 0): 222}
assert gat6 == ["gat"]

# Múltiplos gatilhos (ng=2)
b7 = bytearray(300)
b7[8:40] = (1).to_bytes(4, "little") + (40).to_bytes(4, "little") + (0).to_bytes(4, "little") + (56).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (88).to_bytes(4, "little") + (2).to_bytes(4, "little")
b7[40:56] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
b7[56:88] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (555).to_bytes(4, "little")
b7[140:142] = b"um"
b7[144:148] = b"dois"
b7[88:104] = (140).to_bytes(4, "little") + (2).to_bytes(4, "little") + (144).to_bytes(4, "little") + (4).to_bytes(4, "little")
r7, gat7 = respostas(bytes(b7))
assert r7 == {(0, 0): 555}
assert gat7 == ["um", "dois"]

# quantas=2 no mesmo estado
b8 = bytearray(300)
b8[8:40] = (1).to_bytes(4, "little") + (40).to_bytes(4, "little") + (0).to_bytes(4, "little") + (56).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (120).to_bytes(4, "little") + (1).to_bytes(4, "little")
b8[40:56] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
b8[56:88] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (100).to_bytes(4, "little")
b8[88:120] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (200).to_bytes(4, "little")
b8[150:153] = b"gat"
b8[120:128] = (150).to_bytes(4, "little") + (3).to_bytes(4, "little")
r8, gat8 = respostas(bytes(b8))
assert r8 == {(0, 0): 100, (0, 1): 200}
assert gat8 == ["gat"]

print("CERTO")

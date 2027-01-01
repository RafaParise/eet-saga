from funcao import tem

# Caso comum: uma entrada casa (tipo 179) no meio de outras
# Header em 0x6A: oe=200, ini=0, q=3
# Entrada 0 (p=200): tipo=178 (nao casa)
# Entrada 1 (p=248): tipo=179, numero=10, arquivo=100, bonus=1000
# Entrada 2 (p=296): tipo=180 (nao casa)
b = bytearray(350)
b[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (3).to_bytes(2, "little")
# Entrada 0
b[200:202] = (178).to_bytes(2, "little")
# Entrada 1
b[248:250] = (179).to_bytes(2, "little")
b[252:256] = (10).to_bytes(4, "little", signed=True)
b[256:260] = (100).to_bytes(4, "little")
b[292:296] = (1000).to_bytes(4, "little")
# Entrada 2
b[296:298] = (180).to_bytes(2, "little")
assert tem(bytes(b)) == [(10, 100, 1000)]

# Limite inferior do tipo: 178 (um a menos que 179) nao casa
b2 = bytearray(300)
b2[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b2[200:202] = (178).to_bytes(2, "little")
assert tem(bytes(b2)) == []

# Limite exato do tipo: 179 casa
b3 = bytearray(300)
b3[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b3[200:202] = (179).to_bytes(2, "little")
b3[204:208] = (42).to_bytes(4, "little", signed=True)
b3[208:212] = (999).to_bytes(4, "little")
b3[244:248] = (555).to_bytes(4, "little")
assert tem(bytes(b3)) == [(42, 999, 555)]

# Limite superior do tipo: 180 (um a mais que 179) nao casa
b4 = bytearray(300)
b4[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b4[200:202] = (180).to_bytes(2, "little")
assert tem(bytes(b4)) == []

# q = 0 (lista vazia)
b5 = bytearray(120)
b5[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert tem(bytes(b5)) == []

# Nenhuma entrada casa (todas com tipo errado)
b6 = bytearray(350)
b6[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
b6[200:202] = (1).to_bytes(2, "little")
b6[248:250] = (2).to_bytes(2, "little")
assert tem(bytes(b6)) == []

# Multiplas entradas casam
b7 = bytearray(400)
b7[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (3).to_bytes(2, "little")
b7[200:202] = (179).to_bytes(2, "little")
b7[204:208] = (1).to_bytes(4, "little", signed=True)
b7[208:212] = (10).to_bytes(4, "little")
b7[244:248] = (100).to_bytes(4, "little")
b7[248:250] = (179).to_bytes(2, "little")
b7[252:256] = (2).to_bytes(4, "little", signed=True)
b7[256:260] = (20).to_bytes(4, "little")
b7[292:296] = (200).to_bytes(4, "little")
b7[296:298] = (179).to_bytes(2, "little")
b7[300:304] = (3).to_bytes(4, "little", signed=True)
b7[304:308] = (30).to_bytes(4, "little")
b7[340:344] = (300).to_bytes(4, "little")
assert tem(bytes(b7)) == [(1, 10, 100), (2, 20, 200), (3, 30, 300)]

# Primeira entrada casa
b8 = bytearray(300)
b8[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
b8[200:202] = (179).to_bytes(2, "little")
b8[204:208] = (7).to_bytes(4, "little", signed=True)
b8[208:212] = (77).to_bytes(4, "little")
b8[244:248] = (777).to_bytes(4, "little")
b8[248:250] = (1).to_bytes(2, "little")
assert tem(bytes(b8)) == [(7, 77, 777)]

# Ultima entrada casa
b9 = bytearray(350)
b9[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
b9[200:202] = (1).to_bytes(2, "little")
b9[248:250] = (179).to_bytes(2, "little")
b9[252:256] = (9).to_bytes(4, "little", signed=True)
b9[256:260] = (99).to_bytes(4, "little")
b9[292:296] = (999).to_bytes(4, "little")
assert tem(bytes(b9)) == [(9, 99, 999)]

# ini > 0 (comeca em indice nao-zero)
b10 = bytearray(350)
b10[0x6A:0x6A+8] = (200).to_bytes(4, "little") + (1).to_bytes(2, "little") + (2).to_bytes(2, "little")
b10[200:202] = (179).to_bytes(2, "little")  # indice 0 - ignorado
b10[248:250] = (179).to_bytes(2, "little")  # indice 1 - primeiro lido
b10[252:256] = (5).to_bytes(4, "little", signed=True)
b10[256:260] = (55).to_bytes(4, "little")
b10[292:296] = (555).to_bytes(4, "little")
b10[296:298] = (179).to_bytes(2, "little")  # indice 2 - segundo lido
b10[300:304] = (6).to_bytes(4, "little", signed=True)
b10[304:308] = (66).to_bytes(4, "little")
b10[340:344] = (666).to_bytes(4, "little")
assert tem(bytes(b10)) == [(5, 55, 555), (6, 66, 666)]

print("CERTO")

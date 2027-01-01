from funcao import local

# Caso comum: um efeito tipo 187 com o nome correto
cre = bytearray(2000)
cre[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")  # o=1000, n=1
efeito = bytearray(264)
efeito[8:12] = (187).to_bytes(4, "little")  # tipo 187
efeito[0x14:0x18] = (42).to_bytes(4, "little", signed=True)  # valor 42
nome_bytes = b"minhavar\0"
efeito[30:30+len(nome_bytes)] = nome_bytes
cre[1000:1000+264] = efeito
assert local(bytes(cre), "minhavar") == 42

# Lista vazia: n = 0
cre2 = bytearray(2000)
cre2[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert local(bytes(cre2), "qualquer") == 0

# Texto vazio: nome nao encontrado no efeito
cre3 = bytearray(2000)
cre3[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito3 = bytearray(264)
efeito3[8:12] = (187).to_bytes(4, "little")
efeito3[0x14:0x18] = (99).to_bytes(4, "little", signed=True)
efeito3[30:40] = b"outravariavel\0"
cre3[1000:1000+264] = efeito3
assert local(bytes(cre3), "minhavar") == 0

# Limite: tipo exatamente 187 (deve casar)
cre4 = bytearray(2000)
cre4[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito4 = bytearray(264)
efeito4[8:12] = (187).to_bytes(4, "little")
efeito4[0x14:0x18] = (1).to_bytes(4, "little", signed=True)
efeito4[30:35] = b"teste\0"
cre4[1000:1000+264] = efeito4
assert local(bytes(cre4), "teste") == 1

# Limite: tipo 186 (um a menos, nao deve casar)
cre5 = bytearray(2000)
cre5[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito5 = bytearray(264)
efeito5[8:12] = (186).to_bytes(4, "little")
efeito5[0x14:0x18] = (999).to_bytes(4, "little", signed=True)
efeito5[30:35] = b"teste\0"
cre5[1000:1000+264] = efeito5
assert local(bytes(cre5), "teste") == 0

# Limite: tipo 188 (um a mais, nao deve casar)
cre6 = bytearray(2000)
cre6[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito6 = bytearray(264)
efeito6[8:12] = (188).to_bytes(4, "little")
efeito6[0x14:0x18] = (999).to_bytes(4, "little", signed=True)
efeito6[30:35] = b"teste\0"
cre6[1000:1000+264] = efeito6
assert local(bytes(cre6), "teste") == 0

# Limite: nome exato com terminador nulo
cre7 = bytearray(2000)
cre7[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito7 = bytearray(264)
efeito7[8:12] = (187).to_bytes(4, "little")
efeito7[0x14:0x18] = (7).to_bytes(4, "little", signed=True)
efeito7[30:34] = b"abc\0"
cre7[1000:1000+264] = efeito7
assert local(bytes(cre7), "abc") == 7

# Limite: nome um caractere a menos (nao casa por causa do \0)
cre8 = bytearray(2000)
cre8[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito8 = bytearray(264)
efeito8[8:12] = (187).to_bytes(4, "little")
efeito8[0x14:0x18] = (7).to_bytes(4, "little", signed=True)
efeito8[30:34] = b"abc\0"
cre8[1000:1000+264] = efeito8
assert local(bytes(cre8), "ab") == 0

# Limite: nome um caractere a mais (nao casa)
cre9 = bytearray(2000)
cre9[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito9 = bytearray(264)
efeito9[8:12] = (187).to_bytes(4, "little")
efeito9[0x14:0x18] = (7).to_bytes(4, "little", signed=True)
efeito9[30:34] = b"abc\0"
cre9[1000:1000+264] = efeito9
assert local(bytes(cre9), "abcd") == 0

# Multiplos efeitos: o segundo casa
cre10 = bytearray(2000)
cre10[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (2).to_bytes(4, "little")
efeito10a = bytearray(264)
efeito10a[8:12] = (187).to_bytes(4, "little")
efeito10a[0x14:0x18] = (111).to_bytes(4, "little", signed=True)
efeito10a[30:38] = b"primeiro\0"
efeito10b = bytearray(264)
efeito10b[8:12] = (187).to_bytes(4, "little")
efeito10b[0x14:0x18] = (222).to_bytes(4, "little", signed=True)
efeito10b[30:38] = b"segundo\0"
cre10[1000:1000+264] = efeito10a
cre10[1264:1264+264] = efeito10b
assert local(bytes(cre10), "segundo") == 222

# Case insensitive: nome em maiusculas no arquivo, busca minuscula
cre11 = bytearray(2000)
cre11[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito11 = bytearray(264)
efeito11[8:12] = (187).to_bytes(4, "little")
efeito11[0x14:0x18] = (55).to_bytes(4, "little", signed=True)
efeito11[30:34] = b"NOME\0"
cre11[1000:1000+264] = efeito11
assert local(bytes(cre11), "nome") == 55

# Valor negativo
cre12 = bytearray(2000)
cre12[0x2C4:0x2C4+8] = (1000).to_bytes(4, "little") + (1).to_bytes(4, "little")
efeito12 = bytearray(264)
efeito12[8:12] = (187).to_bytes(4, "little")
efeito12[0x14:0x18] = (-10).to_bytes(4, "little", signed=True)
efeito12[30:34] = b"neg\0"
cre12[1000:1000+264] = efeito12
assert local(bytes(cre12), "neg") == -10

print("CERTO")

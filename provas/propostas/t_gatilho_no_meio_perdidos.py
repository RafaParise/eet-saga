from funcao import perdidos

# Caso comum: op==232 encontrado, fora nao vazio
b = bytearray(200)
b[0x64:0x68] = (100).to_bytes(4, "little")  # o = 100
b[0x68:0x6A] = (1).to_bytes(2, "little")    # n = 1
b[0x6A:0x6E] = (150).to_bytes(4, "little")  # fo = 150
# Entrada em h=100: q=2, i=0 em h+0x1E=130
b[130:132] = (2).to_bytes(2, "little")
b[132:134] = (0).to_bytes(2, "little")
# es[0] em fo+48*0=150: op=232, alvo=5
b[150:152] = (232).to_bytes(2, "little")
b[152:153] = (5).to_bytes(1, "little")
# es[1] em fo+48*1=198: op=10, alvo=5 (mesmo alvo -> entra em fora)
b[198:200] = (10).to_bytes(2, "little")
b[200:201] = (5).to_bytes(1, "little")
# Valor em h+16=116
b[116:118] = (42).to_bytes(2, "little")
assert perdidos(bytes(b)) == [(42, [10])]

# op==232 encontrado, fora vazio (proximo tem alvo diferente)
b = bytearray(200)
b[0x64:0x68] = (100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (150).to_bytes(4, "little")
b[130:132] = (2).to_bytes(2, "little")
b[132:134] = (0).to_bytes(2, "little")
b[150:152] = (232).to_bytes(2, "little")
b[152:153] = (5).to_bytes(1, "little")
b[198:200] = (10).to_bytes(2, "little")
b[200:201] = (6).to_bytes(1, "little")  # alvo diferente
b[116:118] = (42).to_bytes(2, "little")
assert perdidos(bytes(b)) == []

# Sem op==232 na lista
b = bytearray(200)
b[0x64:0x68] = (100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (150).to_bytes(4, "little")
b[130:132] = (2).to_bytes(2, "little")
b[132:134] = (0).to_bytes(2, "little")
b[150:152] = (100).to_bytes(2, "little")  # op != 232
b[152:153] = (5).to_bytes(1, "little")
b[198:200] = (10).to_bytes(2, "little")
b[200:201] = (5).to_bytes(1, "little")
b[116:118] = (42).to_bytes(2, "little")
assert perdidos(bytes(b)) == []

# n = 0 (lista vazia)
b = bytearray(200)
b[0x64:0x68] = (100).to_bytes(4, "little")
b[0x68:0x6A] = (0).to_bytes(2, "little")  # n = 0
b[0x6A:0x6E] = (150).to_bytes(4, "little")
assert perdidos(bytes(b)) == []

# Limite: q = 1 (so tem o op==232, sem proximo para fora)
b = bytearray(200)
b[0x64:0x68] = (100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (150).to_bytes(4, "little")
b[130:132] = (1).to_bytes(2, "little")  # q = 1
b[132:134] = (0).to_bytes(2, "little")
b[150:152] = (232).to_bytes(2, "little")
b[152:153] = (5).to_bytes(1, "little")
b[116:118] = (42).to_bytes(2, "little")
assert perdidos(bytes(b)) == []

# Limite: q = 2, i = 1 (comeca no segundo elemento)
b = bytearray(250)
b[0x64:0x68] = (100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (150).to_bytes(4, "little")
b[130:132] = (2).to_bytes(2, "little")
b[132:134] = (1).to_bytes(2, "little")  # i = 1
# es[0] em fo+48*1=198: op=232, alvo=5
b[198:200] = (232).to_bytes(2, "little")
b[200:201] = (5).to_bytes(1, "little")
# es[1] em fo+48*2=246: op=10, alvo=5
b[246:248] = (10).to_bytes(2, "little")
b[248:249] = (5).to_bytes(1, "little")
b[116:118] = (42).to_bytes(2, "little")
assert perdidos(bytes(b)) == [(42, [10])]

# Multiplas entradas n=2, so a segunda tem op==232 (usa i=2 para nao colidir com a primeira)
b = bytearray(350)
b[0x64:0x68] = (100).to_bytes(4, "little")
b[0x68:0x6A] = (2).to_bytes(2, "little")  # n = 2
b[0x6A:0x6E] = (150).to_bytes(4, "little")
# h=100 (primeira): sem op==232, i=0, q=1 -> le fo+48*0=150
b[130:132] = (1).to_bytes(2, "little")
b[132:134] = (0).to_bytes(2, "little")
b[150:152] = (100).to_bytes(2, "little")
b[152:153] = (5).to_bytes(1, "little")
# h=140 (segunda): com op==232, i=2, q=2 -> le fo+48*2=246 e fo+48*3=294
b[170:172] = (2).to_bytes(2, "little")  # h+0x1E = 140+30=170
b[172:174] = (2).to_bytes(2, "little")  # i = 2
b[246:248] = (232).to_bytes(2, "little")  # fo+48*2=246
b[248:249] = (5).to_bytes(1, "little")
b[294:296] = (10).to_bytes(2, "little")  # fo+48*3=294
b[296:297] = (5).to_bytes(1, "little")
b[156:158] = (99).to_bytes(2, "little")  # h+16 = 140+16=156
assert perdidos(bytes(b)) == [(99, [10])]

# Varios alvos iguais em fora
b = bytearray(300)
b[0x64:0x68] = (100).to_bytes(4, "little")
b[0x68:0x6A] = (1).to_bytes(2, "little")
b[0x6A:0x6E] = (150).to_bytes(4, "little")
b[130:132] = (4).to_bytes(2, "little")  # q = 4
b[132:134] = (0).to_bytes(2, "little")
b[150:152] = (232).to_bytes(2, "little")
b[152:153] = (7).to_bytes(1, "little")
b[198:200] = (11).to_bytes(2, "little")
b[200:201] = (7).to_bytes(1, "little")
b[246:248] = (22).to_bytes(2, "little")
b[248:249] = (7).to_bytes(1, "little")
b[294:296] = (33).to_bytes(2, "little")
b[296:297] = (7).to_bytes(1, "little")
b[116:118] = (77).to_bytes(2, "little")
assert perdidos(bytes(b)) == [(77, [11, 22, 33])]

print("CERTO")

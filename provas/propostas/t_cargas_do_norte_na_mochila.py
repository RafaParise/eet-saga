from funcao import na_mochila

# Caso comum: 1 personagem, 1 item "espada" com cargas (10, 20, 30)
gam = bytearray(1000)
# offset 0x20: o=100, n=1
gam[0x20:0x28] = (100).to_bytes(4, "little") + (1).to_bytes(4, "little")
# offset 104 (o+4): co=200, ct=800
gam[104:112] = (200).to_bytes(4, "little") + (800).to_bytes(4, "little")
# ficha em gam[200:1000], offset 0x2BC=700: io=100, q=1
gam[200+700:200+708] = (100).to_bytes(4, "little") + (1).to_bytes(4, "little")
# item em ficha[100:120] = gam[300:320]
# nome "espada\0\0" (8 bytes)
gam[300:308] = b"espada\0\0"
# 3 uint16 em ficha[110:116] = gam[310:316]: 10, 20, 30
gam[310:316] = (10).to_bytes(2, "little") + (20).to_bytes(2, "little") + (30).to_bytes(2, "little")
assert na_mochila(bytes(gam), "espada") == [(10, 20, 30)]

# Item nao existe -> lista vazia
assert na_mochila(bytes(gam), "arco") == []

# Lista vazia: n=0
gam2 = bytearray(1000)
gam2[0x20:0x28] = (100).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert na_mochila(bytes(gam2), "espada") == []

# Texto vazio: item="" nao casa com "espada"
assert na_mochila(bytes(gam), "") == []

# Limite: 2 personagens, segundo tem o item
gam3 = bytearray(2000)
gam3[0x20:0x28] = (100).to_bytes(4, "little") + (2).to_bytes(4, "little")
# char 0: co=200, ct=800, sem item
gam3[104:112] = (200).to_bytes(4, "little") + (800).to_bytes(4, "little")
gam3[200+700:200+708] = (100).to_bytes(4, "little") + (0).to_bytes(4, "little")
# char 1: co=1200, ct=800, tem "pocao" com cargas (5,5,5)
gam3[104+352:104+352+8] = (1200).to_bytes(4, "little") + (800).to_bytes(4, "little")
gam3[1200+700:1200+708] = (100).to_bytes(4, "little") + (1).to_bytes(4, "little")
gam3[1300:1308] = b"pocao\0\0\0"
gam3[1310:1316] = (5).to_bytes(2, "little") * 3
assert na_mochila(bytes(gam3), "pocao") == [(5, 5, 5)]

# Limite q: 2 itens no mesmo personagem, pega o que casa
gam4 = bytearray(1500)
gam4[0x20:0x28] = (100).to_bytes(4, "little") + (1).to_bytes(4, "little")
gam4[104:112] = (200).to_bytes(4, "little") + (800).to_bytes(4, "little")
gam4[200+700:200+708] = (100).to_bytes(4, "little") + (2).to_bytes(4, "little")
# item 0: "espada" cargas (1,2,3)
gam4[300:308] = b"espada\0\0"
gam4[310:316] = (1).to_bytes(2, "little") + (2).to_bytes(2, "little") + (3).to_bytes(2, "little")
# item 1: "escudo" cargas (4,5,6)
gam4[320:328] = b"escudo\0\0"
gam4[330:336] = (4).to_bytes(2, "little") + (5).to_bytes(2, "little") + (6).to_bytes(2, "little")
assert na_mochila(bytes(gam4), "escudo") == [(4, 5, 6)]

# Case-sensitive: "ESPADA" NAO casa com "espada" (a funcao faz lower() so no nome do arquivo)
assert na_mochila(bytes(gam), "ESPADA") == []

# Nome com null no meio: so ate o primeiro null
gam5 = bytearray(1000)
gam5[0x20:0x28] = (100).to_bytes(4, "little") + (1).to_bytes(4, "little")
gam5[104:112] = (200).to_bytes(4, "little") + (800).to_bytes(4, "little")
gam5[200+700:200+708] = (100).to_bytes(4, "little") + (1).to_bytes(4, "little")
gam5[300:308] = b"esp\0ada\0"  # nome "esp"
gam5[310:316] = (7).to_bytes(2, "little") * 3
assert na_mochila(bytes(gam5), "esp") == [(7, 7, 7)]

print("CERTO")

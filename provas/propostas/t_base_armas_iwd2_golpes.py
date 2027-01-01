from funcao import golpes

# Caso comum: duas entradas válidas (corpo e arremesso), sem duplicatas
# Header em 0x64: o=200, n=2
d = bytearray(400)
d[0x64:0x68] = (200).to_bytes(4, "little")
d[0x68:0x6A] = (2).to_bytes(2, "little")
# Entrada 1 em p=200: tipo=1 (corpo)
d[200] = 1
d[200+0x14:200+0x16] = (5).to_bytes(2, "little", signed=True)   # acerto
d[200+0x16] = 6                                                  # faces
d[200+0x18] = 7                                                  # dados
d[200+0x1A:200+0x1C] = (8).to_bytes(2, "little", signed=True)   # bonus
# Entrada 2 em p=256 (200+0x38): tipo=2 (arremesso)
d[256] = 2
d[256+0x14:256+0x16] = (9).to_bytes(2, "little", signed=True)
d[256+0x16] = 10
d[256+0x18] = 11
d[256+0x1A:256+0x1C] = (12).to_bytes(2, "little", signed=True)
assert golpes(d) == [("corpo", 7, 6, 8, 5), ("arremesso", 11, 10, 12, 9)]

# n=0 -> lista vazia
d2 = bytearray(400)
d2[0x64:0x68] = (200).to_bytes(4, "little")
d2[0x68:0x6A] = (0).to_bytes(2, "little")
assert golpes(d2) == []

# d[p]=0 (fora de 1,2) -> pula
d3 = bytearray(400)
d3[0x64:0x68] = (200).to_bytes(4, "little")
d3[0x68:0x6A] = (1).to_bytes(2, "little")
d3[200] = 0
assert golpes(d3) == []

# d[p]=3 (fora de 1,2) -> pula
d4 = bytearray(400)
d4[0x64:0x68] = (200).to_bytes(4, "little")
d4[0x68:0x6A] = (1).to_bytes(2, "little")
d4[200] = 3
assert golpes(d4) == []

# Limite: d[p]=1 (corpo) exato, valores min int16
d5 = bytearray(400)
d5[0x64:0x68] = (200).to_bytes(4, "little")
d5[0x68:0x6A] = (1).to_bytes(2, "little")
d5[200] = 1
d5[200+0x14:200+0x16] = (-32768).to_bytes(2, "little", signed=True)
d5[200+0x16] = 0
d5[200+0x18] = 0
d5[200+0x1A:200+0x1C] = (-32768).to_bytes(2, "little", signed=True)
assert golpes(d5) == [("corpo", 0, 0, -32768, -32768)]

# Limite: d[p]=2 (arremesso) exato, valores max int16/uint8
d6 = bytearray(400)
d6[0x64:0x68] = (200).to_bytes(4, "little")
d6[0x68:0x6A] = (1).to_bytes(2, "little")
d6[200] = 2
d6[200+0x14:200+0x16] = (32767).to_bytes(2, "little", signed=True)
d6[200+0x16] = 255
d6[200+0x18] = 255
d6[200+0x1A:200+0x1C] = (32767).to_bytes(2, "little", signed=True)
assert golpes(d6) == [("arremesso", 255, 255, 32767, 32767)]

# Duplicata: mesma tupla aparece duas vezes -> só uma no resultado
d7 = bytearray(400)
d7[0x64:0x68] = (200).to_bytes(4, "little")
d7[0x68:0x6A] = (2).to_bytes(2, "little")
d7[200] = 1
d7[200+0x14:200+0x16] = (1).to_bytes(2, "little", signed=True)
d7[200+0x16] = 2
d7[200+0x18] = 3
d7[200+0x1A:200+0x1C] = (4).to_bytes(2, "little", signed=True)
d7[256] = 1
d7[256+0x14:256+0x16] = (1).to_bytes(2, "little", signed=True)
d7[256+0x16] = 2
d7[256+0x18] = 3
d7[256+0x1A:256+0x1C] = (4).to_bytes(2, "little", signed=True)
assert golpes(d7) == [("corpo", 3, 2, 4, 1)]

# Valores negativos em acerto e bonus
d8 = bytearray(400)
d8[0x64:0x68] = (200).to_bytes(4, "little")
d8[0x68:0x6A] = (1).to_bytes(2, "little")
d8[200] = 1
d8[200+0x14:200+0x16] = (-5).to_bytes(2, "little", signed=True)
d8[200+0x16] = 10
d8[200+0x18] = 20
d8[200+0x1A:200+0x1C] = (-15).to_bytes(2, "little", signed=True)
assert golpes(d8) == [("corpo", 20, 10, -15, -5)]

# faces=255 (max uint8), dados=255 (max uint8)
d9 = bytearray(400)
d9[0x64:0x68] = (200).to_bytes(4, "little")
d9[0x68:0x6A] = (1).to_bytes(2, "little")
d9[200] = 2
d9[200+0x14:200+0x16] = (0).to_bytes(2, "little", signed=True)
d9[200+0x16] = 255
d9[200+0x18] = 255
d9[200+0x1A:200+0x1C] = (0).to_bytes(2, "little", signed=True)
assert golpes(d9) == [("arremesso", 255, 255, 0, 0)]

# n=1, tipo=1 (corpo) - caso simples
d10 = bytearray(400)
d10[0x64:0x68] = (200).to_bytes(4, "little")
d10[0x68:0x6A] = (1).to_bytes(2, "little")
d10[200] = 1
d10[200+0x14:200+0x16] = (100).to_bytes(2, "little", signed=True)
d10[200+0x16] = 8
d10[200+0x18] = 6
d10[200+0x1A:200+0x1C] = (50).to_bytes(2, "little", signed=True)
assert golpes(d10) == [("corpo", 6, 8, 50, 100)]

# n=1, tipo=2 (arremesso) - caso simples
d11 = bytearray(400)
d11[0x64:0x68] = (200).to_bytes(4, "little")
d11[0x68:0x6A] = (1).to_bytes(2, "little")
d11[200] = 2
d11[200+0x14:200+0x16] = (-100).to_bytes(2, "little", signed=True)
d11[200+0x16] = 12
d11[200+0x18] = 4
d11[200+0x1A:200+0x1C] = (-50).to_bytes(2, "little", signed=True)
assert golpes(d11) == [("arremesso", 4, 12, -50, -100)]

# Entradas com tipo 1 e 2 misturados, mas uma inválida no meio
d12 = bytearray(400)
d12[0x64:0x68] = (200).to_bytes(4, "little")
d12[0x68:0x6A] = (3).to_bytes(2, "little")
d12[200] = 1
d12[200+0x14:200+0x16] = (1).to_bytes(2, "little", signed=True)
d12[200+0x16] = 2
d12[200+0x18] = 3
d12[200+0x1A:200+0x1C] = (4).to_bytes(2, "little", signed=True)
d12[256] = 5  # inválido
d12[256+0x14:256+0x16] = (99).to_bytes(2, "little", signed=True)
d12[256+0x16] = 99
d12[256+0x18] = 99
d12[256+0x1A:256+0x1C] = (99).to_bytes(2, "little", signed=True)
d12[312] = 2  # 200+2*0x38
d12[312+0x14:312+0x16] = (5).to_bytes(2, "little", signed=True)
d12[312+0x16] = 6
d12[312+0x18] = 7
d12[312+0x1A:312+0x1C] = (8).to_bytes(2, "little", signed=True)
assert golpes(d12) == [("corpo", 3, 2, 4, 1), ("arremesso", 7, 6, 8, 5)]

print("CERTO")

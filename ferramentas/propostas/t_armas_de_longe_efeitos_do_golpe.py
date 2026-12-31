from funcao import efeitos_do_golpe

# Caso comum: uma entrada válida que passa em todos os checks
# d[0:2] = 12 (little endian H), d[2] = 2
# d[4:8] = p1=10 (i), d[8:12] = p2=0 (I)
# d[0x1C:0x20] = a=2 (I), d[0x20:0x24] = b=4 (I), d[0x24:0x28] = salva=0 (I)
# d[0x12] = 50, d[0x13] = 10 -> 50-10+1=41, min(100,max(0,41))=41
# total = (10 + 2*(4+1)/2) * 41/100 * 1 = (10+5)*0.41 = 6.15
d = bytearray(48)
d[0] = 12; d[1] = 0  # 12 little endian
d[2] = 2
d[4] = 10; d[5] = 0; d[6] = 0; d[7] = 0  # p1=10
d[8] = 0; d[9] = 0; d[10] = 0; d[11] = 0  # p2=0
d[0x1C] = 2; d[0x1D] = 0; d[0x1E] = 0; d[0x1F] = 0  # a=2
d[0x20] = 4; d[0x21] = 0; d[0x22] = 0; d[0x23] = 0  # b=4
d[0x24] = 0; d[0x25] = 0; d[0x26] = 0; d[0x27] = 0  # salva=0
d[0x12] = 50
d[0x13] = 10
assert abs(efeitos_do_golpe(d, 0, 0, 1) - 6.15) < 0.001

# Lista vazia (n=0)
assert efeitos_do_golpe(b"", 0, 0, 0) == 0

# Bytes vazios mas n>0 -> p+0x30 > len(d) na primeira iteração
assert efeitos_do_golpe(b"", 0, 0, 1) == 0

# Limite: struct.unpack_from("<H") == 11 (falha, != 12)
d3 = bytearray(48)
d3[0] = 11; d3[1] = 0
d3[2] = 2
d3[4] = 10; d3[5] = 0; d3[6] = 0; d3[7] = 0
d3[8] = 0; d3[9] = 0; d3[10] = 0; d3[11] = 0
d3[0x1C] = 2; d3[0x1D] = 0; d3[0x1E] = 0; d3[0x1F] = 0
d3[0x20] = 4; d3[0x21] = 0; d3[0x22] = 0; d3[0x23] = 0
d3[0x24] = 0; d3[0x25] = 0; d3[0x26] = 0; d3[0x27] = 0
d3[0x12] = 50
d3[0x13] = 10
assert efeitos_do_golpe(d3, 0, 0, 1) == 0

# Limite: struct.unpack_from("<H") == 13 (falha)
d3[0] = 13
assert efeitos_do_golpe(d3, 0, 0, 1) == 0

# Limite: d[p+2] == 1 (falha, != 2)
d4 = bytearray(48)
d4[0] = 12; d4[1] = 0
d4[2] = 1
d4[4] = 10; d4[5] = 0; d4[6] = 0; d4[7] = 0
d4[8] = 0; d4[9] = 0; d4[10] = 0; d4[11] = 0
d4[0x1C] = 2; d4[0x1D] = 0; d4[0x1E] = 0; d4[0x1F] = 0
d4[0x20] = 4; d4[0x21] = 0; d4[0x22] = 0; d4[0x23] = 0
d4[0x24] = 0; d4[0x25] = 0; d4[0x26] = 0; d4[0x27] = 0
d4[0x12] = 50
d4[0x13] = 10
assert efeitos_do_golpe(d4, 0, 0, 1) == 0

# Limite: d[p+2] == 3 (falha)
d4[2] = 3
assert efeitos_do_golpe(d4, 0, 0, 1) == 0

# Limite: p2 & 0xFFFF == 1 (falha, continua)
d5 = bytearray(48)
d5[0] = 12; d5[1] = 0
d5[2] = 2
d5[4] = 10; d5[5] = 0; d5[6] = 0; d5[7] = 0
d5[8] = 1; d5[9] = 0; d5[10] = 0; d5[11] = 0  # p2=1
d5[0x1C] = 2; d5[0x1D] = 0; d5[0x1E] = 0; d5[0x1F] = 0
d5[0x20] = 4; d5[0x21] = 0; d5[0x22] = 0; d5[0x23] = 0
d5[0x24] = 0; d5[0x25] = 0; d5[0x26] = 0; d5[0x27] = 0
d5[0x12] = 50
d5[0x13] = 10
assert efeitos_do_golpe(d5, 0, 0, 1) == 0

# Limite: p2 & 0xFFFF == 0xFFFF (falha)
d5[8] = 0xFF; d5[9] = 0xFF; d5[10] = 0; d5[11] = 0
assert efeitos_do_golpe(d5, 0, 0, 1) == 0

# Limite: p2 & 0xFFFF == 0x10000 (passa, pois & 0xFFFF == 0)
d5[8] = 0; d5[9] = 0; d5[10] = 1; d5[11] = 0
assert abs(efeitos_do_golpe(d5, 0, 0, 1) - 6.15) < 0.001

# Limite: salva & 0x1F == 0 (sem half)
d6 = bytearray(48)
d6[0] = 12; d6[1] = 0
d6[2] = 2
d6[4] = 10; d6[5] = 0; d6[6] = 0; d6[7] = 0
d6[8] = 0; d6[9] = 0; d6[10] = 0; d6[11] = 0
d6[0x1C] = 2; d6[0x1D] = 0; d6[0x1E] = 0; d6[0x1F] = 0
d6[0x20] = 4; d6[0x21] = 0; d6[0x22] = 0; d6[0x23] = 0
d6[0x24] = 0; d6[0x25] = 0; d6[0x26] = 0; d6[0x27] = 0
d6[0x12] = 50
d6[0x13] = 10
assert abs(efeitos_do_golpe(d6, 0, 0, 1) - 6.15) < 0.001

# Limite: salva & 0x1F == 1 (com half)
d6[0x24] = 1
assert abs(efeitos_do_golpe(d6, 0, 0, 1) - 3.075) < 0.001

# Limite: salva & 0x1F == 0x1F (com half)
d6[0x24] = 0x1F
assert abs(efeitos_do_golpe(d6, 0, 0, 1) - 3.075) < 0.001

# Limite: salva & 0x1F == 0x20 (sem half, pois 0x20 & 0x1F == 0)
d6[0x24] = 0x20
assert abs(efeitos_do_golpe(d6, 0, 0, 1) - 6.15) < 0.001

# Limite: d[p+0x12] - d[p+0x13] + 1 <= 0 -> max(0, ...) = 0
d7 = bytearray(48)
d7[0] = 12; d7[1] = 0
d7[2] = 2
d7[4] = 10; d7[5] = 0; d7[6] = 0; d7[7] = 0
d7[8] = 0; d7[9] = 0; d7[10] = 0; d7[11] = 0
d7[0x1C] = 2; d7[0x1D] = 0; d7[0x1E] = 0; d7[0x1F] = 0
d7[0x20] = 4; d7[0x21] = 0; d7[0x22] = 0; d7[0x23] = 0
d7[0x24] = 0; d7[0x25] = 0; d7[0x26] = 0; d7[0x27] = 0
d7[0x12] = 5
d7[0x13] = 10  # 5-10+1 = -4 -> max(0,-4)=0 -> min(100,0)=0 -> total=0
assert efeitos_do_golpe(d7, 0, 0, 1) == 0

# Limite: d[p+0x12] - d[p+0x13] + 1 == 100
d8 = bytearray(48)
d8[0] = 12; d8[1] = 0
d8[2] = 2
d8[4] = 10; d8[5] = 0; d8[6] = 0; d8[7] = 0
d8[8] = 0; d8[9] = 0; d8[10] = 0; d8[11] = 0
d8[0x1C] = 2; d8[0x1D] = 0; d8[0x1E] = 0; d8[0x1F] = 0
d8[0x20] = 4; d8[0x21] = 0; d8[0x22] = 0; d8[0x23] = 0
d8[0x24] = 0; d8[0x25] = 0; d8[0x26] = 0; d8[0x27] = 0
d8[0x12] = 109
d8[0x13] = 10  # 109-10+1 = 100 -> min(100,100)=100
# total = (10+5) * 100/100 * 1 = 15
assert abs(efeitos_do_golpe(d8, 0, 0, 1) - 15.0) < 0.001

# Limite: d[p+0x12] - d[p+0x13] + 1 > 100 -> min(100, ...) = 100
d9 = bytearray(48)
d9[0] = 12; d9[1] = 0
d9[2] = 2
d9[4] = 10; d9[5] = 0; d9[6] = 0; d9[7] = 0
d9[8] = 0; d9[9] = 0; d9[10] = 0; d9[11] = 0
d9[0x1C] = 2; d9[0x1D] = 0; d9[0x1E] = 0; d9[0x1F] = 0
d9[0x20] = 4; d9[0x21] = 0; d9[0x22] = 0; d9[0x23] = 0
d9[0x24] = 0; d9[0x25] = 0; d9[0x26] = 0; d9[0x27] = 0
d9[0x12] = 200
d9[0x13] = 10  # 200-10+1 = 191 -> min(100,191)=100
assert abs(efeitos_do_golpe(d9, 0, 0, 1) - 15.0) < 0.001

# Múltiplas entradas (n=2), segunda válida
d10 = bytearray(96)
# primeira entrada: p2 falha
d10[0] = 12; d10[1] = 0
d10[2] = 2
d10[4] = 10; d10[5] = 0; d10[6] = 0; d10[7] = 0
d10[8] = 1; d10[9] = 0; d10[10] = 0; d10[11] = 0
d10[0x1C] = 2; d10[0x1D] = 0; d10[0x1E] = 0; d10[0x1F] = 0
d10[0x20] = 4; d10[0x21] = 0; d10[0x22] = 0; d10[0x23] = 0
d10[0x24] = 0; d10[0x25] = 0; d10[0x26] = 0; d10[0x27] = 0
d10[0x12] = 50
d10[0x13] = 10
# segunda entrada (offset 0x30): válida
d10[0x30] = 12; d10[0x31] = 0
d10[0x32] = 2
d10[0x34] = 10; d10[0x35] = 0; d10[0x36] = 0; d10[0x37] = 0
d10[0x38] = 0; d10[0x39] = 0; d10[0x3A] = 0; d10[0x3B] = 0
d10[0x4C] = 2; d10[0x4D] = 0; d10[0x4E] = 0; d10[0x4F] = 0
d10[0x50] = 4; d10[0x51] = 0; d10[0x52] = 0; d10[0x53] = 0
d10[0x54] = 0; d10[0x55] = 0; d10[0x56] = 0; d10[0x57] = 0
d10[0x42] = 50
d10[0x43] = 10
assert abs(efeitos_do_golpe(d10, 0, 0, 2) - 6.15) < 0.001

# Entrada com oe != 0 (offset base)
d11 = bytearray(48)
d11[0] = 12; d11[1] = 0
d11[2] = 2
d11[4] = 10; d11[5] = 0; d11[6] = 0; d11[7] = 0
d11[8] = 0; d11[9] = 0; d11[10] = 0; d11[11] = 0
d11[0x1C] = 2; d11[0x1D] = 0; d11[0x1E] = 0; d11[0x1F] = 0
d11[0x20] = 4; d11[0x21] = 0; d11[0x22] = 0; d11[0x23] = 0
d11[0x24] = 0; d11[0x25] = 0; d11[0x26] = 0; d11[0x27] = 0
d11[0x12] = 50
d11[0x13] = 10
# oe=10, k=0, n=1 -> p = 10 + 0x30*0 = 10
# mas a estrutura está no offset 0, não no 10 -> p+0x30=40 > len(d)=48? não, 40<48
# mas os checks falham porque d[10:12] != 12
# então total = 0
assert efeitos_do_golpe(d11, 10, 0, 1) == 0

# k > 0 pula entradas
d12 = bytearray(96)
# primeira entrada (offset 0): válida
d12[0] = 12; d12[1] = 0
d12[2] = 2
d12[4] = 10; d12[5] = 0; d12[6] = 0; d12[7] = 0
d12[8] = 0; d12[9] = 0; d12[10] = 0; d12[11] = 0
d12[0x1C] = 2; d12[0x1D] = 0; d12[0x1E] = 0; d12[0x1F] = 0
d12[0x20] = 4; d12[0x21] = 0; d12[0x22] = 0; d12[0x23] = 0
d12[0x24] = 0; d12[0x25] = 0; d12[0x26] = 0; d12[0x27] = 0
d12[0x12] = 50
d12[0x13] = 10
# segunda entrada (offset 0x30): válida
d12[0x30] = 12; d12[0x31] = 0
d12[0x32] = 2
d12[0x34] = 10; d12[0x35] = 0; d12[0x36] = 0; d12[0x37] = 0
d12[0x38] = 0; d12[0x39] = 0; d12[0x3A] = 0; d12[0x3B] = 0
d12[0x4C] = 2; d12[0x4D] = 0; d12[0x4E] = 0; d12[0x4F] = 0
d12[0x50] = 4; d12[0x51] = 0; d12[0x52] = 0; d12[0x53] = 0
d12[0x54] = 0; d12[0x55] = 0; d12[0x56] = 0; d12[0x57] = 0
d12[0x42] = 50
d12[0x43] = 10
# k=1, n=1 -> só a segunda entrada (i=1)
assert abs(efeitos_do_golpe(d12, 0, 1, 1) - 6.15) < 0.001


print("CERTO")

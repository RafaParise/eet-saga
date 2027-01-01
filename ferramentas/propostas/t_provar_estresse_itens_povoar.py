from funcao import povoar

# ARE minimo valido: cabecalho ate 0x54 + 6, offset 0x60, 1 ator (272 bytes)
base = bytearray(0x60 + 272)
# struct.pack_into("<IH", base, 0x54, 0x60, 1) -> offset=0x60 (little endian 4 bytes), count=1 (little endian 2 bytes)
base[0x54:0x58] = (0x60).to_bytes(4, "little")
base[0x58:0x5A] = (1).to_bytes(2, "little")
# ator molde (272 bytes) ja esta zerado em base[0x60:0x60+272]

# ficha minima: precisa ter bytes 0x280:0x2A0 (32 bytes) -> ficha >= 0x2A0 = 672
ficha = bytearray(672)
for i in range(32):
    ficha[0x280 + i] = i + 1

def ler_offset_count(are):
    return int.from_bytes(are[0x54:0x58], "little"), int.from_bytes(are[0x58:0x5A], "little")

def ler_4H(are, pos):
    return (int.from_bytes(are[pos:pos+2], "little"),
            int.from_bytes(are[pos+2:pos+4], "little"),
            int.from_bytes(are[pos+4:pos+6], "little"),
            int.from_bytes(are[pos+6:pos+8], "little"))

def ler_I(are, pos):
    return int.from_bytes(are[pos:pos+4], "little")

def ler_II(are, pos):
    return (int.from_bytes(are[pos:pos+4], "little"),
            int.from_bytes(are[pos+4:pos+8], "little"))

# 1) caso comum: adiciona 1 ator
are1 = povoar(bytes(base), [(ficha, 100, 200)])
assert len(are1) == len(base) + len(ficha) + 544  # 272 velhos + 272 novos
o, n = ler_offset_count(are1)
assert o == len(base) + len(ficha)
assert n == 2
# novo ator esta APOS os velhos (o + 272 * n_original)
novo = are1[o + 272:o + 544]
assert novo[0:32] == ficha[0x280:0x2A0]
x, y, x2, y2 = ler_4H(novo, 0x20)
assert x == 100 and y == 200 and x2 == 100 and y2 == 200
assert ler_I(novo, 0x40) == 0xFFFFFF
ptr, flen = ler_II(novo, 0x88)
assert ptr == len(base) and flen == len(ficha)

# 2) lista vazia: a funcao ainda anexa os velhos (comportamento atual)
are2 = povoar(bytes(base), [])
assert len(are2) == len(base) + 272  # base + velhos (1 ator * 272)
o2, n2 = ler_offset_count(are2)
assert o2 == len(base)
assert n2 == 1
# velhos estao no fim
velhos2 = are2[o2:o2+272]
assert velhos2 == bytes(base)[0x60:0x60+272]

# 3) limites de x, y (unsigned short: 0..65535)
are3 = povoar(bytes(base), [(ficha, 0, 0)])
o3, _ = ler_offset_count(are3)
novo3 = are3[o3 + 272:o3 + 544]
assert ler_4H(novo3, 0x20) == (0, 0, 0, 0)

are4 = povoar(bytes(base), [(ficha, 65535, 65535)])
o4, _ = ler_offset_count(are4)
novo4 = are4[o4 + 272:o4 + 544]
assert ler_4H(novo4, 0x20) == (65535, 65535, 65535, 65535)

# 4) multiplo atores (2)
are5 = povoar(bytes(base), [(ficha, 1, 2), (ficha, 3, 4)])
o5, n5 = ler_offset_count(are5)
assert n5 == 3
assert o5 == len(base) + 2 * len(ficha)
# novos atores estao APOS os velhos (1 ator original = 272 bytes)
n5a = are5[o5 + 272:o5 + 544]
assert ler_4H(n5a, 0x20) == (1, 2, 1, 2)
# segundo novo
n5b = are5[o5 + 544:o5 + 816]
assert ler_4H(n5b, 0x20) == (3, 4, 3, 4)
# ponteiros sequenciais
p1, _ = ler_II(n5a, 0x88)
p2, _ = ler_II(n5b, 0x88)
assert p1 == len(base)
assert p2 == len(base) + len(ficha)

# 5) ficha no tamanho minimo (672 bytes) - ja testado acima
# 6) ficha maior que o minimo
ficha_grande = bytearray(1000)
for i in range(32):
    ficha_grande[0x280 + i] = i + 10
are6 = povoar(bytes(base), [(ficha_grande, 5, 6)])
o6, n6 = ler_offset_count(are6)
assert n6 == 2
# novo ator esta APOS os velhos (1 ator original = 272 bytes)
n6a = are6[o6 + 272:o6 + 544]
assert n6a[0:32] == ficha_grande[0x280:0x2A0]
p6, fl6 = ler_II(n6a, 0x88)
assert p6 == len(base)
assert fl6 == len(ficha_grande)

# 7) offset original nao-zero (ja e 0x60 no base)
# 8) contador original > 1
base2 = bytearray(0x60 + 272 * 5)
base2[0x54:0x58] = (0x60).to_bytes(4, "little")
base2[0x58:0x5A] = (5).to_bytes(2, "little")
are7 = povoar(bytes(base2), [(ficha, 7, 8)])
o7, n7 = ler_offset_count(are7)
assert n7 == 6
assert o7 == len(base2) + len(ficha)

print("CERTO")

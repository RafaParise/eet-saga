from funcao import listas_cre, struct

def p4(v):
    return v.to_bytes(4, "little")

# Caso comum: 2 efeitos, 3 magias conhecidas, 1 magia memorizada
d = bytearray(0x2C4 + 8 + 2*264 + 3*12 + 1*12)
d[0x2C4:0x2C4+8] = p4(0x2C4 + 8) + p4(2)
d[0x2A0:0x2A0+8] = p4(0x2C4 + 8 + 2*264) + p4(3)
d[0x2B0:0x2B0+8] = p4(0x2C4 + 8 + 2*264 + 3*12) + p4(1)
for i in range(2):
    d[0x2C4 + 8 + i*264:0x2C4 + 8 + (i+1)*264] = b"E" * 264
for i in range(3):
    d[0x2C4 + 8 + 2*264 + i*12:0x2C4 + 8 + 2*264 + (i+1)*12] = b"K" * 12
d[0x2C4 + 8 + 2*264 + 3*12:0x2C4 + 8 + 2*264 + 4*12] = b"M" * 12
efeitos, conhecidas, memorizadas = listas_cre(bytes(d))
assert len(efeitos) == 2 and all(len(e) == 264 for e in efeitos)
assert len(conhecidas) == 3 and all(len(k) == 12 for k in conhecidas)
assert len(memorizadas) == 1 and all(len(m) == 12 for m in memorizadas)

# Listas vazias (q=0)
d = bytearray(0x2C4 + 8)
d[0x2C4:0x2C4+8] = p4(0) + p4(0)
d[0x2A0:0x2A0+8] = p4(0) + p4(0)
d[0x2B0:0x2B0+8] = p4(0) + p4(0)
efeitos, conhecidas, memorizadas = listas_cre(bytes(d))
assert efeitos == [] and conhecidas == [] and memorizadas == []

# Limite: q=1 (um item em cada)
d = bytearray(0x2C4 + 8 + 264 + 12 + 12)
d[0x2C4:0x2C4+8] = p4(0x2C4 + 8) + p4(1)
d[0x2A0:0x2A0+8] = p4(0x2C4 + 8 + 264) + p4(1)
d[0x2B0:0x2B0+8] = p4(0x2C4 + 8 + 264 + 12) + p4(1)
d[0x2C4 + 8:0x2C4 + 8 + 264] = b"E" * 264
d[0x2C4 + 8 + 264:0x2C4 + 8 + 264 + 12] = b"K" * 12
d[0x2C4 + 8 + 264 + 12:0x2C4 + 8 + 264 + 24] = b"M" * 12
efeitos, conhecidas, memorizadas = listas_cre(bytes(d))
assert len(efeitos) == 1 and len(conhecidas) == 1 and len(memorizadas) == 1

# Limite: offset aponta para o final exato dos dados (o + tam*q == len(d))
d = bytearray(0x2C4 + 8 + 264)
d[0x2C4:0x2C4+8] = p4(0x2C4 + 8) + p4(1)
d[0x2A0:0x2A0+8] = p4(0) + p4(0)
d[0x2B0:0x2B0+8] = p4(0) + p4(0)
d[0x2C4 + 8:0x2C4 + 8 + 264] = b"E" * 264
efeitos, conhecidas, memorizadas = listas_cre(bytes(d))
assert len(efeitos) == 1 and conhecidas == [] and memorizadas == []

# Erro: dados insuficientes para struct.unpack_from no primeiro offset (0x2C4 = 708)
try:
    listas_cre(b"curto")
except struct.error:
    pass
else:
    assert False, "esperava struct.error"

# Erro: dados insuficientes para struct.unpack_from no segundo offset (0x2A0 = 672)
d = bytearray(0x2A0 + 4)
d[0x2C4:0x2C4+8] = p4(0) + p4(0)
try:
    listas_cre(bytes(d))
except struct.error:
    pass
else:
    assert False, "esperava struct.error no offset 0x2A0"

# Erro: dados insuficientes para struct.unpack_from no terceiro offset (0x2B0 = 688)
d = bytearray(0x2B0 + 4)
d[0x2C4:0x2C4+8] = p4(0) + p4(0)
d[0x2A0:0x2A0+8] = p4(0) + p4(0)
try:
    listas_cre(bytes(d))
except struct.error:
    pass
else:
    assert False, "esperava struct.error no offset 0x2B0"

# Offset alem do fim: fatiamento em Python nao levanta erro, devolve vazio
d = bytearray(0x2C4 + 8)
d[0x2C4:0x2C4+8] = p4(9999) + p4(1)
d[0x2A0:0x2A0+8] = p4(0) + p4(0)
d[0x2B0:0x2B0+8] = p4(0) + p4(0)
efeitos, conhecidas, memorizadas = listas_cre(bytes(d))
assert efeitos == [b""] and conhecidas == [] and memorizadas == []

# q > 0 mas dados insuficientes para fatias completas: fatiamento devolve o que ha
d = bytearray(0x2C4 + 8)
d[0x2C4:0x2C4+8] = p4(0x2C4 + 8) + p4(2)
d[0x2A0:0x2A0+8] = p4(0) + p4(0)
d[0x2B0:0x2B0+8] = p4(0) + p4(0)
efeitos, conhecidas, memorizadas = listas_cre(bytes(d))
assert len(efeitos) == 2 and efeitos[0] == b"" and efeitos[1] == b""

print("CERTO")

from funcao import formas, struct

# Caso comum: hn=1, q=2 (um efeito em COM_RECURSO, outro não)
# Header em 0x64: ho=0x80, hn=1, eo=0x100
d = bytearray(0x200)
d[0x64:0x6C] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
d[0x8C] = 5
d[0x8E:0x94] = (10).to_bytes(2, "little") + (3).to_bytes(2, "little") + (7).to_bytes(2, "little")
d[0x9E:0xA2] = (2).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[0xA6:0xA8] = (99).to_bytes(2, "little")
d[0x100:0x102] = (146).to_bytes(2, "little")
d[0x102:0x130] = bytes(46)
d[0x130:0x132] = (999).to_bytes(2, "little")
d[0x132:0x160] = bytes(46)

r = formas(bytes(d))
assert r == [(3, 5, 10, 7, 99, [d[0x100:0x130], d[0x130:0x144] + bytes(8) + d[0x14C:0x160]])]

# Limite: hn=0 (lista vazia)
d2 = bytearray(0x200)
d2[0x64:0x6C] = (0x80).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
assert formas(bytes(d2)) == []

# Limite: q=0 (sem efeitos)
d3 = bytearray(0x200)
d3[0x64:0x6C] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
d3[0x8C] = 1
d3[0x8E:0x94] = (5).to_bytes(2, "little") + (2).to_bytes(2, "little") + (3).to_bytes(2, "little")
d3[0x9E:0xA2] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d3[0xA6:0xA8] = (10).to_bytes(2, "little")
assert formas(bytes(d3)) == [(2, 1, 5, 3, 10, [])]

# Cada valor de COM_RECURSO (146, 174, 177, 215) mantém efeito inteiro
for val in (146, 174, 177, 215):
    d4 = bytearray(0x200)
    d4[0x64:0x6C] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
    d4[0x8C] = 2
    d4[0x8E:0x94] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
    d4[0x9E:0xA2] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
    d4[0xA6:0xA8] = (1).to_bytes(2, "little")
    d4[0x100:0x102] = val.to_bytes(2, "little")
    d4[0x102:0x130] = b"X" * 46
    r4 = formas(bytes(d4))
    assert r4[0][5][0] == d4[0x100:0x130]

# Valor fora de COM_RECURSO (ex.: 145, 147, 216) corta o efeito
for val in (145, 147, 216):
    d5 = bytearray(0x200)
    d5[0x64:0x6C] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
    d5[0x8C] = 3
    d5[0x8E:0x94] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
    d5[0x9E:0xA2] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
    d5[0xA6:0xA8] = (1).to_bytes(2, "little")
    d5[0x100:0x102] = val.to_bytes(2, "little")
    d5[0x102:0x130] = b"Y" * 46
    r5 = formas(bytes(d5))
    esperado = d5[0x100:0x114] + bytes(8) + d5[0x11C:0x130]
    assert r5[0][5][0] == esperado

# hn=2 (duas entradas)
d6 = bytearray(0x300)
d6[0x64:0x6C] = (0x80).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x180).to_bytes(4, "little")
# Entrada 0 em ho=0x80
d6[0x8C] = 10
d6[0x8E:0x94] = (11).to_bytes(2, "little") + (12).to_bytes(2, "little") + (13).to_bytes(2, "little")
d6[0x9E:0xA2] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d6[0xA6:0xA8] = (100).to_bytes(2, "little")
# Efeito 0 em eo=0x180 (k=0)
d6[0x180:0x182] = (174).to_bytes(2, "little")
d6[0x182:0x1B0] = b"A" * 46
# Entrada 1 em ho+40=0xA8
d6[0xB4] = 20
d6[0xB6:0xBC] = (21).to_bytes(2, "little") + (22).to_bytes(2, "little") + (23).to_bytes(2, "little")
d6[0xC6:0xCA] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
d6[0xCE:0xD0] = (200).to_bytes(2, "little")
# Efeito 1 em eo+48=0x1B0 (k=1)
d6[0x1B0:0x1B2] = (999).to_bytes(2, "little")
d6[0x1B2:0x1E0] = b"B" * 46
r6 = formas(bytes(d6))
assert len(r6) == 2
assert r6[0] == (12, 10, 11, 13, 100, [d6[0x180:0x1B0]])
assert r6[1][5][0] == d6[0x1B0:0x1C4] + bytes(8) + d6[0x1CC:0x1E0]

# Dados curtos (struct.error do struct.unpack_from)
try:
    formas(b"curto")
except struct.error:
    pass
else:
    assert False, "deveria levantar struct.error com dados curtos"

print("CERTO")

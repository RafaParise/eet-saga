from funcao import dano_extra, struct

# Caso comum: p1>=0, salva sem flags, sem SO_EM_VOLTA
d = bytes(0x30)
d = d[:4] + (10).to_bytes(4, "little", signed=True) + d[8:]
d = d[:0x1C] + (2).to_bytes(4, "little") + (6).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little") + d[0x30:]
d = d[:0x12] + (50).to_bytes(1, "little") + (0).to_bytes(1, "little") + d[0x14:]
v_base = (10 + 2 * (6 + 1) / 2) * 51 / 100
assert dano_extra(d, 0) == (v_base, 0)

# salva & 0x1F verdadeiro, especial & 0x100 verdadeiro -> *0.75
d2 = bytes(0x30)
d2 = d2[:4] + (10).to_bytes(4, "little", signed=True) + d2[8:]
d2 = d2[:0x1C] + (2).to_bytes(4, "little") + (6).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0x100).to_bytes(4, "little") + d2[0x30:]
d2 = d2[:0x12] + (50).to_bytes(1, "little") + (0).to_bytes(1, "little") + d2[0x14:]
assert dano_extra(d2, 0) == (v_base * 0.75, 0)

# salva & 0x1F verdadeiro, especial & 0x100 falso -> *0.5
d3 = bytes(0x30)
d3 = d3[:4] + (10).to_bytes(4, "little", signed=True) + d3[8:]
d3 = d3[:0x1C] + (2).to_bytes(4, "little") + (6).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little") + d3[0x30:]
d3 = d3[:0x12] + (50).to_bytes(1, "little") + (0).to_bytes(1, "little") + d3[0x14:]
assert dano_extra(d3, 0) == (v_base * 0.5, 0)

# salva & SO_EM_VOLTA verdadeiro -> (0, v)
d4 = bytes(0x30)
d4 = d4[:4] + (10).to_bytes(4, "little", signed=True) + d4[8:]
d4 = d4[:0x1C] + (2).to_bytes(4, "little") + (6).to_bytes(4, "little") + (0x1000000).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little") + d4[0x30:]
d4 = d4[:0x12] + (50).to_bytes(1, "little") + (0).to_bytes(1, "little") + d4[0x14:]
assert dano_extra(d4, 0) == (0, v_base)

# p1 negativo -> v = 0
d5 = bytes(0x30)
d5 = d5[:4] + (-5).to_bytes(4, "little", signed=True) + d5[8:]
d5 = d5[:0x1C] + (2).to_bytes(4, "little") + (6).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little") + d5[0x30:]
d5 = d5[:0x12] + (50).to_bytes(1, "little") + (0).to_bytes(1, "little") + d5[0x14:]
assert dano_extra(d5, 0) == (0, 0)

# Limite min/max: d[p+0x12] - d[p+0x13] + 1 = 0 -> fator 0
d6 = bytes(0x30)
d6 = d6[:4] + (10).to_bytes(4, "little", signed=True) + d6[8:]
d6 = d6[:0x1C] + (2).to_bytes(4, "little") + (6).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little") + d6[0x30:]
d6 = d6[:0x12] + (0).to_bytes(1, "little") + (1).to_bytes(1, "little") + d6[0x14:]
assert dano_extra(d6, 0) == (0, 0)

# Limite min/max: = 100 -> fator 1
d7 = bytes(0x30)
d7 = d7[:4] + (10).to_bytes(4, "little", signed=True) + d7[8:]
d7 = d7[:0x1C] + (2).to_bytes(4, "little") + (6).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little") + d7[0x30:]
d7 = d7[:0x12] + (100).to_bytes(1, "little") + (1).to_bytes(1, "little") + d7[0x14:]
v100 = 10 + 2 * (6 + 1) / 2 * 100 / 100
assert dano_extra(d7, 0) == (v100, 0)

# Limite min/max: = 101 -> fator 1 (teto em 100)
d8 = bytes(0x30)
d8 = d8[:4] + (10).to_bytes(4, "little", signed=True) + d8[8:]
d8 = d8[:0x1C] + (2).to_bytes(4, "little") + (6).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little") + d8[0x30:]
d8 = d8[:0x12] + (101).to_bytes(1, "little") + (0).to_bytes(1, "little") + d8[0x14:]
assert dano_extra(d8, 0) == (v100, 0)

# p fora do range -> struct.error
try:
    dano_extra(bytes(10), 0)
    assert False, "esperava erro"
except struct.error:
    pass

# d vazio -> struct.error
try:
    dano_extra(b"", 0)
    assert False, "esperava erro"
except struct.error:
    pass

print("CERTO")

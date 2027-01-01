from funcao import efeitos_spl

# Caso comum: dado válido com 1 habilidade e 1 efeito
d = bytearray(600)
# offset 0x64: oa=0x72, na=1, oe=0x100
d[0x64:0x6E] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
# habilidade em 0x72: level_req em p+0x10 = 1
d[0x72 + 0x10:0x72 + 0x12] = (1).to_bytes(2, "little")
# melhor+0x1E: n=1, ini=0
d[0x72 + 0x1E:0x72 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
# efeito em 0x100: op=10, p1=5, p2=3, tempo=60, rec="spell"
d[0x100:0x100+13] = (10).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (5).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little", signed=True) + (60).to_bytes(1, "little")
d[0x100+0x14:0x100+0x1C] = b"spell\0\0\0"
assert efeitos_spl(bytes(d), 1) == [(10, 5, 3, 60, "spell")]

# Limite: nivel 0 -> max(nivel,1)=1, level_req=1 passa
assert efeitos_spl(bytes(d), 0) == [(10, 5, 3, 60, "spell")]

# Limite: nivel 1 -> max=1, level_req=1 passa
assert efeitos_spl(bytes(d), 1) == [(10, 5, 3, 60, "spell")]

# Limite: nivel 2 -> max=2, level_req=1 passa
assert efeitos_spl(bytes(d), 2) == [(10, 5, 3, 60, "spell")]

# level_req=2, nivel=1 -> max=1, 2<=1 falso -> sem habilidade -> []
d2 = bytearray(600)
d2[0x64:0x6E] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
d2[0x72 + 0x10:0x72 + 0x12] = (2).to_bytes(2, "little")
d2[0x72 + 0x1E:0x72 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d2[0x100:0x100+13] = (10).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (5).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little", signed=True) + (60).to_bytes(1, "little")
d2[0x100+0x14:0x100+0x1C] = b"spell\0\0\0"
assert efeitos_spl(bytes(d2), 1) == []

# level_req=2, nivel=2 -> max=2, 2<=2 verdade -> pega habilidade
assert efeitos_spl(bytes(d2), 2) == [(10, 5, 3, 60, "spell")]

# Duas habilidades: pega a última que passa (melhor sobrescreve)
d3 = bytearray(800)
d3[0x64:0x6E] = (0x72).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x200).to_bytes(4, "little")
# hab 0 em 0x72: level_req=1
d3[0x72 + 0x10:0x72 + 0x12] = (1).to_bytes(2, "little")
d3[0x72 + 0x1E:0x72 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
# hab 1 em 0x9A: level_req=2
d3[0x9A + 0x10:0x9A + 0x12] = (2).to_bytes(2, "little")
d3[0x9A + 0x1E:0x9A + 0x22] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")  # ini=1
# efeito 0 em 0x200
d3[0x200:0x200+13] = (10).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (5).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little", signed=True) + (60).to_bytes(1, "little")
d3[0x200+0x14:0x200+0x1C] = b"spell0\0\0"
# efeito 1 em 0x230
d3[0x230:0x230+13] = (20).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (7).to_bytes(4, "little", signed=True) + (4).to_bytes(4, "little", signed=True) + (120).to_bytes(1, "little")
d3[0x230+0x14:0x230+0x1C] = b"spell1\0\0"
# nivel=1 -> só hab 0 passa -> ini=0, n=1 -> efeito 0
assert efeitos_spl(bytes(d3), 1) == [(10, 5, 3, 60, "spell0")]
# nivel=2 -> hab 1 passa por último -> ini=1, n=1 -> efeito 1
assert efeitos_spl(bytes(d3), 2) == [(20, 7, 4, 120, "spell1")]

# Vários efeitos na mesma habilidade (n=2, ini=0)
d4 = bytearray(800)
d4[0x64:0x6E] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(4, "little")
d4[0x72 + 0x10:0x72 + 0x12] = (1).to_bytes(2, "little")
d4[0x72 + 0x1E:0x72 + 0x22] = (2).to_bytes(2, "little") + (0).to_bytes(2, "little")
# efeito 0
d4[0x200:0x200+13] = (10).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (5).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little", signed=True) + (60).to_bytes(1, "little")
d4[0x200+0x14:0x200+0x1C] = b"spell0\0\0"
# efeito 1
d4[0x230:0x230+13] = (20).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (7).to_bytes(4, "little", signed=True) + (4).to_bytes(4, "little", signed=True) + (120).to_bytes(1, "little")
d4[0x230+0x14:0x230+0x1C] = b"spell1\0\0"
assert efeitos_spl(bytes(d4), 1) == [(10, 5, 3, 60, "spell0"), (20, 7, 4, 120, "spell1")]

# Recurso: termina em null, latin-1, lowercase
d5 = bytearray(600)
d5[0x64:0x6E] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
d5[0x72 + 0x10:0x72 + 0x12] = (1).to_bytes(2, "little")
d5[0x72 + 0x1E:0x72 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d5[0x100:0x100+13] = (10).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (5).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little", signed=True) + (60).to_bytes(1, "little")
d5[0x100+0x14:0x100+0x1C] = b"SPELL\0\0\0"
assert efeitos_spl(bytes(d5), 1) == [(10, 5, 3, 60, "spell")]

# Recurso: sem null (8 bytes) -> pega tudo
d6 = bytearray(600)
d6[0x64:0x6E] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
d6[0x72 + 0x10:0x72 + 0x12] = (1).to_bytes(2, "little")
d6[0x72 + 0x1E:0x72 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d6[0x100:0x100+13] = (10).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (5).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little", signed=True) + (60).to_bytes(1, "little")
d6[0x100+0x14:0x100+0x1C] = b"ABCDEFGH"
assert efeitos_spl(bytes(d6), 1) == [(10, 5, 3, 60, "abcdefgh")]

# Dado curto (< 0x72) -> []
assert efeitos_spl(b"", 1) == []
assert efeitos_spl(bytes(100), 1) == []

# na = 0 -> []
d7 = bytearray(600)
d7[0x64:0x6E] = (0x72).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
assert efeitos_spl(bytes(d7), 1) == []

# melhor is None (nenhuma habilidade passa) -> []
d8 = bytearray(600)
d8[0x64:0x6E] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
d8[0x72 + 0x10:0x72 + 0x12] = (5).to_bytes(2, "little")  # level_req=5
d8[0x72 + 0x1E:0x72 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert efeitos_spl(bytes(d8), 1) == []

# p1/p2 negativos (signed int)
d9 = bytearray(600)
d9[0x64:0x6E] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little")
d9[0x72 + 0x10:0x72 + 0x12] = (1).to_bytes(2, "little")
d9[0x72 + 0x1E:0x72 + 0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d9[0x100:0x100+13] = (10).to_bytes(2, "little") + (0).to_bytes(1, "little") + (0).to_bytes(1, "little") + (-5).to_bytes(4, "little", signed=True) + (-3).to_bytes(4, "little", signed=True) + (60).to_bytes(1, "little")
d9[0x100+0x14:0x100+0x1C] = b"spell\0\0\0"
assert efeitos_spl(bytes(d9), 1) == [(10, -5, -3, 60, "spell")]

print("CERTO")

from funcao import por_nivel

# b mínimo válido: 0x9A bytes (154)
b_min = bytes(0x9A)

# caso comum: duas formas com efeitos
b = b_min
formas = [(1, [b"efeito1", b"efeito2"]), (2, [b"efeito3"])]
res = por_nivel(b, formas)
assert len(res) > 0x72
assert res[0x64:0x68] == (0x72).to_bytes(4, "little")
assert res[0x68:0x6A] == (2).to_bytes(2, "little")
assert res[0x6A:0x6E] == (0x72 + 2 * 0x28).to_bytes(4, "little")

# lista vazia: deve devolver só o topo com 0 formas (topo é modificado em 0x64)
res = por_nivel(b, [])
assert res[0x68:0x6A] == (0).to_bytes(2, "little")
assert res[0x6A:0x6E] == (0x72).to_bytes(4, "little")
assert len(res) == 0x72
# topo original preservado exceto em 0x64-0x6D
assert res[:0x64] == b[:0x64]
assert res[0x6E:0x72] == b[0x6E:0x72]

# uma forma, efeitos vazios
res = por_nivel(b, [(5, [])])
assert res[0x68:0x6A] == (1).to_bytes(2, "little")
assert res[0x6A:0x6E] == (0x72 + 1 * 0x28).to_bytes(4, "little")
# cabeçalho da forma: nível 5 em 0x10, len(efs)=0 e i=0 em 0x1E
cab = res[0x72:0x72+0x28]
assert cab[0x10:0x12] == (5).to_bytes(2, "little")
assert cab[0x1E:0x22] == (0).to_bytes(2, "little") + (0).to_bytes(2, "little")

# limites de nível: 0, 1, 65535 (max uint16)
for nv in (0, 1, 65535):
    res = por_nivel(b, [(nv, [b"x"])])
    cab = res[0x72:0x72+0x28]
    assert cab[0x10:0x12] == nv.to_bytes(2, "little")

# limites de len(efs): 0, 1, 65535
for qtd in (0, 1, 65535):
    efs = [b"x"] * qtd if qtd <= 3 else [b"x"] * 3  # evita bytes enorme no teste
    res = por_nivel(b, [(1, efs)])
    cab = res[0x72:0x72+0x28]
    assert cab[0x1E:0x20] == (len(efs)).to_bytes(2, "little")

# i (índice acumulado) cresce corretamente
res = por_nivel(b, [(1, [b"a"]), (2, [b"b", b"c"]), (3, [])])
cab1 = res[0x72:0x72+0x28]
cab2 = res[0x72+0x28:0x72+2*0x28]
cab3 = res[0x72+2*0x28:0x72+3*0x28]
assert cab1[0x1E:0x22] == (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert cab2[0x1E:0x22] == (2).to_bytes(2, "little") + (1).to_bytes(2, "little")
assert cab3[0x1E:0x22] == (0).to_bytes(2, "little") + (3).to_bytes(2, "little")

# corpo concatena efeitos na ordem
res = por_nivel(b, [(1, [b"AA", b"BB"]), (2, [b"CC"])])
corpo = res[0x72 + 2*0x28:]
assert corpo == b"AABBCC"

# b maior que o mínimo: topo preserva bytes originais exceto 0x64-0x6D
b_grande = b"X" * 200
res = por_nivel(b_grande, [(1, [])])
assert res[:0x64] == b_grande[:0x64]
assert res[0x6E:0x72] == b_grande[0x6E:0x72]

print("CERTO")

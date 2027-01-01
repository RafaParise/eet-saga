from funcao import ataques

# vazio
assert ataques(b"") == []

# curto demais (< 0x72)
assert ataques(b"ITM " + b"\x00" * 100) == []

# magic errado
assert ataques(b"XXX " + b"\x00" * 110) == []

# tipo invalido no offset 0x1C (15 = um a menos do 16)
b_tipo15 = b"ITM " + b"\x00" * 24 + (15).to_bytes(2, "little") + b"\x00" * 200
assert ataques(b_tipo15) == []

# tipo valido 16 (adaga) - limite inferior
b_tipo16 = b"ITM " + b"\x00" * 24 + (16).to_bytes(2, "little") + b"\x00" * 200
b_tipo16 = b_tipo16[:0x64] + (114).to_bytes(4, "little") + (1).to_bytes(2, "little") + b_tipo16[0x6A:]
b_tipo16 = b_tipo16[:114] + b"\x05" + b_tipo16[115:]
assert ataques(b_tipo16) == [(114, 5)]

# tipo 17 (um a mais do 16, invalido)
b_tipo17 = b"ITM " + b"\x00" * 24 + (17).to_bytes(2, "little") + b"\x00" * 200
assert ataques(b_tipo17) == []

# tipo 20 (um a menos do 21)
b_tipo20 = b"ITM " + b"\x00" * 24 + (20).to_bytes(2, "little") + b"\x00" * 200
assert ataques(b_tipo20) == []

# tipo 21 (martelo) - valido
b_tipo21 = b"ITM " + b"\x00" * 24 + (21).to_bytes(2, "little") + b"\x00" * 200
b_tipo21 = b_tipo21[:0x64] + (114).to_bytes(4, "little") + (2).to_bytes(2, "little") + b_tipo21[0x6A:]
b_tipo21 = b_tipo21[:114] + b"\x07" + b_tipo21[115:]
b_tipo21 = b_tipo21[:170] + b"\x09" + b_tipo21[171:]
assert ataques(b_tipo21) == [(114, 7), (170, 9)]

# tipo 22 (um a mais do 21, invalido)
b_tipo22 = b"ITM " + b"\x00" * 24 + (22).to_bytes(2, "little") + b"\x00" * 200
assert ataques(b_tipo22) == []

# tipo 23 (um a menos do 24)
b_tipo23 = b"ITM " + b"\x00" * 24 + (23).to_bytes(2, "little") + b"\x00" * 200
assert ataques(b_tipo23) == []

# tipo 24 (dardo) - valido
b_tipo24 = b"ITM " + b"\x00" * 24 + (24).to_bytes(2, "little") + b"\x00" * 200
b_tipo24 = b_tipo24[:0x64] + (114).to_bytes(4, "little") + (1).to_bytes(2, "little") + b_tipo24[0x6A:]
b_tipo24 = b_tipo24[:114] + b"\x0A" + b_tipo24[115:]
assert ataques(b_tipo24) == [(114, 10)]

# tipo 25 (machado) - valido
b_tipo25 = b"ITM " + b"\x00" * 24 + (25).to_bytes(2, "little") + b"\x00" * 200
b_tipo25 = b_tipo25[:0x64] + (114).to_bytes(4, "little") + (1).to_bytes(2, "little") + b_tipo25[0x6A:]
b_tipo25 = b_tipo25[:114] + b"\x0B" + b_tipo25[115:]
assert ataques(b_tipo25) == [(114, 11)]

# tipo 26 (um a mais do 25, invalido)
b_tipo26 = b"ITM " + b"\x00" * 24 + (26).to_bytes(2, "little") + b"\x00" * 200
assert ataques(b_tipo26) == []

# tipo 28 (um a menos do 29)
b_tipo28 = b"ITM " + b"\x00" * 24 + (28).to_bytes(2, "little") + b"\x00" * 200
assert ataques(b_tipo28) == []

# tipo 29 (azagaia) - valido, limite superior
b_tipo29 = b"ITM " + b"\x00" * 24 + (29).to_bytes(2, "little") + b"\x00" * 200
b_tipo29 = b_tipo29[:0x64] + (114).to_bytes(4, "little") + (1).to_bytes(2, "little") + b_tipo29[0x6A:]
b_tipo29 = b_tipo29[:114] + b"\x0C" + b_tipo29[115:]
assert ataques(b_tipo29) == [(114, 12)]

# tipo 30 (um a mais do 29, invalido)
b_tipo30 = b"ITM " + b"\x00" * 24 + (30).to_bytes(2, "little") + b"\x00" * 200
assert ataques(b_tipo30) == []

# n=0 (sem ataques)
b_n0 = b"ITM " + b"\x00" * 24 + (16).to_bytes(2, "little") + b"\x00" * 200
b_n0 = b_n0[:0x64] + (114).to_bytes(4, "little") + (0).to_bytes(2, "little") + b_n0[0x6A:]
assert ataques(b_n0) == []

# q + 56 > len(b) (entrada truncada, deve ser filtrada)
b_trunc = b"ITM " + b"\x00" * 24 + (16).to_bytes(2, "little") + b"\x00" * 200
b_trunc = b_trunc[:0x64] + (114).to_bytes(4, "little") + (2).to_bytes(2, "little") + b_trunc[0x6A:]
b_trunc = b_trunc[:114] + b"\x0D"
# truncar para 150 bytes (q=114 precisa 170)
b_trunc = b_trunc[:150]
assert ataques(b_trunc) == []

print("CERTO")

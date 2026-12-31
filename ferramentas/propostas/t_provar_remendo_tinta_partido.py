from funcao import partido

# Caso comum: 2 golpes, 3 efeitos (um filtrado 7/8/9)
# Cabeçalho em 0x64: oh, nh, oe, ie, ne = struct.unpack_from("<IHIHH", b, 0x64)
# oh=114, nh=2, oe=114+112=226, ie=0, ne=3
b = bytearray(226 + 48 * 3)
b[0x64:0x68] = b"\x72\x00\x00\x00"  # oh=114
b[0x68:0x6A] = b"\x02\x00"          # nh=2
b[0x6A:0x6E] = b"\xE2\x00\x00\x00"  # oe=226
b[0x6E:0x70] = b"\x00\x00"          # ie=0
b[0x70:0x72] = b"\x03\x00"          # ne=3
# golpe 1 em oh+0: n=1, k=0 em offset 0x1E
b[114 + 0x1E:114 + 0x20] = b"\x01\x00\x00\x00"
# golpe 2 em oh+56: n=2, k=1
b[114 + 56 + 0x1E:114 + 56 + 0x20] = b"\x02\x00\x01\x00"
# efeito 0 em oe+0: tipo 1 (inclui)
b[226 + 0:226 + 2] = b"\x01\x00"
# efeito 1 em oe+48: tipo 7 (filtra)
b[226 + 48:226 + 50] = b"\x07\x00"
# efeito 2 em oe+96: tipo 2 (inclui)
b[226 + 96:226 + 98] = b"\x02\x00"

cab, golpes, efs, dos = partido(bytes(b))
assert len(cab) == 0x64
assert len(golpes) == 2
assert all(len(g) == 56 for g in golpes)
assert golpes[0][0x20:0x22] == b"\0\0"
assert golpes[1][0x20:0x22] == b"\0\0"
assert len(efs) == 2
assert int.from_bytes(efs[0][:2], "little") == 1
assert int.from_bytes(efs[1][:2], "little") == 2
assert len(dos) == 2
assert len(dos[0]) == 1
assert len(dos[1]) == 2

# Limite: nh=0 (sem golpes)
b2 = bytearray(114)
b2[0x64:0x68] = b"\x72\x00\x00\x00"  # oh=114
b2[0x68:0x6A] = b"\x00\x00"          # nh=0
b2[0x6A:0x6E] = b"\x72\x00\x00\x00"  # oe=114
b2[0x6E:0x70] = b"\x00\x00"          # ie=0
b2[0x70:0x72] = b"\x00\x00"          # ne=0
cab2, golpes2, efs2, dos2 = partido(bytes(b2))
assert len(golpes2) == 0
assert len(dos2) == 0
assert len(efs2) == 0

# Limite: ne=0 (sem efeitos no intervalo)
b3 = bytearray(114 + 48)
b3[0x64:0x68] = b"\x72\x00\x00\x00"
b3[0x68:0x6A] = b"\x00\x00"
b3[0x6A:0x6E] = b"\x72\x00\x00\x00"
b3[0x6E:0x70] = b"\x00\x00"
b3[0x70:0x72] = b"\x00\x00"
cab3, golpes3, efs3, dos3 = partido(bytes(b3))
assert len(efs3) == 0

# Limite: ie no fim (ie == len(ef))
b4 = bytearray(114 + 48)
b4[0x64:0x68] = b"\x72\x00\x00\x00"
b4[0x68:0x6A] = b"\x00\x00"
b4[0x6A:0x6E] = b"\x72\x00\x00\x00"
b4[0x6E:0x70] = b"\x01\x00"          # ie=1
b4[0x70:0x72] = b"\x00\x00"          # ne=0
cab4, golpes4, efs4, dos4 = partido(bytes(b4))
assert len(efs4) == 0

# Limite: ie+ne passa do fim (corte natural do slice)
b5 = bytearray(114 + 48)
b5[0x64:0x68] = b"\x72\x00\x00\x00"
b5[0x68:0x6A] = b"\x00\x00"
b5[0x6A:0x6E] = b"\x72\x00\x00\x00"
b5[0x6E:0x70] = b"\x00\x00"          # ie=0
b5[0x70:0x72] = b"\x05\x00"          # ne=5
b5[114:116] = b"\x01\x00"            # efeito tipo 1
cab5, golpes5, efs5, dos5 = partido(bytes(b5))
assert len(efs5) == 1
assert int.from_bytes(efs5[0][:2], "little") == 1

# Filtro: tipo 8 e 9 também são excluídos
b6 = bytearray(114 + 48 * 3)
b6[0x64:0x68] = b"\x72\x00\x00\x00"
b6[0x68:0x6A] = b"\x00\x00"
b6[0x6A:0x6E] = b"\x72\x00\x00\x00"
b6[0x6E:0x70] = b"\x00\x00"
b6[0x70:0x72] = b"\x03\x00"
b6[114:116] = b"\x08\x00"            # tipo 8
b6[114+48:114+50] = b"\x09\x00"      # tipo 9
b6[114+96:114+98] = b"\x05\x00"      # tipo 5
cab6, golpes6, efs6, dos6 = partido(bytes(b6))
assert len(efs6) == 1
assert int.from_bytes(efs6[0][:2], "little") == 5

# Erro: entrada nao suporta buffer (TypeError)
try:
    partido("curto")
    assert False, "esperava TypeError"
except TypeError:
    pass

print("CERTO")

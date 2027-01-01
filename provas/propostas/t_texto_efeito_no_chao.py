from funcao import no_chao

# Caso comum: len >= 0x226, pro[8:10] == 3, marcas & 0x300 == 0, vezes > 1
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 0
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 30
pro[0x211] = 0
pro[0x216] = 5
assert no_chao(pro, 2, 0) == 30 * (5 - 1) / 15

# Limite len == 0x226 (exato)
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 0
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 2
assert no_chao(pro, 1, 0) == 15 * (2 - 1) / 15

# Limite len == 0x225 (um a menos -> retorna 0)
pro = bytearray(0x225)
pro[8] = 3
pro[9] = 0
assert no_chao(pro, 1, 0) == 0

# Limite pro[8:10] == 3 (exato)
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 0
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 2
assert no_chao(pro, 1, 0) == 1.0

# Limite pro[8:10] == 2 (um a menos -> retorna 0)
pro = bytearray(0x226)
pro[8] = 2
pro[9] = 0
assert no_chao(pro, 1, 0) == 0

# Limite pro[8:10] == 4 (um a mais -> retorna 0)
pro = bytearray(0x226)
pro[8] = 4
pro[9] = 0
assert no_chao(pro, 1, 0) == 0

# marcas & 0x300 != 0, vezes < 2 (vezes = 1 -> max(1,1)*nv)
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 3
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 1
assert no_chao(pro, 3, 0) == 15 * (3 - 1) / 15

# marcas & 0x300 != 0, vezes == 0 (max(1,0)*nv = nv)
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 3
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 0
assert no_chao(pro, 4, 0) == 15 * (4 - 1) / 15

# marcas & 0x300 != 0, vezes >= 2 (vezes = vezes * nv)
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 3
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 2
assert no_chao(pro, 3, 0) == 15 * (6 - 1) / 15

# vezes == 1 (retorna 0)
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 0
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 1
assert no_chao(pro, 1, 0) == 0

# vezes == 0 (retorna 0)
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 0
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 0
assert no_chao(pro, 1, 0) == 0

# bytes vazio (len < 0x226 -> retorna 0)
assert no_chao(b"", 1, 0) == 0

# bytearray vazio (len < 0x226 -> retorna 0)
assert no_chao(bytearray(), 1, 0) == 0

# marcas tem bit 0x200 setado (0x300 = 0x100 | 0x200)
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 2
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 2
assert no_chao(pro, 2, 0) == 15 * (4 - 1) / 15

# marcas tem bit 0x100 setado
pro = bytearray(0x226)
pro[8] = 3
pro[9] = 0
pro[0x200] = 0
pro[0x201] = 1
pro[0x202] = 0
pro[0x203] = 0
pro[0x210] = 15
pro[0x211] = 0
pro[0x216] = 2
assert no_chao(pro, 2, 0) == 15 * (4 - 1) / 15

print("CERTO")

from funcao import so_com

# ARE mínimo: offset 0x54=0x60, count=0 em 0x58
are_vazio = bytearray(0x60)
are_vazio[0x54:0x58] = (0x60).to_bytes(4, "little")
are_vazio[0x58:0x5A] = (0).to_bytes(2, "little")
assert so_com(bytes(are_vazio), []) == bytes(are_vazio)

# 1 ator "ABCD" (4 chars + null + padding), offset 0x60, count=1
are_1 = bytearray(0x60 + 0x110)
are_1[0x54:0x58] = (0x60).to_bytes(4, "little")
are_1[0x58:0x5A] = (1).to_bytes(2, "little")
ator = bytearray(0x110)
ator[0x80:0x88] = b"ABCD\0\0\0\0"
are_1[0x60:0x60+0x110] = ator
# fica com o ator
assert so_com(bytes(are_1), ["ABCD"]) == bytes(are_1)
# remove o ator (lista vazia)
are_1_esperado = bytearray(are_1)
are_1_esperado[0x58:0x5A] = (0).to_bytes(2, "little")
assert so_com(bytes(are_1), []) == bytes(are_1_esperado)
# case-insensitive: a funcao faz .upper() no nome do ator, entao fichas deve ser uppercase
assert so_com(bytes(are_1), ["ABCD"]) == bytes(are_1)

# 2 atores: "AAAA" e "BBBB", offset 0x60, count=2
are_2 = bytearray(0x60 + 2*0x110)
are_2[0x54:0x58] = (0x60).to_bytes(4, "little")
are_2[0x58:0x5A] = (2).to_bytes(2, "little")
for i, nome in enumerate([b"AAAA\0\0\0\0", b"BBBB\0\0\0\0"]):
    a = bytearray(0x110)
    a[0x80:0x88] = nome
    are_2[0x60 + i*0x110:0x60 + (i+1)*0x110] = a
# mantém só AAAA
are_2_a = bytearray(are_2)
are_2_a[0x58:0x5A] = (1).to_bytes(2, "little")
are_2_a[0x60:0x60+0x110] = are_2[0x60:0x60+0x110]
assert so_com(bytes(are_2), ["AAAA"]) == bytes(are_2_a)
# mantém só BBBB
are_2_b = bytearray(are_2)
are_2_b[0x58:0x5A] = (1).to_bytes(2, "little")
are_2_b[0x60:0x60+0x110] = are_2[0x60+0x110:0x60+2*0x110]
assert so_com(bytes(are_2), ["BBBB"]) == bytes(are_2_b)
# mantém ambos
are_2_ab = bytearray(are_2)
are_2_ab[0x58:0x5A] = (2).to_bytes(2, "little")
assert so_com(bytes(are_2), ["AAAA", "BBBB"]) == bytes(are_2_ab)
# remove ambos
are_2_0 = bytearray(are_2)
are_2_0[0x58:0x5A] = (0).to_bytes(2, "little")
assert so_com(bytes(are_2), []) == bytes(are_2_0)

# nome com 8 chars exatos (sem null no meio dos 8)
are_8 = bytearray(0x60 + 0x110)
are_8[0x54:0x58] = (0x60).to_bytes(4, "little")
are_8[0x58:0x5A] = (1).to_bytes(2, "little")
a8 = bytearray(0x110)
a8[0x80:0x88] = b"ABCDEFGH"
are_8[0x60:0x60+0x110] = a8
# split(b"\0")[0] pega tudo; decode upper = "ABCDEFGH"
assert so_com(bytes(are_8), ["ABCDEFGH"]) == bytes(are_8)
# case-insensitive: fichas deve ser uppercase
assert so_com(bytes(are_8), ["ABCDEFGH"]) == bytes(are_8)

# nome com null no meio: "AB\0CD" -> split pega "AB"
are_null = bytearray(0x60 + 0x110)
are_null[0x54:0x58] = (0x60).to_bytes(4, "little")
are_null[0x58:0x5A] = (1).to_bytes(2, "little")
an = bytearray(0x110)
an[0x80:0x88] = b"AB\0CD\0\0\0"
are_null[0x60:0x60+0x110] = an
assert so_com(bytes(are_null), ["AB"]) == bytes(are_null)

# offset diferente de 0x60 (ex.: 0x100)
are_off = bytearray(0x100 + 0x110)
are_off[0x54:0x58] = (0x100).to_bytes(4, "little")
are_off[0x58:0x5A] = (1).to_bytes(2, "little")
ao = bytearray(0x110)
ao[0x80:0x88] = b"OFFSET\0\0"
are_off[0x100:0x100+0x110] = ao
assert so_com(bytes(are_off), ["OFFSET"]) == bytes(are_off)

print("CERTO")

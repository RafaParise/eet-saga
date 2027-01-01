from funcao import atores

def make_actor(o, n, actors_data):
    """Build test data: header + padding + actors. actors_data is list of (scripts_list, ficha_bytes)."""
    header = bytearray(b"AREAV1.0" + b"\0" * (0x54 - 8))
    header[0x54:0x58] = o.to_bytes(4, "little")
    header[0x58:0x5a] = n.to_bytes(2, "little")
    data = header
    # padding to reach offset o
    if len(data) < o:
        data.extend(b"\0" * (o - len(data)))
    for scripts, ficha in actors_data:
        actor = bytearray(b"\0" * 0x110)
        for i, s in enumerate(scripts):
            if i < 6:  # 6 script slots (0x50 to 0x80, step 8)
                actor[0x50 + i * 8:0x50 + i * 8 + 8] = s.ljust(8, b"\0")[:8]
        actor[0x80:0x88] = ficha.ljust(8, b"\0")[:8]
        data.extend(actor)
    # Ensure k + 0x110 <= len(data) for the last actor
    if n > 0:
        last_k = o + 0x110 * (n - 1)
        if last_k + 0x110 > len(data):
            data.extend(b"\0" * (last_k + 0x110 - len(data)))
    return bytes(data)

# Caso comum: header válido, 1 ator com 2 scripts válidos (offset 0x60)
d = make_actor(0x60, 1, [([b"SCRIPT01", b"SCRIPT02"], b"FICHA01")])
assert atores(d) == {"ficha01": {"script01", "script02"}}

# Lista vazia: header válido, n = 0
d2 = make_actor(0x60, 0, [])
assert atores(d2) == {}

# Texto vazio: dados vazios
assert atores(b"") == {}

# Header errado: não começa com AREAV1.0
assert atores(b"WRONG\0\0\0" + b"\0" * 100) == {}

# Limite: offset = 0x5a (logo após header), k + 0x110 == len(d) (ator exatamente no final)
d4 = make_actor(0x5a, 1, [([b"SCR002"], b"FICH002")])
assert atores(d4) == {"fich002": {"scr002"}}

# Limite: k + 0x110 > len(d) (ator passa do fim - deve ser ignorado)
d5 = bytearray(b"AREAV1.0" + b"\0" * (0x54 - 8))
d5[0x54:0x58] = (0x5a).to_bytes(4, "little")
d5[0x58:0x5a] = (1).to_bytes(2, "little")
d5.extend(b"\0" * 0x100)  # Only 0x100 bytes after header, not 0x110
d5[0x5a + 0x50:0x5a + 0x58] = b"SCR003".ljust(8, b"\0")
d5[0x5a + 0x80:0x5a + 0x88] = b"FICH003".ljust(8, b"\0")
# len = 0x5a + 0x100 = 0x15a, k+0x110 = 0x5a+0x110 = 0x16a > 0x15a
assert atores(bytes(d5)) == {}

# Limite: k + 0x110 < len(d) (um byte a mais - deve funcionar)
d5b = bytearray(b"AREAV1.0" + b"\0" * (0x54 - 8))
d5b[0x54:0x58] = (0x5a).to_bytes(4, "little")
d5b[0x58:0x5a] = (1).to_bytes(2, "little")
d5b.extend(b"\0" * 0x110)  # Full actor
d5b[0x5a + 0x50:0x5a + 0x58] = b"SCR004".ljust(8, b"\0")
d5b[0x5a + 0x80:0x5a + 0x88] = b"FICH004".ljust(8, b"\0")
d5b.append(0)  # One extra byte
assert atores(bytes(d5b)) == {"fich004": {"scr004"}}

# Ator sem ficha entra com a chave "": nenhum chefe tem nome vazio, entao nao atrapalha
d6 = make_actor(0x60, 1, [([b"SCR004"], b"\0\0\0\0\0\0\0\0")])
assert atores(d6) == {"": {"scr004"}}

# Script "none" - deve ser filtrado (ator fica com set vazio)
d7 = make_actor(0x60, 1, [([b"NONE\0\0\0\0", b"VALID01"], b"FICH004")])
assert atores(d7) == {"fich004": {"valid01"}}

# Script "none" apenas - ator com set vazio (chave existe)
d7b = make_actor(0x60, 1, [([b"NONE\0\0\0\0"], b"FICH007")])
assert atores(d7b) == {"fich007": set()}

# Múltiplos atores
d8 = make_actor(0x60, 2, [([b"SCR_A1"], b"FICH_A1"), ([b"SCR_A2"], b"FICH_A2")])
assert atores(d8) == {"fich_a1": {"scr_a1"}, "fich_a2": {"scr_a2"}}

# Script vazio ("") - filtrado pelo - {""}
d9 = make_actor(0x60, 1, [([b"\0\0\0\0\0\0\0\0", b"GOODSCR"], b"FICH005")])
assert atores(d9) == {"fich005": {"goodscr"}}

# n = 2 mas segundo ator truncado (k+0x110 > len para o segundo)
d10 = bytearray(b"AREAV1.0" + b"\0" * (0x54 - 8))
d10[0x54:0x58] = (0x60).to_bytes(4, "little")
d10[0x58:0x5a] = (2).to_bytes(2, "little")
d10.extend(b"\0" * (0x110 + 50))  # 1.5 actors worth
d10[0x60 + 0x50:0x60 + 0x58] = b"SCR1".ljust(8, b"\0")
d10[0x60 + 0x80:0x60 + 0x88] = b"FICH1".ljust(8, b"\0")
d10[0x170 + 0x50:0x170 + 0x58] = b"SCR2".ljust(8, b"\0")
d10[0x170 + 0x80:0x170 + 0x88] = b"FICH2".ljust(8, b"\0")
assert atores(bytes(d10)) == {"fich1": {"scr1"}}

# n = 2, ambos válidos
d11 = make_actor(0x60, 2, [([b"SCR1"], b"FICH1"), ([b"SCR2"], b"FICH2")])
assert atores(d11) == {"fich1": {"scr1"}, "fich2": {"scr2"}}

# Script "NONE" maiúsculo - filtrado (case-insensitive via lower())
d12 = make_actor(0x60, 1, [([b"NONE\0\0\0\0"], b"FICH12")])
assert atores(d12) == {"fich12": set()}

# 6 scripts no ator (máximo)
d13 = make_actor(0x60, 1, [([b"S1", b"S2", b"S3", b"S4", b"S5", b"S6"], b"FICH13")])
res13 = atores(d13)
assert res13 == {"fich13": {"s1", "s2", "s3", "s4", "s5", "s6"}}

# 7 scripts - o 7º é ignorado (só 6 slots)
d14 = make_actor(0x60, 1, [([b"S1", b"S2", b"S3", b"S4", b"S5", b"S6", b"S7"], b"FICH14")])
res14 = atores(d14)
assert res14 == {"fich14": {"s1", "s2", "s3", "s4", "s5", "s6"}}

print("CERTO")

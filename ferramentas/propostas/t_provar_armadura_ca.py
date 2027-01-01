from funcao import ca, struct


def make_f(o, n, entries):
    """entries = list of (opcode, has_uvqca, value)"""
    min_size = max(0x2C4 + 8, o + n * 264)
    f = bytearray(min_size)
    f[0x2C4:0x2C4+4] = o.to_bytes(4, 'little')
    f[0x2C4+4:0x2C4+8] = n.to_bytes(4, 'little')
    for i, (opcode, has_uvqca, value) in enumerate(entries):
        z = o + i * 264
        f[z+8:z+12] = opcode.to_bytes(4, 'little')
        if has_uvqca:
            f[z:z+5] = b"UVQCA"
        f[z+20:z+24] = value.to_bytes(4, 'little', signed=True)
    return f


# Caso comum: opcode 187 + UVQCA + valor 100 -> 50
f = make_f(1000, 1, [(187, True, 100)])
assert ca(f) == 50

# Lista vazia (n=0)
f = make_f(1000, 0, [])
assert ca(f) is None

# Limite: opcode 186 (um a menos que 187)
f = make_f(1000, 1, [(186, True, 100)])
assert ca(f) is None

# Limite: opcode 188 (um a mais que 187)
f = make_f(1000, 1, [(188, True, 100)])
assert ca(f) is None

# Opcode 187 mas sem UVQCA
f = make_f(1000, 1, [(187, False, 100)])
assert ca(f) is None

# UVQCA case-insensitive (minúsculo)
f = make_f(1000, 1, [(187, True, 100)])
f[1000:1005] = b"uvqca"
assert ca(f) == 50

# Múltiplas entradas: a primeira casa
f = make_f(1000, 2, [(187, True, 100), (187, True, 200)])
assert ca(f) == 50

# Múltiplas entradas: a segunda casa
f = make_f(1000, 2, [(186, True, 100), (187, True, 200)])
assert ca(f) == 150

# Valor 50 -> retorna 0 (limite da subtração)
f = make_f(1000, 1, [(187, True, 50)])
assert ca(f) == 0

# Valor 0 -> retorna -50
f = make_f(1000, 1, [(187, True, 0)])
assert ca(f) == -50

# Valor negativo -10 -> retorna -60
f = make_f(1000, 1, [(187, True, -10)])
assert ca(f) == -60

# Buffer curto para o unpack inicial (< 716 bytes)
try:
    ca(b"short")
except struct.error:
    pass
else:
    assert False, "esperava struct.error"

# Buffer curto para o unpack da entrada (o=2000, n=1, precisa 2264 bytes)
f = bytearray(2008)
f[0x2C4:0x2C4+4] = (2000).to_bytes(4, 'little')
f[0x2C4+4:0x2C4+8] = (1).to_bytes(4, 'little')
try:
    ca(f)
except struct.error:
    pass
else:
    assert False, "esperava struct.error"

print("CERTO")

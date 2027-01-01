from funcao import duracoes, struct


def make_ficha(o, n, entries):
    """Monta uma ficha v2: cabeçalho em 0x2C4 + entradas de 264 bytes."""
    base = bytearray(0x2C4 + 8)
    base[0x2C4:0x2C4+4] = o.to_bytes(4, "little")
    base[0x2C8:0x2CC] = n.to_bytes(4, "little")
    for idx, (fonte, dur_raw) in enumerate(entries):
        i = o + idx * 264
        if i + 264 > len(base):
            base.extend(b"\0" * (i + 264 - len(base)))
        nome = fonte.encode("latin1")[:7] + b"\0"
        base[i + 0x8C:i + 0x94] = nome.ljust(8, b"\0")
        base[i + 0x20:i + 0x24] = dur_raw.to_bytes(4, "little")
    return bytes(base)


# caso comum: uma entrada, fonte em duas, duração positiva
f = make_ficha(0x1000, 1, [("FOGO", 300)])  # 300/15 = 20s; agora=5 -> 15
assert duracoes(f, 5, {"FOGO"}) == {"FOGO": 15}

# lista vazia (n=0)
f = make_ficha(0x1000, 0, [])
assert duracoes(f, 10, {"FOGO"}) == {}

# fonte NÃO em duas -> ignorada
f = make_ficha(0x1000, 1, [("AGUA", 300)])
assert duracoes(f, 5, {"FOGO"}) == {}

# duas entradas, mesma fonte -> max
f = make_ficha(0x1000, 2, [("FOGO", 300), ("FOGO", 450)])  # 20 e 30; agora=5 -> 15 e 25
assert duracoes(f, 5, {"FOGO"}) == {"FOGO": 25}

# limite exato: duração/15 - agora = 0
f = make_ficha(0x1000, 1, [("FOGO", 75)])  # 75/15 = 5; agora=5 -> 0
assert duracoes(f, 5, {"FOGO"}) == {"FOGO": 0}

# um a menos: resultado negativo (max com 0 mantém 0)
f = make_ficha(0x1000, 1, [("FOGO", 60)])  # 60/15 = 4; agora=5 -> -1; max(0, -1) = 0
assert duracoes(f, 5, {"FOGO"}) == {"FOGO": 0}

# um a mais: resultado positivo
f = make_ficha(0x1000, 1, [("FOGO", 90)])  # 90/15 = 6; agora=5 -> 1
assert duracoes(f, 5, {"FOGO"}) == {"FOGO": 1}

# ficha curta: struct.unpack_from levanta struct.error (buffer too small)
try:
    duracoes(b"curto", 0, {"FOGO"})
    assert False, "esperava struct.error"
except struct.error:
    pass

# offset aponta fora do buffer (sem estender) -> devolve vazio
f = bytearray(0x2C4 + 8)
f[0x2C4:0x2C8] = (0xFFFF).to_bytes(4, "little")
f[0x2C8:0x2CC] = (1).to_bytes(4, "little")
assert duracoes(bytes(f), 5, {"FOGO"}) == {}

print("CERTO")

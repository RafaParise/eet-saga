from funcao import sem_efeito, struct


def make_cre(effect_size=48, effects=None, cre_0x33=0):
    num_effects = len(effects) if effects else 0
    total_size = 0x2CC + effect_size * num_effects + 8
    cre = bytearray(total_size)
    cre[0x33] = cre_0x33
    if effects is None:
        effects = []
    offset = 0x2CC
    count = len(effects)
    struct.pack_into("<II", cre, 0x2C4, offset, count)
    for i, (opcode, *rest) in enumerate(effects):
        eff = bytearray(effect_size)
        if effect_size == 264:
            struct.pack_into("<I", eff, 8, opcode)
        else:
            struct.pack_into("<H", eff, 0, opcode)
        cre[offset + effect_size * i:offset + effect_size * (i + 1)] = eff
    return cre


# Caso comum: efeito 48 bytes, remove um do meio
cre = make_cre(48, [(1,), (2,), (3,)])
r = sem_efeito(cre, 2)
assert r[0x33] == 0
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 2
assert struct.unpack_from("<H", r, off)[0] == 1
assert struct.unpack_from("<H", r, off + 48)[0] == 3

# Limite: opcode exato a remover (48 bytes)
cre = make_cre(48, [(5,)])
r = sem_efeito(cre, 5)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 0

# Limite: opcode um a menos (não remove)
cre = make_cre(48, [(4,)])
r = sem_efeito(cre, 5)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 1
assert struct.unpack_from("<H", r, off)[0] == 4

# Limite: opcode um a mais (não remove)
cre = make_cre(48, [(6,)])
r = sem_efeito(cre, 5)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 1
assert struct.unpack_from("<H", r, off)[0] == 6

# Lista vazia de efeitos (48 bytes)
cre = make_cre(48, [])
r = sem_efeito(cre, 1)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 0

# Caso comum: efeito 264 bytes, remove um
cre = make_cre(264, [(10,), (20,), (30,)], cre_0x33=1)
r = sem_efeito(cre, 20)
assert r[0x33] == 1
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 2
assert struct.unpack_from("<I", r, off + 8)[0] == 10
assert struct.unpack_from("<I", r, off + 264 + 8)[0] == 30

# Limite: opcode exato a remover (264 bytes)
cre = make_cre(264, [(99,)], cre_0x33=1)
r = sem_efeito(cre, 99)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 0

# Limite: opcode um a menos (264 bytes, não remove)
cre = make_cre(264, [(98,)], cre_0x33=1)
r = sem_efeito(cre, 99)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 1
assert struct.unpack_from("<I", r, off + 8)[0] == 98

# Limite: opcode um a mais (264 bytes, não remove)
cre = make_cre(264, [(100,)], cre_0x33=1)
r = sem_efeito(cre, 99)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 1
assert struct.unpack_from("<I", r, off + 8)[0] == 100

# Vários efeitos com mesmo opcode (remove todos)
cre = make_cre(48, [(7,), (7,), (8,)])
r = sem_efeito(cre, 7)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 1
assert struct.unpack_from("<H", r, off)[0] == 8

# Efeito no início e no fim (48 bytes)
cre = make_cre(48, [(11,), (12,), (13,)])
r = sem_efeito(cre, 11)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 2
assert struct.unpack_from("<H", r, off)[0] == 12
assert struct.unpack_from("<H", r, off + 48)[0] == 13

cre = make_cre(48, [(11,), (12,), (13,)])
r = sem_efeito(cre, 13)
off, cnt = struct.unpack_from("<II", r, 0x2C4)
assert cnt == 2
assert struct.unpack_from("<H", r, off)[0] == 11
assert struct.unpack_from("<H", r, off + 48)[0] == 12

print("CERTO")

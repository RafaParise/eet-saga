from funcao import so_a_duracao

class R:
    def __init__(self, velha_map, nova_map):
        self._velha = velha_map
        self._nova = nova_map
    def velha(self, n):
        return self._velha.get(n, 0)
    def nova(self, n):
        return self._nova.get(n, 0)

def u16(v):
    return v.to_bytes(2, "little")
def u32(v):
    return v.to_bytes(4, "little")
def i32(v):
    return v.to_bytes(4, "little", signed=True)

def make_skill_data(skills):
    """skills: list of (level, [(deadline_type, deadline_val), ...])"""
    o = 0x72
    n = len(skills)
    skills_size = n * 0x28
    f = 0x72 + skills_size
    header = bytearray(0x72)
    header[0x64:0x68] = u32(o)
    header[0x68:0x6A] = u16(n)
    header[0x6A:0x6E] = u32(f)
    
    skills_data = bytearray()
    eff_data = bytearray()
    eff_index = 0
    for level, effects in skills:
        entry = bytearray(0x28)
        entry[0x10:0x12] = u16(level)
        entry[0x1E:0x22] = u16(len(effects)) + u16(eff_index)
        skills_data += entry
        for dt, dv in effects:
            eff = bytearray(0x30)
            eff[0xC] = dt
            eff[0xE:0x12] = i32(dv)
            eff_data += eff
        eff_index += len(effects)
    return bytes(header + skills_data + eff_data)

# Caso comum: só duração muda, retorna True
a = make_skill_data([(1, [(3, 10)])])
d = make_skill_data([(1, [(3, 7)])])
r = R({1: 10}, {1: 7})
assert so_a_duracao(a, d, r) == True

# Lista vazia de habilidades
a = make_skill_data([])
d = make_skill_data([])
r = R({}, {})
assert so_a_duracao(a, d, r) == True

# Limite PRAZO: 0 (dentro), -1 (fora), 1 (fora)
a = make_skill_data([(1, [(0, 5)])])
d = make_skill_data([(1, [(0, 3)])])
r = R({1: 5}, {1: 3})
assert so_a_duracao(a, d, r) == True

# deadline type 1 não está em PRAZO: efeitos idênticos -> True (nada muda)
a = make_skill_data([(1, [(1, 5)])])
d = make_skill_data([(1, [(1, 5)])])
r = R({1: 5}, {1: 5})
assert so_a_duracao(a, d, r) == True

# Limite PRAZO: 3 (dentro), 2 (fora), 4 (dentro), 5 (fora)
a = make_skill_data([(1, [(3, 5)])])
d = make_skill_data([(1, [(3, 3)])])
r = R({1: 5}, {1: 3})
assert so_a_duracao(a, d, r) == True

# deadline type 2 não está em PRAZO: efeitos idênticos -> True
a = make_skill_data([(1, [(2, 5)])])
d = make_skill_data([(1, [(2, 5)])])
r = R({1: 5}, {1: 5})
assert so_a_duracao(a, d, r) == True

a = make_skill_data([(1, [(4, 5)])])
d = make_skill_data([(1, [(4, 3)])])
r = R({1: 5}, {1: 3})
assert so_a_duracao(a, d, r) == True

# deadline type 5 não está em PRAZO: efeitos idênticos -> True
a = make_skill_data([(1, [(5, 5)])])
d = make_skill_data([(1, [(5, 5)])])
r = R({1: 5}, {1: 5})
assert so_a_duracao(a, d, r) == True

# efeito_novo: a_deadline == velha - 3 -> returns nova - 3
a = make_skill_data([(1, [(3, 7)])])
d = make_skill_data([(1, [(3, 7)])])
r = R({1: 10}, {1: 10})
assert so_a_duracao(a, d, r) == True

# efeito_novo: a_deadline == velha -> returns nova
a = make_skill_data([(1, [(3, 10)])])
d = make_skill_data([(1, [(3, 10)])])
r = R({1: 10}, {1: 10})
assert so_a_duracao(a, d, r) == True

# efeito_novo: a_deadline == velha - 6 -> returns nova
a = make_skill_data([(1, [(3, 4)])])
d = make_skill_data([(1, [(3, 10)])])
r = R({1: 10}, {1: 10})
assert so_a_duracao(a, d, r) == True

# efeito_novo: caso else (a_deadline diferente de velha, velha-3, velha-6) -> returns a_deadline
a = make_skill_data([(1, [(3, 8)])])
d = make_skill_data([(1, [(3, 8)])])
r = R({1: 10}, {1: 10})
assert so_a_duracao(a, d, r) == True

# Cabeçalhos diferentes (ca != cd) - muda byte fora das áreas zeradas (0x50:0x54 e 0x68:0x6E)
a = make_skill_data([(1, [(3, 10)])])
d = bytearray(make_skill_data([(1, [(3, 10)])]))
d[0x40] = 1  # fora das áreas zeradas
r = R({1: 10}, {1: 10})
assert so_a_duracao(a, bytes(d), r) == False

# Tamanho de d inválido
a = make_skill_data([(1, [(3, 10)])])
d = make_skill_data([(1, [(3, 10)])])[:-1]
r = R({1: 10}, {1: 10})
assert so_a_duracao(a, d, r) == False

# Efeitos duplicados (usados) - duas skills apontam para o mesmo efeito
a = make_skill_data([(1, [(3, 10)]), (2, [(3, 20)])])
d = bytearray(make_skill_data([(1, [(3, 10)]), (2, [(3, 20)])]))
d[0x72 + 0x28 + 0x1E:0x72 + 0x28 + 0x22] = u16(1) + u16(0)
r = R({1: 10}, {2: 20})
assert so_a_duracao(a, bytes(d), r) == False

# Número de efeitos diferente
a = make_skill_data([(1, [(3, 10)])])
d = make_skill_data([(1, [(3, 10), (3, 20)])])
r = R({1: 10}, {1: 10})
assert so_a_duracao(a, d, r) == False

# Habilidade nova tem nível diferente da velha -> True (nível é zerado antes de comparar)
a = make_skill_data([(1, [(3, 10)])])
d = make_skill_data([(2, [(3, 10)])])
r = R({1: 10}, {2: 10})
assert so_a_duracao(a, d, r) == True

# Efeito modificado não bate com d (PRAZO)
a = make_skill_data([(1, [(3, 10)])])
d = make_skill_data([(1, [(3, 99)])])
r = R({1: 10}, {1: 7})
assert so_a_duracao(a, d, r) == False

# Efeito NÃO-PRAZO diferente -> False
a = make_skill_data([(1, [(1, 5)])])
d = make_skill_data([(1, [(1, 99)])])
r = R({1: 5}, {1: 5})
assert so_a_duracao(a, d, r) == False

print("CERTO")

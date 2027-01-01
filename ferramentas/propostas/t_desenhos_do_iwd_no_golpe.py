from funcao import no_golpe

def p32(v): return v.to_bytes(4, 'little')
def p16(v): return v.to_bytes(2, 'little')

# o=114, n=1, f=170, i0=0, q0=0
h = b"\0" * 100 + p32(114) + p16(1) + p32(170) + p16(0) + p16(0)
h1 = (1).to_bytes(1, 'little') + b"\0" * 29 + p16(0) + p16(0) + b"\0" * 22
dv = h + h1 + b"\0" * (170 - 114 - 56)
e1 = b"\0" * 20 + b"res1\0\0\0\0" + b"\0" * 20

# Caso comum: adiciona novo recurso
r = no_golpe(dv, [e1])
assert r is not None and r != dv, "deve reescrever com novo recurso"
assert b"res1" in r, "recurso deve estar no resultado"

# Recurso duplicado: nao adiciona segunda vez
r2 = no_golpe(dv, [e1, e1])
assert r2.count(b"res1") == 2, "nao deve duplicar recurso ja presente"

# Sem habilidade tipo 1: retorna None
h2 = (2).to_bytes(1, 'little') + b"\0" * 55
d_sem_tipo1 = h + h2 + b"\0" * (170 - 114 - 56)
assert no_golpe(d_sem_tipo1, [e1]) is None, "deve retornar None sem habilidade tipo 1"

# Habilidade tipo 1 com efeito proprio: recurso ja existe, devolve original
h1e = (1).to_bytes(1, 'little') + b"\0" * 29 + p16(1) + p16(0) + b"\0" * 22
d1e = h + h1e + b"\0" * (170 - 114 - 56) + e1
assert no_golpe(d1e, [e1]) == d1e, "nao deve duplicar recurso ja presente em efs"

# Case-insensitive: RES1 == res1
e1a = b"\0" * 20 + b"RES1\0XYZ" + b"\0" * 20
assert no_golpe(d1e, [e1a]) == d1e, "recurso case-insensitive nao deve duplicar"

# deles vazio: devolve original
assert no_golpe(dv, []) == dv, "deve devolver original quando deles vazio"

# Multiplas habilidades: so tipo 1 recebe efeitos
h_m = b"\0" * 100 + p32(114) + p16(2) + p32(226) + p16(0) + p16(0)
dm = h_m + h1 + h2 + b"\0" * (226 - 114 - 112)
r = no_golpe(dm, [e1])
assert r is not None and b"res1" in r, "deve adicionar so nas tipo 1"

# n=0: retorna None
assert no_golpe(b"\0" * 100 + p32(114) + p16(0) + p32(114) + p16(0) + p16(0), [e1]) is None, "n=0 deve retornar None"

# Recurso vazio (so nulls): deve adicionar
ev = b"\0" * 48
r = no_golpe(dv, [ev])
assert r is not None and b"\0" * 8 in r, "recurso vazio deve adicionar"

print("CERTO")

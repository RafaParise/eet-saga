from funcao import no_chao

def p32(v, o, d):
    d[o:o+4] = v.to_bytes(4, "little")
def p16(v, o, d):
    d[o:o+2] = v.to_bytes(2, "little")
def p8(v, o, d):
    d[o] = v

# Caso comum: spell no chão (target 4), projetil 0, efeito invocação com target 2 -> vira 1
d = bytearray(0x300)  # grande o suficiente para offsets até 0x200+48
p32(0x100, 0x64, d); p16(1, 0x68, d); p32(0x200, 0x6A, d)  # heads, n, efs
p8(4, 0x100 + 0x0C, d)           # target 4 (chão)
p16(0, 0x100 + 0x26, d)          # projetil 0
p16(1, 0x100 + 0x1E, d); p16(0, 0x100 + 0x20, d)  # q=1, j=0
p16(67, 0x200 + 0, d)            # opcode 67 (INVOCA)
p8(2, 0x200 + 2, d)              # target 2
r = no_chao(bytes(d))
assert r[0x200 + 2] == 1, "target 2 vira 1"

# Limite: projetil 1 também passa (≤1)
d = bytearray(0x300)
p32(0x100, 0x64, d); p16(1, 0x68, d); p32(0x200, 0x6A, d)
p8(4, 0x100 + 0x0C, d)
p16(1, 0x100 + 0x26, d)          # projetil 1
p16(1, 0x100 + 0x1E, d); p16(0, 0x100 + 0x20, d)
p16(127, 0x200 + 0, d)           # opcode 127 (INVOCA)
p8(2, 0x200 + 2, d)
r = no_chao(bytes(d))
assert r[0x200 + 2] == 1, "projetil 1 passa"

# Limite: projetil 2 NÃO passa (>1)
d = bytearray(0x300)
p32(0x100, 0x64, d); p16(1, 0x68, d); p32(0x200, 0x6A, d)
p8(4, 0x100 + 0x0C, d)
p16(2, 0x100 + 0x26, d)          # projetil 2
p16(1, 0x100 + 0x1E, d); p16(0, 0x100 + 0x20, d)
p16(331, 0x200 + 0, d)           # opcode 331 (INVOCA)
p8(2, 0x200 + 2, d)
r = no_chao(bytes(d))
assert r[0x200 + 2] == 2, "projetil 2 não muda"

# Target diferente de 4 não entra no if
d = bytearray(0x300)
p32(0x100, 0x64, d); p16(1, 0x68, d); p32(0x200, 0x6A, d)
p8(1, 0x100 + 0x0C, d)           # target 1 (criatura)
p16(0, 0x100 + 0x26, d)
p16(1, 0x100 + 0x1E, d); p16(0, 0x100 + 0x20, d)
p16(67, 0x200 + 0, d)
p8(2, 0x200 + 2, d)
r = no_chao(bytes(d))
assert r[0x200 + 2] == 2, "target 1 não muda"

# Opcode fora de INVOCA não muda
d = bytearray(0x300)
p32(0x100, 0x64, d); p16(1, 0x68, d); p32(0x200, 0x6A, d)
p8(4, 0x100 + 0x0C, d)
p16(0, 0x100 + 0x26, d)
p16(1, 0x100 + 0x1E, d); p16(0, 0x100 + 0x20, d)
p16(999, 0x200 + 0, d)           # opcode não-invocação
p8(2, 0x200 + 2, d)
r = no_chao(bytes(d))
assert r[0x200 + 2] == 2, "opcode fora não muda"

# Target do efeito != 2 não muda
d = bytearray(0x300)
p32(0x100, 0x64, d); p16(1, 0x68, d); p32(0x200, 0x6A, d)
p8(4, 0x100 + 0x0C, d)
p16(0, 0x100 + 0x26, d)
p16(1, 0x100 + 0x1E, d); p16(0, 0x100 + 0x20, d)
p16(67, 0x200 + 0, d)
p8(1, 0x200 + 2, d)              # target 1
r = no_chao(bytes(d))
assert r[0x200 + 2] == 1, "target 1 não muda"

# Múltiplos efeitos: só o que bate muda
d = bytearray(0x300)
p32(0x100, 0x64, d); p16(1, 0x68, d); p32(0x200, 0x6A, d)
p8(4, 0x100 + 0x0C, d)
p16(0, 0x100 + 0x26, d)
p16(2, 0x100 + 0x1E, d); p16(0, 0x100 + 0x20, d)  # q=2
p16(67, 0x200 + 0, d)
p8(2, 0x200 + 2, d)
p16(67, 0x200 + 48 + 0, d)
p8(1, 0x200 + 48 + 2, d)         # target 1
r = no_chao(bytes(d))
assert r[0x200 + 2] == 1 and r[0x200 + 48 + 2] == 1, "só o target 2 muda"

# Cabeçalho vazio (n=0): loop não roda, retorna igual
d = bytearray(0x300)
p32(0x100, 0x64, d); p16(0, 0x68, d); p32(0x200, 0x6A, d)  # n=0
r = no_chao(bytes(d))
assert r == bytes(d), "n=0 retorna igual"

# Dados mínimos (só o struct em 0x64): não explode
d = bytearray(0x300)
p32(0, 0x64, d); p16(0, 0x68, d); p32(0, 0x6A, d)
r = no_chao(bytes(d))
assert r == bytes(d), "dados mínimos ok"

print("CERTO")

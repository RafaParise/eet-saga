from funcao import condicoes

def u32(x):
    return x.to_bytes(4, "little")

def u32s(*xs):
    return b"".join(u32(x) for x in xs)

def i32(x):
    return x.to_bytes(4, "little", signed=True)

def i32s(*xs):
    return b"".join(i32(x) for x in xs)

# Caso comum: duas falas com condição, flags 1 e 2 ativos
b = bytearray(0x100)
b[0x10:0x18] = u32s(2, 0x40)  # nt=2, ot=0x40
b[0x20:0x24] = u32(0x80)      # ott=0x80
# Transição 0: fl=3 (1|2), fala=10, cond=0
b[0x40:0x50] = u32(3) + i32s(10, 0) + u32(0)
# Transição 1: fl=3, fala=20, cond=1
b[0x60:0x70] = u32(3) + i32s(20, 0) + u32(1)
# Condição 0: p=0x90, t=5
b[0x80:0x88] = u32s(0x90, 5)
# Condição 1: p=0x9A, t=2 (dados "c1" = 2 bytes)
b[0x88:0x90] = u32s(0x9A, 2)
# Dados das condições
b[0x90:0x95] = b"cond0"
b[0x9A:0x9C] = b"c1"
assert condicoes(bytes(b), {10, 20}) == {10: b"cond0", 20: b"c1"}

# fl & 1 == 0: não entra no if, fala ignorada
b2 = bytearray(0x100)
b2[0x10:0x18] = u32s(1, 0x40)
b2[0x20:0x24] = u32(0x80)
b2[0x40:0x50] = u32(0) + i32s(10, 0) + u32(0)  # fl=0
assert condicoes(bytes(b2), {10}) == {}

# fl & 1 == 1 mas fl & 2 == 0: p=0, t=0, fatia vazia
b3 = bytearray(0x100)
b3[0x10:0x18] = u32s(1, 0x40)
b3[0x20:0x24] = u32(0x80)
b3[0x40:0x50] = u32(1) + i32s(10, 0) + u32(0)  # fl=1 (sem bit 2)
assert condicoes(bytes(b3), {10}) == {10: b""}

# fala não está em falas: não entra no if
b4 = bytearray(0x100)
b4[0x10:0x18] = u32s(1, 0x40)
b4[0x20:0x24] = u32(0x80)
b4[0x40:0x50] = u32(3) + i32s(99, 0) + u32(0)
b4[0x80:0x88] = u32s(0x90, 4)
b4[0x90:0x94] = b"test"
assert condicoes(bytes(b4), {10}) == {}

# nt = 0: loop não roda, retorna vazio
b5 = bytearray(0x100)
b5[0x10:0x18] = u32s(0, 0x40)
b5[0x20:0x24] = u32(0x80)
assert condicoes(bytes(b5), {10}) == {}

# Limite: fl=1 (exato bit 1), fl=2 (exato bit 2), fl=3 (ambos)
# fl=2 não tem bit 1, então não entra no if
b6 = bytearray(0x100)
b6[0x10:0x18] = u32s(3, 0x40)
b6[0x20:0x24] = u32(0xC0)
b6[0x40:0x50] = u32(1) + i32s(10, 0) + u32(0)   # fl=1
b6[0x60:0x70] = u32(2) + i32s(20, 0) + u32(0)   # fl=2 (sem bit 1)
b6[0x80:0x90] = u32(3) + i32s(30, 0) + u32(0)   # fl=3
# Tabela de condições em 0xC0
b6[0xC0:0xC8] = u32s(0x90, 2)
b6[0x90:0x92] = b"ok"
assert condicoes(bytes(b6), {10, 20, 30}) == {10: b"", 30: b"ok"}

# cond índice fora do range da tabela de condições: buffer grande para não crashear
b7 = bytearray(2000)
b7[0x10:0x18] = u32s(1, 0x40)
b7[0x20:0x24] = u32(0x80)
b7[0x40:0x50] = u32(3) + i32s(10, 0) + u32(99)  # cond=99, ott+8*99 = 0x80+798 = 0x3DE
# Não preenchemos a tabela de condições; o slice b[p:p+t] com p,t lixo dá bytes vazios ou lixo
# O teste aceita o comportamento atual (não valida índice)
r = condicoes(bytes(b7), {10})
assert isinstance(r, dict) and 10 in r

# falas vazio: nenhum match
b8 = bytearray(0x100)
b8[0x10:0x18] = u32s(1, 0x40)
b8[0x20:0x24] = u32(0x80)
b8[0x40:0x50] = u32(3) + i32s(10, 0) + u32(0)
b8[0x80:0x88] = u32s(0x90, 2)
b8[0x90:0x92] = b"x"
assert condicoes(bytes(b8), set()) == {}

print("CERTO")

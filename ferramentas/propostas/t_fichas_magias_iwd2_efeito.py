from funcao import efeito

# Caso comum: todos os campos preenchidos
d = (
    (1).to_bytes(2, "little") +   # op
    (2).to_bytes(1, "little") +   # al
    (0).to_bytes(1, "little") +   # _pw
    (10).to_bytes(4, "little", signed=True) +   # a
    (0x12345678).to_bytes(4, "little", signed=True) +   # b (com horas)
    (3).to_bytes(1, "little") +   # ti
    (4).to_bytes(1, "little") +   # re
    (5).to_bytes(4, "little", signed=True) +   # du
    (6).to_bytes(1, "little") +   # p1
    (7).to_bytes(1, "little") +   # p2
    b"FIREBAL\0" +                # res (8 bytes)
    (8).to_bytes(4, "little", signed=True) +   # mx
    (9).to_bytes(4, "little", signed=True) +   # mn
    (10).to_bytes(4, "little", signed=True) +  # sv
    (11).to_bytes(4, "little", signed=True)    # sb
)
assert efeito(d, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 7-6% [FIREBAL] 8d9 save=0xa/11"

# Nome vazio (res todo zero)
d2 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"\0\0\0\0\0\0\0\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d2, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 7-6% 8d9 save=0xa/11"

# re = 0 (sem "res")
d3 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +   # re = 0
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d3, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 7-6% [FIREBAL] 8d9 save=0xa/11"

# (p1, p2) = (100, 0) -> sem porcentagem
d4 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (100).to_bytes(1, "little") +  # p1 = 100
    (0).to_bytes(1, "little") +    # p2 = 0
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d4, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 [FIREBAL] 8d9 save=0xa/11"

# Limite p1=99, p2=0 -> tem porcentagem
d5 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (99).to_bytes(1, "little") +   # p1 = 99
    (0).to_bytes(1, "little") +    # p2 = 0
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d5, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 0-99% [FIREBAL] 8d9 save=0xa/11"

# Limite p1=100, p2=1 -> tem porcentagem
d6 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (100).to_bytes(1, "little") +
    (1).to_bytes(1, "little") +    # p2 = 1
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d6, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 1-100% [FIREBAL] 8d9 save=0xa/11"

# mx=0, mn=0 -> sem dados
d7 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (0).to_bytes(4, "little", signed=True) +   # mx = 0
    (0).to_bytes(4, "little", signed=True) +   # mn = 0
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d7, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 7-6% [FIREBAL] save=0xa/11"

# mx=1, mn=0 -> tem dados (mx or mn)
d8 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (1).to_bytes(4, "little", signed=True) +   # mx = 1
    (0).to_bytes(4, "little", signed=True) +   # mn = 0
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d8, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 7-6% [FIREBAL] 1d0 save=0xa/11"

# mx=0, mn=1 -> tem dados
d9 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (0).to_bytes(4, "little", signed=True) +   # mx = 0
    (1).to_bytes(4, "little", signed=True) +   # mn = 1
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d9, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 7-6% [FIREBAL] 0d1 save=0xa/11"

# sv=0, sb=0 -> sem save
d10 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) +   # sv = 0
    (0).to_bytes(4, "little", signed=True)     # sb = 0
)
assert efeito(d10, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 7-6% [FIREBAL] 8d9"

# sv=1, sb=0 -> tem save
d11 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (1).to_bytes(4, "little", signed=True) +   # sv = 1
    (0).to_bytes(4, "little", signed=True)     # sb = 0
)
assert efeito(d11, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 7-6% [FIREBAL] 8d9 save=0x1/0"

# sv=0, sb=1 -> tem save
d12 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x12345678).to_bytes(4, "little", signed=True) +
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) +   # sv = 0
    (1).to_bytes(4, "little", signed=True)     # sb = 1
)
assert efeito(d12, 0) == "op1 alvo2 p1=10 p2=22136+4660h t3 dur=5 res4 7-6% [FIREBAL] 8d9 save=0x0/1"

# b sem horas (b >> 16 == 0)
d13 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x00005678).to_bytes(4, "little", signed=True) +  # b sem horas
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d13, 0) == "op1 alvo2 p1=10 p2=22136 t3 dur=5 res4 7-6% [FIREBAL] 8d9 save=0xa/11"

# b com horas = 1 (limite)
d14 = (
    (1).to_bytes(2, "little") +
    (2).to_bytes(1, "little") +
    (0).to_bytes(1, "little") +
    (10).to_bytes(4, "little", signed=True) +
    (0x00010000).to_bytes(4, "little", signed=True) +  # b = 1 << 16
    (3).to_bytes(1, "little") +
    (4).to_bytes(1, "little") +
    (5).to_bytes(4, "little", signed=True) +
    (6).to_bytes(1, "little") +
    (7).to_bytes(1, "little") +
    b"FIREBAL\0" +
    (8).to_bytes(4, "little", signed=True) +
    (9).to_bytes(4, "little", signed=True) +
    (10).to_bytes(4, "little", signed=True) +
    (11).to_bytes(4, "little", signed=True)
)
assert efeito(d14, 0) == "op1 alvo2 p1=10 p2=0+1h t3 dur=5 res4 7-6% [FIREBAL] 8d9 save=0xa/11"

print("CERTO")

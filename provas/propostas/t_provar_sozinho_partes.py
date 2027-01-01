from funcao import partes

# Caso comum: uma entrada de cada tipo
d = bytearray(500)
# o=0x100 (256), ini=0, n=3
d[0x6A:0x6E] = (256).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (3).to_bytes(2, "little")
# Entrada 0: op=0, p1=5, p2=16 -> base = max(0, 10-5) = 5
p = 256 + 48 * 0
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (5).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
# Entrada 1: op=0, p1=3, p2=0 -> soma += 3
p = 256 + 48 * 1
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (3).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
# Entrada 2: op=325, p1=20, p2=0 -> soma += 20/2 = 10
p = 256 + 48 * 2
d[p:p+2] = (325).to_bytes(2, "little")
d[p+4:p+12] = (20).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert partes(bytes(d)) == (5, 13.0)

# Lista vazia (n=0)
d = bytearray(500)
d[0x6A:0x6E] = (100).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert partes(bytes(d)) == (0, 0.0)

# Limite p2 == 16: 15, 16, 17
for p2_val, expected_base in [(15, 0), (16, 5), (17, 0)]:
    d = bytearray(500)
    d[0x6A:0x6E] = (200).to_bytes(4, "little")
    d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    p = 200
    d[p:p+2] = (0).to_bytes(2, "little")
    d[p+4:p+12] = (5).to_bytes(4, "little", signed=True) + (p2_val).to_bytes(4, "little", signed=True)
    base, soma = partes(bytes(d))
    assert base == expected_base, f"p2={p2_val}: base={base} esperado {expected_base}"
    assert soma == 0.0

# Limite op == 0: -1, 0, 1 (op e uint16, entao 65535, 0, 1)
for op_val, should_enter in [(65535, False), (0, True), (1, False)]:
    d = bytearray(500)
    d[0x6A:0x6E] = (200).to_bytes(4, "little")
    d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    p = 200
    d[p:p+2] = (op_val).to_bytes(2, "little")
    d[p+4:p+12] = (5).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
    base, soma = partes(bytes(d))
    if should_enter:
        assert base == 5 and soma == 0.0, f"op={op_val}: base={base} soma={soma}"
    else:
        assert base == 0 and soma == 0.0, f"op={op_val}: base={base} soma={soma}"

# op=0, p2=0 (segundo if)
d = bytearray(500)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (7).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert partes(bytes(d)) == (0, 7.0)

# op=0, p2 & contra (contra=4, p2=4 -> 4&4=4 verdadeiro)
d = bytearray(500)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (9).to_bytes(4, "little", signed=True) + (4).to_bytes(4, "little", signed=True)
assert partes(bytes(d), contra=4) == (0, 9.0)

# op=0, p2 & contra falso (contra=4, p2=2 -> 2&4=0)
d = bytearray(500)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (9).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little", signed=True)
assert partes(bytes(d), contra=4) == (0, 0.0)

# op=325, p2=0 (terceiro if, op==325)
d = bytearray(500)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (325).to_bytes(2, "little")
d[p+4:p+12] = (30).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert partes(bytes(d)) == (0, 15.0)

# Limite op == 325: 324, 325, 326
for op_val, should_enter in [(324, False), (325, True), (326, False)]:
    d = bytearray(500)
    d[0x6A:0x6E] = (200).to_bytes(4, "little")
    d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    p = 200
    d[p:p+2] = (op_val).to_bytes(2, "little")
    d[p+4:p+12] = (30).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
    base, soma = partes(bytes(d))
    if should_enter:
        assert base == 0 and soma == 15.0, f"op={op_val}: base={base} soma={soma}"
    else:
        assert base == 0 and soma == 0.0, f"op={op_val}: base={base} soma={soma}"

# op in (33,34,35,36,37), p2=0 (terceiro if, ops 33-37)
for op_val in (33, 34, 35, 36, 37):
    d = bytearray(500)
    d[0x6A:0x6E] = (200).to_bytes(4, "little")
    d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    p = 200
    d[p:p+2] = (op_val).to_bytes(2, "little")
    d[p+4:p+12] = (50).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
    base, soma = partes(bytes(d))
    assert base == 0 and soma == 5.0, f"op={op_val}: base={base} soma={soma}"

# Limite ops 33-37: 32, 33, 37, 38
for op_val, should_enter in [(32, False), (33, True), (37, True), (38, False)]:
    d = bytearray(500)
    d[0x6A:0x6E] = (200).to_bytes(4, "little")
    d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    p = 200
    d[p:p+2] = (op_val).to_bytes(2, "little")
    d[p+4:p+12] = (50).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
    base, soma = partes(bytes(d))
    if should_enter:
        assert base == 0 and soma == 5.0, f"op={op_val}: base={base} soma={soma}"
    else:
        assert base == 0 and soma == 0.0, f"op={op_val}: base={base} soma={soma}"

# p2 negativo no segundo if (p2=-1, contra=0 -> p2==0 falso, p2&0=0 falso)
d = bytearray(500)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (7).to_bytes(4, "little", signed=True) + (-1).to_bytes(4, "little", signed=True)
assert partes(bytes(d)) == (0, 0.0)

# Multiplas entradas somando
d = bytearray(500)
d[0x6A:0x6E] = (256).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (4).to_bytes(2, "little")
# op=0, p2=16, p1=2 -> base=8
p = 256 + 48 * 0
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (2).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
# op=0, p2=0, p1=4 -> soma+=4
p = 256 + 48 * 1
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (4).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
# op=325, p2=0, p1=10 -> soma+=5
p = 256 + 48 * 2
d[p:p+2] = (325).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
# op=33, p2=0, p1=20 -> soma+=2
p = 256 + 48 * 3
d[p:p+2] = (33).to_bytes(2, "little")
d[p+4:p+12] = (20).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert partes(bytes(d)) == (8, 11.0)

print("CERTO")

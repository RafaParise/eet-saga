from funcao import protege

# Caso comum: vazio (n=0) -> retorna 0
d = bytearray(200)
d[0x6A:0x6E] = (200).to_bytes(4, "little")  # o = 200
d[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")  # ini=0, n=0
assert protege(d) == 0

# op=0, p2=16: base = max(base, 10 - p1)
# p1=5 -> base=5
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200 + 48 * 0
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (5).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
assert protege(d) == 5

# p1=15 -> 10-15=-5, max(0,-5)=0
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (15).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# p1=10 -> 10-10=0
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# p1=9 -> 10-9=1
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (9).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
assert protege(d) == 1

# p1=11 -> 10-11=-1, max(0,-1)=0
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (11).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# op=0, p2=0: soma += p1
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert protege(d) == 10

# p1 negativo
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (-3).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert protege(d) == -3

# op=325, p2=0: soma += p1/2
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (325).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert protege(d) == 5.0

# p1 impar
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (325).to_bytes(2, "little")
d[p+4:p+12] = (9).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert protege(d) == 4.5

# op in (33,34,35,36,37), p2=0: soma += p1/10
for op in (33, 34, 35, 36, 37):
    d = bytearray(300)
    d[0x6A:0x6E] = (200).to_bytes(4, "little")
    d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    p = 200
    d[p:p+2] = (op).to_bytes(2, "little")
    d[p+4:p+12] = (100).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
    assert protege(d) == 10.0

# Limite: op=32 (fora) nao entra
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (32).to_bytes(2, "little")
d[p+4:p+12] = (100).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# Limite: op=38 (fora) nao entra
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (38).to_bytes(2, "little")
d[p+4:p+12] = (100).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# Limite p2: -1 nao entra no op=0
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (-1).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# Limite p2: 1 nao entra no op=0
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# Limite p2: 15 nao entra no op=0 p2==16
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (15).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# Limite p2: 17 nao entra no op=0 p2==16
d = bytearray(300)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (17).to_bytes(4, "little", signed=True)
assert protege(d) == 0

# Multiplos blocos: base=5 (p1=5,p2=16) + soma=10 (p1=10,p2=0) + soma=5 (op=325,p1=10) + soma=10 (op=33,p1=100) = 30
d = bytearray(400)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[0x6E:0x72] = (0).to_bytes(2, "little") + (4).to_bytes(2, "little")
# bloco 0: op=0, p1=5, p2=16 -> base=5
p = 200
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (5).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True)
# bloco 1: op=0, p1=10, p2=0 -> soma=10
p = 248
d[p:p+2] = (0).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
# bloco 2: op=325, p1=10, p2=0 -> soma=5
p = 296
d[p:p+2] = (325).to_bytes(2, "little")
d[p+4:p+12] = (10).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
# bloco 3: op=33, p1=100, p2=0 -> soma=10
p = 344
d[p:p+2] = (33).to_bytes(2, "little")
d[p+4:p+12] = (100).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
assert protege(d) == 30.0

print("CERTO")

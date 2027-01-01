from funcao import com_itens

# Caso comum: 2 itens em lugares válidos (buffer >= 0x2B8+12)
c = b"x" * (0x2B8 + 12)
r = com_itens(c, {0: "espada", 5: "escudo"})
assert len(r) == len(c) + 80 + 2 * 20
assert r[0x2B8:0x2BC] == len(c).to_bytes(4, "little")
assert r[0x2BC:0x2C0] == (len(c) + 80).to_bytes(4, "little")
assert r[0x2C0:0x2C4] == (2).to_bytes(4, "little")
assert r[0x2C4:0x2C6] == (0).to_bytes(2, "little")
assert r[0x2C4 + 5 * 2:0x2C4 + 5 * 2 + 2] == (1).to_bytes(2, "little")

# Lista vazia
c = b"y" * (0x2B8 + 12)
r = com_itens(c, {})
assert len(r) == len(c) + 80
assert r[0x2C0:0x2C4] == (0).to_bytes(4, "little")
lugares = r[0x2C4:0x2C4 + 40 * 2]
assert all(lugares[i] == 0xFF and lugares[i+1] == 0xFF for i in range(0, 38*2, 2))
assert lugares[38*2:] == b"\x00\x00\x00\x00"

# Limite inferior do lugar (0)
c = b"z" * (0x2B8 + 12)
r = com_itens(c, {0: "a"})
assert r[0x2C4:0x2C6] == (0).to_bytes(2, "little")

# Limite superior do lugar (39)
c = b"w" * (0x2B8 + 12)
r = com_itens(c, {39: "b"})
assert r[0x2C4 + 39 * 2:0x2C4 + 39 * 2 + 2] == (0).to_bytes(2, "little")

# Lugar fora do range (40) - deve estourar IndexError
c = b"v" * (0x2B8 + 12)
try:
    com_itens(c, {40: "c"})
    assert False, "esperava IndexError"
except IndexError:
    pass

# Nome com 8 bytes (limite do 8s)
c = b"u" * (0x2B8 + 12)
r = com_itens(c, {1: "12345678"})
assert b"12345678" in r

# Nome com 9 bytes (trunca no pack)
c = b"t" * (0x2B8 + 12)
r = com_itens(c, {2: "123456789"})
assert r.count(b"12345678") == 1

# Vários itens: último no mesmo lugar vence (dict sobrescreve)
c = b"r" * (0x2B8 + 12)
r = com_itens(c, {10: "segundo"})
assert r[0x2C4 + 10 * 2:0x2C4 + 10 * 2 + 2] == (0).to_bytes(2, "little")

# Ordem dos itens preserva índice
c = b"q" * (0x2B8 + 12)
r = com_itens(c, {1: "a", 2: "b", 3: "c"})
assert r[0x2C4 + 1 * 2:0x2C4 + 1 * 2 + 2] == (0).to_bytes(2, "little")
assert r[0x2C4 + 2 * 2:0x2C4 + 2 * 2 + 2] == (1).to_bytes(2, "little")
assert r[0x2C4 + 3 * 2:0x2C4 + 3 * 2 + 2] == (2).to_bytes(2, "little")

print("CERTO")

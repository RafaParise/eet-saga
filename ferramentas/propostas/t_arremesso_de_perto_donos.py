from funcao import donos


class MockL:
    def __init__(self, data):
        self.data = data

    def nomes(self, ext):
        return self.data.get(ext, [])

    def ler(self, n, ext):
        return self.data.get((n, ext), b"")


estados = [1, 2, 3]

# Caso comum: spl/itm com dono válido
# valor em 0x6A = 1 (início do loop), marcador em p=1, dono em p+8=9
d = bytearray(200)
d[0x6A:0x6E] = b"\x01\x00\x00\x00"  # start=1
d[1:3] = b"\x48\x01"  # marcador em p=1
d[9:13] = b"\x01\x00\x00\x00"  # dono=1 em p+8
l = MockL({"spl": ["a"], ("a", "spl"): bytes(d)})
assert donos(l, estados) == {1: {"a.spl"}, 2: set(), 3: set()}

# Lista vazia
l = MockL({"spl": [], "itm": [], "eff": []})
assert donos(l, estados) == {1: set(), 2: set(), 3: set()}

# Dados vazios (len < 0x72)
l = MockL({"spl": ["b"], ("b", "spl"): b"x" * 0x71})
assert donos(l, estados) == {1: set(), 2: set(), 3: set()}

# Limite len == 0x72
d = bytearray(0x72)
d[0x6A:0x6E] = b"\x00\x00\x00\x00"
l = MockL({"spl": ["c"], ("c", "spl"): bytes(d)})
assert donos(l, estados) == {1: set(), 2: set(), 3: set()}

# Limite start no 0x6A: 0, 1, 2
for start in (0, 1, 2):
    d = bytearray(200)
    d[0x6A:0x6E] = start.to_bytes(4, "little")
    if start <= 150:  # dentro do range até len-47
        d[start:start+2] = b"\x48\x01"
        d[start+8:start+12] = b"\x01\x00\x00\x00"
    l = MockL({"spl": ["d"], ("d", "spl"): bytes(d)})
    r = donos(l, estados)
    if start == 0:
        # p=0, verifica d[0:2], dono em d[8:12]
        assert "d.spl" in r[1]
    elif start == 1:
        assert "d.spl" in r[1]
    else:
        assert "d.spl" in r[1]

# Bytes \x48\x01: exato, um a menos, um a mais
for bval in (b"\x48\x01", b"\x48\x00", b"\x48\x02"):
    d = bytearray(200)
    d[0x6A:0x6E] = b"\x01\x00\x00\x00"
    d[1:3] = bval
    d[9:13] = b"\x01\x00\x00\x00"
    l = MockL({"spl": ["e"], ("e", "spl"): bytes(d)})
    r = donos(l, estados)
    if bval == b"\x48\x01":
        assert "e.spl" in r[1]
    else:
        assert "e.spl" not in r[1]

# Dono em estados vs fora
for dono in (1, 0, 4):
    d = bytearray(200)
    d[0x6A:0x6E] = b"\x01\x00\x00\x00"
    d[1:3] = b"\x48\x01"
    d[9:13] = dono.to_bytes(4, "little", signed=True)
    l = MockL({"spl": ["f"], ("f", "spl"): bytes(d)})
    r = donos(l, estados)
    if dono in estados:
        assert "f.spl" in r[dono]
    else:
        assert all("f.spl" not in s for s in r.values())

# eff: len == 272, opcode 328, dono válido
d = bytearray(272)
d[0x10:0x14] = b"\x48\x01\x00\x00"  # 328 little-endian
d[0x20:0x24] = b"\x02\x00\x00\x00"
l = MockL({"eff": ["g"], ("g", "eff"): bytes(d)})
assert donos(l, estados) == {1: set(), 2: {"g.eff"}, 3: set()}

# eff: len 271, 273
for ln in (271, 273):
    d = bytearray(ln)
    d[0x10:0x14] = b"\x48\x01\x00\x00"
    d[0x20:0x24] = b"\x02\x00\x00\x00"
    l = MockL({"eff": ["h"], ("h", "eff"): bytes(d)})
    assert donos(l, estados) == {1: set(), 2: set(), 3: set()}

# eff: opcode 327, 329
for op in (327, 329):
    d = bytearray(272)
    d[0x10:0x14] = op.to_bytes(4, "little")
    d[0x20:0x24] = b"\x02\x00\x00\x00"
    l = MockL({"eff": ["i"], ("i", "eff"): bytes(d)})
    assert donos(l, estados) == {1: set(), 2: set(), 3: set()}

# eff: dono fora de estados
d = bytearray(272)
d[0x10:0x14] = b"\x48\x01\x00\x00"
d[0x20:0x24] = (99).to_bytes(4, "little", signed=True)
l = MockL({"eff": ["j"], ("j", "eff"): bytes(d)})
assert donos(l, estados) == {1: set(), 2: set(), 3: set()}

print("CERTO")

from funcao import preparadas

def make_blob(om, nm, oq, entries, strings):
    blob = bytearray(0x2B8)
    # Header no offset 0x2A8: 4 uint32 little-endian
    blob[0x2A8:0x2AC] = om.to_bytes(4, "little")
    blob[0x2AC:0x2B0] = nm.to_bytes(4, "little")
    blob[0x2B0:0x2B4] = oq.to_bytes(4, "little")
    blob[0x2B4:0x2B8] = (0).to_bytes(4, "little")
    # Entry data no offset om: cada entry tem 8 bytes padding + 2 uint32 = 16 bytes
    for i, (ini, n) in enumerate(entries):
        base = om + 16 * i + 8
        blob[base:base+4] = ini.to_bytes(4, "little")
        blob[base+4:base+8] = n.to_bytes(4, "little")
    # String data no offset oq: stride 12, le 8 bytes
    for k, s in enumerate(strings):
        start = oq + 12 * k
        blob[start:start+8] = s.ljust(8, b"\0")[:8]
    return bytes(blob)

# Caso comum: 2 entradas, cada uma com 2 strings
blob = make_blob(
    om=0x100, nm=2, oq=0x200,
    entries=[(0, 2), (2, 2)],
    strings=[b"FOO\0", b"BAR\0", b"BAZ\0", b"QUX\0"]
)
c = preparadas(blob)
assert c["FOO"] == 1
assert c["BAR"] == 1
assert c["BAZ"] == 1
assert c["QUX"] == 1

# nm = 0 (lista vazia)
blob = make_blob(om=0x100, nm=0, oq=0x200, entries=[], strings=[])
c = preparadas(blob)
assert c == {}

# n = 0 (entrada com zero strings)
blob = make_blob(om=0x100, nm=1, oq=0x200, entries=[(0, 0)], strings=[])
c = preparadas(blob)
assert c == {}

# Limite: ini = 0, n = 1 (uma string)
blob = make_blob(om=0x100, nm=1, oq=0x200, entries=[(0, 1)], strings=[b"UNICO\0"])
c = preparadas(blob)
assert c["UNICO"] == 1

# Limite: ini = 1, n = 1 (pula a primeira string)
blob = make_blob(om=0x100, nm=1, oq=0x200, entries=[(1, 1)], strings=[b"IGNORA\0", b"PEGA\0"])
c = preparadas(blob)
assert c["PEGA"] == 1

# Limite: string vazia (so \0)
blob = make_blob(om=0x100, nm=1, oq=0x200, entries=[(0, 1)], strings=[b"\0"])
c = preparadas(blob)
assert c[""] == 1

# Limite: string com 8 chars (sem \0 no meio)
blob = make_blob(om=0x100, nm=1, oq=0x200, entries=[(0, 1)], strings=[b"ABCDEFGH"])
c = preparadas(blob)
assert c["ABCDEFGH"] == 1

# Multiplas entradas somando contadores (segunda entrada com ini=2)
blob = make_blob(
    om=0x100, nm=2, oq=0x200,
    entries=[(0, 2), (2, 2)],
    strings=[b"A\0", b"B\0", b"A\0", b"C\0"]
)
c = preparadas(blob)
assert c["A"] == 2
assert c["B"] == 1
assert c["C"] == 1

# Limite: ini no final da lista de strings
blob = make_blob(om=0x100, nm=1, oq=0x200, entries=[(3, 1)], strings=[b"A\0", b"B\0", b"C\0", b"ULTIMO\0"])
c = preparadas(blob)
assert c["ULTIMO"] == 1

# Limite: n grande (multiplas strings)
blob = make_blob(om=0x100, nm=1, oq=0x200, entries=[(0, 4)], strings=[b"1\0", b"2\0", b"3\0", b"4\0"])
c = preparadas(blob)
assert c["1"] == 1
assert c["2"] == 1
assert c["3"] == 1
assert c["4"] == 1

# Case insensitive: txt faz .upper()
blob = make_blob(om=0x100, nm=1, oq=0x200, entries=[(0, 2)], strings=[b"foo\0", b"FOO\0"])
c = preparadas(blob)
assert c["FOO"] == 2

print("CERTO")

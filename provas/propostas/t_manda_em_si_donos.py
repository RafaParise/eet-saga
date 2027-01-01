from funcao import donos


class MockS:
    def __init__(self, cre_dict=None, ler_dict=None):
        self.d = {"cre": cre_dict or {}}
        self._ler = ler_dict or {}

    def ler(self, tab, fmt):
        return self._ler.get((tab, fmt), b"")


# Caso comum: CRE válido + 2DA com dados
# owner em 0x280-0x2A0 (32 bytes), name em 0x2CC-0x2D4 (8 bytes)
# gap: 0x2CC - 0x2A0 = 0x2C = 44 bytes
s1 = MockS(
    cre_dict={
        "a.cre": b"CRE " + b"\0" * 0x27C + b"Owner1" + b"\0" * 26 + b"\0" * 44 + b"Name1" + b"\0" * 3,
        "b.cre": b"CRE " + b"\0" * 0x27C + b"Owner2" + b"\0" * 26 + b"\0" * 44 + b"Name2" + b"\0" * 3,
    },
    ler_dict={
        ("interdia", "2da"): b"col1 col2\nval1 val2\nval3 val4",
        ("pdialog", "2da"): b"col1 col2\nval5 val6",
    },
)
r1 = donos(s1)
assert "name1" in r1 and "owner1" in r1["name1"]
assert "name2" in r1 and "owner2" in r1["name2"]
assert "val2" in r1 and "val1" in r1["val2"]
assert "val4" in r1 and "val3" in r1["val4"]
assert "val6" in r1 and "val5" in r1["val6"]

# CRE vazio (sem chaves)
s2 = MockS(cre_dict={})
r2 = donos(s2)
assert r2 == {}

# CRE com header errado (não CRE )
s3 = MockS(cre_dict={"x.cre": b"XXXX" + b"\0" * 0x27C + b"Owner\0" + b"\0" * 0x1F + b"Name\0" + b"\0" * 0x7})
r3 = donos(s3)
assert r3 == {}

# CRE com owner vazio
s4 = MockS(cre_dict={"x.cre": b"CRE " + b"\0" * 0x27C + b"\0" + b"\0" * 0x1F + b"Name\0" + b"\0" * 0x7})
r4 = donos(s4)
assert r4 == {}

# CRE com owner "none"
s5 = MockS(cre_dict={"x.cre": b"CRE " + b"\0" * 0x27C + b"none\0" + b"\0" * 0x1F + b"Name\0" + b"\0" * 0x7})
r5 = donos(s5)
assert r5 == {}

# CRE com name vazio
s6 = MockS(cre_dict={"x.cre": b"CRE " + b"\0" * 0x27C + b"Owner\0" + b"\0" * 0x1F + b"\0" + b"\0" * 0x7})
r6 = donos(s6)
assert r6 == {}

# CRE com name "none"
s7 = MockS(cre_dict={"x.cre": b"CRE " + b"\0" * 0x27C + b"Owner\0" + b"\0" * 0x1F + b"none\0" + b"\0" * 0x7})
r7 = donos(s7)
assert r7 == {}

# 2DA vazio
s8 = MockS(ler_dict={("interdia", "2da"): b"", ("pdialog", "2da"): b""})
r8 = donos(s8)
assert r8 == {}

# 2DA só cabeçalho (o cabeçalho vira dado: p[0]=col1, p[1:]=col2)
s9 = MockS(ler_dict={("interdia", "2da"): b"col1 col2", ("pdialog", "2da"): b""})
r9 = donos(s9)
assert "col2" in r9 and "col1" in r9["col2"]

# Limite: owner exatamente 32 bytes (0x280 a 0x29F), gap 44 bytes, name 8 bytes
owner_32 = b"O" * 32
name_8 = b"Name" + b"\0" * 4
s10 = MockS(cre_dict={"x.cre": b"CRE " + b"\0" * 0x27C + owner_32 + b"\0" * 44 + name_8})
r10 = donos(s10)
assert "name" in r10 and "o" * 32 in r10["name"]

# Limite: name exatamente 8 bytes (0x2CC a 0x2D3)
name_8 = b"N" * 8
owner = b"Owner" + b"\0" * 27
s11 = MockS(cre_dict={"x.cre": b"CRE " + b"\0" * 0x27C + owner + b"\0" * 44 + name_8})
r11 = donos(s11)
assert "n" * 8 in r11 and "owner" in r11["n" * 8]

# 2DA com múltiplos valores por linha
s12 = MockS(ler_dict={("interdia", "2da"): b"a b c d", ("pdialog", "2da"): b""})
r12 = donos(s12)
assert "b" in r12 and "a" in r12["b"]
assert "c" in r12 and "a" in r12["c"]
assert "d" in r12 and "a" in r12["d"]

print("CERTO")

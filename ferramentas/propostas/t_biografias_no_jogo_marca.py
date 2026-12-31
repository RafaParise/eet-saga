from funcao import marca

def u32(v):
    return bytes([v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >> 24) & 255])

def i32(v):
    v &= 0xFFFFFFFF
    return bytes([v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >> 24) & 255])

def make_cre(eo, en, entries):
    cre = bytearray(0x2C4 + 8)
    cre[0x2C4:0x2C4+4] = u32(eo)
    cre[0x2C4+4:0x2C4+8] = u32(en)
    cre += entries
    return bytes(cre)

def make_chr(cre_bytes):
    o = 0x28 + 8
    n = len(cre_bytes)
    chr_ = bytearray(0x28 + 8)
    chr_[0x28:0x28+4] = u32(o)
    chr_[0x28+4:0x28+8] = u32(n)
    chr_ += cre_bytes
    return bytes(chr_)

def make_entry(id_val, name, bio_val):
    e = bytearray(264)
    e[8:12] = u32(id_val)
    e[0xA0:0xA0+len(name)] = name
    e[0x14:0x18] = i32(bio_val)
    return bytes(e)

# Caso comum: encontra UVBIO e retorna o valor
cre = make_cre(0x2C4 + 8, 1, make_entry(187, b"UVBIO", 42))
chr_ = make_chr(cre)
assert marca(chr_) == 42

# Lista vazia: en = 0
cre = make_cre(0x2C4 + 8, 0, b"")
chr_ = make_chr(cre)
assert marca(chr_) is None

# ID um a menos (186) não casa
cre = make_cre(0x2C4 + 8, 1, make_entry(186, b"UVBIO", 99))
chr_ = make_chr(cre)
assert marca(chr_) is None

# ID exato (187) casa
cre = make_cre(0x2C4 + 8, 1, make_entry(187, b"UVBIO", 100))
chr_ = make_chr(cre)
assert marca(chr_) == 100

# ID um a mais (188) não casa
cre = make_cre(0x2C4 + 8, 1, make_entry(188, b"UVBIO", 101))
chr_ = make_chr(cre)
assert marca(chr_) is None

# Nome diferente (não UVBIO)
cre = make_cre(0x2C4 + 8, 1, make_entry(187, b"OUTRO", 200))
chr_ = make_chr(cre)
assert marca(chr_) is None

# UVBIO na segunda entry
e1 = make_entry(187, b"OUTRO", 1)
e2 = make_entry(187, b"UVBIO", 300)
cre = make_cre(0x2C4 + 8, 2, e1 + e2)
chr_ = make_chr(cre)
assert marca(chr_) == 300

# Valor negativo no bio
cre = make_cre(0x2C4 + 8, 1, make_entry(187, b"UVBIO", -5))
chr_ = make_chr(cre)
assert marca(chr_) == -5

# Valor zero no bio
cre = make_cre(0x2C4 + 8, 1, make_entry(187, b"UVBIO", 0))
chr_ = make_chr(cre)
assert marca(chr_) == 0

print("CERTO")

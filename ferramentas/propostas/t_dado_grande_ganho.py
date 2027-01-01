from funcao import ganho


def make_itm(header=b"ITM ", flags=0, wtype=0, cat=90, offset=0x72, count=None, tipos=None):
    """Monta bytes minimos de ITM para testar ganho()."""
    if tipos is None:
        tipos = [1]
    if count is None:
        count = len(tipos)
    b = bytearray(0x200)
    b[0:4] = header
    b[0x18:0x1C] = flags.to_bytes(4, "little")
    b[0x1C:0x1E] = wtype.to_bytes(2, "little")
    b[0x31] = cat
    b[0x64:0x68] = offset.to_bytes(4, "little")
    b[0x68:0x6A] = count.to_bytes(2, "little")
    for i, t in enumerate(tipos):
        b[offset + 0x38 * i] = t
    return bytes(b)


# Caso comum: TABELA (90, False) -> ganho 2
# media2((1,8,0))=9, media2((1,12,0))=13 -> (13-9+1)//2 = 2
assert ganho(make_itm(cat=90, flags=0, tipos=[1])) == 2

# Limite: cat 89 (bastarda uma mao) -> ganho 2
# media2((2,4,0))=10, media2((1,12,0))=13 -> (13-10+1)//2 = 2
assert ganho(make_itm(cat=89, flags=0, tipos=[1])) == 2

# Limite: cat 89 duas maos (flags & 2) -> ganho 4
# media2((2,4,0))=10, media2((2,8,0))=18 -> (18-10+1)//2 = 4
assert ganho(make_itm(cat=89, flags=2, tipos=[1])) == 4

# Limite: cat 93 duas maos -> ganho 5
# media2((1,10,0))=11, media2((3,6,0))=21 -> (21-11+1)//2 = 5
assert ganho(make_itm(cat=93, flags=2, tipos=[1])) == 5

# Limite: cat 94 (katana) -> ganho 1
# media2((1,10,0))=11, media2((1,12,0))=13 -> (13-11+1)//2 = 1
assert ganho(make_itm(cat=94, flags=0, tipos=[1])) == 1

# Limite: cat 91 (curta) -> ganho 1
# media2((1,6,0))=7, media2((1,8,0))=9 -> (9-7+1)//2 = 1
assert ganho(make_itm(cat=91, flags=0, tipos=[1])) == 1

# Limite: cat 98 duas maos (lanca) -> ganho 2
# media2((1,8,1))=11, media2((2,6,0))=14 -> (14-11+1)//2 = 2
assert ganho(make_itm(cat=98, flags=2, tipos=[1])) == 2

# Limite: cat 99 duas maos (alabarda) -> ganho 2
# media2((1,10,0))=11, media2((2,6,0))=14 -> (14-11+1)//2 = 2
assert ganho(make_itm(cat=99, flags=2, tipos=[1])) == 2

# Limite: cat 97 duas maos -> ganho 1
# media2((2,4,0))=10, media2((1,10,0))=11 -> (11-10+1)//2 = 1
assert ganho(make_itm(cat=97, flags=2, tipos=[1])) == 1

# MANGUAL: cat 100, wtype 23 -> ganho 1
# media2((1,6,1))=9, media2((2,4,0))=10 -> (10-9+1)//2 = 1
assert ganho(make_itm(cat=100, wtype=23, tipos=[1])) == 1

# MANGUAL: cat 100, wtype != 23 -> par=None -> 0
assert ganho(make_itm(cat=100, wtype=24, tipos=[1])) == 0

# Cat nao esta na TABELA -> par=None -> 0
assert ganho(make_itm(cat=50, flags=0, tipos=[1])) == 0

# Header invalido -> 0
assert ganho(b"XXX" + b"\x00" * 200) == 0

# Tamanho insuficiente -> 0
assert ganho(b"ITM ") == 0

# tipos vazio (count=0) -> 0
assert ganho(make_itm(count=0, tipos=[])) == 0

# tipos[0] != 1 -> 0
assert ganho(make_itm(tipos=[2])) == 0

# 2 em tipos -> 0
assert ganho(make_itm(tipos=[1, 2])) == 0

print("CERTO")

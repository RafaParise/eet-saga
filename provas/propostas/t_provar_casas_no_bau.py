from funcao import no_bau

def make_are(n, o, itens, containers, items):
    """Constrói bytes 'are' no formato esperado.
    containers: lista de (nome32, de, q_)
    items: lista de nomes (cada um vira 8 bytes + padding para 20)"""
    are = bytearray(0x3000)
    # offsets
    are[0x70:0x74] = o.to_bytes(4, "little")
    are[0x74:0x76] = n.to_bytes(2, "little")
    are[0x78:0x7C] = itens.to_bytes(4, "little")
    # containers
    for i, (nome, de, q_) in enumerate(containers):
        base = o + 0xC0 * i
        b = nome.encode("latin-1")[:31] + b"\0"
        are[base:base+32] = b.ljust(32, b"\0")
        are[base+0x40:base+0x48] = de.to_bytes(4, "little") + q_.to_bytes(4, "little")
    # items
    for k, nome in enumerate(items):
        base = itens + 20 * k
        b = nome.encode("latin-1")[:7] + b"\0"
        are[base:base+8] = b.ljust(8, b"\0")
    return bytes(are)

# Caso comum: 1 baú com 2 itens
are = make_are(1, 0x100, 0x1000, [("bau1", 0, 2)], ["espada", "pocao"])
assert no_bau(are, "bau1") == ["espada", "pocao"]

# Baú não existe -> lista vazia
assert no_bau(are, "bau2") == []

# Baú com nome vazio (bau="") casa com container de nome vazio
are2 = make_are(1, 0x100, 0x1000, [("", 0, 1)], ["item"])
assert no_bau(are2, "") == ["item"]

# n = 0 (sem containers) -> lista vazia
are3 = make_are(0, 0x100, 0x1000, [], [])
assert no_bau(are3, "qualquer") == []

# n = 1, q_ = 0 (baú existe mas sem itens) -> lista vazia
are4 = make_are(1, 0x100, 0x1000, [("bau", 0, 0)], [])
assert no_bau(are4, "bau") == []

# n = 1, q_ = 1 (limite inferior de itens)
are5 = make_are(1, 0x100, 0x1000, [("bau", 0, 1)], ["item1"])
assert no_bau(are5, "bau") == ["item1"]

# n = 1, q_ = 2 (limite superior de itens no teste)
are6 = make_are(1, 0x100, 0x1000, [("bau", 0, 2)], ["item1", "item2"])
assert no_bau(are6, "bau") == ["item1", "item2"]

# Case-insensitive: bau "BAU" casa com container "bau"
are7 = make_are(1, 0x100, 0x1000, [("bau", 0, 1)], ["item"])
assert no_bau(are7, "BAU") == ["item"]
assert no_bau(are7, "Bau") == ["item"]

# Dois containers, achar o segundo
are8 = make_are(2, 0x100, 0x1000, [("bau1", 0, 1), ("bau2", 1, 1)], ["item1", "item2"])
assert no_bau(are8, "bau2") == ["item2"]

# de > 0 (itens não começam no índice 0) - função retorna lowercase
are9 = make_are(1, 0x100, 0x1000, [("bau", 2, 2)], ["x", "y", "itemA", "itemB"])
assert no_bau(are9, "bau") == ["itema", "itemb"]

# Container com nome com null no meio (split pega só antes do null)
are10 = make_are(1, 0x100, 0x1000, [("bau\0extra", 0, 1)], ["item"])
assert no_bau(are10, "bau") == ["item"]

# Item com nome vazio
are11 = make_are(1, 0x100, 0x1000, [("bau", 0, 1)], [""])
assert no_bau(are11, "bau") == [""]

print("CERTO")

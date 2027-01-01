from funcao import conferir

# Caso comum: um match exato em la
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = [("faldor", "AR0100", 1000, 2000, 1)]
assert conferir(tab, lista) == [(True, "faldor: ('faldor', 'AR0100', 1000, 2000, 1)")]

# Limite x: 259 (dentro) vs 260 (fora)
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = [("faldor", "AR0100", 1259, 2000, 1)]
assert conferir(tab, lista) == [(True, "faldor: ('faldor', 'AR0100', 1259, 2000, 1)")]
lista = [("faldor", "AR0100", 1260, 2000, 1)]
assert conferir(tab, lista) == [(False, "faldor: [('faldor', 'AR0100', 1260, 2000, 1)]")]

# Limite y: 259 (dentro) vs 260 (fora)
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = [("faldor", "AR0100", 1000, 2259, 1)]
assert conferir(tab, lista) == [(True, "faldor: ('faldor', 'AR0100', 1000, 2259, 1)")]
lista = [("faldor", "AR0100", 1000, 2260, 1)]
assert conferir(tab, lista) == [(False, "faldor: [('faldor', 'AR0100', 1000, 2260, 1)]")]

# area diferente -> vai para q, nao para la
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = [("faldor", "AR0200", 1000, 2000, 1)]
assert conferir(tab, lista) == [(False, "faldor: [('faldor', 'AR0200', 1000, 2000, 1)]")]

# z[4] == 0 -> excluido de la, mas entra em q
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = [("faldor", "AR0100", 1000, 2000, 0)]
assert conferir(tab, lista) == [(False, "faldor: [('faldor', 'AR0100', 1000, 2000, 0)]")]

# Multiplos em la -> len(la) != 1 -> False
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = [("faldor", "AR0100", 1000, 2000, 1), ("faldor", "AR0100", 1000, 2000, 2)]
assert conferir(tab, lista) == [(False, "faldor: ('faldor', 'AR0100', 1000, 2000, 1)")]

# Varios em q, um em la
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = [("faldor", "AR0200", 1000, 2000, 1), ("faldor", "AR0100", 1000, 2000, 1)]
assert conferir(tab, lista) == [(True, "faldor: ('faldor', 'AR0100', 1000, 2000, 1)")]

# startswith com underscore no nome da tab
tab = {"faldor_": ("AR0100", 1000, 2000)}
lista = [("faldor", "AR0100", 1000, 2000, 1)]
assert conferir(tab, lista) == [(True, "faldor_: ('faldor', 'AR0100', 1000, 2000, 1)")]

# lista vazia
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = []
assert conferir(tab, lista) == [(False, "faldor: sumiu")]

# tab vazia
tab = {}
lista = [("faldor", "AR0100", 1000, 2000, 1)]
assert conferir(tab, lista) == []

# Sem match no startswith
tab = {"faldor": ("AR0100", 1000, 2000)}
lista = [("outro", "AR0100", 1000, 2000, 1)]
assert conferir(tab, lista) == [(False, "faldor: sumiu")]

print("CERTO")

from funcao import dar_nome


class TextosMock:
    def __init__(self, le_map, numero_map):
        self._le_map = le_map
        self._numero_map = numero_map

    def le(self, idx):
        return self._le_map.get(idx, "")

    def numero(self, texto):
        return self._numero_map.get(texto, 0)


def le32(v):
    return v.to_bytes(4, "little")


def make_b(a, c, prefix=b"\x00" * 8):
    return prefix + le32(a) + le32(c)


# 1. Caso comum: if falso, ext != "itm" e != "cre", a != c
textos = TextosMock({1: "outro", 2: "outro"}, {"nome": 42})
b = make_b(1, 2)
assert dar_nome(b, "spl", "nome", textos) == b"\x00" * 8 + le32(1) + le32(42)

# 2. If verdadeiro: textos.le(c) == texto e ext == "itm"
textos = TextosMock({2: "item"}, {})
b = make_b(99, 2)
assert dar_nome(b, "itm", "item", textos) == b

# 3. If verdadeiro: textos.le(c) == texto e textos.le(a) == texto
textos = TextosMock({1: "igual", 2: "igual"}, {})
b = make_b(1, 2)
assert dar_nome(b, "spl", "igual", textos) == b

# 4. Limite: a == c no else (primeiro pack usa n)
textos = TextosMock({5: "x"}, {"y": 7})
b = make_b(5, 5)
assert dar_nome(b, "spl", "y", textos) == b"\x00" * 8 + le32(7) + le32(7)

# 5. Limite: ext == "cre" (primeiro pack usa n)
textos = TextosMock({1: "y", 2: "z"}, {"y": 10})
b = make_b(1, 2)
assert dar_nome(b, "cre", "y", textos) == b"\x00" * 8 + le32(10) + le32(10)

# 6. Texto vazio: textos.le retorna "" -> if verdadeiro (textos.le(a) == "")
textos = TextosMock({0: "", 1: ""}, {"": 1})
b = make_b(0, 1)
assert dar_nome(b, "spl", "", textos) == b

# 7. ext == "itm" mas textos.le(c) != texto -> cai no else
textos = TextosMock({2: "diferente"}, {"nome": 5})
b = make_b(1, 2)
assert dar_nome(b, "itm", "nome", textos) == b"\x00" * 8 + le32(1) + le32(5)

# 8. a != c, ext != "cre", textos.le(a) != texto -> primeiro pack usa a
textos = TextosMock({1: "a", 2: "b"}, {"c": 9})
b = make_b(1, 2)
assert dar_nome(b, "spl", "c", textos) == b"\x00" * 8 + le32(1) + le32(9)

print("CERTO")

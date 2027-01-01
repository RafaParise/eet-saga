from funcao import lotes

# Caso comum: grupos normais com itens que casam letras diferentes
# Ordem para grupos != "todas" é "opmi"
grupos = {"g1": ["a", "b", "c", "d"], "g2": ["e", "f"]}
jeito = {"a": "m", "b": "i", "c": "o", "d": "p", "e": "m", "f": "i"}
r = lotes(grupos, jeito)
assert r == {
    "uvao000": ("g1", ["c"]),
    "uvap001": ("g1", ["d"]),
    "uvam002": ("g1", ["a"]),
    "uvai003": ("g1", ["b"]),
    "uvam004": ("g2", ["e"]),
    "uvai005": ("g2", ["f"]),
}

# Grupo "todas" usa ordem "miop"; outros usam "opmi"
grupos = {"todas": ["x", "y"], "outra": ["z"]}
jeito = {"x": "m", "y": "i", "z": "o"}
r = lotes(grupos, jeito)
assert r == {
    "uvam000": ("todas", ["x"]),
    "uvai001": ("todas", ["y"]),
    "uvao002": ("outra", ["z"]),
}

# Limite exato de 8 itens -> um lote só
grupos = {"g": list("abcdefgh")}
jeito = {c: "m" for c in "abcdefgh"}
r = lotes(grupos, jeito)
assert r == {"uvam000": ("g", list("abcdefgh"))}

# 9 itens -> dois lotes (8 + 1)
grupos = {"g": list("abcdefghi")}
jeito = {c: "m" for c in "abcdefghi"}
r = lotes(grupos, jeito)
assert r == {
    "uvam000": ("g", list("abcdefgh")),
    "uvam001": ("g", ["i"]),
}

# 7 itens -> um lote (menos que 8)
grupos = {"g": list("abcdefg")}
jeito = {c: "m" for c in "abcdefg"}
r = lotes(grupos, jeito)
assert r == {"uvam000": ("g", list("abcdefg"))}

# Lista vazia num grupo -> nenhum lote para esse grupo
grupos = {"g1": [], "g2": ["a"]}
jeito = {"a": "m"}
r = lotes(grupos, jeito)
assert r == {"uvam000": ("g2", ["a"])}

# grupos vazio -> dict vazio
assert lotes({}, {}) == {}

# Itens que não casam nenhuma letra -> ignorados
grupos = {"g": ["a", "b"]}
jeito = {"a": "x", "b": "y"}
assert lotes(grupos, jeito) == {}

# KeyError se jeito não tem a chave do item
grupos = {"g": ["a"]}
jeito = {}
try:
    lotes(grupos, jeito)
    assert False, "esperava KeyError"
except KeyError:
    pass

print("CERTO")

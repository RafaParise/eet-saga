from funcao import comparar

# vazio
assert comparar({}) == []

# uma entrada só
assert comparar({"a": [(1, 0x10)]}) == []

# duas entradas, sem mudança
assert comparar({"a": [(1, 0x10)], "b": [(1, 0x10)]}) == []

# duas entradas, corpo muda (limite 0)
assert comparar({"a": [(1, 0)], "b": [(1, 1)]}) == ["b: pessoa 1 (raca 1) corpo 0x0 -> 0x1"]

# duas entradas, corpo muda (limite 255/256)
assert comparar({"a": [(1, 255)], "b": [(1, 256)]}) == ["b: pessoa 1 (raca 1) corpo 0xff -> 0x100"]

# duas entradas, raça muda
assert comparar({"a": [(1, 0x10)], "b": [(2, 0x10)]}) == ["b: pessoa 1 (raca 1) corpo 0x10 -> 0x10"]

# duas entradas, equipe cresce
assert comparar({"a": [(1, 0x10)], "b": [(1, 0x10), (2, 0x20)]}) == ["b: 1 -> 2 na equipe"]

# duas entradas, equipe encolhe
assert comparar({"a": [(1, 0x10), (2, 0x20)], "b": [(1, 0x10)]}) == ["b: 2 -> 1 na equipe"]

# três entradas, cadeia
assert comparar({"a": [(1, 1)], "b": [(1, 2)], "c": [(1, 3)]}) == [
    "b: pessoa 1 (raca 1) corpo 0x1 -> 0x2",
    "c: pessoa 1 (raca 1) corpo 0x2 -> 0x3",
]

# listas vazias dentro do dicionário
assert comparar({"a": [], "b": []}) == []

# uma lista vazia, outra não
assert comparar({"a": [], "b": [(1, 0x10)]}) == ["b: 0 -> 1 na equipe"]

# múltiplas pessoas, uma muda
assert comparar({"a": [(1, 0x10), (2, 0x20)], "b": [(1, 0x10), (2, 0x21)]}) == [
    "b: pessoa 2 (raca 2) corpo 0x20 -> 0x21"
]

# corpo no limite superior de 1 byte
assert comparar({"a": [(1, 255)], "b": [(1, 254)]}) == ["b: pessoa 1 (raca 1) corpo 0xff -> 0xfe"]

# corpo no limite superior de 2 bytes
assert comparar({"a": [(1, 65535)], "b": [(1, 65534)]}) == ["b: pessoa 1 (raca 1) corpo 0xffff -> 0xfffe"]

print("CERTO")

from funcao import diferencas

# Caso comum: apenas campos simples diferem
a = {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
b = {"vida max": 12, "niveis": 6, "atributos": "FOR 16", "sabe": set(), "memo": set(), "efeitos": set()}
assert diferencas(a, b) == [
    "vida max 10 -> 12",
    "niveis 5 -> 6",
    "atributos FOR 18 -> FOR 16",
]

# Limite exato: vida max igual, outros diferem
a = {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
b = {"vida max": 10, "niveis": 6, "atributos": "FOR 16", "sabe": set(), "memo": set(), "efeitos": set()}
assert diferencas(a, b) == [
    "niveis 5 -> 6",
    "atributos FOR 18 -> FOR 16",
]

# Um a menos / um a mais nos atributos simples
a = {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
b = {"vida max": 9, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
assert diferencas(a, b) == ["vida max 10 -> 9"]

b = {"vida max": 11, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
assert diferencas(a, b) == ["vida max 10 -> 11"]

# Todos iguais (lista vazia)
a = {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
b = {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
assert diferencas(a, b) == []

# conjunto no lugar do Counter que a ferramenta passa: TypeError
try:
    diferencas(
        {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": {1}, "memo": set(), "efeitos": set()},
        {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": {2}, "memo": set(), "efeitos": set()}
    )
except TypeError:
    pass
else:
    assert False, "esperava TypeError no dict(set)"

# Sets: apenas adição - também dá TypeError
try:
    diferencas(
        {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": {1}, "memo": set(), "efeitos": set()},
        {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": {1, 2}, "memo": set(), "efeitos": set()}
    )
except TypeError:
    pass
else:
    assert False, "esperava TypeError no dict(set)"

# Sets: apenas remoção - também dá TypeError
try:
    diferencas(
        {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": {1, 2}, "memo": set(), "efeitos": set()},
        {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": {1}, "memo": set(), "efeitos": set()}
    )
except TypeError:
    pass
else:
    assert False, "esperava TypeError no dict(set)"

# Sets: ambos vazios - não entra no if, não dá erro
a = {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
b = {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": set(), "memo": set(), "efeitos": set()}
assert diferencas(a, b) == []

# Erro: valor não suporta subtração de set (TypeError no operador -)
try:
    diferencas(
        {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": "x", "memo": set(), "efeitos": set()},
        {"vida max": 10, "niveis": 5, "atributos": "FOR 18", "sabe": "y", "memo": set(), "efeitos": set()}
    )
except TypeError:
    pass
else:
    assert False, "esperava TypeError no operador -"

print("CERTO")

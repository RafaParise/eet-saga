from funcao import tarefas

# Caso comum: corpos com "novo", letras e raças
corpos = [
    (1, "novo", "espada", 0, 0, ["guerreiro", "mago"]),
    (2, "velho", "arco", 0, 0, ["arqueiro"]),
    (3, "novo", "cajado", 0, 0, ["mago", "clerigo"]),
]
letras = ["A", "B"]
racas = ["humano", "elfo"]
resultado = tarefas(corpos, letras, racas)
# sort key=lambda x: (x[1], x[0]) -> por arma (x[1]) depois classe (x[0])
assert resultado == [
    ("corpo", "clerigo", "cajado"),
    ("corpo", "mago", "cajado"),
    ("corpo", "guerreiro", "espada"),
    ("corpo", "mago", "espada"),
    ("arma", "elfo", "A"),
    ("arma", "elfo", "B"),
    ("arma", "humano", "A"),
    ("arma", "humano", "B"),
]

# Lista vazia de corpos
assert tarefas([], ["A"], ["humano"]) == [("arma", "humano", "A")]

# Lista vazia de letras
assert tarefas([(1, "novo", "espada", 0, 0, ["guerreiro"])], [], ["humano"]) == [
    ("corpo", "guerreiro", "espada")
]

# Lista vazia de raças
assert tarefas([(1, "novo", "espada", 0, 0, ["guerreiro"])], ["A"], []) == [
    ("corpo", "guerreiro", "espada")
]

# Todas listas vazias
assert tarefas([], [], []) == []

# so vazio (tupla vazia) não filtra
assert tarefas(corpos, letras, racas, so=()) == resultado

# so com prefixo que casa em corpos
filtrado = tarefas(corpos, letras, racas, so=("guer",))
# so filtra corpos por startswith e armas por x[0] in so (raça exata)
assert filtrado == [("corpo", "guerreiro", "espada")]

# so com prefixo que casa em raças (arma)
filtrado2 = tarefas(corpos, letras, racas, so=("elfo",))
# so filtra corpos por startswith (nenhum) e armas por raça exata
assert filtrado2 == [("arma", "elfo", "A"), ("arma", "elfo", "B")]

# so com múltiplos prefixos
filtrado3 = tarefas(corpos, letras, racas, so=("guer", "elfo"))
assert filtrado3 == [
    ("corpo", "guerreiro", "espada"),
    ("arma", "elfo", "A"),
    ("arma", "elfo", "B"),
]

# so que não casa nada em corpos nem raças
assert tarefas(corpos, letras, racas, so=("xyz",)) == []

# Ordem de sort: corpos por (x[1], x[0]) = (arma, classe)
# p vem de x[5] que são strings, então sort lexicográfico por arma depois classe
corpos_ordem = [
    (1, "novo", "a", 0, 0, ["z", "a"]),
    (2, "novo", "b", 0, 0, ["m"]),
]
assert tarefas(corpos_ordem, [], []) == [
    ("corpo", "a", "a"),
    ("corpo", "z", "a"),
    ("corpo", "m", "b"),
]

# Ordem de sort: armas por raça depois letra
assert tarefas([], ["B", "A"], ["elfo", "humano"]) == [
    ("arma", "elfo", "A"),
    ("arma", "elfo", "B"),
    ("arma", "humano", "A"),
    ("arma", "humano", "B"),
]

# Corpos sem "novo" são ignorados
corpos_misto = [
    (1, "velho", "espada", 0, 0, ["guerreiro"]),
    (2, "novo", "arco", 0, 0, ["arqueiro"]),
]
assert tarefas(corpos_misto, [], []) == [("corpo", "arqueiro", "arco")]

# x[5] pode ter duplicatas; set remove
corpos_dup = [(1, "novo", "espada", 0, 0, ["guerreiro", "guerreiro", "mago"])]
assert tarefas(corpos_dup, [], []) == [
    ("corpo", "guerreiro", "espada"),
    ("corpo", "mago", "espada"),
]

print("CERTO")

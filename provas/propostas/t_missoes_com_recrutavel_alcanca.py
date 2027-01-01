from funcao import alcanca

# Caso comum: cadeia linear de 3 estados
ts1 = [
    ("A", None, None, None, None, "=", "B"),
    ("B", None, None, None, None, "=", "C"),
    ("C", None, None, None, None, "=", "D"),
]
assert alcanca(ts1, "A") == {"A", "B", "C", "D"}

# Lista vazia: só o início
assert alcanca([], "X") == {"X"}

# Início sem arestas de saída
ts2 = [("B", None, None, None, None, "=", "C")]
assert alcanca(ts2, "A") == {"A"}

# p != "=" é ignorado
ts3 = [
    ("A", None, None, None, None, "!=", "B"),
    ("A", None, None, None, None, "=", "C"),
]
assert alcanca(ts3, "A") == {"A", "C"}

# Ramificação: um estado vai para dois
ts4 = [
    ("A", None, None, None, None, "=", "B"),
    ("A", None, None, None, None, "=", "C"),
    ("B", None, None, None, None, "=", "D"),
    ("C", None, None, None, None, "=", "E"),
]
assert alcanca(ts4, "A") == {"A", "B", "C", "D", "E"}

# Ciclo: A -> B -> A
ts5 = [
    ("A", None, None, None, None, "=", "B"),
    ("B", None, None, None, None, "=", "A"),
]
assert alcanca(ts5, "A") == {"A", "B"}

# Limite passos: exato (passos=3 visita A,B,C)
ts6 = [
    ("A", None, None, None, None, "=", "B"),
    ("B", None, None, None, None, "=", "C"),
    ("C", None, None, None, None, "=", "D"),
]
assert alcanca(ts6, "A", passos=3) == {"A", "B", "C"}

# Limite passos: um a menos (passos=2 visita A,B)
assert alcanca(ts6, "A", passos=2) == {"A", "B"}

# Limite passos: um a mais (passos=4 visita A,B,C,D)
assert alcanca(ts6, "A", passos=4) == {"A", "B", "C", "D"}

# passos=1: só o início
assert alcanca(ts6, "A", passos=1) == {"A"}

# passos=0: loop não roda, só início
assert alcanca(ts6, "A", passos=0) == {"A"}

# Múltiplas arestas do mesmo estado (set evita duplicata)
ts7 = [
    ("A", None, None, None, None, "=", "B"),
    ("A", None, None, None, None, "=", "B"),
    ("A", None, None, None, None, "=", "C"),
]
assert alcanca(ts7, "A") == {"A", "B", "C"}

# Estado intermediário sem saída
ts8 = [
    ("A", None, None, None, None, "=", "B"),
    ("B", None, None, None, None, "=", "C"),
    ("D", None, None, None, None, "=", "E"),
]
assert alcanca(ts8, "A") == {"A", "B", "C"}

print("CERTO")

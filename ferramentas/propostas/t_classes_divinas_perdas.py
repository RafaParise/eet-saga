from funcao import perdas

# Caso comum: classe perdida detectada
original = {"arq": [(1, "a", 1, "orig"), (2, "b", 0, "orig")]}
saga = {"arq": [(10, "x", 1), (20, "y", 1)]}
assert perdas(original, saga) == [("orig", 1, "clérigo", [10, 20])]

# Classe não perdida: original já tem o bit em todos
original = {"arq": [(1, "a", 1, "orig"), (2, "b", 1, "orig")]}
saga = {"arq": [(10, "x", 1)]}
assert perdas(original, saga) == []

# Saga sem o nome: não entra no loop
original = {"arq": [(1, "a", 0, "orig")]}
saga = {}
assert perdas(original, saga) == []

# Original vazio
original = {}
saga = {"arq": [(1, "x", 1)]}
assert perdas(original, saga) == []

# Saga com lista vazia para o nome: s é falsy, não itera classes
original = {"arq": [(1, "a", 0, "orig")]}
saga = {"arq": []}
assert perdas(original, saga) == []

# Limite do bit 1 (clérigo): valor exato 1
original = {"arq": [(1, "a", 0, "orig")]}
saga = {"arq": [(1, "x", 1)]}
assert perdas(original, saga) == [("orig", 1, "clérigo", [1])]

# Um a menos que o bit 1 (0): não tem o bit
original = {"arq": [(1, "a", 0, "orig")]}
saga = {"arq": [(1, "x", 0)]}
assert perdas(original, saga) == []

# Um a mais que o bit 1 (4): não tem bit 1 nem bit 2
original = {"arq": [(1, "a", 0, "orig")]}
saga = {"arq": [(1, "x", 4)]}
assert perdas(original, saga) == []

# Limite do bit 2 (druida): valor exato 2
original = {"arq": [(1, "a", 0, "orig")]}
saga = {"arq": [(1, "x", 2)]}
assert perdas(original, saga) == [("orig", 1, "druida", [1])]

# Um a menos que o bit 2 (1): tem bit 1, então clérigo é detectado
original = {"arq": [(1, "a", 0, "orig")]}
saga = {"arq": [(1, "x", 1)]}
assert perdas(original, saga) == [("orig", 1, "clérigo", [1])]

# Um a mais que o bit 2 (3): tem bit 1 e bit 2, ambas detectadas
original = {"arq": [(1, "a", 0, "orig")]}
saga = {"arq": [(1, "x", 3)]}
assert perdas(original, saga) == [("orig", 1, "clérigo", [1]), ("orig", 1, "druida", [1])]

# Múltiplos arquivos mesmo nome: vs[0] pega o primeiro, s pega todos
original = {"arq": [(1, "a", 0, "orig1"), (2, "b", 0, "orig2")]}
saga = {"arq": [(10, "x", 1), (20, "y", 1)]}
assert perdas(original, saga) == [("orig1", 1, "clérigo", [10, 20])]

# Ordem alfabética dos nomes
original = {"b": [(1, "a", 0, "orig")], "a": [(1, "a", 0, "orig")]}
saga = {"a": [(1, "x", 1)], "b": [(1, "x", 1)]}
assert perdas(original, saga) == [("orig", 1, "clérigo", [1]), ("orig", 1, "clérigo", [1])]



print("CERTO")

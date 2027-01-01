from funcao import citados_bcs

# Caso comum: TR e AC com números nos mapas e strings entre aspas
gat = {1: "TriggerFunc", 2: "AnotherTrigger"}
aco = {10: "ActionFunc", 20: "AnotherAction"}
b = b"TR\n1 O \"Hello\" \"World\" TR\nAC\n10 O \"DoSomething\" AC\n"
assert citados_bcs(b, gat, aco) == {("TriggerFunc", "hello"), ("TriggerFunc", "world"), ("ActionFunc", "dosomething")}

# Bytes vazio
assert citados_bcs(b"", {}, {}) == set()

# Apenas TR, sem AC
b = b"TR\n1 O \"OnlyTrigger\" TR\n"
assert citados_bcs(b, {1: "Trig"}, {}) == {("Trig", "onlytrigger")}

# Apenas AC, sem TR
b = b"AC\n10 O \"OnlyAction\" AC\n"
assert citados_bcs(b, {}, {10: "Act"}) == {("Act", "onlyaction")}

# Número não está no mapa (deve ser ignorado)
b = b"TR\n99 O \"Ignored\" TR\n"
assert citados_bcs(b, {1: "OnlyOne"}, {}) == set()

# String vazia entre aspas (filtrada pelo if x)
b = b"TR\n1 O \"\" \"Valid\" TR\n"
assert citados_bcs(b, {1: "T"}, {}) == {("T", "valid")}

# Múltiplas strings no mesmo bloco
b = b"TR\n1 O \"One\" \"Two\" \"Three\" TR\n"
assert citados_bcs(b, {1: "T"}, {}) == {("T", "one"), ("T", "two"), ("T", "three")}

# Limite do lookahead: espaço após número (match)
b = b"TR\n1 O \"Space\" TR\n"
assert citados_bcs(b, {1: "T"}, {}) == {("T", "space")}

# Limite do lookahead: 'O' após número (match)
b = b"TR\n1O \"LetterO\" TR\n"
assert citados_bcs(b, {1: "T"}, {}) == {("T", "lettero")}

# Limite do lookahead: outro caractere após número (sem match)
b = b"TR\n1X \"NoMatch\" TR\n"
assert citados_bcs(b, {1: "T"}, {}) == set()

# Número com zero strings entre aspas
b = b"TR\n1 O TR\n"
assert citados_bcs(b, {1: "T"}, {}) == set()

# Minúsculas: resultado deve vir em lower()
b = b"TR\n1 O \"UPPER\" \"MiXeD\" TR\n"
assert citados_bcs(b, {1: "T"}, {}) == {("T", "upper"), ("T", "mixed")}

# TR e AC no mesmo bloco de bytes
b = b"TR\n1 O \"Trig\" TR\nAC\n10 O \"Act\" AC\n"
assert citados_bcs(b, {1: "TG"}, {10: "AC"}) == {("TG", "trig"), ("AC", "act")}

# Número negativo não casa com \d+ (não é capturado)
b = b"TR\n-1 O \"Neg\" TR\n"
assert citados_bcs(b, {-1: "T"}, {}) == set()

print("CERTO")

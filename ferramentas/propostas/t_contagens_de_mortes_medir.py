from funcao import medir

# Caso comum: MORTO com ha < k e criados=False -> FALTA
assert medir(
    [("sprite_is_deadX", None, 5, "r1")],
    {}, {}, {}, {"X": 3}, {}, {"X": ()}, {}
) == [("FALTA", "sprite_is_deadX", 5, 3, ["r1"])]

# MORTO: ha == k, criados=False -> JUSTO
assert medir(
    [("sprite_is_deadY", None, 2, "r2")],
    {}, {}, {}, {"Y": 2}, {}, {"Y": ()}, {}
) == [("JUSTO", "sprite_is_deadY", 2, 2, ["r2"])]

# MORTO: ha > k -> folga (k > ha é False, k == ha é False)
assert medir(
    [("sprite_is_deadZ", None, 1, "r3")],
    {}, {}, {}, {"Z": 5}, {}, {"Z": ()}, {}
) == [("folga", "sprite_is_deadZ", 1, 5, ["r3"])]

# MORTO: criados=True por ficha em cria -> folga mesmo com k > ha
assert medir(
    [("sprite_is_deadW", None, 10, "r4")],
    {}, {}, {"f1": 1}, {"W": 0}, {}, {"W": ("f1",)}, {}
) == [("folga", "sprite_is_deadW", 10, 0, ["r4"])]

# MORTO: criados=True por v em poe com valor > 0
assert medir(
    [("sprite_is_deadV", None, 3, "r5")],
    {}, {"sprite_is_deadV": 1}, {}, {"V": 0}, {}, {"V": ()}, {}
) == [("folga", "sprite_is_deadV", 3, 0, ["r5"])]

# MORTO: criados=True por v em soma
assert medir(
    [("sprite_is_deadU", None, 4, "r6")],
    {"sprite_is_deadU": set()}, {}, {}, {"U": 0}, {}, {"U": ()}, {}
) == [("folga", "sprite_is_deadU", 4, 0, ["r6"])]

# Não-MORTO: donos vazio -> continua (não aparece no resultado)
assert medir(
    [("varA", None, 1, "r7")],
    {}, {}, {}, {}, {}, {}, {}
) == []

# Não-MORTO: VIVO em donos -> continua
assert medir(
    [("varB", None, 1, "r8")],
    {"varB": {"(sem morte)"}}, {}, {}, {}, {}, {}, {}
) == []

# Não-MORTO: nenhum roteiro ativo em donos -> continua
assert medir(
    [("varC", None, 1, "r9")],
    {"varC": {"rX"}}, {}, {}, {}, {"rX": 0}, {}, {"rX": ()}
) == []

# Não-MORTO: poe[v] > 1 -> continua
assert medir(
    [("varD", None, 1, "r10")],
    {"varD": {"rY"}}, {"varD": 2}, {}, {}, {"rY": 1}, {}, {"rY": ()}
) == []

# Não-MORTO: caso comum ha < k, criados=False -> FALTA
assert medir(
    [("varE", None, 5, "r11")],
    {"varE": {"rZ"}}, {}, {}, {}, {"rZ": 3}, {}, {"rZ": ()}
) == [("FALTA", "varE", 5, 3, ["r11"])]

# Não-MORTO: ha == k, criados=False -> JUSTO
assert medir(
    [("varF", None, 2, "r12")],
    {"varF": {"rW"}}, {}, {}, {}, {"rW": 2}, {}, {"rW": ()}
) == [("JUSTO", "varF", 2, 2, ["r12"])]

# Não-MORTO: ha > k -> folga
assert medir(
    [("varG", None, 1, "r13")],
    {"varG": {"rQ"}}, {}, {}, {}, {"rQ": 5}, {}, {"rQ": ()}
) == [("folga", "varG", 1, 5, ["r13"])]

# Não-MORTO: criados=True por ficha em cria via usa
assert medir(
    [("varH", None, 10, "r14")],
    {"varH": {"rT"}}, {}, {"f2": 1}, {}, {"rT": 0}, {}, {"rT": ("f2",)}
) == [("folga", "varH", 10, 0, ["r14"])]

# Não-MORTO: criados=True por roteiro sem por_roteiro e sem usa (precisa outro roteiro ativo para passar o continue)
assert medir(
    [("varI", None, 3, "r15")],
    {"varI": {"rS", "rT"}}, {}, {}, {}, {"rS": 1, "rT": 0}, {}, {"rS": (), "rT": ()}
) == [("folga", "varI", 3, 1, ["r15"])]

# Lista vazia -> resultado vazio
assert medir([], {}, {}, {}, {}, {}, {}, {}) == []

# Múltiplas entradas com mesmo (v, k) agregam roteiros
assert medir(
    [("sprite_is_deadM", None, 2, "rA"), ("sprite_is_deadM", None, 2, "rB")],
    {}, {}, {}, {"M": 2}, {}, {"M": ()}, {}
) == [("JUSTO", "sprite_is_deadM", 2, 2, ["rA", "rB"])]

print("CERTO")

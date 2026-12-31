from funcao import de_fabrica

# Caso comum: achado corresponde a original via base (a em base adiciona sufixo mesmo se mapeia para si)
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {"a1": "a1"}
) == {"t1 a1 l1 m1": "de fábrica: orig1 (a1)"}

# Achado com 'a' que está em base e mapeia para outro valor
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a2", "l1", "m1", "x")]},
    {"a1": "a2"}
) == {"t1 a1 l1 m1": "de fábrica: orig1 (a2)"}

# Múltiplos originais para a mesma chave
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")], "orig2": [("t1", "a1", "l1", "m1", "y")]},
    {}
) == {"t1 a1 l1 m1": "de fábrica: orig1, orig2"}

# Achado sem correspondência (if de: falso)
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t2", "a1", "l1", "m1", "x")]},
    {}
) == {}

# Achados vazios
assert de_fabrica([], {"orig1": [("t1", "a1", "l1", "m1", "x")]}, {}) == {}

# Originais vazios
assert de_fabrica([("t1", "a1", "l1", "m1", "extra")], {}, {}) == {}

# Base vazia
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {"t1 a1 l1 m1": "de fábrica: orig1"}

# 'a' não está em base (else do ternário)
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {"a2": "a3"}
) == {"t1 a1 l1 m1": "de fábrica: orig1"}

# Limite: t difere em 1 (t exato, t-1, t+1)
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {"t1 a1 l1 m1": "de fábrica: orig1"}
assert de_fabrica(
    [("t0", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {}
assert de_fabrica(
    [("t2", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {}

# Limite: l difere em 1
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {"t1 a1 l1 m1": "de fábrica: orig1"}
assert de_fabrica(
    [("t1", "a1", "l0", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {}
assert de_fabrica(
    [("t1", "a1", "l2", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {}

# Limite: m difere em 1
assert de_fabrica(
    [("t1", "a1", "l1", "m1", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {"t1 a1 l1 m1": "de fábrica: orig1"}
assert de_fabrica(
    [("t1", "a1", "l1", "m0", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {}
assert de_fabrica(
    [("t1", "a1", "l1", "m2", "extra")],
    {"orig1": [("t1", "a1", "l1", "m1", "x")]},
    {}
) == {}

# base.get(a, a): a não está em base, usa a mesmo
assert de_fabrica(
    [("t1", "a99", "l1", "m1", "extra")],
    {"orig1": [("t1", "a99", "l1", "m1", "x")]},
    {}
) == {"t1 a99 l1 m1": "de fábrica: orig1"}

print("CERTO")

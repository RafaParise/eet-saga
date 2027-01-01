from funcao import classificar

# Caso comum: "unica" - todos textos iguais
assert classificar(
    [(1, [], set(), {}), (1, [], set(), {})],
    {1: "ola"},
    {}
) == "unica"

# Limite "unica": 1 texto unico (len == 1) -> "unica"
assert classificar(
    [(1, [], set(), {}), (2, [], set(), {})],
    {1: "ola", 2: "ola"},
    {}
) == "unica"

# Limite "unica": 2 textos diferentes (len == 2) -> nao "unica", cai no proximo if
assert classificar(
    [(1, [], set(), {}), (2, [], set(), {})],
    {1: "ola", 2: "tchau"},
    {}
) != "unica"

# "companheiro": todos tem pelo menos um de joinparty ou leaveparty nos servicos
assert classificar(
    [(1, [], {"joinparty", "leaveparty"}, {}), (2, [], {"joinparty", "leaveparty"}, {})],
    {1: "a", 2: "b"},
    {}
) == "companheiro"

# Limite "companheiro": so joinparty -> "companheiro" (intersecao nao vazia)
assert classificar(
    [(1, [], {"joinparty"}, {}), (2, [], {"joinparty"}, {})],
    {1: "a", 2: "b"},
    {}
) == "companheiro"

# Limite "companheiro": so leaveparty -> "companheiro" (intersecao nao vazia)
assert classificar(
    [(1, [], {"leaveparty"}, {}), (2, [], {"leaveparty"}, {})],
    {1: "a", 2: "b"},
    {}
) == "companheiro"

# Limite "companheiro": vazio -> nao "companheiro" (intersecao vazia)
assert classificar(
    [(1, [], set(), {}), (2, [], set(), {})],
    {1: "a", 2: "b"},
    {}
) != "companheiro"

# "registro": vistos diferentes (len(set(vistos)) > 1)
assert classificar(
    [(1, [1], set(), {}), (2, [2], set(), {})],
    {1: "a", 2: "b"},
    {1: "texto1", 2: "texto2"}
) == "registro"

# Limite "registro": 1 unico visto (len == 1) -> nao "registro"
assert classificar(
    [(1, [1], set(), {}), (2, [1], set(), {})],
    {1: "a", 2: "b"},
    {1: "texto1"}
) != "registro"

# Limite "registro": 2 vistos diferentes (len == 2) -> "registro"
assert classificar(
    [(1, [1], set(), {}), (2, [2], set(), {})],
    {1: "a", 2: "b"},
    {1: "texto1", 2: "texto2"}
) == "registro"

# "servico": algum servico nao vazio (e nao caiu em companheiro)
assert classificar(
    [(1, [1], {"outro"}, {}), (2, [1], set(), {})],
    {1: "a", 2: "b"},
    {1: "texto1"}
) == "servico"

# Limite "servico": servico vazio -> nao "servico", cai em "repete"
assert classificar(
    [(1, [1], set(), {}), (2, [1], set(), {})],
    {1: "a", 2: "b"},
    {1: "texto1"}
) == "repete"

# "repete": caso default (textos diferentes, sem joinparty/leaveparty, vistos iguais, servicos vazios)
assert classificar(
    [(1, [1], set(), {}), (2, [1], set(), {})],
    {1: "a", 2: "b"},
    {1: "texto1"}
) == "repete"

# Lista vazia de falas: len({textos[f[0]]...}) == 0 < 2 -> "unica"
assert classificar([], {}, {}) == "unica"

# Uma fala so: len({textos[f[0]]}) == 1 < 2 -> "unica"
assert classificar(
    [(1, [], set(), {})],
    {1: "ola"},
    {}
) == "unica"

print("CERTO")

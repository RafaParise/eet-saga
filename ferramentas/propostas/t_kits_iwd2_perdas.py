from funcao import perdas

# Caso comum: base tem níveis que o kit não tem
assert perdas({("AP", "spcl100"): [1, 2, 3]}, {("AP", "spcl100"): [1, 2]}) == [("spcl100", [3])]

# Base vazia
assert perdas({}, {("AP", "spcl100"): [1]}) == []

# Kit vazio (tab vazio)
assert perdas({("AP", "spcl100"): [1, 2]}, {}) == [("spcl100", [1, 2])]

# Correspondência exata: nada falta
assert perdas({("AP", "spcl100"): [1, 2]}, {("AP", "spcl100"): [1, 2]}) == []

# Kit tem mais níveis que a base: não entra no if (len(tab) >= len(base))
assert perdas({("AP", "spcl100"): [1]}, {("AP", "spcl100"): [1, 2]}) == []

# Mesmo número de níveis, mas diferentes: falta existe mas len(tab) == len(base)
assert perdas({("AP", "spcl100"): [1, 2]}, {("AP", "spcl100"): [2, 3]}) == []

# Múltiplas chaves: ambas faltam (o kit tem lista vazia para ambas)
assert perdas({("AP", "a"): [1], ("AP", "b"): [2]}, {("AP", "a"): [], ("AP", "b"): []}) == [("a", [1]), ("b", [2])]

# Expulsar mortos-vivos no kit mas não na base (caso especial linha 11-12)
assert perdas({}, {("AP", "spcl235"): [5]}) == [("spcl235", [5])]

# Expulsar em ambos: loop principal vê len(tab) == len(base), não entra no if; caso especial não dispara
assert perdas({("AP", "spcl235"): [3]}, {("AP", "spcl235"): [5]}) == []

# Limite: um nível a menos no kit (entra no if)
assert perdas({("AP", "x"): [1, 2]}, {("AP", "x"): [1]}) == [("x", [2])]

# Limite: mesmo número (não entra no if)
assert perdas({("AP", "x"): [1, 2]}, {("AP", "x"): [1, 2]}) == []

# Limite: um nível a mais no kit (não entra no if)
assert perdas({("AP", "x"): [1, 2]}, {("AP", "x"): [1, 2, 3]}) == []

# Níveis duplicados na base: cada ocorrência conta
assert perdas({("AP", "x"): [1, 1]}, {("AP", "x"): [1]}) == [("x", [1])]

# Níveis duplicados no kit: conta no len, mas falta o nível diferente
assert perdas({("AP", "x"): [1, 2]}, {("AP", "x"): [1, 1]}) == []

# Chave ordenada: saída usa k_[1] (o segundo elemento da tupla)
assert perdas({("CL", "spcl999"): [10]}, {}) == [("spcl999", [10])]

print("CERTO")

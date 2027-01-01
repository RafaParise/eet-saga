from funcao import previsto

# t["max"] falsy -> {0}
assert previsto({"max": 0, "base": 10, "quem": ["a"]}, {"a": 5}, 100) == {0}
assert previsto({"max": None, "base": 10, "quem": ["a"]}, {"a": 5}, 100) == {0}

# t["quem"] vazio -> set()
assert previsto({"max": 5, "base": 10, "quem": []}, {}, 100) == set()

# caso comum: verba // poder > 1, abaixo do max
assert previsto({"max": 10, "base": 100, "quem": ["a", "b"]}, {"a": 10, "b": 20}, 100) == {10, 5}

# limite: verba // poder == 0 -> max(1, 0) = 1
assert previsto({"max": 10, "base": 10, "quem": ["a"]}, {"a": 100}, 100) == {1}

# limite: verba // poder == 1 -> max(1, 1) = 1
assert previsto({"max": 10, "base": 100, "quem": ["a"]}, {"a": 100}, 100) == {1}

# limite: resultado == max
assert previsto({"max": 5, "base": 100, "quem": ["a"]}, {"a": 10}, 100) == {5}

# limite: resultado > max -> min(max, x) = max
assert previsto({"max": 3, "base": 100, "quem": ["a"]}, {"a": 10}, 100) == {3}

# poder[c] == 0 -> max(1, 0) = 1 (evita divisao por zero)
assert previsto({"max": 10, "base": 100, "quem": ["a"]}, {"a": 0}, 100) == {10}

# poder[c] negativo -> max(1, neg) = 1
assert previsto({"max": 10, "base": 100, "quem": ["a"]}, {"a": -5}, 100) == {10}

# soma == 0 -> verba = 0 -> verba // poder = 0 -> max(1, 0) = 1
assert previsto({"max": 10, "base": 100, "quem": ["a"]}, {"a": 10}, 0) == {1}

# base == 0 -> verba = 0 -> mesmo efeito
assert previsto({"max": 10, "base": 0, "quem": ["a"]}, {"a": 10}, 100) == {1}

# multiplas criaturas, algumas no limite
assert previsto({"max": 4, "base": 50, "quem": ["a", "b", "c"]}, {"a": 5, "b": 25, "c": 100}, 100) == {4, 2, 1}

print("CERTO")

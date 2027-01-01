from funcao import ler

# caso comum: golpe com vida > 0 e m[2] == 1
assert ler(["golpe 1 1 10 5"]) == {1: True}

# golpe com vida == 0 mas m[4] != 0 (float(m[4]) or float(m[3]) passa)
assert ler(["golpe 2 1 0 7"]) == {2: False}

# golpe com vida < 0
assert ler(["golpe 3 1 -5 2"]) == {3: False}

# cedo: m[2] == 0, vida > 0
assert ler(["cedo 4 0 8 1"], nome="cedo") == {4: True}

# cedo: m[2] == 0, vida == 0 mas m[4] != 0
assert ler(["cedo 5 0 0 3"], nome="cedo") == {5: False}

# limite: m[2] == 1.0 (float) vira int 1 para golpe
assert ler(["golpe 6 1.0 3 4"]) == {6: True}

# limite: m[2] == 0.9 vira int 0 -> nao entra (golpe exige 1)
assert ler(["golpe 7 0.9 3 4"]) == {}

# limite: m[2] == 1.1 vira int 1 -> entra (golpe)
assert ler(["golpe 8 1.1 3 4"]) == {8: True}

# limite: m[2] == 0.0 para cedo
assert ler(["cedo 9 0.0 2 1"], nome="cedo") == {9: True}

# limite: m[2] == -0.1 vira int 0 -> entra no cedo
assert ler(["cedo 10 -0.1 2 1"], nome="cedo") == {10: True}

# lista vazia
assert ler([]) == {}

# texto vazio na lista (nao casa com regex)
assert ler([""]) == {}

# linha que nao casa com o nome
assert ler(["outro 1 1 5 5"]) == {}

# m[3] e m[4] ambos zero -> condicao falha (float(0) or float(0) == 0)
assert ler(["golpe 11 1 0 0"]) == {}

# m[4] negativo conta como truthy
assert ler(["golpe 12 1 5 -1"]) == {12: True}

print("CERTO")

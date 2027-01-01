from funcao import valendo

class Q:
    def __init__(self, largada, partes):
        self.largada = largada
        self.partes = partes

# caso comum: largada existe, novo > velho -> inclui largada
q = Q("A", ["A", "B", "C"])
assert valendo(q, [5, 10, 3]) == [("A", 5), ("B", 10), ("C", 3)]

# caso comum: largada existe, novo <= velho -> exclui largada
q = Q("A", ["A", "B", "C"])
assert valendo(q, [10, 5, 3]) == [("B", 5), ("C", 3)]

# largada falsy (None) -> retorna todos
q = Q(None, ["A", "B"])
assert valendo(q, [1, 2]) == [("A", 1), ("B", 2)]

# largada falsy (string vazia) -> retorna todos
q = Q("", ["A", "B"])
assert valendo(q, [1, 2]) == [("A", 1), ("B", 2)]

# largada falsy (0) -> retorna todos
q = Q(0, ["A", "B"])
assert valendo(q, [1, 2]) == [("A", 1), ("B", 2)]

# limite: novo == velho -> exclui largada (não é >)
q = Q("A", ["A", "B"])
assert valendo(q, [5, 5]) == [("B", 5)]

# limite: novo == velho + 1 -> inclui largada
q = Q("A", ["A", "B"])
assert valendo(q, [5, 6]) == [("A", 5), ("B", 6)]

# partes vazias -> ValueError no index
q = Q("A", [])
try:
    valendo(q, [])
    assert False, "esperava ValueError"
except ValueError:
    pass

# nv vazia com partes não-vazia -> IndexError no nv[index]
q = Q("A", ["A"])
try:
    valendo(q, [])
    assert False, "esperava IndexError"
except IndexError:
    pass

# largada não está em partes -> ValueError no index
q = Q("X", ["A", "B"])
try:
    valendo(q, [1, 2])
    assert False, "esperava ValueError"
except ValueError:
    pass

# todas as partes são a largada -> max em gerador vazio -> ValueError
q = Q("A", ["A", "A"])
try:
    valendo(q, [1, 2])
    assert False, "esperava ValueError"
except ValueError:
    pass

# múltiplas ocorrências da largada: index pega a primeira
q = Q("A", ["A", "B", "A"])
assert valendo(q, [5, 10, 3]) == [("A", 5), ("B", 10), ("A", 3)]

# partes e nv tamanhos diferentes: zip trunca, index usa partes
q = Q("A", ["A", "B", "C"])
assert valendo(q, [5, 10]) == [("A", 5), ("B", 10)]

print("CERTO")

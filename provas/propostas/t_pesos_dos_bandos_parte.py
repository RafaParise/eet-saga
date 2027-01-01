from funcao import parte

# Caso comum: modo sem 0x20, pesos iguais (1 cada)
assert parte(0, [5, 5], ["A", "B"]) == [("A", 50.0), ("B", 50.0)]

# modo com 0x20: usa pesos passados
assert parte(0x20, [3, 1], ["A", "B"]) == [("A", 75.0), ("B", 25.0)]

# Limite do bit 0x20: 31 (não tem), 32 (tem), 33 (tem)
assert parte(31, [10, 1], ["A", "B"]) == [("A", 50.0), ("B", 50.0)]
assert parte(32, [10, 1], ["A", "B"]) == [("A", 90.9090909090909), ("B", 9.090909090909092)]
assert parte(33, [10, 1], ["A", "B"]) == [("A", 90.9090909090909), ("B", 9.090909090909092)]

# Lista vazia: quem vazio -> w=[] -> sum=0 -> if not sum(w): w=[1] -> loop vazio -> retorna []
assert parte(0, [], []) == []
assert parte(0x20, [], []) == []

# Pesos todos zero com modo 0x20: cai no if not sum(w) -> w=[0,0,1], loop roda os 3
assert parte(0x20, [0, 0, 0], ["A", "B", "C"]) == [("C", 100.0), ("A", 0.0), ("B", 0.0)]

# Pesos todos zero sem modo 0x20: w = [1,1,1], sum=3, não entra no if
assert parte(0, [0, 0, 0], ["A", "B", "C"]) == [("A", 33.333333333333336), ("B", 33.333333333333336), ("C", 33.333333333333336)]

# Mesmo bando aparece mais de uma vez: soma os pesos
assert parte(0, [1, 1, 1], ["A", "A", "B"]) == [("A", 66.66666666666667), ("B", 33.333333333333336)]
assert parte(0x20, [2, 3, 5], ["X", "X", "Y"]) == [("X", 50.0), ("Y", 50.0)]

# Um único elemento
assert parte(0, [7], ["Z"]) == [("Z", 100.0)]
assert parte(0x20, [0], ["Z"]) == [("Z", 100.0)]  # peso zero -> if not sum(w) -> w=[1]

# pesos mais longos que quem: corta no len(quem)
assert parte(0x20, [10, 20, 30, 40], ["A", "B"]) == [("B", 66.66666666666667), ("A", 33.333333333333336)]

# pesos mais curtos que quem: zip para no menor, sobra em quem fica sem peso (IndexError no zip? não, zip para no menor)
# O código usa zip(quem, w) onde w tem len(quem) ou len(pesos) se modo&0x20
# Se pesos mais curto: w = pesos[:len(quem)] -> w menor que quem -> zip para no w
# Testa: pesos=[1], quem=["A","B"] -> w=[1] -> zip para em 1 item -> B some
assert parte(0x20, [1], ["A", "B"]) == [("A", 100.0)]

print("CERTO")

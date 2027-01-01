from funcao import julgar_marcas

# Caso comum: marca truthy -> "passou"
assert julgar_marcas([0], [True], ["x"], ["outro"], False) == {0: "passou"}

# marca None e tipo != "are" -> "passou"
assert julgar_marcas([0], [None], ["x"], ["outro"], False) == {0: "passou"}

# marca falsy (False) e tipo != "are" -> else: antes != "de novo" -> "de novo", presa = False
assert julgar_marcas([0], [False], ["outro"], ["outro"], False) == {0: "de novo"}

# marca falsy (0) e tipo != "are" -> else: antes != "de novo" -> "de novo"
assert julgar_marcas([0], [0], ["outro"], ["outro"], False) == {0: "de novo"}

# marca falsy ("") e tipo != "are" -> else: antes != "de novo" -> "de novo"
assert julgar_marcas([0], [""], ["outro"], ["outro"], False) == {0: "de novo"}

# tipo == "are" e presa=True -> elif: out = antes
# Primeiro item: marca=None, tipo="outro" -> if True -> "passou"
# Segundo item: marca=None, tipo="are", presa=False, caiu=False -> elif False -> else: antes="b"!="de novo" -> "de novo", presa=True
assert julgar_marcas([0, 1], [None, None], ["a", "b"], ["outro", "are"], False) == {0: "passou", 1: "de novo"}

# tipo == "are", caiu=True, marca=None -> elif: out = antes
assert julgar_marcas([0], [None], ["estado"], ["are"], True) == {0: "estado"}

# tipo == "are", caiu=True, marca truthy -> else (marca truthy pega o if): "passou"
assert julgar_marcas([0], [True], ["estado"], ["are"], True) == {0: "passou"}

# tipo == "are", caiu=False, marca=None, presa=False -> else: antes != "de novo" -> "de novo", presa=True
assert julgar_marcas([0], [None], ["outro"], ["are"], False) == {0: "de novo"}

# else com antes == "de novo" -> "nao aconteceu"
assert julgar_marcas([0], [False], ["de novo"], ["outro"], False) == {0: "nao aconteceu"}

# else com antes == "de novo" e tipo == "are" -> "nao aconteceu", presa=True
assert julgar_marcas([0], [False], ["de novo"], ["are"], False) == {0: "nao aconteceu"}

# Lista vazia -> {}
assert julgar_marcas([], [], [], [], False) == {}

# Múltiplos itens: mistura de caminhos
# i=0: marca=True -> "passou"
# i=1: marca=None, tipo="are", presa=False, caiu=False -> else -> "de novo", presa=True
# i=2: marca=False, tipo="outro" -> else -> "de novo"
assert julgar_marcas([0, 1, 2], [True, None, False], ["x", "y", "z"], ["outro", "are", "outro"], False) == {0: "passou", 1: "de novo", 2: "de novo"}

# presa propagada: primeiro "are" no else seta presa=True, segundo "are" pega elif
assert julgar_marcas([0, 1], [False, None], ["x", "y"], ["are", "are"], False) == {0: "de novo", 1: "y"}

# caiu=True com marca=None em "are" -> elif, mas marca truthy -> if
assert julgar_marcas([0, 1], [None, True], ["a", "b"], ["are", "are"], True) == {0: "a", 1: "passou"}

print("CERTO")

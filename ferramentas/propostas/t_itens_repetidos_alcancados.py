from funcao import alcancados

# caso comum: cadeia A->B->C, A é vivo (tem tipo "usa"), B e C são "item"
assert alcancados({
    "A": [("usa", "X")],
    "B": [("item", "A")],
    "C": [("item", "B")],
}) == {"A", "B", "C"}

# múltiplas raízes vivas
assert alcancados({
    "A": [("usa", "X")],
    "B": [("faz", "Y")],
    "C": [("item", "A")],
    "D": [("item", "B")],
}) == {"A", "B", "C", "D"}

# vazio
assert alcancados({}) == set()

# só tipos excluídos: ninguém vira vivo
assert alcancados({
    "A": [("cita", "X")],
    "B": [("tira", "Y")],
    "C": [("nota", "Z")],
    "D": [("item", "A")],
}) == set()

# limite: tipo "item" não torna vivo; tipo "itemm" (um a mais) torna
assert alcancados({"A": [("item", "X")]}) == set()
assert alcancados({"A": [("itemm", "X")]}) == {"A"}

# limite: tipo "cita" não torna vivo; tipo "cit" (um a menos) torna
assert alcancados({"A": [("cita", "X")]}) == set()
assert alcancados({"A": [("cit", "X")]}) == {"A"}

# limite: tipo "tira" não torna vivo; tipo "tir" (um a menos) torna
assert alcancados({"A": [("tira", "X")]}) == set()
assert alcancados({"A": [("tir", "X")]}) == {"A"}

# limite: tipo "nota" não torna vivo; tipo "not" (um a menos) torna
assert alcancados({"A": [("nota", "X")]}) == set()
assert alcancados({"A": [("not", "X")]}) == {"A"}

# item que só é citado (não é vivo nem alcançado)
assert alcancados({
    "A": [("usa", "X")],
    "B": [("item", "A")],
    "C": [("cita", "B")],
}) == {"A", "B"}

# ciclo: A->B->A, A é vivo
assert alcancados({
    "A": [("usa", "X")],
    "B": [("item", "A")],
    "C": [("item", "B")],
}) == {"A", "B", "C"}

# filho de item que não é vivo não entra
assert alcancados({
    "A": [("item", "X")],
    "B": [("item", "A")],
}) == set()

# vivo com múltiplos filhos
assert alcancados({
    "A": [("usa", "X")],
    "B": [("item", "A")],
    "C": [("item", "A")],
    "D": [("item", "B")],
}) == {"A", "B", "C", "D"}

print("CERTO")

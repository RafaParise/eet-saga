from funcao import alcancados

# Caso comum: cadeia A -> B -> C, onde C usa algo real
assert alcancados(None, {
    "A": [("feitico", "B")],
    "B": [("feitico", "C")],
    "C": [("item", "espada")],
}) == {"A", "B", "C"}

# Lista vazia: ninguém usa nada
assert alcancados(None, {}) == set()

# Texto vazio: dicionário com listas vazias
assert alcancados(None, {"A": [], "B": []}) == set()

# Limite: t == "feitico" exatamente (entra no if t == "feitico")
assert alcancados(None, {"A": [("feitico", "B")], "B": [("item", "x")]}) == {"A", "B"}

# Limite: t == "barra" exatamente (não entra em vivos, nem no if t == "feitico")
assert alcancados(None, {"A": [("barra", "B")], "B": [("item", "x")]}) == {"B"}

# Limite: t nem "feitico" nem "barra" (entra em vivos direto)
assert alcancados(None, {"A": [("outro", "B")], "B": [("item", "x")]}) == {"A", "B"}

# Limite: dono == n (auto-referência, deve ser ignorado pelo if dono != n)
assert alcancados(None, {"A": [("feitico", "A")]}) == set()
assert alcancados(None, {"A": [("feitico", "A"), ("item", "x")]}) == {"A"}

# Limite: dono != n (caso normal, cria filho)
assert alcancados(None, {"A": [("feitico", "B")], "B": [("item", "x")]}) == {"A", "B"}

# Múltiplos filhos de um pai
assert alcancados(None, {
    "Pai": [("item", "x")],
    "Filho1": [("feitico", "Pai")],
    "Filho2": [("feitico", "Pai")],
}) == {"Pai", "Filho1", "Filho2"}

# Cadeia longa: A->B->C->D->E (E usa real)
assert alcancados(None, {
    "A": [("feitico", "B")],
    "B": [("feitico", "C")],
    "C": [("feitico", "D")],
    "D": [("feitico", "E")],
    "E": [("item", "real")],
}) == {"A", "B", "C", "D", "E"}

# Nó isolado que só tem "feitico" apontando para quem não existe
assert alcancados(None, {"A": [("feitico", "B")]}) == set()

# Nó com "feitico" e "barra" misturado: "barra" não conta para vivos
assert alcancados(None, {"A": [("feitico", "B"), ("barra", "C")], "B": [("item", "x")]}) == {"A", "B"}

# Vários itens na lista: um "feitico" e um real -> entra em vivos pelo real
assert alcancados(None, {"A": [("feitico", "B"), ("item", "real")], "B": []}) == {"A"}

print("CERTO")

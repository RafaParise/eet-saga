from funcao import rumo

# Caso comum: joinparty direto em uma transição
dlgs1 = {
    "d1": [
        (None, [(None, "JoinParty()", "d2", 0)], None),
        (None, [(None, "OutraAcao()", "d2", 1)], None),
    ]
}
assert rumo(dlgs1) == {("d1", 0)}

# JoinParty em minúsculas (case insensitive)
dlgs2 = {
    "d1": [
        (None, [(None, "joinparty()", "d2", 0)], None),
    ]
}
assert rumo(dlgs2) == {("d1", 0)}

# JoinParty misto (JoinParty)
dlgs3 = {
    "d1": [
        (None, [(None, "JoinParty", "d2", 0)], None),
    ]
}
assert rumo(dlgs3) == {("d1", 0)}

# Transitivo: entrada leva a outra que tem joinparty
dlgs4 = {
    "d1": [
        (None, [(None, "Acao()", "d1", 1)], None),  # índice 0 -> aponta para índice 1
        (None, [(None, "JoinParty()", "d2", 0)], None),  # índice 1 tem joinparty
    ]
}
assert rumo(dlgs4) == {("d1", 0), ("d1", 1)}

# Transitivo em cadeia: 0 -> 1 -> 2 (joinparty)
dlgs5 = {
    "d1": [
        (None, [(None, "Acao()", "d1", 1)], None),
        (None, [(None, "Acao()", "d1", 2)], None),
        (None, [(None, "JoinParty()", "d2", 0)], None),
    ]
}
assert rumo(dlgs5) == {("d1", 0), ("d1", 1), ("d1", 2)}

# Múltiplos diálogos
dlgs6 = {
    "d1": [
        (None, [(None, "Acao()", "d2", 0)], None),
    ],
    "d2": [
        (None, [(None, "JoinParty()", "d3", 0)], None),
    ]
}
assert rumo(dlgs6) == {("d1", 0), ("d2", 0)}

# Dicionário vazio
assert rumo({}) == set()

# Diálogo com lista vazia de entradas
dlgs7 = {
    "d1": []
}
assert rumo(dlgs7) == set()

# Entrada com lista vazia de transições
dlgs8 = {
    "d1": [
        (None, [], None),
    ]
}
assert rumo(dlgs8) == set()

# Entrada que aponta para si mesma (ciclo) mas sem joinparty
dlgs9 = {
    "d1": [
        (None, [(None, "Acao()", "d1", 0)], None),
    ]
}
assert rumo(dlgs9) == set()

# Ciclo com joinparty em uma das entradas
dlgs10 = {
    "d1": [
        (None, [(None, "Acao()", "d1", 1)], None),  # 0 -> 1
        (None, [(None, "JoinParty()", "d1", 0)], None),  # 1 -> 0 (tem joinparty)
    ]
}
assert rumo(dlgs10) == {("d1", 0), ("d1", 1)}

# Limite: transição aponta para (p, n) que está em leva (valor exato)
dlgs11 = {
    "d1": [
        (None, [(None, "Acao()", "d1", 1)], None),
        (None, [(None, "JoinParty()", "d2", 0)], None),
    ]
}
# ("d1", 1) está em leva, então ("d1", 0) também entra porque aponta para ("d1", 1)
assert rumo(dlgs11) == {("d1", 0), ("d1", 1)}

# Limite: índice um a menos (não está em leva)
dlgs12 = {
    "d1": [
        (None, [(None, "Acao()", "d1", 0)], None),  # aponta para 0, mas 0 não tem joinparty
        (None, [(None, "JoinParty()", "d2", 0)], None),  # 1 tem joinparty
    ]
}
# 0 aponta para 0 (si mesmo), não para 1; só 1 tem joinparty
assert rumo(dlgs12) == {("d1", 1)}

# Limite: índice um a mais (não existe)
dlgs13 = {
    "d1": [
        (None, [(None, "Acao()", "d1", 2)], None),  # aponta para índice 2 (não existe)
        (None, [(None, "JoinParty()", "d2", 0)], None),
    ]
}
assert rumo(dlgs13) == {("d1", 1)}

# Transição com ação vazia (não tem joinparty)
dlgs14 = {
    "d1": [
        (None, [(None, "", "d2", 0)], None),
    ]
}
assert rumo(dlgs14) == set()

# Múltiplas transições na mesma entrada: uma tem joinparty
dlgs15 = {
    "d1": [
        (None, [(None, "Acao1()", "d2", 0), (None, "JoinParty()", "d3", 0)], None),
    ]
}
assert rumo(dlgs15) == {("d1", 0)}

# Entrada já em leva não é adicionada de novo (idempotência do set)
dlgs16 = {
    "d1": [
        (None, [(None, "JoinParty()", "d2", 0)], None),
        (None, [(None, "Acao()", "d1", 0)], None),  # aponta para 0 que já está em leva
    ]
}
assert rumo(dlgs16) == {("d1", 0), ("d1", 1)}

print("CERTO")

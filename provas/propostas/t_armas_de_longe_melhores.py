from funcao import melhores

# Caso comum: vários itens, agrupa por (nivel, pontos) e mantém maior rodada por tipo
linhas = [
    {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 5, "dura": True},
    {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 8, "dura": True},
    {"nivel": 1, "pontos": 10, "tipo": "arco", "rodada": 3, "dura": True},
    {"nivel": 2, "pontos": 20, "tipo": "espada", "rodada": 4, "dura": True},
]
assert melhores(linhas, False) == {
    (1, 10): {"espada": {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 8, "dura": True},
              "arco": {"nivel": 1, "pontos": 10, "tipo": "arco", "rodada": 3, "dura": True}},
    (2, 20): {"espada": {"nivel": 2, "pontos": 20, "tipo": "espada", "rodada": 4, "dura": True}},
}

# Lista vazia
assert melhores([], False) == {}

# dura=True filtra itens sem dura
linhas_dura = [
    {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 5, "dura": True},
    {"nivel": 1, "pontos": 10, "tipo": "arco", "rodada": 7, "dura": False},
]
assert melhores(linhas_dura, True) == {
    (1, 10): {"espada": {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 5, "dura": True}},
}

# dura=False não filtra
assert melhores(linhas_dura, False) == {
    (1, 10): {"espada": {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 5, "dura": True},
              "arco": {"nivel": 1, "pontos": 10, "tipo": "arco", "rodada": 7, "dura": False}},
}

# Limite de rodada: mesmo tipo, rodada exata, uma a menos, uma a mais
linhas_rodada = [
    {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 5, "dura": True},
    {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 4, "dura": True},
    {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 6, "dura": True},
]
assert melhores(linhas_rodada, False) == {
    (1, 10): {"espada": {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 6, "dura": True}},
}

# Múltiplos tipos no mesmo grupo (nivel, pontos)
linhas_tipos = [
    {"nivel": 3, "pontos": 30, "tipo": "espada", "rodada": 2, "dura": True},
    {"nivel": 3, "pontos": 30, "tipo": "arco", "rodada": 5, "dura": True},
    {"nivel": 3, "pontos": 30, "tipo": "cajado", "rodada": 1, "dura": True},
]
assert melhores(linhas_tipos, False) == {
    (3, 30): {"espada": {"nivel": 3, "pontos": 30, "tipo": "espada", "rodada": 2, "dura": True},
              "arco": {"nivel": 3, "pontos": 30, "tipo": "arco", "rodada": 5, "dura": True},
              "cajado": {"nivel": 3, "pontos": 30, "tipo": "cajado", "rodada": 1, "dura": True}},
}

# Mesmo tipo em grupos diferentes (nivel, pontos distintos)
linhas_grupos = [
    {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 5, "dura": True},
    {"nivel": 2, "pontos": 10, "tipo": "espada", "rodada": 3, "dura": True},
    {"nivel": 1, "pontos": 20, "tipo": "espada", "rodada": 7, "dura": True},
]
assert melhores(linhas_grupos, False) == {
    (1, 10): {"espada": {"nivel": 1, "pontos": 10, "tipo": "espada", "rodada": 5, "dura": True}},
    (2, 10): {"espada": {"nivel": 2, "pontos": 10, "tipo": "espada", "rodada": 3, "dura": True}},
    (1, 20): {"espada": {"nivel": 1, "pontos": 20, "tipo": "espada", "rodada": 7, "dura": True}},
}

print("CERTO")

from funcao import ler

# Caso comum: ato e confere com 11 campos, múltiplas entradas, nome em maiúsculas
assert ler("ato JOAO 10 20 30 40 50 60 70 80 90\nconfere MARIA 1 2 3 4 5 6 7 8 9\nentrou") == (
    {"joao": [{"x": 10, "y": 20, "claridade": 30, "silencio": 40, "sombras": 50, "sorte": 60, "modo": 70, "dado": 80, "relogio": 90, "tipo": "ato"}],
     "maria": [{"x": 1, "y": 2, "claridade": 3, "silencio": 4, "sombras": 5, "sorte": 6, "modo": 7, "dado": 8, "relogio": 9, "tipo": "confere"}]},
    True
)

# Texto vazio
assert ler("") == ({}, False)

# Apenas "entrou"
assert ler("entrou") == ({}, True)

# "entrou" com espaços extras (split() remove espaços, então vira ["entrou"])
assert ler("  entrou  ") == ({}, True)

# ato com 10 campos (9 inteiros: len(c) == 11 passa)
assert ler("ato JOAO 1 2 3 4 5 6 7 8 9") == (
    {"joao": [{"x": 1, "y": 2, "claridade": 3, "silencio": 4, "sombras": 5, "sorte": 6, "modo": 7, "dado": 8, "relogio": 9, "tipo": "ato"}]},
    False
)

# ato com 9 campos (8 inteiros: len(c) == 10 falha)
assert ler("ato JOAO 1 2 3 4 5 6 7 8") == ({}, False)

# ato com 12 campos (10 inteiros: len(c) == 12 falha)
assert ler("ato JOAO 1 2 3 4 5 6 7 8 9 10") == ({}, False)

# Primeiro campo não é "ato" nem "confere" (limite: c[0] in ("ato", "confere") falha)
assert ler("outro JOAO 1 2 3 4 5 6 7 8 9") == ({}, False)

# Valores limite nos inteiros: 0, -1, 1
assert ler("ato JOAO 0 -1 1 0 -1 1 0 -1 1") == (
    {"joao": [{"x": 0, "y": -1, "claridade": 1, "silencio": 0, "sombras": -1, "sorte": 1, "modo": 0, "dado": -1, "relogio": 1, "tipo": "ato"}]},
    False
)

# Múltiplas jogadas para o mesmo nome (agrupa em lista)
assert ler("ato JOAO 1 2 3 4 5 6 7 8 9\nato JOAO 10 20 30 40 50 60 70 80 90") == (
    {"joao": [
        {"x": 1, "y": 2, "claridade": 3, "silencio": 4, "sombras": 5, "sorte": 6, "modo": 7, "dado": 8, "relogio": 9, "tipo": "ato"},
        {"x": 10, "y": 20, "claridade": 30, "silencio": 40, "sombras": 50, "sorte": 60, "modo": 70, "dado": 80, "relogio": 90, "tipo": "ato"}
    ]},
    False
)

# Nome com maiúsculas e minúsculas (c[1].lower())
assert ler("ato JoAo 1 2 3 4 5 6 7 8 9") == (
    {"joao": [{"x": 1, "y": 2, "claridade": 3, "silencio": 4, "sombras": 5, "sorte": 6, "modo": 7, "dado": 8, "relogio": 9, "tipo": "ato"}]},
    False
)

# Linhas misturadas: válidas e inválidas
assert ler("ato JOAO 1 2 3 4 5 6 7 8 9\ninvalido\nconfere MARIA 10 20 30 40 50 60 70 80 90") == (
    {"joao": [{"x": 1, "y": 2, "claridade": 3, "silencio": 4, "sombras": 5, "sorte": 6, "modo": 7, "dado": 8, "relogio": 9, "tipo": "ato"}],
     "maria": [{"x": 10, "y": 20, "claridade": 30, "silencio": 40, "sombras": 50, "sorte": 60, "modo": 70, "dado": 80, "relogio": 90, "tipo": "confere"}]},
    False
)

print("CERTO")

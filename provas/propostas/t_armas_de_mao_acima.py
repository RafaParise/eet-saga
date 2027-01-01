from funcao import acima

# Caso comum: duas armas passam, uma por dano e outra por derruba
ref = {(1, True): 10, (1, False): 8, (2, True): 15}
linhas = [
    {"quem": "A", "nivel": 1, "duas": True, "nome": "Espada", "rodada": 12, "derruba": 0},
    {"quem": "B", "nivel": 1, "duas": False, "nome": "Machado", "rodada": 8, "derruba": 5},
    {"quem": "C", "nivel": 2, "duas": True, "nome": "Lança", "rodada": 14, "derruba": 0},
]
assert acima(linhas, ref, 15, 3) == [
    {"quem": "A", "nivel": 1, "duas": True, "nome": "Espada", "rodada": 12, "derruba": 0, "mais": 20},
    {"quem": "B", "nivel": 1, "duas": False, "nome": "Machado", "rodada": 8, "derruba": 5, "mais": 0},
]

# Lista vazia
assert acima([], ref, 10, 2) == []

# Item com "quem" vazio é ignorado
linhas_vazio = [{"quem": "", "nivel": 1, "duas": True, "nome": "X", "rodada": 20, "derruba": 0}]
assert acima(linhas_vazio, ref, 10, 2) == []

# Limite exato: mais == limite NÃO passa (precisa ser >)
linhas_limite = [{"quem": "A", "nivel": 1, "duas": True, "nome": "Espada", "rodada": 11, "derruba": 0}]  # mais = 10
assert acima(linhas_limite, ref, 10, 2) == []
# Um a mais passa
linhas_limite_mais = [{"quem": "A", "nivel": 1, "duas": True, "nome": "Espada", "rodada": 11.1, "derruba": 0}]  # mais > 10
assert len(acima(linhas_limite_mais, ref, 10, 2)) == 1
# Um a menos não passa
linhas_limite_menos = [{"quem": "A", "nivel": 1, "duas": True, "nome": "Espada", "rodada": 10.9, "derruba": 0}]  # mais < 10
assert acima(linhas_limite_menos, ref, 10, 2) == []

# Derruba exato: derruba == limite PASSA (>=)
linhas_derruba = [{"quem": "A", "nivel": 1, "duas": True, "nome": "Martelo", "rodada": 5, "derruba": 3}]
assert len(acima(linhas_derruba, ref, 100, 3)) == 1
# Um a mais passa
linhas_derruba_mais = [{"quem": "A", "nivel": 1, "duas": True, "nome": "Martelo", "rodada": 5, "derruba": 4}]
assert len(acima(linhas_derruba_mais, ref, 100, 3)) == 1
# Um a menos não passa
linhas_derruba_menos = [{"quem": "A", "nivel": 1, "duas": True, "nome": "Martelo", "rodada": 5, "derruba": 2}]
assert acima(linhas_derruba_menos, ref, 100, 3) == []

# Mesmo (nivel, nome): fica o de maior rodada
linhas_dup = [
    {"quem": "A", "nivel": 1, "duas": True, "nome": "Espada", "rodada": 10, "derruba": 0},
    {"quem": "A", "nivel": 1, "duas": True, "nome": "Espada", "rodada": 15, "derruba": 0},
]
res = acima(linhas_dup, ref, 5, 2)
assert len(res) == 1
assert res[0]["rodada"] == 15

# Ordenação: nivel crescente, rodada decrescente
linhas_ord = [
    {"quem": "A", "nivel": 2, "duas": True, "nome": "B", "rodada": 20, "derruba": 0},
    {"quem": "A", "nivel": 1, "duas": True, "nome": "A", "rodada": 10, "derruba": 0},
    {"quem": "A", "nivel": 1, "duas": True, "nome": "C", "rodada": 30, "derruba": 0},
]
res = acima(linhas_ord, {(1, True): 5, (2, True): 10}, 50, 2)
assert [x["nivel"] for x in res] == [1, 1, 2]
assert [x["rodada"] for x in res] == [30, 10, 20]

# Chave ref inexistente levanta KeyError (comportamento atual)
try:
    acima([{"quem": "A", "nivel": 9, "duas": True, "nome": "X", "rodada": 10, "derruba": 0}], ref, 10, 2)
    assert False, "esperava KeyError"
except KeyError:
    pass

print("CERTO")

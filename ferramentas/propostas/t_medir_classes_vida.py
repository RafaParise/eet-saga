from funcao import vida

tab = {
    "1": {"SIDES": "6", "ROLLS": "1", "MODIFIER": "0"},
    "2": {"SIDES": "8", "ROLLS": "1", "MODIFIER": "2"},
    "3": {"SIDES": "10", "ROLLS": "2", "MODIFIER": "1"},
}

# caso comum: nivel dentro da tabela
assert vida(tab, 1) == 6
assert vida(tab, 2) == 16
assert vida(tab, 3) == 37

# limite: nivel zero (loop vazio)
assert vida(tab, 0) == 0

# limite: nivel exato no maximo da tabela
assert vida(tab, 3) == 37

# limite: nivel um a mais que o maximo (cai no fallback)
assert vida(tab, 4) == 58

# limite: nivel dois a mais que o maximo (fallback repetido)
assert vida(tab, 5) == 79

# caso: chave string inexistente cai no fallback (nivel 10)
assert vida(tab, 10) == 184

print("CERTO")

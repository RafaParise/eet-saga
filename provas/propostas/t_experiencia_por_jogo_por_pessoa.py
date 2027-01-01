from funcao import por_pessoa

# tipo == "party": caso comum
assert por_pessoa(("party", 100), {}, 5) == 20.0
# tipo == "party": limite v = 0
assert por_pessoa(("party", 0), {}, 5) == 0.0
# tipo == "party": limite v = -1 (max(0, v) zera)
assert por_pessoa(("party", -1), {}, 5) == 0.0
# tipo == "party": limite v = 1
assert por_pessoa(("party", 1), {}, 5) == 0.2

# tipo != "party": v em lista com "P_" e dígito (caso comum)
assert por_pessoa(("xp", "chave"), {"chave": "P_50"}, 5) == 10.0
# tipo != "party": limite "P_0"
assert por_pessoa(("xp", "chave"), {"chave": "P_0"}, 5) == 0.0
# tipo != "party": limite "P_1"
assert por_pessoa(("xp", "chave"), {"chave": "P_1"}, 5) == 0.2
# tipo != "party": "P_" mas resto não é dígito -> cai no else -> 0
assert por_pessoa(("xp", "chave"), {"chave": "P_abc"}, 5) == 0

# tipo != "party": v em lista é dígito puro (caso comum): o número puro já é de cada um, não se divide
assert por_pessoa(("xp", "chave"), {"chave": "100"}, 5) == 100
# tipo != "party": limite "0"
assert por_pessoa(("xp", "chave"), {"chave": "0"}, 5) == 0
# tipo != "party": limite "1"
assert por_pessoa(("xp", "chave"), {"chave": "1"}, 5) == 1
# tipo != "party": v não é dígito nem "P_" -> 0
assert por_pessoa(("xp", "chave"), {"chave": "abc"}, 5) == 0

# tipo != "party": chave ausente em lista -> default "0" -> 0
assert por_pessoa(("xp", "chave"), {}, 5) == 0
# tipo != "party": v string vazia -> 0
assert por_pessoa(("xp", "chave"), {"chave": ""}, 5) == 0

print("CERTO")

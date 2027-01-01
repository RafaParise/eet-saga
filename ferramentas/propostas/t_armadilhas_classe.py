from funcao import classe

# Caso comum: magias vazias
assert classe([], {}, lambda m: []) == "nenhuma"

# Caso comum: nome não "Armadilha" -> magica
assert classe(["s1"], {"s1": "Fogo"}, lambda m: []) == "magica"

# Limite: nome "Armadilha" (não dispara magica)
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: []) == "duvidosa"

# Caso comum: efeito o==12 com modo>>16 em FISICO (0) -> mecanica
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: [(12, 0, 0 << 16, 0)]) == "mecanica"

# Limite: modo>>16 = 16 (0x10) em FISICO
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: [(12, 0, 16 << 16, 0)]) == "mecanica"

# Limite: modo>>16 = 32 (0x20) em FISICO
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: [(12, 0, 32 << 16, 0)]) == "mecanica"

# Limite: modo>>16 = 128 (0x80) em FISICO
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: [(12, 0, 128 << 16, 0)]) == "mecanica"

# Limite: modo>>16 = 256 (0x100) em FISICO
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: [(12, 0, 256 << 16, 0)]) == "mecanica"

# Um a menos: modo>>16 = 15 (fora de FISICO) -> não dispara mecanica
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: [(12, 0, 15 << 16, 0)]) == "duvidosa"

# Um a mais: modo>>16 = 17 (fora de FISICO) -> não dispara mecanica
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: [(12, 0, 17 << 16, 0)]) == "duvidosa"

# Caso comum: efeito o==25 -> mecanica
assert classe(["s1"], {"s1": "Armadilha"}, lambda m: [(25, 0, 0, 0)]) == "mecanica"

# DECIDIDAS: spin708 -> mecanica
assert classe(["spin708"], {"spin708": "Armadilha"}, lambda m: []) == "mecanica"

# DECIDIDAS: spin772 -> magica
assert classe(["spin772"], {"spin772": "Armadilha"}, lambda m: []) == "magica"

# DECIDIDAS: primeiro que casa (spin708 antes de spin772)
assert classe(["spin708", "spin772"], {"spin708": "Armadilha", "spin772": "Armadilha"}, lambda m: []) == "mecanica"

# Nenhum em DECIDIDAS -> duvidosa
assert classe(["s999"], {"s999": "Armadilha"}, lambda m: []) == "duvidosa"

print("CERTO")

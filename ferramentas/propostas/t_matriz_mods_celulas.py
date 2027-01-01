from funcao import celulas

# Caso comum: arquivo em LUGAR
assert celulas(["ar0001.cre"], {("ar0001", "cre"): {"BG2"}}) == {"BP": "-", "BG1": "-", "SoD": "-", "BG2": 1, "ToB": "-", "IWD1": "-", "IWD2": "-"}

# Caso comum: arquivo em AREAS
assert celulas(["ar0001.are"], {}) == {"BP": "-", "BG1": "-", "SoD": "-", "BG2": 1, "ToB": "-", "IWD1": "-", "IWD2": "-"}

# Lista vazia
assert celulas([], {}) == {"BP": "regra", "BG1": "regra", "SoD": "regra", "BG2": "regra", "ToB": "regra", "IWD1": "regra", "IWD2": "regra"}

# Arquivo sem extensão (não entra em if/elif)
assert celulas(["teste"], {}) == {"BP": "regra", "BG1": "regra", "SoD": "regra", "BG2": "regra", "ToB": "regra", "IWD1": "regra", "IWD2": "regra"}

# Arquivo com extensão desconhecida
assert celulas(["teste.txt"], {}) == {"BP": "regra", "BG1": "regra", "SoD": "regra", "BG2": "regra", "ToB": "regra", "IWD1": "regra", "IWD2": "regra"}

# Caso com lugar=False e conta[j]=0
assert celulas(["ar0001.cre"], {("ar0001", "cre"): set()}) == {"BP": "regra", "BG1": "regra", "SoD": "regra", "BG2": "regra", "ToB": "regra", "IWD1": "regra", "IWD2": "regra"}

# Caso com múltiplos jogos
assert celulas(["ar0001.cre", "id0001.cre"], {("ar0001", "cre"): {"BG2"}, ("id0001", "cre"): {"IWD1"}}) == {"BP": "-", "BG1": "-", "SoD": "-", "BG2": 1, "ToB": "-", "IWD1": 1, "IWD2": "-"}

# Caso com pvrz
assert celulas(["ar01.pvrz"], {}) == {"BP": "-", "BG1": "-", "SoD": "-", "BG2": 1, "ToB": "-", "IWD1": "-", "IWD2": "-"}

print("CERTO")

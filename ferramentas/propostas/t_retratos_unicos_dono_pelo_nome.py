from funcao import dono_pelo_nome

# Caso comum: entrada corresponde a um nome na lista
assert dono_pelo_nome("njaheir", ["njaheir", "bdimoen"]) == "njaheir"

# Lista vazia: deve retornar None
assert dono_pelo_nome("njaheir", []) is None

# Entrada de 1 char: len < 5, deve retornar None (não crasha)
assert dono_pelo_nome("n", ["njaheir"]) is None

# Entrada com dígito: deve retornar None (primeiro if)
assert dono_pelo_nome("njahe1r", ["njaheir"]) is None

# Entrada começando com 'n': usa variante n[1:]
assert dono_pelo_nome("njaheir", ["jaheir", "outro"]) == "jaheir"

# Entrada começando com 'o': usa variante n[1:]
assert dono_pelo_nome("oimoen", ["imoen", "outro"]) == "imoen"

# Entrada começando com 'bd': usa variante n[2:]
assert dono_pelo_nome("bdimoen", ["imoen", "outro"]) == "imoen"

# Limite: variante com len == 4 (não deve matchar, precisa >= 5)
assert dono_pelo_nome("njahe", ["jahe", "outro"]) is None

# Limite: variante com len == 5 (deve matchar)
assert dono_pelo_nome("njahei", ["jahei", "outro"]) == "jahei"

# Limite: variante com len == 6 (deve matchar)
assert dono_pelo_nome("njaheir", ["jaheir", "outro"]) == "jaheir"

# Múltiplos matches: retorna o primeiro em ordem alfabética
assert dono_pelo_nome("njaheir", ["jaheir_z", "jaheir_a"]) == "jaheir_a"

# Sem match na lista: retorna None
assert dono_pelo_nome("njaheir", ["outro", "totalmente"]) is None

# Entrada que não começa com n, o, bd: só testa a entrada completa
assert dono_pelo_nome("korgan", ["korgan", "outro"]) == "korgan"

# Entrada minúscula vs maiúscula na lista: a lista não é alterada, match é case-sensitive no startswith
assert dono_pelo_nome("njaheir", ["JAHEIR", "jaheir"]) == "jaheir"

print("CERTO")

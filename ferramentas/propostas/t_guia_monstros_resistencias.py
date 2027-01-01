from funcao import resistencias

# Caso comum: múltiplas resistências com porcentagens diferentes
assert resistencias({30: 50, 28: 25, 84: 75}) == "fogo mágico 75%, fogo 50%, frio 25%"

# Lista vazia
assert resistencias({}) == "nenhuma"

# Valores zerados ou falsy são ignorados
assert resistencias({30: 0, 28: 0}) == "nenhuma"
assert resistencias({30: None, 28: ""}) == "nenhuma"

# op 166 (magia) é ignorado mesmo com valor
assert resistencias({166: 100}) == "nenhuma"
assert resistencias({30: 50, 166: 100}) == "fogo 50%"

# Limite do if x: valor exato 1 (truthy), 0 (falsy)
assert resistencias({30: 1}) == "fogo 1%"
assert resistencias({30: 0}) == "nenhuma"

# Agrupamento por porcentagem igual
assert resistencias({30: 50, 84: 50}) == "fogo e fogo mágico 50%"

# Três resistências na mesma porcentagem (testa join com vírgula e "e")
assert resistencias({30: 30, 28: 30, 84: 30}) == "fogo, frio e fogo mágico 30%"

# Ordenação decrescente por porcentagem
assert resistencias({30: 10, 28: 90, 84: 50}) == "frio 90%, fogo mágico 50%, fogo 10%"

# Resistências com None no RESISTE (veneno, dano mágico) - entram se op != 166 e x truthy
assert resistencias({31: 40, 173: 60}) == "veneno 60%, dano mágico 40%"

# Mistura: alguns ignorados, alguns agrupados, ordenados
assert resistencias({30: 50, 28: 50, 166: 99, 31: 0, 84: 75}) == "fogo mágico 75%, fogo e frio 50%"

# Valor negativo (truthy) entra
assert resistencias({30: -10}) == "fogo -10%"

print("CERTO")

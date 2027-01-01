from funcao import golpes

# Caso comum: todas as três partes presentes
log = "UVREF REG Guerreiro: Roll:15 DamageMod // Guerreiro: Roll:+Right:+3 // Guerreiro: Guerreiro causou 12 de dano"
assert golpes(log) == {"Guerreiro": [(3, 15, 12)]}

# Lista vazia / texto vazio
assert golpes("") == {}
assert golpes("   \n\t  ") == {}

# Sem linhas UVREF REG
assert golpes("outra linha\nmais uma") == {}

# UVREF REG mas sem partes válidas
log = "UVREF REG Maga: Roll:10 OutraCoisa // Maga: Roll:+Left:+2 // Maga causou 5 de dano"
assert golpes(log) == {}

# Limite: DamageMod roll = 0
log = "UVREF REG A: Roll:0 DamageMod // A: Roll:+Right:+1 // A: A causou 1 de dano"
assert golpes(log) == {"A": [(1, 0, 1)]}

# Limite: DamageMod roll = 1
log = "UVREF REG B: Roll:1 DamageMod // B: Roll:+Right:+1 // B: B causou 1 de dano"
assert golpes(log) == {"B": [(1, 1, 1)]}

# Limite: +Right bonus negativo
log = "UVREF REG C: Roll:10 DamageMod // C: Roll:+Right:-5 // C: C causou 8 de dano"
assert golpes(log) == {"C": [(-5, 10, 8)]}

# Limite: +Right bonus = 0
log = "UVREF REG D: Roll:10 DamageMod // D: Roll:+Right:+0 // D: D causou 8 de dano"
assert golpes(log) == {"D": [(0, 10, 8)]}

# Limite: +Right bonus positivo
log = "UVREF REG E: Roll:10 DamageMod // E: Roll:+Right:+99 // E: E causou 8 de dano"
assert golpes(log) == {"E": [(99, 10, 8)]}

# Limite: dano = 0
log = "UVREF REG F: Roll:10 DamageMod // F: Roll:+Right:+3 // F: F causou 0 de dano"
assert golpes(log) == {"F": [(3, 10, 0)]}

# Limite: dano = 1
log = "UVREF REG G: Roll:10 DamageMod // G: Roll:+Right:+3 // G: G causou 1 de dano"
assert golpes(log) == {"G": [(3, 10, 1)]}

# Múltiplas entradas para o mesmo nome (acumula na lista)
log = ("UVREF REG H: Roll:5 DamageMod // H: Roll:+Right:+1 // H: H causou 3 de dano\n"
       "UVREF REG H: Roll:8 DamageMod // H: Roll:+Right:+2 // H: H causou 6 de dano")
assert golpes(log) == {"H": [(1, 5, 3), (2, 8, 6)]}

# Múltiplos nomes diferentes
log = ("UVREF REG I: Roll:10 DamageMod // I: Roll:+Right:+1 // I: I causou 5 de dano\n"
       "UVREF REG J: Roll:20 DamageMod // J: Roll:+Right:+2 // J: J causou 10 de dano")
assert golpes(log) == {"I": [(1, 10, 5)], "J": [(2, 20, 10)]}

# Falta DamageMod (não entra no out)
log = "UVREF REG K: Roll:+Right:+3 // K: K causou 5 de dano"
assert golpes(log) == {}

# Falta +Right (não entra no out)
log = "UVREF REG L: Roll:10 DamageMod // L: L causou 5 de dano"
assert golpes(log) == {}

# Nome no "causou" não está em ambos dado e acerto
log = "UVREF REG M: Roll:10 DamageMod // M: Roll:+Right:+1 // N: N causou 5 de dano"
assert golpes(log) == {}

# Parte "causou" com nome que não tem DamageMod
log = "UVREF REG O: Roll:+Right:+1 // O: O causou 5 de dano"
assert golpes(log) == {}

# Parte "causou" com nome que não tem +Right
log = "UVREF REG P: Roll:10 DamageMod // P: P causou 5 de dano"
assert golpes(log) == {}

print("CERTO")

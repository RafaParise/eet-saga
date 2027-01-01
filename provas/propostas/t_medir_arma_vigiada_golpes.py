from funcao import golpes

# Caso comum: log com entradas válidas antes de "UVREF mudou"
log1 = (
    "UVREF REG Fulano: Roll: DamageMod +5\n"
    "UVREF REG Ciclano: Roll: DamageMod -3\n"
    "UVREF mudou algo\n"
    "UVREF REG Outro: Roll: DamageMod +10"
)
assert golpes(log1, {"Fulano", "Ciclano"}) == {
    "Fulano": [{"DamageMod": 5}],
    "Ciclano": [{"DamageMod": -3}],
}

# Lista/texto vazio
assert golpes("", {"Fulano"}) == {}
assert golpes("   \n\n", {"Fulano"}) == {}

# Limite: "UVREF mudou" no início — nada antes dele
log2 = "UVREF mudou\nUVREF REG Fulano: Roll: DamageMod +5"
assert golpes(log2, {"Fulano"}) == {}

# Limite: "UVREF mudou" não existe — processa tudo
log3 = "UVREF REG Fulano: Roll: DamageMod +5"
assert golpes(log3, {"Fulano"}) == {"Fulano": [{"DamageMod": 5}]}

# nome NÃO está em quem — pula
log4 = "UVREF REG Fulano: Roll: DamageMod +5"
assert golpes(log4, {"Ciclano"}) == {}

# resto NÃO começa com "Roll:" — pula
log5 = "UVREF REG Fulano: Outro: DamageMod +5"
assert golpes(log5, {"Fulano"}) == {}

# resto NÃO tem "DamageMod" — pula
log6 = "UVREF REG Fulano: Roll: OutraCoisa +5"
assert golpes(log6, {"Fulano"}) == {}

# Múltiplas entradas separadas por "//" na mesma linha
log7 = "UVREF REG Fulano: Roll: DamageMod +5//Ciclano: Roll: DamageMod -2"
assert golpes(log7, {"Fulano", "Ciclano"}) == {
    "Fulano": [{"DamageMod": 5}],
    "Ciclano": [{"DamageMod": -2}],
}

# Múltiplas linhas para o mesmo nome — acumula na lista
log8 = (
    "UVREF REG Fulano: Roll: DamageMod +5\n"
    "UVREF REG Fulano: Roll: DamageMod -1"
)
assert golpes(log8, {"Fulano"}) == {"Fulano": [{"DamageMod": 5}, {"DamageMod": -1}]}

# Regex de pares: chave com espaço, valor com sinal, dois-pontos opcional (sem espaço após :)
log9 = "UVREF REG Fulano: Roll: DamageMod +10  Crit Chance:-5"
assert golpes(log9, {"Fulano"}) == {"Fulano": [{"DamageMod": 10, "Crit Chance": -5}]}

# Valor zero e negativo no limite do int
log10 = "UVREF REG Fulano: Roll: DamageMod +0//Ciclano: Roll: DamageMod -2147483648"
assert golpes(log10, {"Fulano", "Ciclano"}) == {
    "Fulano": [{"DamageMod": 0}],
    "Ciclano": [{"DamageMod": -2147483648}],
}

# Linha sem "UVREF REG " — ignorada
log11 = "Lixo\nUVREF REG Fulano: Roll: DamageMod +1\nMais lixo"
assert golpes(log11, {"Fulano"}) == {"Fulano": [{"DamageMod": 1}]}

# quem vazio — nada casa
log12 = "UVREF REG Fulano: Roll: DamageMod +5"
assert golpes(log12, set()) == {}

# Entrada com ^0x... e ^- que devem ser removidos
log13 = "UVREF REG Fulano^0x12345678: Roll: DamageMod +5^-"
assert golpes(log13, {"Fulano"}) == {"Fulano": [{"DamageMod": 5}]}

print("CERTO")

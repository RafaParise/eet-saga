from funcao import melhor

# Caso comum: dois lados, janela pega alguns
us = [
    ("aliado", "A1", "tipo1", 10),
    ("aliado", "A2", "tipo2", 12),
    ("inimigo", "I1", "tipo1", 11),
    ("inimigo", "I2", "tipo3", 13),
]
t0, quem, cont = melhor(us, 5)
assert t0 == 10
assert quem == {"aliado": {"A1", "A2"}, "inimigo": {"I1", "I2"}}
assert cont == {"aliado": {"tipo1": 1, "tipo2": 1}, "inimigo": {"tipo1": 1, "tipo3": 1}}

# Lista vazia: retorna (0, {}, {})
assert melhor([], 5) == (0, {}, {})

# Um lado vazio: min(len) = 0, best[0] = -1 -> 0 > -1, pega a primeira janela
us = [("aliado", "A1", "t1", 10), ("aliado", "A2", "t2", 12)]
t0, quem, cont = melhor(us, 5)
assert t0 == 10
assert quem == {"aliado": {"A1", "A2"}, "inimigo": set()}
assert cont == {"aliado": {"t1": 1, "t2": 1}, "inimigo": {}}

# Janela 0: t0 <= u[3] < t0 + 0 nunca é verdadeiro, d sempre vazio
us = [("aliado", "A1", "t1", 10), ("inimigo", "I1", "t1", 10), ("aliado", "A2", "t2", 11)]
t0, quem, cont = melhor(us, 0)
assert t0 == 10
assert quem == {"aliado": set(), "inimigo": set()}
assert cont == {"aliado": {}, "inimigo": {}}

# Limite inferior exato: u[3] == t0 entra
us = [("aliado", "A1", "t1", 10), ("inimigo", "I1", "t1", 15)]
t0, quem, cont = melhor(us, 5)
assert t0 == 10
assert quem == {"aliado": {"A1"}, "inimigo": set()}

# Limite superior exato: u[3] == t0 + janela NÃO entra (menor estrito)
us = [("aliado", "A1", "t1", 10), ("inimigo", "I1", "t1", 15)]
t0, quem, cont = melhor(us, 5)
assert quem["inimigo"] == set()

# Um a menos no limite superior: 14 entra com janela 5 (10 <= 14 < 15)
us = [("aliado", "A1", "t1", 10), ("inimigo", "I1", "t1", 14)]
t0, quem, cont = melhor(us, 5)
assert quem["inimigo"] == {"I1"}

# Um a mais no limite superior: 15 NÃO entra
us = [("aliado", "A1", "t1", 10), ("inimigo", "I1", "t1", 15)]
t0, quem, cont = melhor(us, 5)
assert quem["inimigo"] == set()

# Empate no k: primeira janela vence (usa >, não >=)
us = [
    ("aliado", "A1", "t1", 10), ("inimigo", "I1", "t1", 10),  # k=1 em t0=10
    ("aliado", "A2", "t2", 20), ("inimigo", "I2", "t2", 20),  # k=1 em t0=20
]
t0, quem, cont = melhor(us, 5)
assert t0 == 10

# Janela maior que todos os timestamps: pega todos no primeiro t0
us = [("aliado", "A1", "t1", 10), ("inimigo", "I1", "t1", 20)]
t0, quem, cont = melhor(us, 100)
assert t0 == 10
assert quem == {"aliado": {"A1"}, "inimigo": {"I1"}}

# Múltiplos tipos no mesmo lado
us = [
    ("aliado", "A1", "tipo1", 10),
    ("aliado", "A2", "tipo1", 11),
    ("aliado", "A3", "tipo2", 12),
    ("inimigo", "I1", "tipo1", 10),
]
t0, quem, cont = melhor(us, 5)
assert cont["aliado"] == {"tipo1": 2, "tipo2": 1}

# Ordem dos elementos em us não importa para o resultado (itera todos como t0)
us = [
    ("inimigo", "I1", "t1", 20),
    ("aliado", "A1", "t1", 10),
]
t0, quem, cont = melhor(us, 15)
assert t0 == 10
assert quem == {"aliado": {"A1"}, "inimigo": {"I1"}}

print("CERTO")

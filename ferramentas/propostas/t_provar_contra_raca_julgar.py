from funcao import julgar

# Caso comum: 3 golpes certos por mão
golpes = [
    ("Guerreiro", "D", 5), ("Guerreiro", "D", 5), ("Guerreiro", "D", 5),
    ("Guerreiro", "E", 3), ("Guerreiro", "E", 3), ("Guerreiro", "E", 3),
]
cs = [("Espada", None, (5, 3), "Ataque")]
quem = ["Guerreiro"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert len(linhas) == 2
assert ruim == []
assert falta == []

# Golpes vazio: tudo vira falta (< 3)
golpes = []
cs = [("Espada", None, (5, 3), "Ataque")]
quem = ["Guerreiro"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert len(linhas) == 2
assert ruim == []
assert len(falta) == 2

# cs/quem vazio: nada processa
golpes = [("Guerreiro", "D", 5)]
cs = []
quem = []
linhas, ruim, falta = julgar(golpes, cs, quem)
assert linhas == []
assert ruim == []
assert falta == []

# Limite inferior: 2 golpes (um a menos que 3) -> falta
golpes = [("Guerreiro", "D", 5), ("Guerreiro", "D", 5)]
cs = [("Espada", None, (5, 3), "Ataque")]
quem = ["Guerreiro"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert "SEM PROVA" in falta[0]

# Limite exato: 3 golpes certos por mão -> sem falta, sem ruim
golpes = [("Guerreiro", "D", 5), ("Guerreiro", "D", 5), ("Guerreiro", "D", 5),
          ("Guerreiro", "E", 3), ("Guerreiro", "E", 3), ("Guerreiro", "E", 3)]
cs = [("Espada", None, (5, 3), "Ataque")]
quem = ["Guerreiro"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert falta == []
assert ruim == []

# Limite superior: 4 golpes certos (um a mais que 3) -> sem falta
golpes = [("Guerreiro", "D", 5)] * 4 + [("Guerreiro", "E", 3)] * 4
cs = [("Espada", None, (5, 3), "Ataque")]
quem = ["Guerreiro"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert falta == []
assert ruim == []

# Bonus diferente do esperado -> ruim
golpes = [("Guerreiro", "D", 6), ("Guerreiro", "D", 6), ("Guerreiro", "D", 6)]
cs = [("Espada", None, (5, 3), "Ataque")]
quem = ["Guerreiro"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert "DIFERENTE" in ruim[0]

# Bonus misto (alguns certos, alguns errados) -> ruim
golpes = [("Guerreiro", "D", 5), ("Guerreiro", "D", 5), ("Guerreiro", "D", 6)]
cs = [("Espada", None, (5, 3), "Ataque")]
quem = ["Guerreiro"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert "DIFERENTE" in ruim[0]

# Duas classes, duas mãos cada
golpes = [
    ("Guerreiro", "D", 5), ("Guerreiro", "D", 5), ("Guerreiro", "D", 5),
    ("Guerreiro", "E", 3), ("Guerreiro", "E", 3), ("Guerreiro", "E", 3),
    ("Mago", "D", 2), ("Mago", "D", 2), ("Mago", "D", 2),
    ("Mago", "E", 1), ("Mago", "E", 1), ("Mago", "E", 1),
]
cs = [("Espada", None, (5, 3), "Ataque G"), ("Cajado", None, (2, 1), "Ataque M")]
quem = ["Guerreiro", "Mago"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert len(linhas) == 4
assert ruim == []
assert falta == []

# Uma classe com mão D certa, mão E errada
golpes = [
    ("Guerreiro", "D", 5), ("Guerreiro", "D", 5), ("Guerreiro", "D", 5),
    ("Guerreiro", "E", 4), ("Guerreiro", "E", 4), ("Guerreiro", "E", 4),
]
cs = [("Espada", None, (5, 3), "Ataque")]
quem = ["Guerreiro"]
linhas, ruim, falta = julgar(golpes, cs, quem)
assert len(ruim) == 1
assert "DIFERENTE" in ruim[0]
assert "mao E" in ruim[0]

print("CERTO")

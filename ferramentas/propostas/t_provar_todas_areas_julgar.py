from funcao import julgar

# Caso comum: mistura de areas em ruim, vistos e nenhum
assert julgar(["A", "B", "C"], {"A", "B"}, {"C": "CAIU"}) == {
    "ABRIU": ["A", "B"], "CAIU": ["C"], "MATOU": [], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": [], "ENTROU": ["A", "B"]
}

# Areas vazias
assert julgar([], {"A"}, {"A": "MATOU"}) == {
    "ABRIU": [], "CAIU": [], "MATOU": [], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": [], "ENTROU": []
}

# Vistos vazios
assert julgar(["A", "B"], set(), {"A": "PRENDEU"}) == {
    "ABRIU": [], "CAIU": [], "MATOU": [], "PRENDEU": ["A"],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": ["B"], "ENTROU": []
}

# Ruim vazio
assert julgar(["A", "B"], {"A"}, {}) == {
    "ABRIU": ["A"], "CAIU": [], "MATOU": [], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": ["B"], "ENTROU": ["A"]
}

# Cada valor de ruim: CAIU
assert julgar(["X"], set(), {"X": "CAIU"}) == {
    "ABRIU": [], "CAIU": ["X"], "MATOU": [], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": [], "ENTROU": []
}

# Cada valor de ruim: MATOU
assert julgar(["X"], set(), {"X": "MATOU"}) == {
    "ABRIU": [], "CAIU": [], "MATOU": ["X"], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": [], "ENTROU": []
}

# Cada valor de ruim: PRENDEU
assert julgar(["X"], set(), {"X": "PRENDEU"}) == {
    "ABRIU": [], "CAIU": [], "MATOU": [], "PRENDEU": ["X"],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": [], "ENTROU": []
}

# Cada valor de ruim: CENA
assert julgar(["X"], set(), {"X": "CENA"}) == {
    "ABRIU": [], "CAIU": [], "MATOU": [], "PRENDEU": [],
    "CENA": ["X"], "NAO ABRIU": [], "SEM PROVA": [], "ENTROU": []
}

# Cada valor de ruim: NAO ABRIU
assert julgar(["X"], set(), {"X": "NAO ABRIU"}) == {
    "ABRIU": [], "CAIU": [], "MATOU": [], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": ["X"], "SEM PROVA": [], "ENTROU": []
}

# Area em vistos mas nao em ruim -> ABRIU
assert julgar(["A"], {"A"}, {}) == {
    "ABRIU": ["A"], "CAIU": [], "MATOU": [], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": [], "ENTROU": ["A"]
}

# Area em nenhum -> SEM PROVA
assert julgar(["A"], set(), {}) == {
    "ABRIU": [], "CAIU": [], "MATOU": [], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": ["A"], "ENTROU": []
}

# ENTROU so contem areas em vistos (ordem de areas); ABRIU so as que estao em vistos
assert julgar(["B", "A", "C"], {"A", "C"}, {}) == {
    "ABRIU": ["A", "C"], "CAIU": [], "MATOU": [], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": ["B"], "ENTROU": ["A", "C"]
}

# Ruim tem prioridade sobre vistos: area em ambos vai para ruim
assert julgar(["A"], {"A"}, {"A": "MATOU"}) == {
    "ABRIU": [], "CAIU": [], "MATOU": ["A"], "PRENDEU": [],
    "CENA": [], "NAO ABRIU": [], "SEM PROVA": [], "ENTROU": ["A"]
}

print("CERTO")

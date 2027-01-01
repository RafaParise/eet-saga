from funcao import espalhar

# Caso comum: grafo simples A->B, B->C, C->D
tem = {"A"}
linhas = {"A": ["B"], "B": ["C"], "C": ["D"], "D": []}
assert espalhar(tem, linhas) == {"A", "B", "C", "D"}

# tem vazio: nada para expandir
tem = set()
linhas = {"A": ["B"], "B": ["C"]}
assert espalhar(tem, linhas) == set()

# linhas vazio: nada para percorrer
tem = {"A"}
linhas = {}
assert espalhar(tem, linhas) == {"A"}

# Item em tem que não é chave em linhas: não expande
tem = {"X"}
linhas = {"A": ["B"]}
assert espalhar(tem, linhas) == {"X"}

# Item em linhas que não está em tem inicialmente: não entra na fila
tem = {"A"}
linhas = {"A": ["B"], "B": ["C"], "C": ["D"]}
assert espalhar(tem, linhas) == {"A", "B", "C", "D"}

# Ciclo: A->B, B->A (não deve loop infinito)
tem = {"A"}
linhas = {"A": ["B"], "B": ["A"]}
assert espalhar(tem, linhas) == {"A", "B"}

# Lista vazia como valor: não adiciona nada
tem = {"A"}
linhas = {"A": [], "B": ["C"]}
assert espalhar(tem, linhas) == {"A"}

# Múltiplos filhos: A->B, A->C
tem = {"A"}
linhas = {"A": ["B", "C"], "B": [], "C": []}
assert espalhar(tem, linhas) == {"A", "B", "C"}

# Item adicionado que também é chave: entra na fila
tem = {"A"}
linhas = {"A": ["B"], "B": ["C"], "C": ["D"]}
assert espalhar(tem, linhas) == {"A", "B", "C", "D"}

# Ordem não importa: conjunto é o mesmo
tem = {"A"}
linhas = {"A": ["B", "C"], "B": ["D"], "C": ["D"]}
resultado = espalhar(tem, linhas)
assert resultado == {"A", "B", "C", "D"}

# Item que aponta para si mesmo
tem = {"A"}
linhas = {"A": ["A"]}
assert espalhar(tem, linhas) == {"A"}

# Dois pontos de partida em tem
tem = {"A", "X"}
linhas = {"A": ["B"], "X": ["Y"], "B": [], "Y": []}
assert espalhar(tem, linhas) == {"A", "B", "X", "Y"}

# Valor que não é chave em linhas: não entra na fila
tem = {"A"}
linhas = {"A": ["B"], "B": ["C"]}
assert espalhar(tem, linhas) == {"A", "B", "C"}

# Expansão em cadeia longa
tem = {"1"}
linhas = {"1": ["2"], "2": ["3"], "3": ["4"], "4": ["5"], "5": []}
assert espalhar(tem, linhas) == {"1", "2", "3", "4", "5"}

# tem com item que não existe em linhas nem como valor
tem = {"Z"}
linhas = {"A": ["B"]}
assert espalhar(tem, linhas) == {"Z"}

print("CERTO")

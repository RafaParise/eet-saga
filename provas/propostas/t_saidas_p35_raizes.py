from funcao import raizes

# 1) Caso comum: cadeia A -> B (alvo), ambos com gatilho
dlgs = {"A": [("gatilho A",)], "B": [("gatilho B",)]}
chega = {("B", 0): {("A", 0)}, ("A", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0), ("B", 0)]

# 2) alvo sem gatilho (texto vazio) -> não entra em out
dlgs = {"A": [("gatilho",)], "B": [("",)]}
chega = {("B", 0): {("A", 0)}, ("A", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0)]

# 3) alvo com apenas espaços no gatilho -> strip() fica vazio, não entra
dlgs = {"A": [("gatilho",)], "B": [("   ",)]}
chega = {("B", 0): {("A", 0)}, ("A", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0)]

# 4) Índice fora dos limites (i == len(dlgs[n])) -> condição i < len falha
dlgs = {"A": [("gatilho",)], "B": []}
chega = {("B", 0): {("A", 0)}, ("A", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0)]

# 5) Índice exato no limite (i == len(dlgs[n]) - 1) -> condição passa
dlgs = {"A": [("gatilho",)], "B": [("gatilho B",)]}
chega = {("B", 0): {("A", 0)}, ("A", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0), ("B", 0)]

# 6) Nó alvo não existe em dlgs -> dlgs.get(n, []) retorna [], i < 0 falha
dlgs = {"A": [("gatilho",)]}
chega = {("B", 0): {("A", 0)}, ("A", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0)]

# 7) Ciclo em chega (A <-> B) -> visto evita loop infinito
dlgs = {"A": [("gatilho A",)], "B": [("gatilho B",)]}
chega = {("B", 0): {("A", 0)}, ("A", 0): {("B", 0)}}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0), ("B", 0)]

# 8) Múltiplos predecessores diretos do alvo
dlgs = {"A": [("gatilho A",)], "C": [("gatilho C",)], "B": [("gatilho B",)]}
chega = {("B", 0): {("A", 0), ("C", 0)}, ("A", 0): set(), ("C", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0), ("B", 0), ("C", 0)]

# 9) dlgs vazio -> dlgs.get(n, []) sempre [], nada passa no i < len
dlgs = {}
chega = {("B", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == []

# 10) chega vazio para o alvo -> só o alvo (se tiver gatilho) entra
dlgs = {"B": [("gatilho",)]}
chega = {("B", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("B", 0)]

# 11) Caminho de dois saltos: A -> C -> B (alvo)
dlgs = {"A": [("gatilho A",)], "C": [("gatilho C",)], "B": [("gatilho B",)]}
chega = {("B", 0): {("C", 0)}, ("C", 0): {("A", 0)}, ("A", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0), ("B", 0), ("C", 0)]

# 12) alvo com índice 1 (segundo diálogo do nó) -> i=1 dentro do limite
dlgs = {"A": [("gatilho A0",), ("gatilho A1",)], "B": [("gatilho B",)]}
chega = {("B", 0): {("A", 1)}, ("A", 1): {("A", 0)}, ("A", 0): set()}
assert raizes(dlgs, chega, ("B", 0)) == [("A", 0), ("A", 1), ("B", 0)]

print("CERTO")

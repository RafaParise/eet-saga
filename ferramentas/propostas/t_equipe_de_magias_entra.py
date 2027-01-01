from funcao import entra

# Caso comum: op=12, nivel dentro do intervalo, rm=0, sv com bits, salva decente
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.55)

# op=17 (outro op valido)
e = {"op": 17, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
assert entra(e, x) == (1.0, 0.55)

# op fora de (12,17) mas nivel dentro do intervalo -> passa
e = {"op": 99, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
assert entra(e, x) == (1.0, 0.55)

# op fora e nivel > dados -> retorna (0,0)
e = {"op": 99, "dados": 4, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (0, 0)

# op fora e nivel < lados -> retorna (0,0)
e = {"op": 99, "dados": 10, "lados": 6, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (0, 0)

# limite exato: nivel == dados (nao >)
e = {"op": 99, "dados": 5, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.55)

# limite exato: nivel == lados (nao <)
e = {"op": 99, "dados": 10, "lados": 5, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.55)

# um a mais que dados -> (0,0)
e = {"op": 99, "dados": 5, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 6, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (0, 0)

# um a menos que lados -> (0,0)
e = {"op": 99, "dados": 10, "lados": 5, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 4, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (0, 0)

# dados falsy (0 ou None) -> nao checa nivel
e = {"op": 99, "dados": 0, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 100, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.55)

# rm com marca 1 (respeita resistencia): rm=50, menos_rm=0 -> passa=0.5
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 50, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (0.5, 0.55)

# rm com marca 1, menos_rm=20 -> passa=0.7
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 50, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x, menos_rm=20) == (0.7, 0.55)

# rm com marca 1, rm limitado a 100
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 150, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (0.0, 0.55)

# rm com marca 1, menos_rm > rm -> passa=1 (max 0)
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 30, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x, menos_rm=50) == (1.0, 0.55)

# rm sem marca 1 (ex: rm=0, 2, 3) -> passa=1
e = {"op": 12, "dados": 10, "lados": 1, "rm": 0, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 100, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.55)

e = {"op": 12, "dados": 10, "lados": 1, "rm": 2, "sv": 3, "sb": 0, "pct": 1}
assert entra(e, x) == (1.0, 0.55)

e = {"op": 12, "dados": 10, "lados": 1, "rm": 3, "sv": 3, "sb": 0, "pct": 1}
assert entra(e, x) == (1.0, 0.55)

# sv sem bits (sv=0) -> retorna (passa * pct, 0)
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 0, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0)

# sv com um bit (sv=1 -> bit 4)
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 1, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.55)

# sv com varios bits -> usa o melhor (menor salva)
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}  # bits 1 e 2 -> salva 4 e 3
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.55)  # melhor = min(10, 12) = 10 -> (21-10+0)/20 = 0.55

# sb (bonus de salva) aumenta a chance de segurar
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 4, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.75)  # (21-10+4)/20 = 0.75

# pior (penalidade) diminui a chance de segurar
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x, pior=4) == (1.0, 0.35)  # (21-10-4)/20 = 0.35

# teto superior de segura: 0.95
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 1, "sb": 20, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 1, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.95)  # (21-1+20)/20 = 2.0 -> min(2.0, 0.95) = 0.95

# teto inferior de segura: 0
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 1, "sb": -30, "pct": 1}
x = {"nivel": 5, "rm": 0, "salva": {4: 20, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.0)  # (21-20-30)/20 = -1.45 -> max(-1.45, 0) = 0

# pct multiplica a chance de passar
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0, "pct": 0.5}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (0.5, 0.55)

# pct default = 1
e = {"op": 12, "dados": 10, "lados": 1, "rm": 1, "sv": 3, "sb": 0}
x = {"nivel": 5, "rm": 0, "salva": {4: 10, 3: 12, 0: 14, 1: 16, 2: 18}}
assert entra(e, x) == (1.0, 0.55)

print("CERTO")

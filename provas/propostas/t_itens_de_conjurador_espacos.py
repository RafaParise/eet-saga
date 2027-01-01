from funcao import espacos

# Caso comum: tudo preenchido, sabedoria com extras, dobra e mais
x = {"sab": 14, "sab_mais": 2, "dobra": {2}, "mais": [0, 1, 0, 0]}
base = [4, 3, 2, 1]
sabedoria = {16: [1, 1, 0, 0]}
assert espacos(x, base, sabedoria) == [5, 9, 2, 1]

# x["sab"] is None -> usa sab default (18) + sab_mais
x = {"sab": None, "sab_mais": 0, "dobra": set(), "mais": [0, 0, 0]}
base = [2, 1]
sabedoria = {18: [1, 0]}
assert espacos(x, base, sabedoria, sab=18) == [3, 1]

# Limite: sab + sab_mais = 0 (min clamp)
x = {"sab": 0, "sab_mais": 0, "dobra": set(), "mais": [0]}
base = [1]
sabedoria = {0: [1]}
assert espacos(x, base, sabedoria) == [2]

# Limite: sab + sab_mais = 25 (max clamp)
x = {"sab": 25, "sab_mais": 0, "dobra": set(), "mais": [0]}
base = [1]
sabedoria = {25: [1]}
assert espacos(x, base, sabedoria) == [2]

# Um a menos do max (24)
x = {"sab": 24, "sab_mais": 0, "dobra": set(), "mais": [0]}
base = [1]
sabedoria = {24: [1]}
assert espacos(x, base, sabedoria) == [2]

# Um a mais do max (26 -> clamp para 25)
x = {"sab": 26, "sab_mais": 0, "dobra": set(), "mais": [0]}
base = [1]
sabedoria = {25: [1]}
assert espacos(x, base, sabedoria) == [2]

# sabedoria None -> extra = []
x = {"sab": 16, "sab_mais": 0, "dobra": set(), "mais": [0, 0]}
base = [2, 1]
sabedoria = None
assert espacos(x, base, sabedoria) == [2, 1]

# sabedoria vazia -> extra = []
x = {"sab": 16, "sab_mais": 0, "dobra": set(), "mais": [0, 0]}
base = [2, 1]
sabedoria = {}
assert espacos(x, base, sabedoria) == [2, 1]

# i >= len(extra) -> extra[i] nao existe, usa 0
x = {"sab": 16, "sab_mais": 0, "dobra": set(), "mais": [0, 0, 0]}
base = [2, 1, 1]
sabedoria = {16: [1]}  # so 1 elemento
assert espacos(x, base, sabedoria) == [3, 1, 1]

# base com 0 -> resultado 0 (curto-circuito do if n)
x = {"sab": 16, "sab_mais": 0, "dobra": set(), "mais": [0, 0, 0]}
base = [2, 0, 1]
sabedoria = {16: [1, 1, 1]}
assert espacos(x, base, sabedoria) == [3, 0, 2]

# dobra: nivel em x["dobra"] -> multiplica por 2 (nivel 1 = indice 0)
x = {"sab": 16, "sab_mais": 0, "dobra": {1}, "mais": [0, 0]}
base = [2, 1]
sabedoria = {16: [0, 0]}
assert espacos(x, base, sabedoria) == [4, 1]

# dobra: nivel NAO em x["dobra"] -> nao multiplica (dobra={2} dobra nivel 2, indice 1)
x = {"sab": 16, "sab_mais": 0, "dobra": {2}, "mais": [0, 0]}
base = [2, 1]
sabedoria = {16: [0, 0]}
assert espacos(x, base, sabedoria) == [2, 2]

# mais: soma x["mais"][i] apos multiplicacao
x = {"sab": 16, "sab_mais": 0, "dobra": set(), "mais": [1, 2]}
base = [2, 1]
sabedoria = {16: [0, 0]}
assert espacos(x, base, sabedoria) == [3, 3]

# max(0, ...) evita negativo: base 1, dobra, mais -5 -> -3 -> 0
x = {"sab": 16, "sab_mais": 0, "dobra": {1}, "mais": [-5, 0]}
base = [1, 1]
sabedoria = {16: [0, 0]}
assert espacos(x, base, sabedoria) == [0, 1]

# lista base vazia -> retorna lista vazia
x = {"sab": 16, "sab_mais": 0, "dobra": set(), "mais": []}
base = []
sabedoria = {16: [1]}
assert espacos(x, base, sabedoria) == []

# x["mais"] menor que base -> IndexError? (comportamento atual: explode)
# Nao testamos erro aqui; a funcao assume tamanhos compativeis

print("CERTO")

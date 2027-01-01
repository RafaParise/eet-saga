from funcao import donos

# Caso comum: dois donos, B chega em 4 com dist 1, A chega em 4 com dist 2 -> so B
raiz = {"A": {1}, "B": {3}}
vizinho = {1: {2}, 2: {1, 4}, 3: {4}, 4: {2, 3}}
assert donos(raiz, vizinho, 3) == {1: {"A"}, 2: {"A"}, 3: {"B"}, 4: {"B"}}

# raiz vazia
assert donos({}, {1: {2}}, 3) == {}

# vizinho vazio
assert donos({"A": {1}}, {}, 3) == {1: {"A"}}

# passos = 0 (loop nao roda)
assert donos({"A": {1}}, {1: {2}}, 0) == {}

# passos = 1 (so fronteira inicial)
assert donos({"A": {1}}, {1: {2}}, 1) == {1: {"A"}}

# No alcancado em distancias diferentes: so o menor conta
raiz2 = {"A": {1}, "B": {5}}
vizinho2 = {1: {2}, 2: {3}, 3: {4}, 5: {4}}
# A chega em 4 com dist 3; B chega em 4 com dist 1 -> so B
assert donos(raiz2, vizinho2, 4) == {1: {"A"}, 2: {"A"}, 3: {"A"}, 5: {"B"}, 4: {"B"}}

# No alcancado na mesma distancia por dois donos
raiz3 = {"A": {1}, "B": {3}}
vizinho3 = {1: {2}, 3: {2}}
assert donos(raiz3, vizinho3, 2) == {1: {"A"}, 3: {"B"}, 2: {"A", "B"}}

# Limite k < perto.get(x, (99,))[0]: k=0 vs 99 (primeira vez)
raiz4 = {"A": {10}}
vizinho4 = {10: {20}}
assert donos(raiz4, vizinho4, 1) == {10: {"A"}}

# Limite k == perto[x][0]: mesmo k, segundo dono
raiz5 = {"A": {1}, "B": {2}}
vizinho5 = {1: {3}, 2: {3}}
assert donos(raiz5, vizinho5, 2) == {1: {"A"}, 2: {"B"}, 3: {"A", "B"}}

# No isolado (sem vizinhos)
assert donos({"A": {99}}, {}, 5) == {99: {"A"}}

# Ciclo no grafo nao trava
raiz6 = {"A": {1}}
vizinho6 = {1: {2}, 2: {1}}
assert donos(raiz6, vizinho6, 5) == {1: {"A"}, 2: {"A"}}

# passos maior que diametro: para quando fronteira vazia
raiz7 = {"A": {1}}
vizinho7 = {1: {2}, 2: {3}}
assert donos(raiz7, vizinho7, 10) == {1: {"A"}, 2: {"A"}, 3: {"A"}}

# Multiplos nos na fronteira inicial do mesmo dono
raiz8 = {"A": {1, 2}}
vizinho8 = {1: {3}, 2: {3}}
assert donos(raiz8, vizinho8, 2) == {1: {"A"}, 2: {"A"}, 3: {"A"}}

print("CERTO")

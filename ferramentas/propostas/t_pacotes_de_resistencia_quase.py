from funcao import quase

# 1) lista vazia
assert quase([]) == []

# 2) sem itens "itm"
assert quase([{"ext": "spl", "chave": [[], 1], "codigo": "A"}]) == []

# 3) itm com menos de 5 efeitos (após expansão de tuplas)
assert quase([{"ext": "itm", "chave": [[1, 2, 3], 1], "codigo": "A"}]) == []

# 4) dois itm IDÊNTICOS -> NÃO casa porque a != b é False (comportamento atual)
a = {"ext": "itm", "chave": [[1, 2, 3, 4, 5], 10], "codigo": "A"}
b = {"ext": "itm", "chave": [[1, 2, 3, 4, 5], 10], "codigo": "B"}
assert quase([a, b]) == []

# 5) mesmo chave[1], 5 efeitos, 4 iguais -> Jaccard = 4/6 = 0.666... -> NÃO casa
c = {"ext": "itm", "chave": [[1, 2, 3, 4, 6], 10], "codigo": "C"}
assert quase([a, c]) == []

# 6) chaves[1] diferentes -> não casa mesmo com efeitos idênticos
d = {"ext": "itm", "chave": [[1, 2, 3, 4, 5], 99], "codigo": "D"}
assert quase([a, d]) == []

# 7) limite Jaccard: 5 efeitos vs 6 efeitos, 5 em comum (subconjunto) -> 5/6 = 0.833... -> casa
e = {"ext": "itm", "chave": [[1, 2, 3, 4, 5], 20], "codigo": "E"}
f = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 6], 20], "codigo": "F"}
r = quase([e, f])
assert len(r) == 1
assert abs(r[0][0] - 5/6) < 1e-9
assert r[0][1]["codigo"] == "E"
assert r[0][2]["codigo"] == "F"

# 8) 6 efeitos vs 6 efeitos, 5 em comum -> Jaccard = 5/7 = 0.714... -> NÃO casa
g = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 6], 20], "codigo": "G"}
h = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 7], 20], "codigo": "H"}
assert quase([g, h]) == []

# 9) 6 efeitos IDÊNTICOS -> NÃO casa (a != b é False)
i = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 6], 30], "codigo": "I"}
j = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 6], 30], "codigo": "J"}
assert quase([i, j]) == []

# 10) efeitos como tuplas - idênticos -> NÃO casa (a != b é False)
k = {"ext": "itm", "chave": [[(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)], 40], "codigo": "K"}
l = {"ext": "itm", "chave": [[(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)], 40], "codigo": "L"}
assert quase([k, l]) == []

# 11) tuplas com 4 de 5 iguais -> Jaccard = 4/6 = 0.666... -> NÃO casa
m = {"ext": "itm", "chave": [[(1, 2), (3, 4), (5, 6), (7, 8), (11, 12)], 40], "codigo": "M"}
assert quase([k, m]) == []

# 12) tuplas com subconjunto: 5 tuplas vs 6 tuplas, 5 em comum -> 5/6 = 0.833... -> casa
n = {"ext": "itm", "chave": [[(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)], 50], "codigo": "N"}
o = {"ext": "itm", "chave": [[(1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12)], 50], "codigo": "O"}
r = quase([n, o])
assert len(r) == 1
assert abs(r[0][0] - 5/6) < 1e-9

# 13) misto: tuplas e valores soltos - subconjunto 6 em 7 -> casa (6/7 = 0.857...)
p = {"ext": "itm", "chave": [[(1, 2), 3, 4, 5, 6], 60], "codigo": "P"}
q = {"ext": "itm", "chave": [[(1, 2), 3, 4, 5, 6, 7], 60], "codigo": "Q"}
r = quase([p, q])
assert len(r) == 1
assert abs(r[0][0] - 6/7) < 1e-9

# 14) ordem de saída: maior similaridade primeiro, depois código
# P: 6 elementos (tupla + 5 ints), Q: 7 elementos (tupla + 6 ints) -> 6/7
# R: 6 ints, S: 7 ints (R subconjunto de S) -> 6/7
# T: 6 ints (1,2,3,4,5,7), S: 7 ints (1,2,3,4,5,6,7) -> intersecção 6, união 7 -> 6/7
# U: 6 ints (1,2,3,4,5,8), S: 7 ints -> intersecção 5, união 8 -> 5/8 = 0.625 não casa
r_item = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 6], 70], "codigo": "R"}
s = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 6, 7], 70], "codigo": "S"}
t = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 7], 70], "codigo": "T"}
u = {"ext": "itm", "chave": [[1, 2, 3, 4, 5, 8], 70], "codigo": "U"}
# Pares válidos com Jaccard >= 0.8:
# (P,Q)=6/7, (R,S)=6/7, (S,T)=6/7
# (P,R): P tem '(1, 2)' e 3,4,5,6; R tem 1,2,3,4,5,6 -> intersecção {3,4,5,6}=4, união=8 -> 0.5 não
# (P,T): similar -> 0.5 não
# (P,U): similar -> 0.5 não
# (R,T): intersecção {1,2,3,4,5}=5, união {1,2,3,4,5,6,7}=7 -> 5/7=0.714 não
# (R,U): intersecção {1,2,3,4,5}=5, união {1,2,3,4,5,6,8}=7 -> 5/7=0.714 não
# (T,U): intersecção {1,2,3,4,5}=5, união {1,2,3,4,5,7,8}=7 -> 5/7=0.714 não
# Ordenado por -similaridade (todos 6/7), depois codigo do primeiro, depois codigo do segundo
# P < Q < R < S < T < U
# Pares: (P,Q), (R,S), (S,T)
r = quase([p, q, r_item, s, t, u])
assert len(r) == 3
assert r[0][1]["codigo"] == "P" and r[0][2]["codigo"] == "Q"
assert r[1][1]["codigo"] == "R" and r[1][2]["codigo"] == "S"
assert r[2][1]["codigo"] == "S" and r[2][2]["codigo"] == "T"

# 15) chave[0] com lista vazia -> 0 efeitos -> filtrado na linha 4
v = {"ext": "itm", "chave": [[], 80], "codigo": "V"}
assert quase([v]) == []

print("CERTO")

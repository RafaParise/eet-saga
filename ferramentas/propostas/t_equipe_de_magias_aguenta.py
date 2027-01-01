from funcao import aguenta

# n=1 (len 1..3): loop roda k=0, resto = sum(vs)/1, vs[0] <= resto sempre verdade (vs[0] == resto)
assert aguenta([10]) == 10
assert aguenta([5, 3]) == 8.0
assert aguenta([7, 2, 1]) == 10.0

# n=2 (len 4..5): k=0 testa vs[0] <= sum(vs)/2; k=1 testa vs[1] <= sum(vs[1:])
# k=0 retorna (vs[0] <= resto)
assert aguenta([10, 10, 10, 10]) == 40.0

# k=0 nao retorna, k=1 retorna (vs[1] <= sum(vs[1:]))
assert aguenta([20, 10, 5, 3, 1]) == 38.0

# limite exato k=0: vs[0] == sum(vs)/2 -> vs[0] == sum(vs[1:])
assert aguenta([10, 5, 3, 2]) == 20.0

# limite -1 k=0: vs[0] < resto, retorna no k=0
assert aguenta([9, 5, 3, 2]) == 19.0

# limite +1 k=0: vs[0] > resto, nao retorna no k=0, retorna no k=1
assert aguenta([11, 5, 3, 2]) == 20.0

# n=3 (len>=6): k=0, k=1, k=2
# k=0 retorna
assert aguenta([20, 10, 10, 10, 10, 10]) == 70.0

# k=1 retorna (vs[0]>sum/3, vs[1]<=sum(vs[1:])/2)
assert aguenta([30, 20, 10, 5, 3, 1]) == 57.0

# k=2 retorna (vs[0]>sum/3, vs[1]>sum(vs[1:])/2, vs[2]<=sum(vs[2:]))
assert aguenta([40, 30, 20, 5, 3, 1]) == 87.0

# limite exato k=1: vs[1] == sum(vs[1:])/2
assert aguenta([40, 19, 10, 5, 3, 1]) == 57.0

# limite exato k=2: vs[2] == sum(vs[2:])
assert aguenta([50, 40, 10, 0, 0, 0]) == 30.0

# ramo final (loop completa): precisa vs[k] > resto para todo k
# k=n-1: vs[n-1] > sum(vs[n-1:]) -> sum(vs[n:]) < 0
assert aguenta([100, 80, 60, -10, -20, -30]) == 180

# lista vazia -> IndexError (vs[0] falha)
try:
    aguenta([])
    assert False, "esperava IndexError"
except IndexError:
    pass

# texto (string) -> TypeError no sorted ou len
try:
    aguenta("abc")
    assert False, "esperava TypeError"
except TypeError:
    pass

print("CERTO")

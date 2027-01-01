from funcao import conta

# Caso comum: modo simples (bit 0x40 desligado)
assert conta(10, 5, 0, [1, 2], [(2, 10), (3, 20)], 100) == (5.0, 83.33333333333333)

# Limite: total // p exato no mx
assert conta(10, 3, 0, [1], [(5, 10)], 15) == (3.0, 30.0)

# Um a menos que o limite mx (total//p > mx, mas mx limita)
assert conta(10, 5, 0, [1], [(3, 10)], 14) == (5.0, 50.0)

# Um a mais que o limite mx
assert conta(10, 3, 0, [1], [(2, 10)], 10) == (3.0, 30.0)

# p == 0 usa mx direto
assert conta(10, 4, 0, [1], [(0, 99)], 100) == (4.0, 396.0)

# p > total usa fs[0][1]; pesos=[1] só usa 1º elemento de fs
assert conta(5, 10, 0, [1], [(10, 5), (20, 999)], 10) == (5.0, 25.0)

# Pesos diferentes
assert conta(10, 5, 0, [2, 1], [(2, 10), (4, 30)], 20) == (5.0, 83.33333333333333)

# div != 1
assert conta(10, 5, 0, [1], [(2, 10)], 100, div=2) == (5.0, 50.0)

# fs vazio: r vazio, zip vazio, soma=0, retorna (0.0, 0.0)
assert conta(10, 5, 0, [1], [], 100) == (0.0, 0.0)

# pesos vazio: ZeroDivisionError em / t
try:
    conta(10, 5, 0, [], [(2, 10)], 100)
    assert False, "esperava ZeroDivisionError"
except ZeroDivisionError:
    pass

# Modo recursivo (bit 0x40 ligado): caso comum
assert conta(10, 3, 0x40, [1, 1], [(2, 10), (3, 20)], 30) == (3.0, 45.0)

# Limite n == mx retorna (0.0, 0.0) — mas verba=1 permite 1 iteração antes de n==mx
assert conta(1, 1, 0x40, [1], [(1, 10)], 10) == (1.0, 10.0)

# p <= verba entra na recursão
assert conta(10, 2, 0x40, [1], [(5, 10)], 20) == (2.0, 20.0)

# p > verba e n == 0 usa fs[0][1] — pesos=[1] só usa 1º fs
assert conta(5, 3, 0x40, [1], [(10, 5), (20, 999)], 10) == (3.0, 15.0)

# verba limitada por mx * max(p)
assert conta(100, 2, 0x40, [1], [(10, 5)], 1000) == (2.0, 10.0)

# memo evita recálculo: mesma verba, n diferente — pesos=[1] só 1º fs
assert conta(10, 3, 0x40, [1], [(3, 7), (4, 11)], 30) == (3.0, 21.0)

print("CERTO")

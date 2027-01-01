from funcao import contraste

# Caso comum: duas cores válidas
assert abs(contraste((255, 255, 255), (0, 0, 0)) - 21.0) < 0.01
assert abs(contraste((128, 128, 128), (128, 128, 128)) - 1.0) < 0.01

# Limite do if em luz(): x <= 10 vs x > 10
# Valor exato 10 (usa branch <= 10)
assert abs(contraste((10, 10, 10), (10, 10, 10)) - 1.0) < 0.01
# Um a menos: 9 (usa branch <= 10)
assert abs(contraste((9, 9, 9), (9, 9, 9)) - 1.0) < 0.01
# Um a mais: 11 (usa branch > 10)
assert abs(contraste((11, 11, 11), (11, 11, 11)) - 1.0) < 0.01

# Limites 0 e 255
assert abs(contraste((0, 0, 0), (0, 0, 0)) - 1.0) < 0.01
assert abs(contraste((255, 255, 255), (255, 255, 255)) - 1.0) < 0.01

# Cores diferentes: preto vs branco (contraste máximo)
assert abs(contraste((0, 0, 0), (255, 255, 255)) - 21.0) < 0.01

# Lista vazia: deve falhar (IndexError ao acessar c[0])
try:
    contraste([], (0, 0, 0))
    assert False, "esperava IndexError"
except IndexError:
    pass

# String: deve falhar (TypeError ao iterar string, depois IndexError)
try:
    contraste("", (0, 0, 0))
    assert False, "esperava erro"
except (TypeError, IndexError):
    pass

# Tupla com 2 elementos: deve falhar (IndexError em v[2])
try:
    contraste((100, 100), (0, 0, 0))
    assert False, "esperava IndexError"
except IndexError:
    pass

print("CERTO")

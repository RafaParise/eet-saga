from funcao import serve

# conduta "bom": filtra rs onde sinal(acoes) nao contem -1
def sinal_bom(x):
    return {x}

assert serve([(1, 0, 'a'), (2, -1, 'b'), (3, 2, 'c')], "bom", {}, sinal_bom) == [(1, 0, 'a'), (3, 2, 'c')]
assert serve([], "bom", {}, sinal_bom) == []
assert serve([(1, -1, 'a')], "bom", {}, sinal_bom) == []
assert serve([(1, 0, 'a')], "bom", {}, sinal_bom) == [(1, 0, 'a')]

# conduta "mau" com -1 no alcance_de: filtra onde -1 in alcance ou 1 not in alcance
def sinal_mau(x):
    return {x}

s = {'a': {1}, 'b': set(), 'c': {-1}}
assert serve([(1, 0, 'a'), (2, -1, 'b'), (3, 2, 'c')], "mau", s, sinal_mau) == [(2, -1, 'b'), (3, 2, 'c')]

# conduta "mau" sem -1 no alcance_de: retorna rs inteiro
s2 = {'a': {1}, 'b': {2}}
assert serve([(1, 0, 'a'), (2, 2, 'b')], "mau", s2, sinal_mau) == [(1, 0, 'a'), (2, 2, 'b')]

# conduta desconhecida: retorna rs inteiro
assert serve([(1, 0, 'a')], "outro", {}, sinal_bom) == [(1, 0, 'a')]

# limites: sinal devolve exatamente -1, 0, 1
def sinal_limite(x):
    return {x}

assert serve([(1, -1, 'a')], "bom", {}, sinal_limite) == []
assert serve([(1, 0, 'a')], "bom", {}, sinal_limite) == [(1, 0, 'a')]
assert serve([(1, 1, 'a')], "bom", {}, sinal_limite) == [(1, 1, 'a')]

# s.get retorna set vazio para destino inexistente
assert serve([(1, 0, 'x')], "mau", {}, sinal_limite) == [(1, 0, 'x')]

# alcance_de combina sinal e s.get
def sinal_combo(x):
    return {x * 2}
s3 = {'a': {5}}
assert serve([(1, 2, 'a')], "mau", s3, sinal_combo) == [(1, 2, 'a')]

print("CERTO")

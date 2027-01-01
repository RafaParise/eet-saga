from funcao import escolher

# Caso comum: vários itens, tipos diferentes, textos diferentes
itens = {
    'a': (0, 'tipo1', None),
    'b': (1, 'tipo2', None),
    'c': (2, 'tipo3', None),
}
textos = {0: 'curto', 1: 'medio', 2: 'longissimo'}
# ordem: c (len 10), a (len 5, 'a' < 'b'), b (len 5)
assert escolher(itens, textos, 3) == ['c', 'a', 'b']

# Limite: quantos = 0
assert escolher(itens, textos, 0) == []

# Limite: quantos maior que disponíveis
assert escolher(itens, textos, 5) == ['c', 'a', 'b']

# Mesmo tipo: pega o primeiro na ordenação (texto mais longo primeiro)
itens2 = {
    'x': (0, 'tipoA', None),
    'y': (1, 'tipoA', None),
    'z': (2, 'tipoB', None),
}
textos2 = {0: 'pequeno', 1: 'grande', 2: 'outro'}
# ordem: x (len 7), y (len 6), z (len 5) -> pega x (tipoA), pula y (tipoA visto), pega z (tipoB)
assert escolher(itens2, textos2, 2) == ['x', 'z']

# Mesmo texto: deve pular o segundo (vistos)
itens3 = {
    'p': (0, 'tipoX', None),
    'q': (1, 'tipoY', None),
}
textos3 = {0: 'igual', 1: 'igual'}
# 'p' vem primeiro na ordenação (chave 'p' < 'q'), 'q' tem mesmo texto -> pula
assert escolher(itens3, textos3, 2) == ['p']

# Tipo já visto + texto já visto combinados
itens4 = {
    'k1': (0, 'T1', None),
    'k2': (1, 'T1', None),
    'k3': (2, 'T2', None),
    'k4': (3, 'T3', None),
}
textos4 = {0: 'txtA', 1: 'txtA', 2: 'txtB', 3: 'txtC'}
# k1: T1, txtA -> pega
# k2: T1 (já visto), txtA (já visto) -> pula
# k3: T2, txtB -> pega
# k4: T3, txtC -> pega
assert escolher(itens4, textos4, 3) == ['k1', 'k3', 'k4']

# Ordem de desempate pela chave quando textos têm mesmo tamanho
itens5 = {
    'm': (0, 'TA', None),
    'n': (1, 'TB', None),
}
textos5 = {0: 'abc', 1: 'def'}  # mesmo tamanho 3
# ordenação: (-3, 'm') < (-3, 'n') -> 'm' vem antes
assert escolher(itens5, textos5, 2) == ['m', 'n']

# Um item só
itens6 = {'solo': (0, 'unico', None)}
textos6 = {0: 'texto'}
assert escolher(itens6, textos6, 1) == ['solo']
assert escolher(itens6, textos6, 0) == []

# itens vazio
assert escolher({}, {}, 3) == []

# quantos = 1 pega só o primeiro da ordenação
itens7 = {
    'primeiro': (0, 'A', None),
    'segundo': (1, 'B', None),
}
textos7 = {0: 'zzz', 1: 'aaa'}  # 'zzz' mais longo
assert escolher(itens7, textos7, 1) == ['primeiro']

print("CERTO")

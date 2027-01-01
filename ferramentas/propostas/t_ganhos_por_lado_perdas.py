from funcao import perdas

# Caso comum: bom18 > mau10 em alguns, mau1 > bom18 em outros
conv1 = {
    "c1": {
        "bom18": {"experiencia": 10, "ouro": 5, "item": 3},
        "mau10": {"experiencia": 8, "ouro": 5, "item": 1},
        "mau1":  {"experiencia": 12, "ouro": 3, "item": 3},
    }
}
assert perdas(conv1) == [
    ("c1", "mau10", {"experiencia": 2, "item": 2}, {}),
    ("c1", "mau1",  {"ouro": 2}, {"experiencia": 2}),
]

# Lista vazia: conv vazio
assert perdas({}) == []

# bom18 vazio: perde vazio, ganha vazio -> nao entra no out
conv2 = {"c2": {"bom18": {}, "mau10": {"ouro": 5}}}
assert perdas(conv2) == []

# Perfis maus ausentes: .get devolve {} -> perde o que tem no bom18
conv3 = {"c3": {"bom18": {"poder": 10}}}
assert perdas(conv3) == [
    ("c3", "mau10", {"poder": 10}, {}),
    ("c3", "mau1",  {"poder": 10}, {}),
]

# Valores iguais no mau10, mas mau1 ausente -> perde no mau1
conv4 = {"c4": {"bom18": {"companheiro": 7}, "mau10": {"companheiro": 7}}}
assert perdas(conv4) == [("c4", "mau1", {"companheiro": 7}, {})]

# Limite exato: bom18=5, mau=4 -> perde 1; bom18=5, mau=5 -> nada; bom18=5, mau=6 -> ganha 1 (so entra se houver perde)
conv5 = {
    "c5": {
        "bom18": {"loja": 5},
        "mau10": {"loja": 4},
        "mau1":  {"loja": 6},
    }
}
assert perdas(conv5) == [("c5", "mau10", {"loja": 1}, {})]

# Chave fora de VALE e ignorada; mau1 ausente -> perde tudo do bom18
conv6 = {"c6": {"bom18": {"experiencia": 10, "outro": 99}, "mau10": {"experiencia": 5, "outro": 1}}}
assert perdas(conv6) == [
    ("c6", "mau10", {"experiencia": 5}, {}),
    ("c6", "mau1",  {"experiencia": 10}, {}),
]

# Apenas ganha no mau10, mas mau1 ausente -> perde no mau1
conv7 = {"c7": {"bom18": {"item": 2}, "mau10": {"item": 5}}}
assert perdas(conv7) == [("c7", "mau1", {"item": 2}, {})]

# Multiplas conversas: mau1 ausente -> perde tudo do bom18 em cada
conv8 = {
    "a": {"bom18": {"ouro": 10}, "mau10": {"ouro": 8}},
    "b": {"bom18": {"poder": 3}, "mau10": {"poder": 3}},
}
assert perdas(conv8) == [
    ("a", "mau10", {"ouro": 2}, {}),
    ("a", "mau1",  {"ouro": 10}, {}),
    ("b", "mau1",  {"poder": 3}, {}),
]

# Testa operador > vs >=: igual nao entra em perde nem ganha (mas mau1 ausente perde)
conv9 = {"c9": {"bom18": {"experiencia": 5}, "mau10": {"experiencia": 5}, "mau1": {"experiencia": 5}}}
assert perdas(conv9) == []

# Testa subtracao: diferenca exata; so entra se houver perde
conv10 = {"c10": {"bom18": {"ouro": 100}, "mau10": {"ouro": 97}, "mau1": {"ouro": 103}}}
assert perdas(conv10) == [("c10", "mau10", {"ouro": 3}, {})]

# Testa get(k, 0) com chave ausente: default 0, nao 1
conv11 = {"c11": {"bom18": {"poder": 10}, "mau10": {}, "mau1": {}}}
assert perdas(conv11) == [
    ("c11", "mau10", {"poder": 10}, {}),
    ("c11", "mau1",  {"poder": 10}, {}),
]

# Testa if perde: so entra quando perde nao vazio
conv12 = {"c12": {"bom18": {"item": 1}, "mau10": {"item": 5}, "mau1": {"item": 10}}}
assert perdas(conv12) == []

# Multiplas chaves VALE: cada uma avaliada separadamente; so entra se houver perde
conv13 = {
    "c13": {
        "bom18": {"experiencia": 10, "ouro": 5, "poder": 3},
        "mau10": {"experiencia": 8, "ouro": 7, "poder": 3},
        "mau1":  {"experiencia": 10, "ouro": 5, "poder": 5},
    }
}
assert perdas(conv13) == [("c13", "mau10", {"experiencia": 2}, {"ouro": 2})]

# Ordem das chaves nao importa: dict comprehension preserva ordem de VALE; mau1 ausente -> perde tudo
conv14 = {"c14": {"bom18": {"loja": 5, "experiencia": 10}, "mau10": {"loja": 3, "experiencia": 8}}}
assert perdas(conv14) == [
    ("c14", "mau10", {"experiencia": 2, "loja": 2}, {}),
    ("c14", "mau1",  {"experiencia": 10, "loja": 5}, {}),
]

# Testa > vs >=: igual nao entra; com >= entraria (ja coberto em conv9)

# Testa > vs <: inverte perde/ganha; so entra se houver perde
conv15 = {"c15": {"bom18": {"experiencia": 10}, "mau10": {"experiencia": 5}, "mau1": {"experiencia": 15}}}
assert perdas(conv15) == [("c15", "mau10", {"experiencia": 5}, {})]

# Testa - vs +: soma em vez de diferenca; so entra se houver perde
conv16 = {"c16": {"bom18": {"ouro": 10}, "mau10": {"ouro": 4}, "mau1": {"ouro": 20}}}
assert perdas(conv16) == [("c16", "mau10", {"ouro": 6}, {})]

# Testa get(k,0) vs get(k,1): chave ausente usa 0, nao 1
conv17 = {"c17": {"bom18": {"poder": 5}, "mau10": {}, "mau1": {}}}
assert perdas(conv17) == [
    ("c17", "mau10", {"poder": 5}, {}),
    ("c17", "mau1",  {"poder": 5}, {}),
]

# Testa > vs <=: igual entra no perde com <=
conv18 = {"c18": {"bom18": {"item": 5}, "mau10": {"item": 5}, "mau1": {"item": 5}}}
assert perdas(conv18) == []

# Multiplos perfis: cada um avaliado independentemente
conv19 = {
    "c19": {
        "bom18": {"experiencia": 10, "ouro": 5},
        "mau10": {"experiencia": 8, "ouro": 7},
        "mau1":  {"experiencia": 12, "ouro": 3},
    }
}
assert perdas(conv19) == [
    ("c19", "mau10", {"experiencia": 2}, {"ouro": 2}),
    ("c19", "mau1",  {"ouro": 2}, {"experiencia": 2}),
]

# Chave so no mau: ganha (mas so entra se houver perde em outra chave)
conv20 = {"c20": {"bom18": {"experiencia": 10}, "mau10": {"experiencia": 8, "ouro": 5}, "mau1": {"experiencia": 10}}}
assert perdas(conv20) == [("c20", "mau10", {"experiencia": 2}, {"ouro": 5})]

print("CERTO")

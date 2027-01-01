from funcao import repetidas

# 1. Entrada vazia
assert repetidas({}) == []

# 2. Um único item (sem duplicatas)
assert repetidas({"a": {"formas": "quadrado", "cores": "vermelho", "ver": {}}}) == []

# 3. Dois itens: mesma forma, cores diferentes -> recolor
assert repetidas({
    "a": {"formas": "circulo", "cores": "azul", "ver": {}},
    "b": {"formas": "circulo", "cores": "vermelho", "ver": {}},
}) == [("recolor", ["a", "b"], [])]

# 4. Dois itens: mesma forma, mesma cor, mesmo ver -> gemea
assert repetidas({
    "a": {"formas": "triangulo", "cores": "verde", "ver": {"tam": 1}},
    "b": {"formas": "triangulo", "cores": "verde", "ver": {"tam": 1}},
}) == [("gemea", ["a", "b"], [])]

# 5. Dois itens: mesma forma, mesma cor, ver diferente -> mesmo-desenho
assert repetidas({
    "a": {"formas": "quadrado", "cores": "amarelo", "ver": {"tam": 1}},
    "b": {"formas": "quadrado", "cores": "amarelo", "ver": {"tam": 2}},
}) == [("mesmo-desenho", ["a", "b"], ["tam"])]

# 6. Três itens: dois gemea + um ver diferente -> gemea e mesmo-desenho
assert repetidas({
    "a": {"formas": "estrela", "cores": "rosa", "ver": {"pontas": 5}},
    "b": {"formas": "estrela", "cores": "rosa", "ver": {"pontas": 5}},
    "c": {"formas": "estrela", "cores": "rosa", "ver": {"pontas": 6}},
}) == [("gemea", ["a", "b"], []), ("mesmo-desenho", ["a", "c"], ["pontas"])]

# 7. Quatro itens: duas cores, cada uma com duas gemea -> recolor + gemea
assert repetidas({
    "a": {"formas": "losango", "cores": "preto", "ver": {"lado": 10}},
    "b": {"formas": "losango", "cores": "preto", "ver": {"lado": 10}},
    "c": {"formas": "losango", "cores": "branco", "ver": {"lado": 10}},
    "d": {"formas": "losango", "cores": "branco", "ver": {"lado": 10}},
}) == [("gemea", ["a", "b"], []), ("gemea", ["c", "d"], []), ("recolor", ["a", "c"], [])]

# 8. Forma com um item só (ignorado) + outra forma com duplicatas
assert repetidas({
    "a": {"formas": "unico", "cores": "cinza", "ver": {}},
    "b": {"formas": "duplo", "cores": "azul", "ver": {"x": 1}},
    "c": {"formas": "duplo", "cores": "azul", "ver": {"x": 1}},
}) == [("gemea", ["b", "c"], [])]

# 9. Mesmo desenho com múltiplas chaves diferentes
assert repetidas({
    "a": {"formas": "hex", "cores": "roxo", "ver": {"a": 1, "b": 2}},
    "b": {"formas": "hex", "cores": "roxo", "ver": {"a": 1, "b": 3}},
}) == [("mesmo-desenho", ["a", "b"], ["b"])]

# 10. Ordem das chaves no ver não importa (json.dumps sort_keys=True)
assert repetidas({
    "a": {"formas": "ordem", "cores": "ciano", "ver": {"z": 1, "y": 2}},
    "b": {"formas": "ordem", "cores": "ciano", "ver": {"y": 2, "z": 1}},
}) == [("gemea", ["a", "b"], [])]

print("CERTO")

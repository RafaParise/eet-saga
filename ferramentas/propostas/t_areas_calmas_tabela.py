from funcao import tabela

def d(r):
    """Converte defaultdict para dict para comparação"""
    return {k: dict(v) for k, v in r.items()}

# Caso comum: linhas com tab e ordem area, tipo, nome
assert d(tabela("area1\tm\tnome1\narea2\tg\tnome2")) == {"area1": {"m": ["nome1"], "g": []}, "area2": {"m": [], "g": ["nome2"]}}

# Caso comum: linhas com espaços e ordem area, tipo, nome
assert d(tabela("area1 m nome1\narea2 g nome2")) == {"area1": {"m": ["nome1"], "g": []}, "area2": {"m": [], "g": ["nome2"]}}

# Ordem invertida: area, nome, tipo (p[1] não é m/g, p[2] é)
assert d(tabela("area1 nome1 m\narea2 nome2 g")) == {"area1": {"m": ["nome1"], "g": []}, "area2": {"m": [], "g": ["nome2"]}}

# Texto vazio
assert d(tabela("")) == {}

# Lista vazia (apenas quebras de linha)
assert d(tabela("\n\n")) == {}

# Linha com menos de 3 partes - ignorada
assert d(tabela("area1 m")) == {}
assert d(tabela("area1")) == {}

# Limite: p[1] == "m" (exato) - entra no if p[1] in "mg"
assert d(tabela("a m n")) == {"a": {"m": ["n"], "g": []}}

# Limite: p[1] == "g" (exato) - entra no if p[1] in "mg"
assert d(tabela("a g n")) == {"a": {"m": [], "g": ["n"]}}

# Limite: p[1] == "mg" (string "mg" está em "mg") - entra no if, mas p[2] vira tipo
# Como "mg" in "mg" é True, usa (p[0], p[1], p[2]) = (a, mg, n), tipo="mg" não passa no if tipo in ("m","g")
assert d(tabela("a mg n")) == {}

# Limite: p[1] == "x" (não está em "mg") - vai para else, usa p[2] como tipo
assert d(tabela("a n m")) == {"a": {"m": ["n"], "g": []}}

# Múltiplas entradas na mesma área
assert d(tabela("a m n1\na m n2\na g n3")) == {"a": {"m": ["n1", "n2"], "g": ["n3"]}}

# Área com maiúsculas - vira lowercase
assert d(tabela("AREA m nome")) == {"area": {"m": ["nome"], "g": []}}

# Tipo inválido (não m nem g) - ignorado
assert d(tabela("a x nome")) == {}
assert d(tabela("a nome x")) == {}

# Nome com espaço (precisa de tab para ter 3 partes)
assert d(tabela("a\tm\tnome com espaco")) == {"a": {"m": ["nome com espaco"], "g": []}}

print("CERTO")

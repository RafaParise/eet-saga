from funcao import caixas

# Caso comum: infobox simples com vários campos
assert caixas("{{infobox\n|nome = João\n|idade = 30\n|cidade = São Paulo\n}}") == [
    {"nome": "João", "idade": "30", "cidade": "São Paulo"}
]

# Texto vazio
assert caixas("") == []

# Texto sem infobox
assert caixas("texto qualquer sem marcação") == []

# Infobox vazio (sem campos)
assert caixas("{{infobox}}") == [{}]

# Infobox com campos vazios (valor vazio após =)
assert caixas("{{infobox\n|nome =\n|idade = \n}}") == [{}]

# Múltiplos infoboxes no mesmo texto
assert caixas("{{infobox|a=1}}{{infobox|b=2}}") == [{"a": "1"}, {"b": "2"}]

# Case insensitive: Infobox, INFOBOX, InFoBoX
assert caixas("{{Infobox|x=1}}") == [{"x": "1"}]
assert caixas("{{INFOBOX|y=2}}") == [{"y": "2"}]

# Chaves aninhadas {{...}} dentro do valor
assert caixas("{{infobox|dado={{valor}}}}") == [{"dado": "{{valor}}"}]

# Colchetes aninhados [[...]] dentro do valor
assert caixas("{{infobox|link=[[página]]}}") == [{"link": "[[página]]"}]

# Campo com = no valor (partition pega só o primeiro)
assert caixas("{{infobox|chave=valor=com=igual}}") == [{"chave": "valor=com=igual"}]

# Espaços extras nas chaves e valores (strip)
assert caixas("{{infobox\n|  nome  =  valor  \n}}") == [{"nome": "valor"}]

# Nível de aninhamento 2: {{...{{...}}...}}
assert caixas("{{infobox|a={{b}}}}") == [{"a": "{{b}}"}]

# Texto antes e depois do infobox
assert caixas("antes {{infobox|x=1}} depois") == [{"x": "1"}]

# Campo sem valor (sem =) é ignorado
assert caixas("{{infobox|semvalor}}") == [{}]

# Valor com pipe dentro de chaves aninhadas
assert caixas("{{infobox|x={{a|b}}}}") == [{"x": "{{a|b}}"}]

print("CERTO")

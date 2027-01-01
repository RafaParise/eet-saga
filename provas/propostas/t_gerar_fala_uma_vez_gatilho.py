from funcao import gatilho

# jeito == "fica": devolve resto direto
assert gatilho({"var": "V", "jeito": "fica", "resto": [("A",)]}) == [("A",)]

# jeito == "vez": resto + (zero,)
assert gatilho({"var": "V", "jeito": "vez", "resto": [("B",)]}) == [("B",), ('Global("V","GLOBAL",0)',)]

# caso comum (jeito outro): resto + aceita + volta + outras
assert gatilho({
    "var": "V", "jeito": "outro", "resto": [("R",)],
    "aceita": "A", "volta": [("V1",)], "outras": ["O1"]
}) == [
    ("R",),
    ('Global("A","GLOBAL",0)',),
    ('Global("V","GLOBAL",0)', "V1"),
    ('Global("V","GLOBAL",0)', 'Global("O1","GLOBAL",1)')
]

# resto vazio
assert gatilho({"var": "V", "jeito": "outro", "resto": [], "aceita": "A", "volta": [], "outras": []}) == [
    ('Global("A","GLOBAL",0)',)
]

# aceita ausente: nao adiciona a clausula aceita
assert gatilho({"var": "V", "jeito": "outro", "resto": [("R",)], "volta": [("V1",)], "outras": ["O1"]}) == [
    ("R",),
    ('Global("V","GLOBAL",0)', "V1"),
    ('Global("V","GLOBAL",0)', 'Global("O1","GLOBAL",1)')
]

# volta vazio: nao adiciona tuplas de volta
assert gatilho({"var": "V", "jeito": "outro", "resto": [("R",)], "aceita": "A", "volta": [], "outras": ["O1"]}) == [
    ("R",),
    ('Global("A","GLOBAL",0)',),
    ('Global("V","GLOBAL",0)', 'Global("O1","GLOBAL",1)')
]

# outras vazio: nao adiciona tuplas de outras
assert gatilho({"var": "V", "jeito": "outro", "resto": [("R",)], "aceita": "A", "volta": [("V1",)], "outras": []}) == [
    ("R",),
    ('Global("A","GLOBAL",0)',),
    ('Global("V","GLOBAL",0)', "V1")
]

# varias em volta e outras
assert gatilho({
    "var": "V", "jeito": "outro", "resto": [],
    "aceita": "A", "volta": [("V1",), ("V2",)], "outras": ["O1", "O2"]
}) == [
    ('Global("A","GLOBAL",0)',),
    ('Global("V","GLOBAL",0)', "V1"),
    ('Global("V","GLOBAL",0)', "V2"),
    ('Global("V","GLOBAL",0)', 'Global("O1","GLOBAL",1)'),
    ('Global("V","GLOBAL",0)', 'Global("O2","GLOBAL",1)')
]

# jeito "vez" com resto vazio
assert gatilho({"var": "V", "jeito": "vez", "resto": []}) == [('Global("V","GLOBAL",0)',)]

print("CERTO")

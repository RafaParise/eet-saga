from funcao import divergencias

# caso comum: kit encontrado na wiki
assert divergencias({"kit": "archer"}, [{"kit": "archer"}]) == []

# kit vazio no jogo e "none" na wiki -> sem divergencia
assert divergencias({"kit": ""}, [{"kit": "none"}]) == []

# kit trueclass no jogo -> sem divergencia
assert divergencias({"kit": "trueclass"}, [{"kit": "trueclass"}]) == []

# kit do jogo nao esta na wiki -> divergencia
assert divergencias({"kit": "unknownkit"}, [{"kit": "archer"}]) == [("kit", "unknownkit", ["archer"])]

# atributo: valor exato na wiki
assert divergencias({"strength": 18}, [{"strength": "18"}]) == []

# atributo: um a menos que o valor da wiki -> divergencia
assert divergencias({"strength": 17}, [{"strength": "18"}]) == [("strength", 17, ["18"])]

# atributo: um a mais que o valor da wiki -> divergencia
assert divergencias({"strength": 19}, [{"strength": "18"}]) == [("strength", 19, ["18"])]

# atributo: dentro do intervalo (exato no limite inferior)
assert divergencias({"strength": 15}, [{"strength": "15-18"}]) == []

# atributo: dentro do intervalo (exato no limite superior)
assert divergencias({"strength": 18}, [{"strength": "15-18"}]) == []

# atributo: um a menos que o limite inferior -> divergencia
assert divergencias({"strength": 14}, [{"strength": "15-18"}]) == [("strength", 14, ["15-18"])]

# atributo: um a mais que o limite superior -> divergencia
assert divergencias({"strength": 19}, [{"strength": "15-18"}]) == [("strength", 19, ["15-18"])]

# alignment: match exato com normalizacao (wiki como lista de strings)
assert divergencias({"alignment": "lawful good"}, [{"alignment": ["Lawful Good"]}]) == []

# alignment: jogo=neutralneutral, wiki=true neutral -> match (wiki replace true->"")
assert divergencias({"alignment": "neutralneutral"}, [{"alignment": ["true neutral"]}]) == []

# class: palavras fora de ordem mas iguais (precisa kit para evitar KeyError)
assert divergencias({"class": "fighter mage", "kit": ""}, [{"class": "mage fighter"}]) == []

# gender/race: match com normalizacao (todos os campos)
g_base = {"gender": "male", "race": "", "class": "", "kit": "", "alignment": "", "strength": 0, "intelligence": 0, "wisdom": 0, "dexterity": 0, "constitution": 0, "charisma": 0}
assert divergencias(g_base, [{"gender": "Male"}]) == []

# versoes vazias -> sem divergencia (continua)
assert divergencias({"kit": "archer", "gender": "", "race": "", "class": "", "alignment": "", "strength": 0, "intelligence": 0, "wisdom": 0, "dexterity": 0, "constitution": 0, "charisma": 0}, []) == []

# campo ausente nas versoes -> sem divergencia (continua)
g_base2 = {"kit": "archer", "gender": "", "race": "", "class": "", "alignment": "", "strength": 0, "intelligence": 0, "wisdom": 0, "dexterity": 0, "constitution": 0, "charisma": 0}
assert divergencias(g_base2, [{"race": "human"}]) == []

print("CERTO")

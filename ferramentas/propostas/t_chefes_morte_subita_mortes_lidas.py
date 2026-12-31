from funcao import mortes_lidas

# Caso comum: gatilhos numéricos, SPRITE_IS_DEAD, NumDead/Dead
textos = [
    b'1 "Boss1"\n2 "Boss2"',
    b'SPRITE_IS_DEAD("Dragon")',
    b'NumDead("Lich")\nNumDeadGT("Golem")\nDead("Wraith")',
]
gatilhos = [1, 2]
assert mortes_lidas(textos, gatilhos) == {"boss1", "boss2", "(", "lich", "golem", "wraith"}

# Lista vazia de textos
assert mortes_lidas([], [1, 2]) == set()

# Texto vazio dentro da lista
assert mortes_lidas([b""], [1]) == set()

# Gatilhos vazios: regex fica vazio, primeira busca não casa nada
assert mortes_lidas([b'1 "X"'], []) == set()

# Limite do gatilho: valor exato, um a menos, um a mais
textos_gat = [b'5 "Exato"\n4 "Menos"\n6 "Mais"']
assert mortes_lidas(textos_gat, [5]) == {"exato"}
assert mortes_lidas(textos_gat, [4]) == {"menos"}
assert mortes_lidas(textos_gat, [6]) == {"mais"}

# SPRITE_IS_DEAD case-insensitive: no roteiro compilado o nome vem colado, sem parentese
assert mortes_lidas([b'xxx SPRITE_IS_DEAD("Abc") yyy'], []) == {"("}
assert mortes_lidas([b'sprite_is_dead("XYZ")'], []) == {"("}

# NumDead, NumDeadGT, NumDeadLT, Dead - cada variante
assert mortes_lidas([b'NumDead("A")'], []) == {"a"}
assert mortes_lidas([b'NumDeadGT("B")'], []) == {"b"}
assert mortes_lidas([b'NumDeadLT("C")'], []) == {"c"}
assert mortes_lidas([b'Dead("D")'], []) == {"d"}

# Nomes com caracteres latinos (decode latin1)
assert mortes_lidas([b'Dead("S\xc3\xa3o")'], []) == {"s\xc3\xa3o"}

# Múltiplas ocorrências no mesmo texto: set remove duplicatas
assert mortes_lidas([b'Dead("X")\nDead("X")'], []) == {"x"}

print("CERTO")

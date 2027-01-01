from funcao import treina, COLUNA

# Caso comum: weapprof.2da típico
# A função adiciona z[1] (2ª coluna dos dados = valor do fighter) quando a coluna da classe tem valor > 0
# guerreiro (fighter, k=1): verifica z[1] > 0, adiciona z[1]
# patrulheiro (ranger, k=2): verifica z[2] > 0, adiciona z[1]
texto_comum = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
10 1 0 0 0 0 0 0 0 0
20 2 0 0 0 0 0 0 0 0
30 0 3 0 0 0 0 0 0 0
"""
assert treina(texto_comum) == {
    "guerreiro": {1, 2}, "patrulheiro": {0}, "paladino": set(),
    "clerigo": set(), "druida": set(), "mago": set(),
    "ladrao": set(), "bardo": set(), "monge": set()
}

# Texto vazio -> IndexError (ls[0] falha)
try:
    treina("")
    assert False, "esperava IndexError"
except IndexError:
    pass

# Apenas 2 linhas (cabeçalho 2DA + colunas) -> IndexError
try:
    treina("2DA V2.0\nfighter ranger")
    assert False, "esperava IndexError"
except IndexError:
    pass

# Linha de colunas sem classes esperadas -> todas vazias
texto_sem_classes = """2DA V2.0
ignorado
foo bar baz
1 0 0 0
"""
assert treina(texto_sem_classes) == {c: set() for c in COLUNA}

# Linha de dados com len(c) <= 4 -> ignorada
texto_linha_curta = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
1 2 3
"""
assert treina(texto_linha_curta) == {c: set() for c in COLUNA}

# Linha onde c[1] não é dígito -> ignorada (c[1] = valor do fighter)
texto_c1_nao_digito = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
10 x 0 0 0 0 0 0 0 0
"""
assert treina(texto_c1_nao_digito) == {c: set() for c in COLUNA}

# Valor exato 0 na coluna da classe -> não entra no set
texto_valor_zero = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
1 0 0 0 0 0 0 0 0 0
"""
assert treina(texto_valor_zero) == {c: set() for c in COLUNA}

# Valor 1 (limite > 0) para guerreiro -> entra, adiciona z[1] (que é 1)
texto_valor_um = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
100 1 0 0 0 0 0 0 0 0
"""
assert treina(texto_valor_um) == {
    "guerreiro": {1}, "patrulheiro": set(), "paladino": set(),
    "clerigo": set(), "druida": set(), "mago": set(),
    "ladrao": set(), "bardo": set(), "monge": set()
}

# Valor 2 (um a mais que o limite) para guerreiro -> entra, adiciona z[1] (que é 2)
texto_valor_dois = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
200 2 0 0 0 0 0 0 0 0
"""
assert treina(texto_valor_dois) == {
    "guerreiro": {2}, "patrulheiro": set(), "paladino": set(),
    "clerigo": set(), "druida": set(), "mago": set(),
    "ladrao": set(), "bardo": set(), "monge": set()
}

# Índice de coluna fora do range (k >= len(z)) -> não entra
texto_coluna_fora = """2DA V2.0
ignorado
fighter ranger
1 1
"""
assert treina(texto_coluna_fora) == {c: set() for c in COLUNA}

# Valor na coluna não é dígito -> não entra
texto_valor_nao_digito = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
1 x 0 0 0 0 0 0 0 0
"""
assert treina(texto_valor_nao_digito) == {c: set() for c in COLUNA}

# Múltiplas linhas de dados para guerreiro -> set com vários valores z[1]
# Para patrulheiro: z[2] > 0 nas linhas 1 e 2 (z[2]=0), linha 3 z[2]=1 -> adiciona z[1]=0
texto_multiplas = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
10 1 0 0 0 0 0 0 0 0
20 1 0 0 0 0 0 0 0 0
30 0 1 0 0 0 0 0 0 0
"""
assert treina(texto_multiplas) == {
    "guerreiro": {1}, "patrulheiro": {0}, "paladino": set(),
    "clerigo": set(), "druida": set(), "mago": set(),
    "ladrao": set(), "bardo": set(), "monge": set()
}

# Classe não está em COLUNA (coluna extra no arquivo) -> ignorada
texto_coluna_extra = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk barbarian
1 1 0 0 0 0 0 0 0 0 0
"""
assert treina(texto_coluna_extra) == {
    "guerreiro": {1}, "patrulheiro": set(), "paladino": set(),
    "clerigo": set(), "druida": set(), "mago": set(),
    "ladrao": set(), "bardo": set(), "monge": set()
}

# Linha de dados com valor negativo na coluna da classe -> não entra (int(z[k]) > 0)
texto_valor_negativo = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
1 -1 0 0 0 0 0 0 0 0
"""
assert treina(texto_valor_negativo) == {c: set() for c in COLUNA}

# Linha de dados com valor vazio na coluna da classe -> não entra (z[k].isdigit() falha)
texto_valor_vazio = """2DA V2.0
ignorado
fighter ranger paladin cleric druid mage thief bard monk
1  0 0 0 0 0 0 0 0 0
"""
assert treina(texto_valor_vazio) == {c: set() for c in COLUNA}

print("CERTO")

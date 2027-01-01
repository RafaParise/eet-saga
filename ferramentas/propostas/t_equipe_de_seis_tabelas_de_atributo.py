from funcao import tabelas_de_atributo

class MockJ:
    def __init__(self, strmod=None, hpconbon=None):
        self._strmod = strmod or {}
        self._hpconbon = hpconbon or {}
    def tab(self, nome):
        return self._strmod if nome == "strmod" else self._hpconbon

# Caso comum: guerreiro
j1 = MockJ(
    strmod={"19": {"TO_HIT": "1", "DAMAGE": "2"}, "20": {"TO_HIT": "2", "DAMAGE": "3"}},
    hpconbon={"19": {"WARRIOR": "4", "OTHER": "2"}, "20": {"WARRIOR": "5", "OTHER": "3"}}
)
f, c = tabelas_de_atributo(j1, True)
assert f == {18: (2, 4), 19: (1, 2), 20: (2, 3)}
assert c == {18: 4, 19: 4, 20: 5}

# Caso comum: não guerreiro
j2 = MockJ(
    strmod={"18": {"TO_HIT": "1", "DAMAGE": "2"}, "19": {"TO_HIT": "2", "DAMAGE": "3"}},
    hpconbon={"19": {"WARRIOR": "4", "OTHER": "2"}, "20": {"WARRIOR": "5", "OTHER": "3"}}
)
f, c = tabelas_de_atributo(j2, False)
assert f == {18: (1, 1), 19: (1, 2), 20: (2, 3)}
assert c == {18: 2, 19: 2, 20: 3}

# Lista vazia: strmod vazio
j3 = MockJ(strmod={}, hpconbon={"19": {"WARRIOR": "4", "OTHER": "2"}})
f, c = tabelas_de_atributo(j3, True)
assert f == {18: (2, 4)}
assert c == {18: 4, 19: 4}

# Lista vazia: hpconbon vazio
j4 = MockJ(strmod={"19": {"TO_HIT": "1", "DAMAGE": "2"}}, hpconbon={})
f, c = tabelas_de_atributo(j4, True)
assert f == {18: (2, 4), 19: (1, 2)}
assert c == {18: 4}

# Limite strmod guerreiro: k=18 (18+0=18 NÃO > 18, fica de fora)
j5 = MockJ(strmod={"18": {"TO_HIT": "9", "DAMAGE": "9"}}, hpconbon={})
f, c = tabelas_de_atributo(j5, True)
assert f == {18: (2, 4)}  # 18 não entra no filtro

# Limite strmod guerreiro: k=19 (19+0=19 > 18, entra)
j6 = MockJ(strmod={"19": {"TO_HIT": "9", "DAMAGE": "9"}}, hpconbon={})
f, c = tabelas_de_atributo(j6, True)
assert f == {18: (2, 4), 19: (9, 9)}

# Limite strmod não guerreiro: k=17 (17+1=18 NÃO > 18, fica de fora)
j7 = MockJ(strmod={"17": {"TO_HIT": "9", "DAMAGE": "9"}}, hpconbon={})
f, c = tabelas_de_atributo(j7, False)
assert f == {18: (1, 1)}  # 17 não entra

# Limite strmod não guerreiro: k=18 (18+1=19 > 18, entra)
j8 = MockJ(strmod={"18": {"TO_HIT": "9", "DAMAGE": "9"}}, hpconbon={})
f, c = tabelas_de_atributo(j8, False)
assert f == {18: (1, 1), 19: (9, 9)}  # chave vira 19

# Limite hpconbon: k=18 (18 NÃO > 18, fica de fora)
j9 = MockJ(strmod={}, hpconbon={"18": {"WARRIOR": "9", "OTHER": "9"}})
f, c = tabelas_de_atributo(j9, True)
assert c == {18: 4}  # 18 não entra

# Limite hpconbon: k=19 (19 > 18, entra)
j10 = MockJ(strmod={}, hpconbon={"19": {"WARRIOR": "9", "OTHER": "9"}})
f, c = tabelas_de_atributo(j10, True)
assert c == {18: 4, 19: 9}

# if guerreiro: usa WARRIOR
j11 = MockJ(strmod={}, hpconbon={"19": {"WARRIOR": "7", "OTHER": "3"}})
f, c = tabelas_de_atributo(j11, True)
assert c == {18: 4, 19: 7}

# if não guerreiro: usa OTHER
j12 = MockJ(strmod={}, hpconbon={"19": {"WARRIOR": "7", "OTHER": "3"}})
f, c = tabelas_de_atributo(j12, False)
assert c == {18: 2, 19: 3}

# Valor exato no dicionário base (18) não duplica
j13 = MockJ(strmod={"19": {"TO_HIT": "1", "DAMAGE": "2"}}, hpconbon={"19": {"WARRIOR": "4", "OTHER": "2"}})
f, c = tabelas_de_atributo(j13, True)
assert 18 in f and 18 in c
assert len(f) == 2 and len(c) == 2

print("CERTO")

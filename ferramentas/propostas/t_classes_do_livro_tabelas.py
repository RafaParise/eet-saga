from funcao import tabelas

class MockLer:
    def __init__(self, kitlist=b"", clastext=b""):
        self._kitlist = kitlist
        self._clastext = clastext
    def ler(self, nome, ext):
        if nome == "kitlist":
            return self._kitlist
        if nome == "clastext":
            return self._clastext
        return b""

# Caso comum: kitlist com entrada válida (classe nova, não em PURAS/SEM_KIT) e clastext preenchendo strref
kitlist_comum = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5 COL6
MYKIT1 NEWKIT1 0 0 100 clabxx01
MYKIT2 NEWKIT2 0 0 200 clabyy01
"""
clastext_comum = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5
CLERIC 0 0 0 1000
THIEF 0 0 0 2000
FIGHTER 0 0 0 3000
RANGER 0 0 0 4000
DRUID 0 0 0 5000
MAGE 0 0 0 6000
SORCERER 0 0 0 7000
PALADIN 0 0 0 8000
BARD 0 0 0 9000
MONK 0 0 0 10000
SHAMAN 0 0 0 11000
NEWKIT1 0 0 0 100
NEWKIT2 0 0 0 200
"""
l = MockLer(kitlist_comum, clastext_comum)
r = tabelas(l)
assert r["CLERIC"] == ("clabpr01", 1000)
assert r["THIEF"] == ("clabth01", 2000)
assert r["FIGHTER"] == ("clabfi01", 3000)
assert r["RANGER"] == ("clabrn01", 4000)
assert r["DRUID"] == ("clabdr01", 5000)
assert r["MAGE"] == ("clabma01", 6000)
assert r["SORCERER"] == ("clabma01", 7000)
assert r["PALADIN"] == ("clabpa01", 8000)
assert r["BARD"] == ("clabba01", 9000)
assert r["MONK"] == ("clabmo01", 10000)
assert r["SHAMAN"] == ("clabsh01", 11000)
assert r["NEWKIT1"] == ("clabxx01", 100)
assert r["NEWKIT2"] == ("clabyy01", 200)

# kitlist vazio (apenas cabeçalho) - não adiciona kits
l = MockLer(b"2DA V1.0\n0\nCOL1 COL2 COL3 COL4 COL5 COL6\n", clastext_comum)
r = tabelas(l)
assert "NEWKIT1" not in r

# kitlist com linha curta (len(w) <= 5) - ignorada
kitlist_curta = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5 COL6
KIT3 NEWKIT3 0 0
"""
l = MockLer(kitlist_curta, clastext_comum)
r = tabelas(l)
assert "KIT3" not in r

# kitlist com w[4] não dígito - ignorada
kitlist_nao_digito = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5 COL6
KIT4 NEWKIT4 0 0 ABC clabzz01
"""
l = MockLer(kitlist_nao_digito, clastext_comum)
r = tabelas(l)
assert "KIT4" not in r

# kitlist com w[1] já em out (classe pura) - ignorada
kitlist_ja_existe = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5 COL6
CLERIC CLERIC 0 0 999 clabxx01
"""
l = MockLer(kitlist_ja_existe, clastext_comum)
r = tabelas(l)
assert r["CLERIC"][0] == "clabpr01"  # tabela original mantida

# kitlist com WILDMAGE - usa LE_OUTRA
kitlist_wildmage = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5 COL6
WM WILDMAGE 0 0 500 clabwm01
"""
l = MockLer(kitlist_wildmage, clastext_comum)
r = tabelas(l)
assert r["WILDMAGE"] == ("clabma01", 500)

# clastext vazio (apenas cabeçalho) - strref fica None para classes puras/SEM_KIT
l = MockLer(kitlist_comum, b"2DA V1.0\n0\nCOL1 COL2 COL3 COL4 COL5\n")
r = tabelas(l)
assert r["CLERIC"][1] is None
assert r["PALADIN"][1] is None

# clastext com linha vazia - ignorada
clastext_vazio = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5

CLERIC 0 0 0 1000
"""
l = MockLer(kitlist_comum, clastext_vazio)
r = tabelas(l)
assert r["CLERIC"][1] == 1000

# clastext com w[0] não em PURAS nem SEM_KIT - ignorada
clastext_outro = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5
OUTRO 0 0 0 9999
CLERIC 0 0 0 1000
"""
l = MockLer(kitlist_comum, clastext_outro)
r = tabelas(l)
assert r["CLERIC"][1] == 1000

# clastext com out[w[0]][1] já preenchido - não sobrescreve
clastext_duplicado = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5
CLERIC 0 0 0 1000
CLERIC 0 0 0 2000
"""
l = MockLer(kitlist_comum, clastext_duplicado)
r = tabelas(l)
assert r["CLERIC"][1] == 1000

# Limite: len(w) == 6 (exato) - processa
kitlist_limite6 = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5 COL6
LIM6 NEWLIM6 0 0 300 clablim01
"""
l = MockLer(kitlist_limite6, clastext_comum)
r = tabelas(l)
assert r["NEWLIM6"] == ("clablim01", 300)

# Limite: len(w) == 5 (um a menos) - não processa
kitlist_limite5 = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5 COL6
LIM5 NEWLIM5 0 0 400
"""
l = MockLer(kitlist_limite5, clastext_comum)
r = tabelas(l)
assert "NEWLIM5" not in r

# Limite: len(w) == 7 (um a mais) - processa
kitlist_limite7 = b"""2DA V1.0
0
COL1 COL2 COL3 COL4 COL5 COL6 COL7
LIM7 NEWLIM7 0 0 500 clablim02 extra
"""
l = MockLer(kitlist_limite7, clastext_comum)
r = tabelas(l)
assert r["NEWLIM7"] == ("clablim02", 500)

print("CERTO")

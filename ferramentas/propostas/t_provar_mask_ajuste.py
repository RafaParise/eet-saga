from funcao import ajuste

def ler_mock(nome, tipo):
    if nome == "skillrac":
        return b"""2DA V1.0
LABEL
FIND_TRAPS
HUMAN 10
ELF 15
HALF_ELF 12
DWARF 5
HALFLING 20
GNOME 8
HALFORC 3"""
    if nome == "skilldex":
        return b"""2DA V1.0
LABEL
FIND_TRAPS
3 0
4 0
5 0
6 0
7 0
8 0
9 0
10 0
11 0
12 0
13 0
14 0
15 5
16 10
17 15
18 20
19 25
20 30
21 35
22 40
23 45
24 50
25 55"""
    return b""

# Caso comum: HUMAN (raca 1) + DEX 15 = 10 + 5 = 15
ficha = bytearray(627)
ficha[0x272] = 1  # HUMAN
ficha[0x23C] = 15
assert ajuste(ficha, ler_mock) == 15

# ELF (raca 2) + DEX 16 = 15 + 10 = 25
ficha[0x272] = 2
ficha[0x23C] = 16
assert ajuste(ficha, ler_mock) == 25

# HALF_ELF (raca 3) + DEX 17 = 12 + 15 = 27
ficha[0x272] = 3
ficha[0x23C] = 17
assert ajuste(ficha, ler_mock) == 27

# DWARF (raca 4) + DEX 18 = 5 + 20 = 25
ficha[0x272] = 4
ficha[0x23C] = 18
assert ajuste(ficha, ler_mock) == 25

# HALFLING (raca 5) + DEX 19 = 20 + 25 = 45
ficha[0x272] = 5
ficha[0x23C] = 19
assert ajuste(ficha, ler_mock) == 45

# GNOME (raca 6) + DEX 20 = 8 + 30 = 38
ficha[0x272] = 6
ficha[0x23C] = 20
assert ajuste(ficha, ler_mock) == 38

# HALFORC (raca 7) + DEX 21 = 3 + 35 = 38
ficha[0x272] = 7
ficha[0x23C] = 21
assert ajuste(ficha, ler_mock) == 38

# Limite inferior raca: 1 (HUMAN) - ja testado acima
# Limite superior raca: 7 (HALFORC) - ja testado acima

# DEX limite inferior da tabela: 3 -> bonus 0
ficha[0x272] = 1
ficha[0x23C] = 3
assert ajuste(ficha, ler_mock) == 10

# DEX limite superior da tabela: 25 -> bonus 55
ficha[0x23C] = 25
assert ajuste(ficha, ler_mock) == 65

# DEX fora da tabela (abaixo): 2 -> StopIteration
ficha[0x23C] = 2
try:
    ajuste(ficha, ler_mock)
    assert False, "deveria levantar StopIteration"
except StopIteration:
    pass

# DEX fora da tabela (acima): 26 -> StopIteration
ficha[0x23C] = 26
try:
    ajuste(ficha, ler_mock)
    assert False, "deveria levantar StopIteration"
except StopIteration:
    pass

# Raca invalida: 0 -> index -1 pega HALFORC (comportamento Python), nao IndexError
ficha[0x272] = 0
ficha[0x23C] = 15
assert ajuste(ficha, ler_mock) == 3 + 5  # HALFORC (3) + DEX 15 (5) = 8

# Raca invalida: 8 -> IndexError na tupla (indice 7 fora do range 0-6)
ficha[0x272] = 8
try:
    ajuste(ficha, ler_mock)
    assert False, "deveria levantar IndexError"
except IndexError:
    pass

# 2DA skillrac vazio -> StopIteration
def ler_vazio(nome, tipo):
    return b""
ficha[0x272] = 1
ficha[0x23C] = 15
try:
    ajuste(ficha, ler_vazio)
    assert False, "deveria levantar StopIteration"
except StopIteration:
    pass

# 2DA skilldex sem coluna FIND_TRAPS -> ValueError no index
def ler_sem_coluna(nome, tipo):
    if nome == "skillrac":
        return b"""2DA V1.0
LABEL OUTRA_COLUNA
TYPE INT
HUMAN 10"""
    return b"""2DA V1.0
LABEL FIND_TRAPS
TYPE INT
15 5"""
try:
    ajuste(ficha, ler_sem_coluna)
    assert False, "deveria levantar ValueError"
except ValueError:
    pass

print("CERTO")

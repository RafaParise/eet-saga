from funcao import ler_ordens

# Caso comum: múltiplos blocos com ordens variadas
ordens, sairam = ler_ordens([
    "ordem entra A",
    "ordem dois B",
    "ordem vaivem C",
    "ordem sai D",
    "saiu E",
    "bloco0",
    "ordem entra F",
    "saiu G",
], 2)
assert ordens == [[("entra", ["A"], 0), ("dois", ["B"], 0), ("vaivem", ["C"], 0), ("sai", ["D"], 0)], [("entra", ["F"], 0)]]
assert sairam == {0: {"e"}, 1: {"g"}}

# Lista vazia
ordens, sairam = ler_ordens([], 3)
assert ordens == [[], [], []]
assert sairam == {}

# blocos = 0
ordens, sairam = ler_ordens(["ordem entra X"], 0)
assert ordens == []
assert sairam == {}

# Limite b < blocos: b == blocos - 1 (último bloco válido processa ordem)
ordens, sairam = ler_ordens(["ordem entra X"], 1)
assert ordens == [[("entra", ["X"], 0)]]
assert sairam == {}

# Limite b < blocos: b == blocos (não processa ordem)
ordens, sairam = ler_ordens(["bloco0", "ordem entra X"], 1)
assert ordens == [[]]
assert sairam == {}

# Cada tipo de ordem
ordens, sairam = ler_ordens(["ordem entra A", "ordem dois B", "ordem vaivem C", "ordem sai D"], 1)
assert ordens[0][0][0] == "entra"
assert ordens[0][1][0] == "dois"
assert ordens[0][2][0] == "vaivem"
assert ordens[0][3][0] == "sai"

# "ordem sai" também remove de sairam
ordens, sairam = ler_ordens(["saiu X", "ordem sai X"], 1)
assert sairam == {0: set()}

# "saiu" adiciona ao sairam (lowercase)
ordens, sairam = ler_ordens(["saiu NOME"], 1)
assert sairam == {0: {"nome"}}

# "blocoN" muda bloco atual (b = N + 1)
ordens, sairam = ler_ordens(["bloco0", "ordem entra A", "bloco1", "ordem entra B"], 3)
assert ordens == [[], [("entra", ["A"], 0)], [("entra", ["B"], 0)]]

# bloco fora de range não quebra, apenas ignora ordens subsequentes
ordens, sairam = ler_ordens(["bloco5", "ordem entra X"], 2)
assert ordens == [[], []]
assert sairam == {}

# Linhas que não casam são ignoradas
ordens, sairam = ler_ordens(["lixo", "ordem entra A", "mais lixo"], 1)
assert ordens == [[("entra", ["A"], 0)]]
assert sairam == {}

print("CERTO")

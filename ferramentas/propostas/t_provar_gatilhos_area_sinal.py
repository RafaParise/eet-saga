from funcao import sinal

# Caso comum: match válido, k[1] == area, prep diferente -> retorna tupla
resp = [(None, ['30OB x OB 42 "MYAREAGLOBAL"'])]
prep = {("GLOBAL", "AR0100"): 0}
assert sinal(resp, prep, "AR0100") == ("GLOBAL", "AR0100", 42)

# Caso comum: match válido, k[1] == GLOBAL, prep diferente -> retorna tupla
resp = [(None, ['30OB x OB -7 "GLOBALTEST"'])]
prep = {("TEST", "GLOBAL"): 0}
assert sinal(resp, prep, "AR0100") == ("TEST", "GLOBAL", -7)

# Lista vazia -> None
assert sinal([], {}, "AR0100") is None

# Ações vazias -> None
assert sinal([(None, [])], {}, "AR0100") is None

# Texto sem match do regex -> None
resp = [(None, ['texto qualquer'])]
assert sinal(resp, {}, "AR0100") is None

# Match mas len(m[2]) == 6 (limite) -> None
resp = [(None, ['30OB x OB 1 "MYAREA"'])]
assert sinal(resp, {}, "AR0100") is None

# Match com len(m[2]) == 7 (um a mais que limite) -> processa
resp = [(None, ['30OB x OB 5 "MYAREAA"'])]
prep = {("A", "AR0100"): 0}
assert sinal(resp, prep, "AR0100") == ("A", "AR0100", 5)

# k[1] não está em ("GLOBAL", area.upper()) -> None
resp = [(None, ['30OB x OB 9 "LOCALVAR"'])]
prep = {("AR", "LOCALV"): 0}
assert sinal(resp, prep, "AR0100") is None

# k[1] == area.upper() mas prep.get(k, 0) == int(m[1]) (igual) -> None
resp = [(None, ['30OB x OB 10 "MYAREAGLOBAL"'])]
prep = {("GLOBAL", "AR0100"): 10}
assert sinal(resp, prep, "AR0100") is None

# k[1] == GLOBAL mas prep.get(k, 0) == int(m[1]) (igual) -> None
resp = [(None, ['30OB x OB -3 "GLOBALTEST"'])]
prep = {("TEST", "GLOBAL"): -3}
assert sinal(resp, prep, "AR0100") is None

# prep.get(k, 0) default 0, valor diferente -> retorna (testa default)
resp = [(None, ['30OB x OB 99 "MYAREAGLOBAL"'])]
prep = {}
assert sinal(resp, prep, "AR0100") == ("GLOBAL", "AR0100", 99)

# Vários itens: primeiro não passa, segundo passa
resp = [(None, ['30OB x OB 1 "MYAREA"']), (None, ['30OB x OB 88 "MYAREAGLOBAL"'])]
prep = {("GLOBAL", "AR0100"): 0}
assert sinal(resp, prep, "AR0100") == ("GLOBAL", "AR0100", 88)

# Valor negativo no limite (um a menos/um a mais da comparação de igualdade)
resp = [(None, ['30OB x OB -1 "MYAREAGLOBAL"'])]
prep = {("GLOBAL", "AR0100"): 0}
assert sinal(resp, prep, "AR0100") == ("GLOBAL", "AR0100", -1)

# Area diferente: MYAREA vira area.upper(), k[1] bate com area
resp = [(None, ['30OB x OB 7 "MYAREAGLOBAL"'])]
prep = {("GLOBAL", "OUTRA"): 0}
assert sinal(resp, prep, "OUTRA") == ("GLOBAL", "OUTRA", 7)

print("CERTO")

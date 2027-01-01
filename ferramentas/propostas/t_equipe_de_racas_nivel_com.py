from funcao import nivel_com


class MockJ:
    def __init__(self, tabela):
        self._tabela = tabela

    def tab(self, nome):
        return self._tabela


xp_simples = {
    "1": "0",
    "2": "1000",
    "3": "3000",
    "4": "6000",
    "5": "10000",
    "6": "15000",
}
j = MockJ({"guerreiro": xp_simples})

# parte == 100: retorna nivel direto
assert nivel_com(j, "guerreiro", 3, 100) == 3

# caso comum: parte 50 no nivel 1 -> xp = (0 + 1000)/2 * 50/100 = 250 -> nivel 1 (1000 > 250)
assert nivel_com(j, "guerreiro", 1, 50) == 1

# parte 50 no nivel 2 -> xp = (1000 + 3000)/2 * 50/100 = 1000 -> nivel 2 (3000 > 1000)
assert nivel_com(j, "guerreiro", 2, 50) == 2

# parte 50 no nivel 3 -> xp = (3000 + 6000)/2 * 50/100 = 2250 -> nivel 2 (3000 > 2250, mas 1000 <= 2250)
assert nivel_com(j, "guerreiro", 3, 50) == 2

# parte 50 no nivel 4 -> xp = (6000 + 10000)/2 * 50/100 = 4000 -> nivel 3 (6000 > 4000, 3000 <= 4000)
assert nivel_com(j, "guerreiro", 4, 50) == 3

# parte 50 no nivel 5 -> xp = (10000 + 15000)/2 * 50/100 = 6250 -> nivel 4 (10000 > 6250, 6000 <= 6250)
assert nivel_com(j, "guerreiro", 5, 50) == 4

# limite: parte 0 -> xp = 0 -> nivel 1 (primeiro xp > 0 e 1000 > 0)
assert nivel_com(j, "guerreiro", 1, 0) == 1

# limite: parte 99 no nivel 1 -> xp = 500 * 0.99 = 495 -> nivel 1
assert nivel_com(j, "guerreiro", 1, 99) == 1

# limite: parte 99 no nivel 2 -> xp = 2000 * 0.99 = 1980 -> nivel 2 (3000 > 1980)
assert nivel_com(j, "guerreiro", 2, 99) == 2

# limite: parte 1 no nivel 5 -> xp = 12500 * 0.01 = 125 -> nivel 1
assert nivel_com(j, "guerreiro", 5, 1) == 1

# tabela com repeticao no fim (simula fim da tabela): nivel 6 repete 15000
xp_com_fim = {**xp_simples, "6": "15000", "7": "15000"}
j_fim = MockJ({"mago": xp_com_fim})

# parte 50 no nivel 6 (ultimo valido) -> xp = (15000 + 15000)/2 * 50/100 = 7500
# while: n=1 (0<1000<=7500), n=2 (1000<3000<=7500), n=3 (3000<6000<=7500), n=4 (6000<10000<=7500 falso)
# retorna n=4
assert nivel_com(j_fim, "mago", 6, 50) == 4

# parte 100 no nivel 6 -> retorna 6 direto (nao entra no while)
assert nivel_com(j_fim, "mago", 6, 100) == 6

# classe inexistente -> KeyError (comportamento atual)
try:
    nivel_com(j, "inexistente", 1, 50)
    assert False, "esperava KeyError"
except KeyError:
    pass

# nivel inexistente na tabela -> KeyError
try:
    nivel_com(j, "guerreiro", 99, 50)
    assert False, "esperava KeyError"
except KeyError:
    pass

print("CERTO")

from funcao import copias

# Caso comum: mago copia de mago aprendido, tempo igual (mesmo nome)
nomes = {1: ("Fireball", 1), 2: ("Fireball", 1)}
tempo = {1: 10, 2: 10}
muda = {1: (10, "Fireball+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {2: (10, "Fireball+")}

# Caso comum: sacerdote copia de sacerdote aprendido, tempo igual
nomes = {1: ("Cure", 2), 2: ("Cure", 2)}
tempo = {1: 5, 2: 5}
muda = {1: (5, "Cure+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {2: (5, "Cure+")}

# Cruzamento de classe: mago copia de sacerdote (tipo oposto 3-2=1), mesmo nome
nomes = {1: ("Bless", 2), 2: ("Bless", 1)}
tempo = {1: 3, 2: 3}
muda = {1: (3, "Bless+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {2: (3, "Bless+")}

# Cruzamento de classe: sacerdote copia de mago (tipo oposto 3-1=2), mesmo nome
nomes = {1: ("Shield", 1), 2: ("Shield", 2)}
tempo = {1: 7, 2: 7}
muda = {1: (7, "Shield+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {2: (7, "Shield+")}

# Lista vazias: nada para copiar
assert copias({}, {}, {}, set()) == {}

# aprende vazio: sem referencia, nada copiado
nomes = {1: ("Fireball", 1)}
tempo = {1: 10}
muda = {1: (10, "Fireball+")}
aprende = set()
assert copias(nomes, tempo, muda, aprende) == {}

# nomes vazio (aprende tambem vazio para evitar KeyError)
assert copias({}, {}, {}, set()) == {}

# tempo vazio
assert copias({1: ("Fireball", 1)}, {}, {1: (10, "x")}, {1}) == {}

# muda vazio
assert copias({1: ("Fireball", 1)}, {1: 10}, {}, {1}) == {}

# Limite: tempo[a] == muda[p][0] (igual passa)
nomes = {1: ("Fireball", 1), 2: ("Fireball", 1)}
tempo = {1: 10, 2: 10}
muda = {1: (10, "Fireball+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {2: (10, "Fireball+")}

# Limite: tempo[a] = muda[p][0] - 1 (um a menos, nao copia)
nomes = {1: ("Fireball", 1), 2: ("Fireball", 1)}
tempo = {1: 10, 2: 9}
muda = {1: (10, "Fireball+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {}

# Limite: tempo[a] = muda[p][0] + 1 (um a mais, nao copia)
nomes = {1: ("Fireball", 1), 2: ("Fireball", 1)}
tempo = {1: 10, 2: 11}
muda = {1: (10, "Fireball+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {}

# If: a in aprende -> continua (ja aprendido, nao copia)
nomes = {1: ("Fireball", 1), 2: ("Fireball", 1)}
tempo = {1: 10, 2: 10}
muda = {1: (10, "Fireball+")}
aprende = {1, 2}
assert copias(nomes, tempo, muda, aprende) == {}

# If: tipo not in (1, 2) -> continua (tipo invalido)
nomes = {1: ("Fireball", 1), 2: ("Fireball", 3)}
tempo = {1: 10, 2: 10}
muda = {1: (10, "Fireball+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {}

# If: nome not in ref -> continua (sem referencia desse nome)
nomes = {1: ("Fireball", 1), 2: ("Lightning", 1)}
tempo = {1: 10, 2: 10}
muda = {1: (10, "Fireball+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {}

# If: p in muda falso -> nao entra no if interno
nomes = {1: ("Fireball", 1), 2: ("Fireball", 1)}
tempo = {1: 10, 2: 10}
muda = {}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {}

# If: tempo[a] == muda[p][0] falso -> nao copia
nomes = {1: ("Fireball", 1), 2: ("Fireball", 1)}
tempo = {1: 10, 2: 5}
muda = {1: (10, "Fireball+")}
aprende = {1}
assert copias(nomes, tempo, muda, aprende) == {}

# Prioridade: mesmo tipo antes do oposto
nomes = {1: ("Fireball", 1), 2: ("Fireball", 1), 3: ("Fireball", 2)}
tempo = {1: 10, 2: 10, 3: 10}
muda = {1: (10, "Fireball+"), 3: (10, "Fireball++")}
aprende = {1, 3}
assert copias(nomes, tempo, muda, aprende) == {2: (10, "Fireball+")}

print("CERTO")

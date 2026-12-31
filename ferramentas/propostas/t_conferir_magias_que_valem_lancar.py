from funcao import lancar

# Caso comum: estado vazio, magia com uma parte
estado = {}
m = {"tira": set(), "barra": {"fogo": {"agua"}}, "partes": {"fogo": {1: (10, 2)}}}
assert lancar(estado, "bola", m) == {("bola", "fogo"): ({1: 10}, {"agua"})}

# Nome ja existe nos recursos barrados do estado -> retorna estado inalterado
estado = {("mae", "fogo"): ({1: 5}, {"bola"})}
m = {"tira": set(), "barra": {"fogo": {"agua"}}, "partes": {"fogo": {1: (10, 2)}}}
assert lancar(estado, "bola", m) == estado

# Lista tira vazia -> nao remove nada
estado = {("mae", "fogo"): ({1: 5}, set()), ("mae", "agua"): ({2: 3}, set())}
m = {"tira": set(), "barra": {"terra": {"ar"}}, "partes": {"terra": {3: (7, 1)}}}
assert lancar(estado, "nova", m) == {
    ("mae", "fogo"): ({1: 5}, set()),
    ("mae", "agua"): ({2: 3}, set()),
    ("nova", "terra"): ({3: 7}, {"ar"}),
}

# Recurso em tira -> remove do estado
estado = {("mae", "fogo"): ({1: 5}, set()), ("mae", "agua"): ({2: 3}, set())}
m = {"tira": {"fogo"}, "barra": {"terra": {"ar"}}, "partes": {"terra": {3: (7, 1)}}}
assert lancar(estado, "nova", m) == {
    ("mae", "agua"): ({2: 3}, set()),
    ("nova", "terra"): ({3: 7}, {"ar"}),
}

# Recurso ja barrado em fica -> nao adiciona parte
estado = {("mae", "fogo"): ({1: 5}, {"agua"})}
m = {"tira": set(), "barra": {"fogo": {"terra"}, "agua": {"ar"}}, "partes": {"fogo": {1: (10, 2)}, "agua": {2: (3, 4)}}}
assert lancar(estado, "nova", m) == {
    ("mae", "fogo"): ({1: 5}, {"agua"}),
    ("nova", "fogo"): ({1: 10}, {"terra"}),
}

# Multiplas partes, algumas barradas, outras nao
estado = {("mae", "fogo"): ({1: 5}, {"agua"})}
m = {"tira": set(), "barra": {"fogo": {"terra"}, "agua": {"ar"}, "terra": {"fogo"}}, "partes": {"fogo": {1: (10, 2)}, "agua": {2: (3, 4)}, "terra": {3: (7, 1)}}}
assert lancar(estado, "nova", m) == {
    ("mae", "fogo"): ({1: 5}, {"agua"}),
    ("nova", "fogo"): ({1: 10}, {"terra"}),
    ("nova", "terra"): ({3: 7}, {"fogo"}),
}

# Parte com multiplos opcodes
estado = {}
m = {"tira": set(), "barra": {"fogo": {"agua"}}, "partes": {"fogo": {1: (10, 2), 2: (20, 3)}}}
assert lancar(estado, "bola", m) == {("bola", "fogo"): ({1: 10, 2: 20}, {"agua"})}

# Estado vazio, tira vazio, partes vazio -> retorna vazio
estado = {}
m = {"tira": set(), "barra": {}, "partes": {}}
assert lancar(estado, "bola", m) == {}

# Nome string vazia nao esta nos barrados -> processa normalmente
estado = {}
m = {"tira": set(), "barra": {"fogo": {"agua"}}, "partes": {"fogo": {1: (10, 2)}}}
assert lancar(estado, "", m) == {("", "fogo"): ({1: 10}, {"agua"})}

# Recurso string vazia em partes
estado = {}
m = {"tira": set(), "barra": {"": {"agua"}}, "partes": {"": {1: (10, 2)}}}
assert lancar(estado, "bola", m) == {("bola", ""): ({1: 10}, {"agua"})}

# Tira com recurso que nao existe -> ignora
estado = {("mae", "fogo"): ({1: 5}, set())}
m = {"tira": {"agua"}, "barra": {"terra": {"ar"}}, "partes": {"terra": {3: (7, 1)}}}
assert lancar(estado, "nova", m) == {
    ("mae", "fogo"): ({1: 5}, set()),
    ("nova", "terra"): ({3: 7}, {"ar"}),
}

# Barra com recurso que nao existe em partes -> ignora (nao adiciona chave)
estado = {}
m = {"tira": set(), "barra": {"fogo": {"agua"}, "agua": {"ar"}}, "partes": {"fogo": {1: (10, 2)}}}
assert lancar(estado, "bola", m) == {("bola", "fogo"): ({1: 10}, {"agua"})}

# Valor exato no opcode (limite 0)
estado = {}
m = {"tira": set(), "barra": {"fogo": {"agua"}}, "partes": {"fogo": {0: (0, 0)}}}
assert lancar(estado, "bola", m) == {("bola", "fogo"): ({0: 0}, {"agua"})}

# Opcode negativo
estado = {}
m = {"tira": set(), "barra": {"fogo": {"agua"}}, "partes": {"fogo": {-1: (-5, 2)}}}
assert lancar(estado, "bola", m) == {("bola", "fogo"): ({-1: -5}, {"agua"})}

# Nome ja existe nos barrados (outro recurso)
estado = {("mae", "agua"): ({2: 3}, {"bola"})}
m = {"tira": set(), "barra": {"fogo": {"terra"}}, "partes": {"fogo": {1: (10, 2)}}}
assert lancar(estado, "bola", m) == estado

print("CERTO")

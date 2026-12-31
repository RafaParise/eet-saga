from funcao import rumo

# Caso comum: joinparty() -> {"vem"}
assert rumo([], ("a", "b", "c", "JoinParty()", "nome", 0)) == {"vem"}

# Caso comum: escapearea -> {"vai"}
assert rumo([], ("a", "b", "c", "EscapeArea", "nome", 0)) == {"vai"}

# Caso comum: escapearea em minusculas
assert rumo([], ("a", "b", "c", "escapearea", "nome", 0)) == {"vai"}

# Texto vazio na acao -> nao entra nos ifs, vai para validacao de fundo/indice/nome
assert rumo([], ("a", "b", "c", "", "nome", 0)) == set()

# Lista estados vazia com indice valido mas fundo > 0 -> recursao em lista vazia retorna set()
estados_vazio = []
assert rumo(estados_vazio, ("a", "b", "c", "outro", "nome", 0), "nome", 1) == set()

# Limite: fundo = 0 -> retorna set() (fundo falsy)
assert rumo([], ("a", "b", "c", "outro", "nome", 0), "nome", 0) == set()

# Limite: fundo = 1 (um a mais que 0) -> prossegue se indice e nome ok
# estados[0] precisa ter pelo menos 3 elementos, onde [2] e a lista de filhos
estados_simples = [[None, None, []]]
assert rumo(estados_simples, ("a", "b", "c", "outro", "nome", 0), "nome", 1) == set()

# Limite: indice t[5] = -1 (um a menos que 0) -> fora dos limites -> set()
assert rumo([[]], ("a", "b", "c", "outro", "nome", -1), "nome", 1) == set()

# Limite: indice t[5] = len(estados) (um a mais que o maximo valido) -> fora dos limites -> set()
assert rumo([[]], ("a", "b", "c", "outro", "nome", 1), "nome", 1) == set()

# Limite: indice t[5] = 0 (valor exato valido) com nome diferente -> set()
# estados[0] precisa ter estrutura valida
assert rumo([[None, None, []]], ("a", "b", "c", "outro", "outro_nome", 0), "nome", 1) == set()

# Limite: indice t[5] = 0 (valor exato valido) com nome igual -> recursao
estados_com_filho = [[None, None, [("x", "y", "z", "JoinParty()", "nome", 0)]]]
assert rumo(estados_com_filho, ("a", "b", "c", "outro", "nome", 0), "nome", 2) == {"vem"}

# Nome com caixa diferente -> lower() iguala
assert rumo([[None, None, []]], ("a", "b", "c", "outro", "NOME", 0), "nome", 1) == set()

# Recursao multipla: uniao de varios filhos
estados_multi = [[None, None, [
    ("x", "y", "z", "JoinParty()", "nome", 0),
    ("x", "y", "z", "EscapeArea", "nome", 0)
]]]
assert rumo(estados_multi, ("a", "b", "c", "outro", "nome", 0), "nome", 2) == {"vem", "vai"}

# Fundo decrementa a cada nivel: fundo=1 so permite um nivel de recursao
estados_dois_niveis = [[None, None, [
    ("x", "y", "z", "outro", "nome", 1)
]], [None, None, [
    ("x", "y", "z", "JoinParty()", "nome", 0)
]]]
# fundo=1: primeiro nivel ok, segundo nivel fundo=0 -> set()
assert rumo(estados_dois_niveis, ("a", "b", "c", "outro", "nome", 0), "nome", 1) == set()

# fundo=2 permite dois niveis
assert rumo(estados_dois_niveis, ("a", "b", "c", "outro", "nome", 0), "nome", 2) == {"vem"}

print("CERTO")

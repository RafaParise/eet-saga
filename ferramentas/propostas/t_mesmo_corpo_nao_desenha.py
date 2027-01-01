from funcao import nao_desenha

# Caso comum: monster com armas e bams
ini = {"resref": "abc", "tipo": "monster"}
bams = ["abcg1x", "abcg1y"]
armas = [(1, "x"), (2, "y"), (3, "z")]
assert nao_desenha(ini, bams, armas) == ["z"]

# Monster: lista vazia de bams
ini = {"resref": "abc", "tipo": "monster"}
bams = []
armas = [(1, "x")]
assert nao_desenha(ini, bams, armas) == ["x"]

# Monster: lista vazia de armas
ini = {"resref": "abc", "tipo": "monster"}
bams = ["abcg1x"]
armas = []
assert nao_desenha(ini, bams, armas) == []

# Monster: codigo vazio (falsy) é ignorado
ini = {"resref": "abc", "tipo": "monster"}
bams = []
armas = [(1, ""), (2, "x")]
assert nao_desenha(ini, bams, armas) == ["x"]

# Monster: limite do resref - bam exatamente igual ao resref (sufixo vazio)
ini = {"resref": "abc", "tipo": "monster"}
bams = ["abc"]
armas = [(1, "x")]
assert nao_desenha(ini, bams, armas) == ["x"]

# Monster: bam com prefixo diferente não entra no resto
ini = {"resref": "abc", "tipo": "monster"}
bams = ["xyzg1x"]
armas = [(1, "x")]
assert nao_desenha(ini, bams, armas) == ["x"]

# Não-monster: caso comum com tipo em ATIRA e sem "a4"
ini = {"resref": "abc", "tipo": "humanoid"}
bams = ["abcxyz"]
armas = [(15, "espada"), (18, "arco"), (27, "cajado")]
assert nao_desenha(ini, bams, armas) == ["arco", "cajado", "espada"]

# Não-monster: tipo fora de ATIRA não entra
ini = {"resref": "abc", "tipo": "humanoid"}
bams = ["abcxyz"]
armas = [(14, "a"), (15, "b"), (16, "c"), (17, "d"), (18, "e"), (19, "f"), (26, "g"), (27, "h"), (28, "i")]
assert nao_desenha(ini, bams, armas) == ["b", "e", "h"]

# Não-monster: "a4" no resto bloqueia todos
ini = {"resref": "abc", "tipo": "humanoid"}
bams = ["abca4"]
armas = [(15, "x"), (18, "y")]
assert nao_desenha(ini, bams, armas) == []

# Não-monster: lista vazia de bams (sem "a4")
ini = {"resref": "abc", "tipo": "humanoid"}
bams = []
armas = [(15, "x")]
assert nao_desenha(ini, bams, armas) == ["x"]

# Não-monster: lista vazia de armas
ini = {"resref": "abc", "tipo": "humanoid"}
bams = ["abcxyz"]
armas = []
assert nao_desenha(ini, bams, armas) == []

# Limite: tipo 15 (mínimo de ATIRA) entra
ini = {"resref": "abc", "tipo": "humanoid"}
bams = ["abcxyz"]
armas = [(15, "min")]
assert nao_desenha(ini, bams, armas) == ["min"]

# Limite: tipo 27 (máximo de ATIRA) entra
ini = {"resref": "abc", "tipo": "humanoid"}
bams = ["abcxyz"]
armas = [(27, "max")]
assert nao_desenha(ini, bams, armas) == ["max"]

# Limite: tipo 14 (um a menos que mínimo) não entra
ini = {"resref": "abc", "tipo": "humanoid"}
bams = ["abcxyz"]
armas = [(14, "fora")]
assert nao_desenha(ini, bams, armas) == []

# Limite: tipo 28 (um a mais que máximo) não entra
ini = {"resref": "abc", "tipo": "humanoid"}
bams = ["abcxyz"]
armas = [(28, "fora")]
assert nao_desenha(ini, bams, armas) == []

print("CERTO")

from funcao import ler_ini

# Caso comum: secao tipo, chaves, sons
kv, tipo, sons = ler_ini("[general]\nfoo=bar\n[sounds]\na=1,2\n[type]\nx=y")
assert kv == {"foo": "bar", "a": "1,2", "x": "y"}
assert tipo == "type"
assert sons == {"y"}

# Texto vazio
kv, tipo, sons = ler_ini("")
assert kv == {}
assert tipo == "?"
assert sons == set()

# So comentarios
kv, tipo, sons = ler_ini("// comentario\n// outro")
assert kv == {}
assert tipo == "?"
assert sons == set()

# So [general] e [sounds] -> tipo "?"
kv, tipo, sons = ler_ini("[general]\na=1\n[sounds]\nb=2")
assert tipo == "?"

# Limite: secao extra alem de general/sounds (primeira vence)
kv, tipo, sons = ler_ini("[general]\n[sounds]\n[primeira]\n[segunda]")
assert tipo == "primeira"

# Sons: remove blank e none
kv, tipo, sons = ler_ini("[sounds]\na=blank, none, valor")
assert sons == {"valor"}

# Sons: string vazia e so separadores
kv, tipo, sons = ler_ini("[sounds]\na=, ,")
assert sons == set()

# Chaves: case-insensitive e strip
kv, tipo, sons = ler_ini("  FOO  =  BAR  \n  baz = qux ")
assert kv == {"foo": "bar", "baz": "qux"}

# Chave sem valor
kv, tipo, sons = ler_ini("chave=")
assert kv == {"chave": ""}

# Sons: filtra so com letra
kv, tipo, sons = ler_ini("[sounds]\na=123, abc, 456def")
assert sons == {"abc", "456def"}

# Multiplas linhas sons
kv, tipo, sons = ler_ini("[sounds]\na=um, dois\nb=tres")
assert sons == {"um", "dois", "tres"}

print("CERTO")

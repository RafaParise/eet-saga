from funcao import conversas

# Caso comum: múltiplas casas com falas
assert conversas("UVREF casa sala\nUVREF fala oi ## tchau .") == {"sala": ["oi", "tchau"]}

# Lista vazia: log vazio
assert conversas("") == {}

# Casa sem falas
assert conversas("UVREF casa cozinha") == {"cozinha": []}

# Fala antes de qualquer casa (ignorado)
assert conversas("UVREF fala oi") == {}

# Múltiplas casas
assert conversas("UVREF casa a\nUVREF fala x\nUVREF casa b\nUVREF fala y") == {"a": ["x"], "b": ["y"]}

# Fala com separador " ## "
assert conversas("UVREF casa q\nUVREF fala um ## dois ## tres .") == {"q": ["um", "dois", "tres"]}

# Fala com sufixo " ." removido
assert conversas("UVREF casa x\nUVREF fala fim .") == {"x": ["fim"]}

# Fala com "nil" filtrado
assert conversas("UVREF casa y\nUVREF fala a ## nil ## b") == {"y": ["a", "b"]}

# Fala com string vazia filtrada
assert conversas("UVREF casa z\nUVREF fala a ##  ## b") == {"z": ["a", "b"]}

# Múltiplas falas na mesma casa acumulam
assert conversas("UVREF casa m\nUVREF fala um\nUVREF fala dois") == {"m": ["um", "dois"]}

# Limite: casa com nome vazio (strip) -> fala ignorada porque casa == '' e falsy
assert conversas("UVREF casa  \nUVREF fala oi") == {"": []}

# Limite: fala com apenas "nil"
assert conversas("UVREF casa n\nUVREF fala nil") == {"n": []}

# Limite: fala com apenas espaços
assert conversas("UVREF casa v\nUVREF fala    ") == {"v": []}

# Limite: rsplit com " ." aparece uma vez
assert conversas("UVREF casa r\nUVREF fala a . b .") == {"r": ["a . b"]}

# Limite: rsplit sem " ." mantém tudo
assert conversas("UVREF casa s\nUVREF fala sem ponto") == {"s": ["sem ponto"]}

print("CERTO")

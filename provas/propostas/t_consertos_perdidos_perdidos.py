from funcao import perdidos

# Caso comum: arquivo em consertados, não na saga, existe, dado() != ler()
assert perdidos(
    {"teste.itm": lambda: b"novo"},
    set(),
    lambda n, e: b"velho",
    lambda n, e: True
) == [("itm", "teste")]

# Lista vazia
assert perdidos({}, set(), lambda n, e: b"", lambda n, e: True) == []

# Texto vazio (nome sem extensão não entra em TIPOS)
assert perdidos({"semext": lambda: b"x"}, set(), lambda n, e: b"", lambda n, e: True) == []

# Extensão não está em TIPOS
assert perdidos({"teste.xyz": lambda: b"x"}, set(), lambda n, e: b"", lambda n, e: True) == []

# Arquivo está na saga (deve ser ignorado)
assert perdidos(
    {"teste.itm": lambda: b"novo"},
    {"teste.itm"},
    lambda n, e: b"velho",
    lambda n, e: True
) == []

# Arquivo não existe (existe retorna False)
assert perdidos(
    {"teste.itm": lambda: b"novo"},
    set(),
    lambda n, e: b"velho",
    lambda n, e: False
) == []

# dado() == ler() (sem diferença, deve ser ignorado)
assert perdidos(
    {"teste.itm": lambda: b"igual"},
    set(),
    lambda n, e: b"igual",
    lambda n, e: True
) == []

# Limite: extensão exata no TIPOS (itm = 0x3ED)
assert perdidos(
    {"item.itm": lambda: b"a"},
    set(),
    lambda n, e: b"b",
    lambda n, e: True
) == [("itm", "item")]

# Limite: extensão maiúscula não está em TIPOS (case sensitive)
assert perdidos(
    {"teste.ITM": lambda: b"a"},
    set(),
    lambda n, e: b"b",
    lambda n, e: True
) == []

# Múltiplos arquivos: ordenação do resultado
assert perdidos(
    {"b.spl": lambda: b"1", "a.itm": lambda: b"2"},
    set(),
    lambda n, e: b"x",
    lambda n, e: True
) == [("itm", "a"), ("spl", "b")]

# dado() é callable que retorna bytes diferentes a cada chamada
chamadas = []
def dado_mutavel():
    chamadas.append(1)
    return b"x" if len(chamadas) == 1 else b"y"
assert perdidos(
    {"teste.itm": dado_mutavel},
    set(),
    lambda n, e: b"z",
    lambda n, e: True
) == [("itm", "teste")]

# na_saga com tuplas (ext, nome) - o código checa arq (nome.ext) não tuplas
assert perdidos(
    {"teste.itm": lambda: b"novo"},
    {("itm", "teste")},
    lambda n, e: b"velho",
    lambda n, e: True
) == [("itm", "teste")]

print("CERTO")

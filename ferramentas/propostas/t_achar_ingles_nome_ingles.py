from funcao import nome_ingles

# caso comum: duas palavras inglesas seguidas
assert nome_ingles("hello world", {"hello", "world"}) == ["hello world"]

# texto vazio
assert nome_ingles("", {"hello"}) == []

# lista vazia de palavras inglesas
assert nome_ingles("hello world", set()) == []

# uma palavra inglesa (len>2), sem conector, nao possessiva -> nao entra
assert nome_ingles("hello", {"hello"}) == []

# uma palavra inglesa possessiva (termina em 's) -> entra
assert nome_ingles("john's", {"john's"}) == ["john's"]

# uma palavra inglesa + conector (of/the/and) -> entra (n=1, j-k>1)
assert nome_ingles("hello of", {"hello"}) == ["hello of"]
assert nome_ingles("hello the", {"hello"}) == ["hello the"]
assert nome_ingles("hello and", {"hello"}) == ["hello and"]

# limite: palavra com len=3 (so_en exige len>2, ou seja 3+)
assert nome_ingles("hey you", {"hey", "you"}) == ["hey you"]

# limite: palavra com len=2 (nao entra em so_en por len>2)
assert nome_ingles("hi there", {"hi", "there"}) == []

# separador: espaco
assert nome_ingles("hello world", {"hello", "world"}) == ["hello world"]

# separador: hifen
assert nome_ingles("hello-world", {"hello", "world"}) == ["hello-world"]

# tags <...> no inicio sao removidas
assert nome_ingles("<tag> hello world", {"hello", "world"}) == ["hello world"]

# tags [...] no inicio da linha sao removidas
assert nome_ingles("[tag] hello world", {"hello", "world"}) == ["hello world"]

# colchetes no meio viram ' | ' e quebram a sequencia
assert nome_ingles("foo [hello world] bar", {"hello", "world", "foo", "bar"}) == []

# colchetes no inicio da linha sao removidos por MARCA (sobra so 'foo')
assert nome_ingles("[hello world] foo", {"hello", "world", "foo"}) == []

# case insensitive (lower() no match)
assert nome_ingles("HELLO WORLD", {"hello", "world"}) == ["HELLO WORLD"]

# apostrofo curvo ’ vira '
assert nome_ingles("john's", {"john's"}) == ["john's"]

# duas sequencias separadas (nao ha separador entre world e foo, entao vira uma sequencia so)
assert nome_ingles("hello world foo bar", {"hello", "world", "foo", "bar"}) == ["hello world foo bar"]

# conector so conta se nao for a primeira palavra
assert nome_ingles("of hello", {"hello"}) == []

# tres palavras: duas inglesas + conector no meio
assert nome_ingles("hello of world", {"hello", "world"}) == ["hello of world"]

# palavra com apostrofo curvo
assert nome_ingles("john's", {"john's"}) == ["john's"]

print("CERTO")

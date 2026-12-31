from funcao import lua_texto

# dict com chaves string (caso comum)
assert lua_texto({"a": 1, "b": 2}) == "{ a = 1, b = 2 }"
# dict com chaves nao-string
assert lua_texto({1: "x", 2: "y"}) == "{ [1] = \"x\", [2] = \"y\" }"
# dict vazio (a funcao devolve dois espacos)
assert lua_texto({}) == "{  }"
# lista (caso comum)
assert lua_texto([1, 2, 3]) == "{ 1, 2, 3 }"
# tupla
assert lua_texto((10, 20)) == "{ 10, 20 }"
# lista vazia (a funcao devolve dois espacos)
assert lua_texto([]) == "{  }"
# True (branch v is True)
assert lua_texto(True) == "true"
# False (bool e subclass de int -> branch int)
assert lua_texto(False) == "False"
# int (branch isinstance int)
assert lua_texto(42) == "42"
# int zero (limite)
assert lua_texto(0) == "0"
# int negativo
assert lua_texto(-1) == "-1"
# float (json.dumps)
assert lua_texto(3.14) == "3.14"
# string (json.dumps com aspas)
assert lua_texto("olá") == "\"olá\""
# string vazia
assert lua_texto("") == "\"\""
# None (json.dumps)
assert lua_texto(None) == "null"
# nested dict com lista
assert lua_texto({"k": [1, 2]}) == "{ k = { 1, 2 } }"

print("CERTO")

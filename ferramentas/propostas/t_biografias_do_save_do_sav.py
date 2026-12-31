from funcao import do_sav

# Caso comum: uma entrada válida
d = b"\x00" * 8 + b"\x04\x00\x00\x00" + b"TEST" + b"\x00\x00\x00\x00\x05\x00\x00\x00" + b"hello"
assert do_sav(d) == {"test": b"hello"}

# n=0: ainda processa entrada com nome vazio e conteúdo vazio
d = b"\x00" * 8 + b"\x00\x00\x00\x00" + b"\x00\x00\x00\x00\x00\x00\x00\x00"
assert do_sav(d) == {"": b""}

# Texto vazio: nome vazio (n=0) com conteúdo
d = b"\x00" * 8 + b"\x00\x00\x00\x00" + b"\x00\x00\x00\x00\x03\x00\x00\x00" + b"abc"
assert do_sav(d) == {"": b"abc"}

# Limite: n exato, conteúdo exato
d = b"\x00" * 8 + b"\x03\x00\x00\x00" + b"ABC" + b"\x00\x00\x00\x00\x00\x00\x00\x00"
assert do_sav(d) == {"abc": b""}

# Limite: n=1 a menos (nome truncado pelo split no \0)
d = b"\x00" * 8 + b"\x05\x00\x00\x00" + b"AB\0CD" + b"\x00\x00\x00\x00\x02\x00\x00\x00" + b"xy"
assert do_sav(d) == {"ab": b"xy"}

# Limite: n=1 a mais (nome com byte extra)
d = b"\x00" * 8 + b"\x04\x00\x00\x00" + b"ABCD" + b"\x00\x00\x00\x00\x01\x00\x00\x00" + b"z"
assert do_sav(d) == {"abcd": b"z"}

# Conteúdo vazio (c=0)
d = b"\x00" * 8 + b"\x02\x00\x00\x00" + b"OK" + b"\x00\x00\x00\x00\x00\x00\x00\x00"
assert do_sav(d) == {"ok": b""}

# Múltiplas entradas
d = (b"\x00" * 8 +
     b"\x03\x00\x00\x00" + b"ONE" + b"\x00\x00\x00\x00\x03\x00\x00\x00" + b"111" +
     b"\x03\x00\x00\x00" + b"TWO" + b"\x00\x00\x00\x00\x03\x00\x00\x00" + b"222")
assert do_sav(d) == {"one": b"111", "two": b"222"}

# Entrada com c=1 a menos (dados cortados)
d = b"\x00" * 8 + b"\x02\x00\x00\x00" + b"HI" + b"\x00\x00\x00\x00\x05\x00\x00\x00" + b"1234"
assert do_sav(d) == {"hi": b"1234"}

# Entrada com c=1 a mais (dados extras ignorados)
d = b"\x00" * 8 + b"\x02\x00\x00\x00" + b"HI" + b"\x00\x00\x00\x00\x03\x00\x00\x00" + b"123456"
assert do_sav(d) == {"hi": b"123"}

# Nome com maiúsculas vira minúsculas
d = b"\x00" * 8 + b"\x04\x00\x00\x00" + b"NaMe" + b"\x00\x00\x00\x00\x01\x00\x00\x00" + b"x"
assert do_sav(d) == {"name": b"x"}

# Loop para quando sobram < 4 bytes (o < len(d) - 4)
d = b"\x00" * 8 + b"\x02\x00\x00\x00" + b"OK" + b"\x00\x00\x00\x00\x01\x00\x00\x00" + b"x" + b"YYY"
assert do_sav(d) == {"ok": b"x"}

print("CERTO")

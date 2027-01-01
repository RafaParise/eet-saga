from funcao import remendar, struct

# Caso comum: dois gatilhos trocados
# Buffer precisa ter espaço para a tabela em og (36) + 8*max_index
# Para índices 0 e 1: precisa 36 + 16 = 52 bytes
b = bytearray(60)
b[32:36] = (36).to_bytes(4, "little")  # og = 36 (após o cabeçalho)
original = bytes(b)
r = remendar(original, {0: "Ola", 1: "Mundo"})
assert len(r) > len(original)
# Dados vão para o fim do buffer original (offset 60)
assert r[60:63] == b"Ola"
assert r[63:68] == b"Mundo"
# Entradas na tabela: offset=60, len=3 e offset=63, len=5
assert int.from_bytes(r[36:40], "little") == 60
assert int.from_bytes(r[40:44], "little") == 3
assert int.from_bytes(r[44:48], "little") == 63
assert int.from_bytes(r[48:52], "little") == 5

# Lista vazia: sem trocas, devolve igual
b2 = bytearray(60)
b2[32:36] = (36).to_bytes(4, "little")
original2 = bytes(b2)
r2 = remendar(original2, {})
assert r2 == original2

# Texto vazio: string vazia vira bytes vazios (len=0)
b3 = bytearray(60)
b3[32:36] = (36).to_bytes(4, "little")
original3 = bytes(b3)
r3 = remendar(original3, {0: ""})
assert int.from_bytes(r3[36:40], "little") == 60  # offset aponta para o fim (sem dados novos)
assert int.from_bytes(r3[40:44], "little") == 0   # len = 0
assert len(r3) == 60  # nada acrescentado

# Limite: índice 0 (primeiro)
b4 = bytearray(60)
b4[32:36] = (36).to_bytes(4, "little")
r4 = remendar(bytes(b4), {0: "X"})
assert int.from_bytes(r4[36:40], "little") == 60
assert int.from_bytes(r4[40:44], "little") == 1
assert r4[60:61] == b"X"

# Limite: índice grande (último antes de estourar)
# Para índice 9: precisa 36 + 8*10 = 116 bytes
b5 = bytearray(130)
b5[32:36] = (36).to_bytes(4, "little")
r5 = remendar(bytes(b5), {9: "Y"})  # 9 * 8 = 72 bytes de tabela
assert int.from_bytes(r5[36+72:36+76], "little") == 130
assert int.from_bytes(r5[36+76:36+80], "little") == 1

# Vários índices fora de ordem (dict não ordenado)
b6 = bytearray(60)
b6[32:36] = (36).to_bytes(4, "little")
r6 = remendar(bytes(b6), {2: "B", 0: "A", 1: "C"})
# Cada um vai para o fim na ordem de iteração do dict
assert b"A" in r6 and b"B" in r6 and b"C" in r6

# Erro: bytes muito curtos (menos de 36 bytes) -> struct.error
try:
    remendar(b"curto", {0: "x"})
except struct.error:
    pass
else:
    assert False, "esperava struct.error com bytes curtos"

# Erro: og aponta fora do buffer original (struct.pack_into falha)
b7 = bytearray(60)
b7[32:36] = (1000).to_bytes(4, "little")  # og = 1000, fora do buffer
try:
    remendar(bytes(b7), {0: "x"})
except struct.error:
    pass
else:
    assert False, "esperava struct.error com og fora do buffer"

print("CERTO")

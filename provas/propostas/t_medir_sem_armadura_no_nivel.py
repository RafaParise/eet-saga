from funcao import no_nivel

# n = 0 (lista vazia): deve retornar bytes inalterados
b = bytearray(500)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6a] = (0).to_bytes(2, "little")
assert no_nivel(bytes(b), 5) == bytes(b)

# n = 1 (entrada unica): if n > 1 falha, retorna inalterado
b = bytearray(500)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6a] = (1).to_bytes(2, "little")
b[0x90:0x92] = (3).to_bytes(2, "little")
assert no_nivel(bytes(b), 5) == bytes(b)

# n > 1 mas vale vazio (todos niveis > nivel pedido): retorna inalterado
b = bytearray(500)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6a] = (2).to_bytes(2, "little")
b[0x90:0x92] = (10).to_bytes(2, "little")
b[0xb8:0xba] = (20).to_bytes(2, "little")
assert no_nivel(bytes(b), 5) == bytes(b)

# caso comum: n=3, niveis [2, 5, 8], nivel=5 -> vale=[0,1], pega o ultimo (indice 1, nivel 5)
b = bytearray(500)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6a] = (3).to_bytes(2, "little")
b[0x90:0x92] = (2).to_bytes(2, "little")
b[0xb8:0xba] = (5).to_bytes(2, "little")
b[0xe0:0xe2] = (8).to_bytes(2, "little")
esperado = bytearray(b)
esperado[0x80:0x80+40] = b[0x80+40:0x80+80]
esperado[0x90:0x92] = (1).to_bytes(2, "little")
esperado[0x68:0x6a] = (1).to_bytes(2, "little")
assert no_nivel(bytes(b), 5) == bytes(esperado)

# limite exato: nivel da entrada == nivel pedido (entra no vale)
b = bytearray(500)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6a] = (2).to_bytes(2, "little")
b[0x90:0x92] = (5).to_bytes(2, "little")
b[0xb8:0xba] = (10).to_bytes(2, "little")
esperado = bytearray(b)
esperado[0x80:0x80+40] = b[0x80:0x80+40]
esperado[0x90:0x92] = (1).to_bytes(2, "little")
esperado[0x68:0x6a] = (1).to_bytes(2, "little")
assert no_nivel(bytes(b), 5) == bytes(esperado)

# limite -1: nivel da entrada = nivel-1 (entra no vale)
b = bytearray(500)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6a] = (2).to_bytes(2, "little")
b[0x90:0x92] = (4).to_bytes(2, "little")
b[0xb8:0xba] = (10).to_bytes(2, "little")
esperado = bytearray(b)
esperado[0x80:0x80+40] = b[0x80:0x80+40]
esperado[0x90:0x92] = (1).to_bytes(2, "little")
esperado[0x68:0x6a] = (1).to_bytes(2, "little")
assert no_nivel(bytes(b), 5) == bytes(esperado)

# limite +1: nivel da entrada = nivel+1 (NAO entra no vale)
b = bytearray(500)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6a] = (2).to_bytes(2, "little")
b[0x90:0x92] = (6).to_bytes(2, "little")
b[0xb8:0xba] = (10).to_bytes(2, "little")
assert no_nivel(bytes(b), 5) == bytes(b)

# multiplo validos: pega o ULTIMO (indice maior)
b = bytearray(500)
b[0x64:0x68] = (0x80).to_bytes(4, "little")
b[0x68:0x6a] = (4).to_bytes(2, "little")
b[0x90:0x92] = (1).to_bytes(2, "little")
b[0xb8:0xba] = (3).to_bytes(2, "little")
b[0xe0:0xe2] = (5).to_bytes(2, "little")
b[0x108:0x10a] = (7).to_bytes(2, "little")
esperado = bytearray(b)
esperado[0x80:0x80+40] = b[0x80+120:0x80+160]
esperado[0x90:0x92] = (1).to_bytes(2, "little")
esperado[0x68:0x6a] = (1).to_bytes(2, "little")
assert no_nivel(bytes(b), 5) == bytes(esperado)

print("CERTO")

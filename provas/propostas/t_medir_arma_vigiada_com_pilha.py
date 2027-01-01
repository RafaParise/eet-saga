from funcao import com_pilha

def p32(x): return x.to_bytes(4, "little")
def p16(x): return x.to_bytes(2, "little")

# Caso comum: uma entrada corresponde, quantos e escrito no offset +10
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)  # o=100, n=1
dados[100:108] = b"ITEM01\0\0"
original = bytes(dados)
r = com_pilha(original, "ITEM01", 42)
assert r[110:112] == p16(42)
assert r[:110] == original[:110]
assert r[112:] == original[112:]

# Lista vazia (n=0): nada muda
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(0)
original = bytes(dados)
r = com_pilha(original, "ITEM01", 99)
assert r == original

# Texto vazio em qual: nao casa com nada (split em b'' vira [b''])
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)
dados[100:108] = b"ITEM01\0\0"
original = bytes(dados)
r = com_pilha(original, "", 7)
assert r == original

# Limite: qual com 8 chars exatos (sem \0 no meio dos 8)
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)
dados[100:108] = b"ABCDEFGH"
original = bytes(dados)
r = com_pilha(original, "ABCDEFGH", 1)
assert r[110:112] == p16(1)

# Limite: qual com 9 chars - nao casa (entrada so tem 8 bytes para comparar)
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)
dados[100:108] = b"ABCDEFGH"
original = bytes(dados)
r = com_pilha(original, "ABCDEFGHI", 2)
assert r == original

# Limite: quantos = 0 (uint16 min)
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)
dados[100:108] = b"ITEM01\0\0"
original = bytes(dados)
r = com_pilha(original, "ITEM01", 0)
assert r[110:112] == b"\0\0"

# Limite: quantos = 65535 (uint16 max)
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)
dados[100:108] = b"ITEM01\0\0"
original = bytes(dados)
r = com_pilha(original, "ITEM01", 65535)
assert r[110:112] == p16(65535)

# Nao ha correspondencia: entrada existe mas nome difere
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)
dados[100:108] = b"OUTRO\0\0\0"
original = bytes(dados)
r = com_pilha(original, "ITEM01", 123)
assert r == original

# Multiplas entradas: so a que casa e alterada
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(3)
dados[100:108] = b"AAA\0\0\0\0\0"
dados[120:128] = b"BBB\0\0\0\0\0"
dados[140:148] = b"CCC\0\0\0\0\0"
original = bytes(dados)
r = com_pilha(original, "BBB", 999)
assert r[130:132] == p16(999)
assert r[110:112] == original[110:112]
assert r[150:152] == original[150:152]

# Multiplas correspondencias: todas sao alteradas
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(2)
dados[100:108] = b"ITEM\0\0\0\0"
dados[120:128] = b"ITEM\0\0\0\0"
original = bytes(dados)
r = com_pilha(original, "ITEM", 55)
assert r[110:112] == p16(55)
assert r[130:132] == p16(55)

# Entrada com \0 no meio dos 8 bytes: split para no primeiro \0
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)
dados[100:108] = b"AB\0CD\0\0\0"
original = bytes(dados)
r = com_pilha(original, "AB", 88)
assert r[110:112] == p16(88)

# qual com \0 no meio: split para no \0, nao casa com ITEM01
dados = bytearray(800)
dados[0x2BC:0x2C4] = p32(100) + p32(1)
dados[100:108] = b"ITEM01\0\0"
original = bytes(dados)
r = com_pilha(original, "ITEM\0XX", 77)
assert r == original

print("CERTO")

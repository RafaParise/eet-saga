from funcao import so_esta, struct

# Estrutura mínima válida:
# offset 8: ne, oe, _, orr = 2, 24, 0, 100
# oe=24: 2 entradas de 16 bytes cada
#   entrada 0: de=0, n=2 (em oe+4), flag em oe+12
#   entrada 1: de=2, n=1 (em oe+20), flag em oe+28
# orr=100: respostas de 32 bytes cada, índices 0,1,2 usados
# offset 0x18: será sobrescrito pelo rodapé (colide com oe=24)

def monta_base():
    b = bytearray(200)
    struct.pack_into("<4I", b, 8, 2, 24, 0, 100)
    struct.pack_into("<II", b, 24 + 4, 0, 2)
    struct.pack_into("<i", b, 24 + 12, -1)
    struct.pack_into("<II", b, 24 + 20, 2, 1)
    struct.pack_into("<i", b, 24 + 28, -1)
    for i in range(3):
        struct.pack_into("<I", b, 100 + 32 * i, 0)
    return b

# 1. Caso comum: fala=0, resposta=None
# O rodapé em 0x18 (24) sobrescreve de da entrada 0 com 1
d = monta_base()
r = so_esta(d, 0, None)
assert len(r) > 0
assert r[:8] == d[:8]
assert struct.unpack_from("<i", r, 24 + 12)[0] == 0
assert struct.unpack_from("<i", r, 24 + 28)[0] == -1
assert struct.unpack_from("<II", r, 24 + 4) == (1, 2)  # de vira 1 pelo rodapé
assert struct.unpack_from("<I", r, 100)[0] == 8
assert struct.unpack_from("<I", r, 132)[0] == 8
assert struct.unpack_from("<I", r, 164)[0] == 0
assert struct.unpack_from("<II", r, 0x18) == (len(d), 1)
assert r[-6:] == b"True()"

# 2. Caso comum: fala=1, resposta=None
d = monta_base()
r = so_esta(d, 1, None)
assert struct.unpack_from("<i", r, 24 + 12)[0] == -1
assert struct.unpack_from("<i", r, 24 + 28)[0] == 0
assert struct.unpack_from("<II", r, 24 + 20) == (2, 1)
assert struct.unpack_from("<I", r, 164)[0] == 8

# 3. resposta não-None: fala=0, resposta=1 -> de=0+1=1, n=1
# Rodapé sobrescreve de com 1 (mesmo valor)
d = monta_base()
r = so_esta(d, 0, 1)
assert struct.unpack_from("<II", r, 24 + 4) == (1, 1)
assert struct.unpack_from("<I", r, 100)[0] == 0
assert struct.unpack_from("<I", r, 132)[0] == 8
assert struct.unpack_from("<I", r, 164)[0] == 0

# 4. resposta não-None: fala=1, resposta=0 -> de=2+0=2, n=1
d = monta_base()
r = so_esta(d, 1, 0)
assert struct.unpack_from("<II", r, 24 + 20) == (2, 1)
assert struct.unpack_from("<I", r, 164)[0] == 8

# 5. Limite: fala = ne-1 (última entrada válida)
d = monta_base()
r = so_esta(d, 1, None)
assert len(r) > 0

# 6. Limite: resposta = n-1 (última resposta válida daquela fala)
d = monta_base()
r = so_esta(d, 0, 1)
assert struct.unpack_from("<II", r, 24 + 4) == (1, 1)

# 7. fala == ne (fora do range): a função não valida, lê lixo e devolve bytes
d = monta_base()
r = so_esta(d, 2, None)
assert len(r) > 0

# 8. resposta >= n (fora do range): a função não valida, usa de+resposta
# Mas rodapé em 0x18 sobrescreve de da entrada 0 com 1
d = monta_base()
r = so_esta(d, 0, 2)
assert struct.unpack_from("<II", r, 24 + 4) == (1, 1)

# 9. Entrada vazia: ne=0 - a função não valida, lê lixo em oe+4
# Buffer grande para evitar struct.error no loop de respostas
b = bytearray(50000)
struct.pack_into("<4I", b, 8, 0, 24, 0, 100)
# Preencher área de respostas para evitar erro
for i in range(1000):
    struct.pack_into("<I", b, 100 + 32 * i, 0)
r = so_esta(b, 0, None)
assert len(r) > 0

# 10. orr + 32*(de+n) além do buffer - struct.pack_into estende bytearray
# Buffer grande para o loop de respostas com de=1000, n=1000
b = bytearray(100000)
struct.pack_into("<4I", b, 8, 1, 24, 0, 100)
struct.pack_into("<II", b, 28, 1000, 1000)
r = so_esta(b, 0, None)
assert len(r) > 0

print("CERTO")

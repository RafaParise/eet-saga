from funcao import marcar, struct

# Caso comum: o < p, v >= ini+q (atualiza índice do efeito)
b = bytearray(600)
struct.pack_into("<IHH", b, 0x6A, 0x100, 2, 1)  # oe=256, ini=2, q=1, ini+q=3, p=400
struct.pack_into("<H", b, 0x68, 1)
struct.pack_into("<I", b, 0x64, 300)  # o=300 < p
struct.pack_into("<H", b, 300 + 0x20, 3)  # v=3 >= 3
r = marcar(bytes(b), [(10, 20, 30)])
assert struct.unpack_from("<H", r, 0x70)[0] == 2  # q+1
assert struct.unpack_from("<I", r, 0x64)[0] == 300  # o inalterado
assert struct.unpack_from("<H", r, 332)[0] == 4  # v+1
assert len(r) == 648
# Verifica conteúdo do efeito inserido em p=400
fx_esperado = struct.pack("<HBBiIBBIBB8sIIiII", 179, 1, 0, 10, 20, 2, 0, 0, 100, 0, b"", 0, 0, 0, 0, 30)
assert r[400:448] == fx_esperado

# Lista vazia: não muda nada
b2 = bytearray(600)
struct.pack_into("<IHH", b2, 0x6A, 0x100, 2, 1)
struct.pack_into("<H", b2, 0x68, 1)
struct.pack_into("<I", b2, 0x64, 300)
struct.pack_into("<H", b2, 300 + 0x20, 3)
r2 = marcar(bytes(b2), [])
assert r2 == bytes(b2)

# Limite: v == ini + q (entra no if, atualiza)
b3 = bytearray(600)
struct.pack_into("<IHH", b3, 0x6A, 0x100, 5, 0)  # ini+q=5
struct.pack_into("<H", b3, 0x68, 1)
struct.pack_into("<I", b3, 0x64, 300)  # o < p
struct.pack_into("<H", b3, 300 + 0x20, 5)  # v == 5
r3 = marcar(bytes(b3), [(1, 2, 3)])
assert struct.unpack_from("<H", r3, 332)[0] == 6  # v+1

# Limite: v == ini + q - 1 (não entra no if)
b4 = bytearray(600)
struct.pack_into("<IHH", b4, 0x6A, 0x100, 5, 0)
struct.pack_into("<H", b4, 0x68, 1)
struct.pack_into("<I", b4, 0x64, 300)
struct.pack_into("<H", b4, 300 + 0x20, 4)  # v == 4
r4 = marcar(bytes(b4), [(1, 2, 3)])
assert struct.unpack_from("<H", r4, 332)[0] == 4  # inalterado

# Limite: o == p (não entra no if da linha 17)
b5 = bytearray(600)
struct.pack_into("<IHH", b5, 0x6A, 0x100, 2, 1)  # p = 400
struct.pack_into("<H", b5, 0x68, 1)
struct.pack_into("<I", b5, 0x64, 400)  # o == p
struct.pack_into("<H", b5, 400 + 0x20, 3)
r5 = marcar(bytes(b5), [(1, 2, 3)])
assert struct.unpack_from("<I", r5, 0x64)[0] == 400  # o inalterado

# Limite: o > p (entra no if da linha 17, o é atualizado)
b6 = bytearray(600)
struct.pack_into("<IHH", b6, 0x6A, 0x100, 2, 1)  # p = 400
struct.pack_into("<H", b6, 0x68, 1)
struct.pack_into("<I", b6, 0x64, 500)  # o > p
struct.pack_into("<H", b6, 500 + 0x20, 3)
r6 = marcar(bytes(b6), [(1, 2, 3)])
assert struct.unpack_from("<I", r6, 0x64)[0] == 548  # o + len(fx) = 500 + 48

# Múltiplas marcas (3)
b7 = bytearray(600)
struct.pack_into("<IHH", b7, 0x6A, 0x100, 1, 1)  # ini+q=2, p=352
struct.pack_into("<H", b7, 0x68, 1)
struct.pack_into("<I", b7, 0x64, 300)  # o < p
struct.pack_into("<H", b7, 300 + 0x20, 2)  # v=2 >= 2
marcas3 = [(10, 20, 30), (40, 50, 60), (70, 80, 90)]
r7 = marcar(bytes(b7), marcas3)
assert struct.unpack_from("<H", r7, 0x70)[0] == 4  # q+3
assert struct.unpack_from("<H", r7, 332)[0] == 5  # v+3
# Verifica os 3 efeitos inseridos
fx1 = struct.pack("<HBBiIBBIBB8sIIiII", 179, 1, 0, 10, 20, 2, 0, 0, 100, 0, b"", 0, 0, 0, 0, 30)
fx2 = struct.pack("<HBBiIBBIBB8sIIiII", 179, 1, 0, 40, 50, 2, 0, 0, 100, 0, b"", 0, 0, 0, 0, 60)
fx3 = struct.pack("<HBBiIBBIBB8sIIiII", 179, 1, 0, 70, 80, 2, 0, 0, 100, 0, b"", 0, 0, 0, 0, 90)
assert r7[352:400] == fx1
assert r7[400:448] == fx2
assert r7[448:496] == fx3

# Erro: struct.error se buffer muito pequeno (erro exato da função)
try:
    marcar(b"curto", [(1, 2, 3)])
    assert False, "deveria ter levantado struct.error"
except struct.error:
    pass

print("CERTO")

from funcao import marcar

def u32(x): return x.to_bytes(4, "little")
def u16(x): return x.to_bytes(2, "little")
def i32(x): return x.to_bytes(4, "little", signed=True)
def get_u32(b, o): return int.from_bytes(b[o:o+4], "little")
def get_u16(b, o): return int.from_bytes(b[o:o+2], "little")

# Caso comum: o < p (golpes antes dos efeitos), v >= ini+q em alguns golpes
b = bytearray(1000)
b[0x6A:0x6E] = u32(100) + u16(2) + u16(3)  # oe=100, ini=2, q=3 -> p=100+48*5=340
b[0x64:0x6A] = u32(200) + u16(2)             # o=200, n=2 (golpes antes dos efeitos)
# golpes: k = o + 0x38*i + 0x20
# i=0: k=200+32=232, v=5 (>= ini+q=5) -> deve incrementar
# i=1: k=200+56+32=288, v=4 (< 5) -> nao incrementa
b[232:234] = u16(5)
b[288:290] = u16(4)
ms = [(10, 20, True), (30, 40, False)]
mais = 99
r = marcar(bytes(b), mais, ms)
assert len(r) == len(b) + 2 * 48  # 2 efeitos * 48 bytes
assert get_u16(r, 0x70) == 5  # q + len(ms) = 3+2
# v=5 >= 5 -> incrementado para 7 (offset nao muda pois o < p)
assert get_u16(r, 232) == 7
# v=4 < 5 -> nao muda
assert get_u16(r, 288) == 4
# o=200 < p=340 -> o NAO atualizado
assert get_u32(r, 0x64) == 200

# ms vazio: nao insere nada, contadores nao mudam
b2 = bytearray(1000)
b2[0x6A:0x6E] = u32(100) + u16(2) + u16(3)
b2[0x64:0x6A] = u32(200) + u16(2)
b2[232:234] = u16(5)
b2[288:290] = u16(4)
r2 = marcar(bytes(b2), 99, [])
assert r2 == bytes(b2)  # nada muda

# Limite v == ini+q (igual): deve incrementar
b3 = bytearray(1000)
b3[0x6A:0x6E] = u32(100) + u16(2) + u16(3)  # ini+q = 5
b3[0x64:0x6A] = u32(200) + u16(1)
b3[232:234] = u16(5)  # v == 5
r3 = marcar(bytes(b3), 1, [(1, 2, True)])
assert get_u16(r3, 232) == 6  # 5+1

# Limite v == ini+q-1 (um a menos): nao incrementa
b4 = bytearray(1000)
b4[0x6A:0x6E] = u32(100) + u16(2) + u16(3)
b4[0x64:0x6A] = u32(200) + u16(1)
b4[232:234] = u16(4)  # v == 4
r4 = marcar(bytes(b4), 1, [(1, 2, True)])
assert get_u16(r4, 232) == 4

# Limite v == ini+q+1 (um a mais): incrementa
b5 = bytearray(1000)
b5[0x6A:0x6E] = u32(100) + u16(2) + u16(3)
b5[0x64:0x6A] = u32(200) + u16(1)
b5[232:234] = u16(6)  # v == 6
r5 = marcar(bytes(b5), 1, [(1, 2, True)])
assert get_u16(r5, 232) == 7

# Limite o == p: nao atualiza o (if o > p falso)
b6 = bytearray(1000)
# p = oe + 0x30*(ini+q) = 100 + 48*5 = 340
# queremos o == 340
b6[0x6A:0x6E] = u32(100) + u16(2) + u16(3)
b6[0x64:0x6A] = u32(340) + u16(0)
r6 = marcar(bytes(b6), 1, [(1, 2, True)])
assert get_u32(r6, 0x64) == 340  # nao muda

# Limite o == p-1 (um a menos): nao atualiza
b7 = bytearray(1000)
b7[0x6A:0x6E] = u32(100) + u16(2) + u16(3)
b7[0x64:0x6A] = u32(339) + u16(0)
r7 = marcar(bytes(b7), 1, [(1, 2, True)])
assert get_u32(r7, 0x64) == 339

# Limite o == p+1 (um a mais): atualiza
b8 = bytearray(1000)
b8[0x6A:0x6E] = u32(100) + u16(2) + u16(3)
b8[0x64:0x6A] = u32(341) + u16(0)
r8 = marcar(bytes(b8), 1, [(1, 2, True)])
assert get_u32(r8, 0x64) == 341 + 48  # o + len(fx)

# g=True: usa 'mais'; g=False: usa 0
# usar oe grande para p > 0x64
b9 = bytearray(1000)
b9[0x6A:0x6E] = u32(200) + u16(0) + u16(0)  # p = 200 > 0x64
b9[0x64:0x6A] = u32(300) + u16(0)
ms9 = [(1, 2, True), (3, 4, False)]
r9 = marcar(bytes(b9), 77, ms9)
# efeito 1: g=True -> mais=77; efeito 2: g=False -> 0
# verificar no fx inserido (p = 200 + 0 = 200)
# struct: "<HBBiIBBIBB8sIIiII" -> 179,1,0,i,ids,2,0,0,100,0,b"",0,0,0,0,mais/0
# campo 15 (0-indexed) = 16o campo = mais/0, offset 44
fx1_mais = get_u32(r9, 200 + 44)  # campo 15 (0-indexed) = 16o campo
fx2_mais = get_u32(r9, 200 + 48 + 44)
assert fx1_mais == 77  # mais
assert fx2_mais == 0   # 0

# n=0: loop nao roda
b10 = bytearray(1000)
b10[0x6A:0x6E] = u32(100) + u16(2) + u16(3)
b10[0x64:0x6A] = u32(200) + u16(0)
r10 = marcar(bytes(b10), 1, [(1, 2, True)])
assert get_u16(r10, 0x70) == 4  # q+1

print("CERTO")

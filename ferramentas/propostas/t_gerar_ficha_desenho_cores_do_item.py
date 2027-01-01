from funcao import cores_do_item, struct

# Caso comum: um efeito tipo 7 válido
b = bytearray(200)
b[0x6A:0x6E] = (0).to_bytes(4, "little")      # oe = 0
b[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")  # ini=0, n=1
# Efeito em q=0: tipo=7 (offset 0), cor=0x12345678 (offset 4), parte=0x9ABCDEF0 (offset 8)
b[0:2] = (7).to_bytes(2, "little")
b[4:8] = (0x12345678).to_bytes(4, "little")
b[8:12] = (0x9ABCDEF0).to_bytes(4, "little")
assert cores_do_item(bytes(b)) == {0x9ABCDEF0: 0x78}

# Lista vazia: n=0
b = bytearray(200)
b[0x6A:0x6E] = (0).to_bytes(4, "little")
b[0x6E:0x72] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert cores_do_item(bytes(b)) == {}

# Limite inferior: q + 48 == len(b) (efeito cabe exatamente)
b = bytearray(160)
b[0x6A:0x6E] = (0).to_bytes(4, "little")
b[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
# Efeito em q=0, precisa q+48 <= len(b) -> 48 <= 160 OK
b[0:2] = (7).to_bytes(2, "little")
b[4:8] = (0xFF).to_bytes(4, "little")
b[8:12] = (1).to_bytes(4, "little")
assert cores_do_item(bytes(b)) == {1: 0xFF}

# Limite superior: q + 48 > len(b) (efeito truncado, deve ser ignorado)
b = bytearray(160)
b[0x6A:0x6E] = (0).to_bytes(4, "little")
b[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
# Efeito em q=112, q+48=160 == len(b) -> passa; q=113, q+48=161 > len(b) -> falha
# Vamos testar q=112 (último válido) e q=113 (inválido)
# Para q=112: ini=2, n=1 -> q = 0 + 48*2 = 96, q+48=144 <= 160
# Para q=113: ini=2, n=1 mas oe=1 -> q = 1 + 48*2 = 97, q+48=145 <= 160
# Melhor: oe=112, ini=0, n=1 -> q=112, q+48=160 == len
b[0x6A:0x6E] = (112).to_bytes(4, "little")
b[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[112:114] = (7).to_bytes(2, "little")
b[116:120] = (0xFF).to_bytes(4, "little")
b[120:124] = (1).to_bytes(4, "little")
assert cores_do_item(bytes(b)) == {1: 0xFF}

# Agora q+48 > len: oe=113, ini=0, n=1 -> q=113, q+48=161 > 160
b = bytearray(160)
b[0x6A:0x6E] = (113).to_bytes(4, "little")
b[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[113:115] = (7).to_bytes(2, "little")
assert cores_do_item(bytes(b)) == {}

# Efeito tipo diferente de 7 (deve ser ignorado)
b = bytearray(200)
b[0x6A:0x6E] = (0).to_bytes(4, "little")
b[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0:2] = (5).to_bytes(2, "little")  # tipo 5, não 7
b[4:8] = (0x11223344).to_bytes(4, "little")
b[8:12] = (0x55667788).to_bytes(4, "little")
assert cores_do_item(bytes(b)) == {}

# Múltiplos efeitos, apenas tipo 7 entra
b = bytearray(200)
b[0x6A:0x6E] = (0).to_bytes(4, "little")
b[0x6E:0x72] = (0).to_bytes(2, "little") + (3).to_bytes(2, "little")
# Efeito 0: tipo 7
b[0:2] = (7).to_bytes(2, "little")
b[4:8] = (0x11).to_bytes(4, "little")
b[8:12] = (0xAA).to_bytes(4, "little")
# Efeito 1: tipo 3 (ignorado)
b[48:50] = (3).to_bytes(2, "little")
b[52:56] = (0x22).to_bytes(4, "little")
b[56:60] = (0xBB).to_bytes(4, "little")
# Efeito 2: tipo 7
b[96:98] = (7).to_bytes(2, "little")
b[100:104] = (0x33).to_bytes(4, "little")
b[104:108] = (0xCC).to_bytes(4, "little")
assert cores_do_item(bytes(b)) == {0xAA: 0x11, 0xCC: 0x33}

# ini > 0: pula efeitos iniciais
b = bytearray(200)
b[0x6A:0x6E] = (0).to_bytes(4, "little")
b[0x6E:0x72] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")  # ini=1, n=1
# Efeito 0 (ignorado por ini=1)
b[0:2] = (7).to_bytes(2, "little")
b[4:8] = (0x99).to_bytes(4, "little")
b[8:12] = (0xDD).to_bytes(4, "little")
# Efeito 1 (o que conta)
b[48:50] = (7).to_bytes(2, "little")
b[52:56] = (0x88).to_bytes(4, "little")
b[56:60] = (0xEE).to_bytes(4, "little")
assert cores_do_item(bytes(b)) == {0xEE: 0x88}

# oe > 0: offset base dos efeitos (depois do header em 0x6A-0x71)
b = bytearray(300)
b[0x6A:0x6E] = (200).to_bytes(4, "little")  # oe = 200 (depois do header)
b[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
# Efeito em q = 200 + 48*0 = 200
b[200:202] = (7).to_bytes(2, "little")
b[204:208] = (0x77).to_bytes(4, "little")
b[208:212] = (0xFF).to_bytes(4, "little")
assert cores_do_item(bytes(b)) == {0xFF: 0x77}

# Bytes curtos demais para unpack inicial (deve dar struct.error)
try:
    cores_do_item(b"curto")
    assert False, "esperava struct.error"
except struct.error:
    pass

# Bytes com oe que aponta fora do buffer (q + 48 > len)
b = bytearray(150)
b[0x6A:0x6E] = (200).to_bytes(4, "little")  # oe = 200, fora do buffer
b[0x6E:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
assert cores_do_item(bytes(b)) == {}

print("CERTO")

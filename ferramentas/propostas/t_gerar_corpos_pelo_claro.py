from funcao import pelo_claro

# Caso comum: paleta com várias cores (índices 0 e 1 são ignorados, 2..255 processados)
pal = bytearray(256 * 4)
# Índice 2: marrom (b=60, gr=90, r=120) -> deve virar cinza-claro
pal[8:11] = (60, 90, 120)
# Índice 3: olho vermelho (r=200, gr=50) -> r>110 e gr<r*0.4 (50<80) -> PULA (continua vermelho)
pal[12:15] = (30, 50, 200)
# Índice 4: verde (b=20, gr=180, r=40) -> não é olho vermelho, vira cinza-claro
pal[16:19] = (20, 180, 40)
# Índice 5: azul (b=200, gr=50, r=30) -> vira cinza-claro
pal[20:23] = (200, 50, 30)
# Índice 6: cinza médio (b=100, gr=100, r=100) -> vira cinza-claro
pal[24:27] = (100, 100, 100)
# Índice 7: limite r=110 (não >110) -> processa normal
pal[28:31] = (50, 50, 110)
# Índice 8: limite r=111 (>110), gr=44 (gr < 111*0.4=44.4) -> PULA (olho vermelho)
pal[32:35] = (10, 44, 111)
# Índice 9: limite r=111, gr=45 (gr >= 44.4) -> processa normal
pal[36:39] = (10, 45, 111)
# Índice 10: limite gr = r*0.4 exato (r=120, gr=48) -> NÃO pula (gr < r*0.4 é falso, 48 < 48 é falso)
pal[40:43] = (20, 48, 120)
# Índice 11: gr = r*0.4 - 1 (r=120, gr=47) -> PULA (47 < 48)
pal[44:47] = (20, 47, 120)
# Índice 12: gr = r*0.4 + 1 (r=120, gr=49) -> processa (49 < 48 é falso)
pal[48:51] = (20, 49, 120)
# Índice 13: preto (0,0,0) -> vira cinza-claro (luz = 6)
pal[52:55] = (0, 0, 0)
# Índice 14: branco (255,255,255) -> vira cinza-claro (luz = 255)
pal[56:59] = (255, 255, 255)

res = pelo_claro(pal)
assert len(res) == 256 * 4
# Índices 0 e 1 inalterados (zeros)
assert res[0:8] == b'\x00' * 8
# Índice 2: marrom virou cinza-claro (não mais marrom)
assert res[8:11] != bytes((60, 90, 120))
# Índice 3: olho vermelho MANTIDO (pula)
assert res[12:15] == bytes((30, 50, 200))
# Índice 4: verde virou cinza-claro
assert res[16:19] != bytes((20, 180, 40))
# Índice 5: azul virou cinza-claro
assert res[20:23] != bytes((200, 50, 30))
# Índice 6: cinza virou cinza-claro
assert res[24:27] != bytes((100, 100, 100))
# Índice 7: r=110 processa normal
assert res[28:31] != bytes((50, 50, 110))
# Índice 8: r=111, gr=44 -> PULA (olho vermelho)
assert res[32:35] == bytes((10, 44, 111))
# Índice 9: r=111, gr=45 -> processa
assert res[36:39] != bytes((10, 45, 111))
# Índice 10: gr = r*0.4 exato -> processa
assert res[40:43] != bytes((20, 48, 120))
# Índice 11: gr = r*0.4 - 1 -> PULA
assert res[44:47] == bytes((20, 47, 120))
# Índice 12: gr = r*0.4 + 1 -> processa
assert res[48:51] != bytes((20, 49, 120))
# Índice 13: preto -> cinza-claro (luz=6)
assert res[52:55] != bytes((0, 0, 0))
# Índice 14: branco -> cinza-claro (luz=255)
assert res[56:59] != bytes((255, 255, 255))

# Lista vazia / bytes vazio -> ValueError (função não trata entrada curta)
try:
    pelo_claro(b'')
    assert False, "esperava ValueError"
except ValueError:
    pass
try:
    pelo_claro(bytearray())
    assert False, "esperava ValueError"
except ValueError:
    pass

# Paleta mínima (só índices 0 e 1) -> ValueError (função não trata entrada curta)
pal_min = bytes(8)
try:
    pelo_claro(pal_min)
    assert False, "esperava ValueError"
except ValueError:
    pass

# Entrada imutável (bytes) -> retorna bytes, não bytearray (precisa de 1024 bytes para loop completo)
assert isinstance(pelo_claro(bytes(1024)), bytes)

print("CERTO")

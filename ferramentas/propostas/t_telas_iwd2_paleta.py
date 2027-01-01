from funcao import paleta

# Caso comum: cores normais (nao verde puro, nao BAM i=0)
dados = bytes([i % 256 for _ in range(4) for i in range(256)])
r = paleta(dados, 0)
assert len(r) == 256
assert all(len(c) == 4 for c in r)
assert all(c[3] == 255 for c in r)  # alpha = 255 para todos

# Verde puro (0, 255, 0) -> alpha = 0
# Ordem no arquivo: b, g, v, _ -> para (v,g,b)=(0,255,0) precisa b=0, g=255, v=0
verde_puro = bytes([0, 255, 0, 0] * 256)
r = paleta(verde_puro, 0)
assert all(c[3] == 0 for c in r)

# Limite: g = 254 (um a menos que 255) -> nao e verde puro, alpha = 255
quase_verde = bytes([0, 254, 0, 0] * 256)
r = paleta(quase_verde, 0)
assert all(c[3] == 255 for c in r)

# Limite: g = 255, v = 1 (um a mais no v) -> nao e verde puro
verde_v1 = bytes([0, 255, 1, 0] * 256)
r = paleta(verde_v1, 0)
assert all(c[3] == 255 for c in r)

# Limite: g = 255, b = 1 (um a mais no b) -> nao e verde puro
verde_b1 = bytes([1, 255, 0, 0] * 256)
r = paleta(verde_b1, 0)
assert all(c[3] == 255 for c in r)

# BAM=True, i=0 -> alpha = 0 (cor 0)
dados_bam = bytes([10, 20, 30, 0] * 256)
r = paleta(dados_bam, 0, bam=True)
assert r[0][3] == 0
assert all(c[3] == 255 for c in r[1:])

# BAM=True, i>0 e nao verde puro -> alpha = 255
r = paleta(dados_bam, 0, bam=True)
assert r[1][3] == 255
assert r[255][3] == 255

# BAM=False, i=0 -> alpha = 255 (so verde puro zera)
r = paleta(dados_bam, 0, bam=False)
assert r[0][3] == 255

# Offset nao zero: dados com 4 bytes extras no inicio
dados_com_offset = bytes(4) + dados_bam
r = paleta(dados_com_offset, 4, bam=False)  # pula os 4 primeiros bytes
assert len(r) == 256
assert r[0][3] == 255

# Dados curtos: ValueError ao ler alem do fim (slice vazio -> unpack falha)
try:
    paleta(bytes(100), 0)
    assert False, "deveria ter levantado ValueError"
except ValueError:
    pass

# Dados vazios: ValueError
try:
    paleta(bytes(), 0)
    assert False, "deveria ter levantado ValueError"
except ValueError:
    pass

# Verde puro so em uma posicao (i=10)
dados_misto = bytearray([10, 20, 30, 0] * 256)
# i=10: offset 40, bytes 40-43 -> b=0, g=255, v=0
dados_misto[40:44] = bytes([0, 255, 0, 0])
r = paleta(bytes(dados_misto), 0)
assert r[10][3] == 0
assert all(c[3] == 255 for i, c in enumerate(r) if i != 10)

# Ordem dos componentes: saida e (v, g, b, alpha)
dados_ordem = bytes([5, 10, 15, 0] * 256)  # b=5, g=10, v=15
r = paleta(dados_ordem, 0)
assert r[0][0] == 15  # v
assert r[0][1] == 10  # g
assert r[0][2] == 5   # b

print("CERTO")

from funcao import bam_da_cor

# Caso comum: 2 quadros, 3 graus
q1 = b"\x00" * 10
q2 = b"\x01" * 20
g = [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
bam = bam_da_cor([q1, q2], g)
assert bam[:8] == b"BAM V1  "
assert len(bam) > 100

# Lista vazia de quadros
bam = bam_da_cor([], [(128, 128, 128)])
assert bam[:8] == b"BAM V1  "
# n=0: header tem n=0, sem entradas, paleta, sem indices de quadro, sem dados
assert bam[8:10] == (0).to_bytes(2, "little")  # n=0

# Lista vazia de graus (paleta so com indices 0 e 13)
bam = bam_da_cor([b"abc"], [])
assert bam[:8] == b"BAM V1  "
pal = bam[24 + 12 * 1 + 4 : 24 + 12 * 1 + 4 + 1024]
assert pal[:4] == b"\0\xff\0\0"
assert pal[52:56] == b"\0\0\0\x80"

# Um quadro, um grau (limite minimo util)
bam = bam_da_cor([b"x"], [(10, 20, 30)])
assert bam[:8] == b"BAM V1  "
n = bam[8:10]
assert n == (1).to_bytes(2, "little")

# Grau com valores nos limites do byte (0 e 255)
bam = bam_da_cor([b"y"], [(0, 0, 0), (255, 255, 255)])
pal = bam[24 + 12 * 1 + 4 : 24 + 12 * 1 + 4 + 1024]
# indice 1 = (0,0,0) -> B,G,R,0 = 0,0,0,0
assert pal[4:8] == b"\0\0\0\0"
# indice 2 = (255,255,255) -> 255,255,255,0
assert pal[8:12] == b"\xff\xff\xff\0"

# Indice 13 fixo em 52:56 = \0\0\0\x80 (ja testado acima, mas reforca)
assert pal[52:56] == b"\0\0\0\x80"

# Multiplos quadros: offsets crescem
q1 = b"A" * 5
q2 = b"B" * 7
q3 = b"C" * 3
bam = bam_da_cor([q1, q2, q3], [(1, 2, 3)])
# entradas: 3 * 12 bytes = 36, comecam no byte 24
ent = bam[24:24 + 36]
# pos inicial = ol + 2*n = (24+36+4+1024) + 6 = 1094 = 0x0446
# cada entrada: TELA(4) + 0,0 + pos(4) = 12 bytes
# pos1=1094, pos2=1099, pos3=1106
assert ent[:12] == b"\x80\x00\xa0\x00\x00\x00\x00\x00\x46\x04\x00\x00"
assert ent[12:24] == b"\x80\x00\xa0\x00\x00\x00\x00\x00\x4b\x04\x00\x00"
assert ent[24:36] == b"\x80\x00\xa0\x00\x00\x00\x00\x00\x52\x04\x00\x00"

# Paleta tem 1024 bytes (256 cores * 4)
bam = bam_da_cor([b"z"], [(1, 2, 3)])
pal = bam[24 + 12 * 1 + 4 : 24 + 12 * 1 + 4 + 1024]
assert len(pal) == 1024

# Indices de quadro no final da paleta: n uint16 (0..n-1)
bam = bam_da_cor([b"a", b"b"], [(1, 2, 3)])
idx_start = 24 + 12 * 2 + 4 + 1024
idx = bam[idx_start:idx_start + 4]
assert idx == b"\0\0\x01\0"  # 0, 1 em little-endian

# Dados dos quadros concatenados no final
bam = bam_da_cor([b"ABC", b"DE"], [(1, 2, 3)])
dados = bam[-5:]
assert dados == b"ABCDE"

# Graus com mais elementos que o necessario (so usa ate len(graus))
bam = bam_da_cor([b"x"], [(1, 2, 3), (4, 5, 6), (7, 8, 9)])
pal = bam[24 + 12 * 1 + 4 : 24 + 12 * 1 + 4 + 1024]
# indices 1,2,3 preenchidos
assert pal[4:8] == b"\x03\x02\x01\0"  # B,G,R de (1,2,3)
assert pal[8:12] == b"\x06\x05\x04\0"  # (4,5,6)
assert pal[12:16] == b"\x09\x08\x07\0"  # (7,8,9)

print("CERTO")

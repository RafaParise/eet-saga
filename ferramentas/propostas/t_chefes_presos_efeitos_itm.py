from funcao import efeitos_itm

# Caso comum: ITM válido com 2 efeitos
# Layout: "ITM " + 0x66 zeros + offset(4) + i,n(4) = 0x72 bytes header
# o=0x80, i=0, n=2 -> efeitos em 0x80 e 0xB0 (cada 48 bytes)
# Precisa len >= 0xB0 + 48 = 0xE0
d = b"ITM " + b"\x00" * 0x66 + b"\x80\x00\x00\x00" + b"\x00\x00\x02\x00" + b"\x00" * (0xE0 - 0x72)
# Efeito 1 em 0x80: type=1, p1=10, p2=20 (4 bytes type+pad, 4 p1, 4 p2)
d = d[:0x80] + b"\x01\x00\x00\x00" + b"\x0a\x00\x00\x00\x14\x00\x00\x00" + d[0x8C:]
# Efeito 2 em 0xB0: type=2, p1=30, p2=40
d = d[:0xB0] + b"\x02\x00\x00\x00" + b"\x1e\x00\x00\x00\x28\x00\x00\x00" + d[0xBC:]
assert efeitos_itm(d) == [(1, 10, 20), (2, 30, 40)]

# Cabeçalho errado (não começa com "ITM ")
assert efeitos_itm(b"ITMX" + b"\x00" * 0x6E) == []

# Tamanho exato 0x72 (limite inferior: len(d) < 0x72 retorna [])
d_min = b"ITM " + b"\x00" * 0x66 + b"\x72\x00\x00\x00" + b"\x00\x00\x00\x00"
assert efeitos_itm(d_min) == []

# Tamanho 0x71 (um a menos que 0x72)
assert efeitos_itm(b"ITM " + b"\x00" * 0x6D) == []

# Tamanho 0x73 (um a mais que 0x72, mas sem efeitos válidos)
d_73 = b"ITM " + b"\x00" * 0x66 + b"\x73\x00\x00\x00" + b"\x00\x00\x00\x00" + b"\x00"
assert efeitos_itm(d_73) == []

# i=0, n=0 (lista vazia de efeitos)
d_empty = b"ITM " + b"\x00" * 0x66 + b"\x80\x00\x00\x00" + b"\x00\x00\x00\x00"
assert efeitos_itm(d_empty) == []

# i=1, n=0 (índice inicial não-zero, mas zero efeitos)
d_i1_n0 = b"ITM " + b"\x00" * 0x66 + b"\x80\x00\x00\x00" + b"\x01\x00\x00\x00"
assert efeitos_itm(d_i1_n0) == []

# i=0, n=1 (um efeito)
d_one = b"ITM " + b"\x00" * 0x66 + b"\x80\x00\x00\x00" + b"\x00\x00\x01\x00" + b"\x00" * (0xB0 - 0x72)
d_one = d_one[:0x80] + b"\x05\x00\x00\x00" + b"\x64\x00\x00\x00\xc8\x00\x00\x00" + d_one[0x8C:]
assert efeitos_itm(d_one) == [(5, 100, 200)]

# Limite k + 48 <= len(d): efeito exatamente no final (k+48 == len)
# o=0x80, i=0, n=1 -> k=0x80, k+48=0xB0, precisa len >= 0xB0
d_exact = b"ITM " + b"\x00" * 0x66 + b"\x80\x00\x00\x00" + b"\x00\x00\x01\x00" + b"\x00" * (0xB0 - 0x72)
d_exact = d_exact[:0x80] + b"\x03\x00\x00\x00" + b"\x01\x00\x00\x00\x02\x00\x00\x00" + d_exact[0x8C:]
assert efeitos_itm(d_exact) == [(3, 1, 2)]

# Limite k + 48 > len(d): efeito passa do final (deve ser ignorado pelo if)
# len=0xAF, k=0x80, k+48=0xB0 > 0xAF
d_over = b"ITM " + b"\x00" * 0x66 + b"\x80\x00\x00\x00" + b"\x00\x00\x01\x00" + b"\x00" * (0xAF - 0x72)
d_over = d_over[:0x80] + b"\x04\x00\x00\x00" + b"\x03\x00\x00\x00\x04\x00\x00\x00" + d_over[0x8C:]
assert efeitos_itm(d_over) == []

# Múltiplos efeitos (n=3)
d_multi = b"ITM " + b"\x00" * 0x66 + b"\x80\x00\x00\x00" + b"\x00\x00\x03\x00" + b"\x00" * (0x110 - 0x72)
for idx, (t, p1, p2) in enumerate([(10, 1, 2), (20, 3, 4), (30, 5, 6)]):
    k = 0x80 + 48 * idx
    d_multi = d_multi[:k] + bytes([t & 0xFF, t >> 8, 0, 0]) + p1.to_bytes(4, 'little') + p2.to_bytes(4, 'little') + d_multi[k+12:]
assert efeitos_itm(d_multi) == [(10, 1, 2), (20, 3, 4), (30, 5, 6)]

# Valores negativos em p1, p2 (signed int little-endian)
d_neg = b"ITM " + b"\x00" * 0x66 + b"\x80\x00\x00\x00" + b"\x00\x00\x01\x00" + b"\x00" * (0xB0 - 0x72)
d_neg = d_neg[:0x80] + b"\x06\x00\x00\x00" + b"\xfc\xff\xff\xff\x00\x00\x00\x00" + d_neg[0x8C:]  # p1=-4, p2=0
assert efeitos_itm(d_neg) == [(6, -4, 0)]

# offset o aponta para antes do cabeçalho (inválido, mas não deve crashar; lê lixo)
# o=0x10, i=0, n=1 -> k=0x10, k+48=0x40 <= len
d_bad_o = b"ITM " + b"\x00" * 0x66 + b"\x10\x00\x00\x00" + b"\x00\x00\x01\x00" + b"\x00" * (0x40 - 0x72)
d_bad_o = d_bad_o[:0x10] + b"\x07\x00\x00\x00" + b"\x08\x00\x00\x00\x09\x00\x00\x00" + d_bad_o[0x1C:]
assert efeitos_itm(d_bad_o) == [(7, 8, 9)]

print("CERTO")

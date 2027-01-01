from funcao import so_isso

# Caso válido base: n=1, q=1
a_hdr = bytes(0x72)
a_mid = bytes(0x1E) + (1).to_bytes(2, "little") + bytes(0x28 - 0x20)
a_rem = bytes([0xAA]) * 0x30
a_val = a_hdr + a_mid + a_rem
d_hdr = bytes(0x68) + (1).to_bytes(2, "little") + bytes(0x72 - 0x6A)
d_lado = a_mid
d_rem = a_rem
d_val = d_hdr + d_lado + d_rem
assert so_isso(a_val, d_val) is True

# n=0: d tem só cabeçalho (0x72 bytes), resto vazio
a_n0 = a_hdr + a_mid + a_rem
d_n0 = bytes(0x68) + (0).to_bytes(2, "little") + bytes(0x72 - 0x6A)
assert so_isso(a_n0, d_n0) is True

# q=0: mesmo n=1, mas q=0 no offset 0x90 de a; a e d têm 0x9A bytes (sem resto)
a_q0_mid = bytes(0x1E) + (0).to_bytes(2, "little") + bytes(0x28 - 0x20)
a_q0 = a_hdr + a_q0_mid
d_q0_hdr = bytes(0x68) + (1).to_bytes(2, "little") + bytes(0x72 - 0x6A)
d_q0_lado = a_q0_mid
d_q0 = d_q0_hdr + d_q0_lado
assert so_isso(a_q0, d_q0) is True

# Cabeçalho difere fora da zona zerada (ca != cd) -> False
a_bad_hdr = bytes(0x40) + bytes([0xFF]) * 4 + bytes(0x72 - 0x44)
d_bad_hdr = bytes(0x68) + (1).to_bytes(2, "little") + bytes(0x72 - 0x6A)
a_bad = a_bad_hdr + a_mid + a_rem
d_bad = d_bad_hdr + d_lado + d_rem
assert so_isso(a_bad, d_bad) is False

# lados[1] difere de lados[0] após zerar -> False
a_lado = a_val
d_lado_bad = d_hdr + (bytes(0x10) + bytes([0xFF]) * 2 + bytes(0x28 - 0x12)) + d_rem
assert so_isso(a_lado, d_lado_bad) is False

# Comprimento de d errado -> False
d_len_bad = d_val[:-1]
assert so_isso(a_val, d_len_bad) is False

# Resto de d não bate com a[0x9A:] * n -> False
d_rem_bad = d_hdr + d_lado + bytes([0xBB]) * 0x30
assert so_isso(a_val, d_rem_bad) is False

# Checagem struct (linha 12) falha: lados[1] em 0x20 != q*0 -> False
d_struct_bad = d_hdr + (bytes(0x20) + (5).to_bytes(2, "little") + bytes(0x28 - 0x22)) + d_rem
assert so_isso(a_val, d_struct_bad) is False

# n=2, q=1: dois lados, segundo deve ter 0x20 == q*1 = 1
a_n2 = a_hdr + a_mid + a_rem
d_n2_hdr = bytes(0x68) + (2).to_bytes(2, "little") + bytes(0x72 - 0x6A)
d_n2_lado0 = bytearray(a_mid)
d_n2_lado0[0x20:0x22] = (0).to_bytes(2, "little")
d_n2_lado1 = bytearray(a_mid)
d_n2_lado1[0x20:0x22] = (1).to_bytes(2, "little")
d_n2_rem = a_rem * 2
d_n2 = d_n2_hdr + bytes(d_n2_lado0) + bytes(d_n2_lado1) + d_n2_rem
assert so_isso(a_n2, d_n2) is True

# n=2, q=1: segundo lado com 0x20 = 0 (deveria ser 1) -> False
d_n2_bad = d_n2_hdr + bytes(d_n2_lado0) + (bytes(0x20) + (0).to_bytes(2, "little") + bytes(0x28 - 0x22)) + d_n2_rem
assert so_isso(a_n2, d_n2_bad) is False

# q=2, n=1: tamanho de d = 0x72 + (0x28 + 0x60)*1 = 0xFA
a_q2_mid = bytes(0x1E) + (2).to_bytes(2, "little") + bytes(0x28 - 0x20)
a_q2_rem = bytes([0xCC]) * 0x60
a_q2 = a_hdr + a_q2_mid + a_q2_rem
d_q2_hdr = bytes(0x68) + (1).to_bytes(2, "little") + bytes(0x72 - 0x6A)
d_q2_lado = a_q2_mid
d_q2_rem = a_q2_rem
d_q2 = d_q2_hdr + d_q2_lado + d_q2_rem
assert so_isso(a_q2, d_q2) is True

# q=2, n=1: d com tamanho para q=1 (0xCA) -> False
d_q2_lenbad = d_q2_hdr + d_q2_lado + a_rem
assert so_isso(a_q2, d_q2_lenbad) is False

print("CERTO")

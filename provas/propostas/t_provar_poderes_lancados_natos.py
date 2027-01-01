from funcao import natos

def make_buf():
    return bytearray(3000)

def w32(b, off, v):
    b[off:off+4] = v.to_bytes(4, "little")

def w16(b, off, v):
    b[off:off+2] = v.to_bytes(2, "little")

def w8(b, off, v):
    b[off] = v

def wname(b, off, s):
    b[off:off+8] = s.encode("latin1").ljust(8, b"\0")[:8]

# Caso comum: FOO entra (val10==2) e recebe +1 do primeiro registro da tabela 2
buf = make_buf()
O, N, M, R = 0x300, 3, 0x500, 2
w32(buf, 0x2A0, O); w32(buf, 0x2A4, N); w32(buf, 0x2A8, 0); w32(buf, 0x2AC, 0); w32(buf, 0x2B0, M); w32(buf, 0x2B4, R)
wname(buf, O + 0, "FOO"); w16(buf, O + 10, 2)
wname(buf, O + 12, "BAR"); w16(buf, O + 22, 1)
wname(buf, O + 24, "BAZ"); w16(buf, O + 34, 3)
wname(buf, M + 0, "FOO"); w8(buf, M + 8, 1)
wname(buf, M + 12, "FOO"); w8(buf, M + 20, 2)
wname(buf, M + 24, "BAR"); w8(buf, M + 32, 1)
data = bytes(buf)
assert natos(data) == {"FOO": 1}


# Lista vazia: n=0
buf2 = make_buf()
w32(buf2, 0x2A0, 0x300); w32(buf2, 0x2A4, 0); w32(buf2, 0x2A8, 0); w32(buf2, 0x2AC, 0); w32(buf2, 0x2B0, 0x500); w32(buf2, 0x2B4, 0)
assert natos(bytes(buf2)) == {}

# Texto vazio: nome vazio em tabela 1 (val10==2) -> chave "" entra
buf3 = make_buf()
w32(buf3, 0x2A0, 0x300); w32(buf3, 0x2A4, 1); w32(buf3, 0x2A8, 0); w32(buf3, 0x2AC, 0); w32(buf3, 0x2B0, 0x500); w32(buf3, 0x2B4, 0)
wname(buf3, 0x300, ""); w16(buf3, 0x30A, 2)
assert natos(bytes(buf3)) == {"": 0}

# Limite val10 == 2 (já coberto no caso comum)
# Limite val10 == 1 (não entra) - BAR no caso comum fica de fora
assert "BAR" not in natos(data)

# Limite val10 == 3 (não entra) - BAZ no caso comum fica de fora
assert "BAZ" not in natos(data)

# byte8 & 1 == 0 não incrementa (segundo registro FOO com byte8=2)
# FOO já tem 1 do primeiro registro; o segundo não muda
assert natos(data)["FOO"] == 1

# byte8 & 1 == 1 incrementa (já coberto)

# Nome na tabela 2 que não está na tabela 1 (BAR) -> ignorado
# (já coberto: BAR não aparece no resultado)

# r=0 (tabela 2 vazia)
buf4 = make_buf()
w32(buf4, 0x2A0, 0x300); w32(buf4, 0x2A4, 1); w32(buf4, 0x2A8, 0); w32(buf4, 0x2AC, 0); w32(buf4, 0x2B0, 0x500); w32(buf4, 0x2B4, 0)
wname(buf4, 0x300, "FOO"); w16(buf4, 0x30A, 2)
assert natos(bytes(buf4)) == {"FOO": 0}

# Múltiplos incrementos no mesmo nome
buf5 = make_buf()
w32(buf5, 0x2A0, 0x300); w32(buf5, 0x2A4, 1); w32(buf5, 0x2A8, 0); w32(buf5, 0x2AC, 0); w32(buf5, 0x2B0, 0x500); w32(buf5, 0x2B4, 3)
wname(buf5, 0x300, "FOO"); w16(buf5, 0x30A, 2)
wname(buf5, 0x500, "FOO"); w8(buf5, 0x508, 1)
wname(buf5, 0x50C, "FOO"); w8(buf5, 0x514, 1)
wname(buf5, 0x518, "FOO"); w8(buf5, 0x520, 1)
assert natos(bytes(buf5)) == {"FOO": 3}

# byte8 = 255 -> &1 == 1 incrementa
buf6 = make_buf()
w32(buf6, 0x2A0, 0x300); w32(buf6, 0x2A4, 1); w32(buf6, 0x2A8, 0); w32(buf6, 0x2AC, 0); w32(buf6, 0x2B0, 0x500); w32(buf6, 0x2B4, 1)
wname(buf6, 0x300, "FOO"); w16(buf6, 0x30A, 2)
wname(buf6, 0x500, "FOO"); w8(buf6, 0x508, 255)
assert natos(bytes(buf6)) == {"FOO": 1}

# byte8 = 0 -> &1 == 0 não incrementa
buf7 = make_buf()
w32(buf7, 0x2A0, 0x300); w32(buf7, 0x2A4, 1); w32(buf7, 0x2A8, 0); w32(buf7, 0x2AC, 0); w32(buf7, 0x2B0, 0x500); w32(buf7, 0x2B4, 1)
wname(buf7, 0x300, "FOO"); w16(buf7, 0x30A, 2)
wname(buf7, 0x500, "FOO"); w8(buf7, 0x508, 0)
assert natos(bytes(buf7)) == {"FOO": 0}

print("CERTO")

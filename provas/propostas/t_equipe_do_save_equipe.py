from funcao import equipe

def u32(v):
    return v.to_bytes(4, "little")

def u16(v):
    return v.to_bytes(2, "little")

def make_gam(o, n, records, fichas=b""):
    """Monta buffer gam: offset 0x20 tem (o, n), records a partir de o, fichas no final."""
    head = b"\0" * 0x20 + u32(o) + u32(n)
    body = b"".join(records)
    return head + body + fichas

def make_rec(ordem, ini, tam, nome=b""):
    """Um registro de 0x160 bytes: ordem em 2, ini/tam em 4, nome em 0xC0..0xDF."""
    r = bytearray(0x160)
    r[2:4] = u16(ordem)
    r[4:8] = u32(ini)
    r[8:12] = u32(tam)
    nome_bytes = (nome + b"\0")[:32]
    r[0xC0:0xC0+len(nome_bytes)] = nome_bytes
    return bytes(r)

# Calcular onde as fichas ficam: depois dos records
# records comecam em o, cada 0x160, n records
# fichas comecam em o + n * 0x160

# Caso comum: dois membros, ordem 10 e 20
o = 0x28
n = 2
fichas_start = o + n * 0x160  # 0x28 + 2*0x160 = 0x2E8
ficha1_off = fichas_start
ficha2_off = fichas_start + 6
fichas1 = b"ficha1" + b"ficha2"
gam1 = make_gam(o, n, [
    make_rec(10, ficha1_off, 6, b"Minsc"),
    make_rec(20, ficha2_off, 6, b"Jaheira"),
], fichas1)
assert equipe(gam1) == [("Minsc", b"ficha1"), ("Jaheira", b"ficha2")]

# Lista vazia: n=0
gam2 = make_gam(0x28, 0, [])
assert equipe(gam2) == []

# Um membro com tam=0 (deve ser ignorado)
o3 = 0x28
n3 = 2
fichas_start3 = o3 + n3 * 0x160
fichas3 = b"okok"
gam3 = make_gam(o3, n3, [
    make_rec(5, fichas_start3, 0, b"Vazio"),
    make_rec(15, fichas_start3, 4, b"Valido"),
], fichas3)
assert equipe(gam3) == [("Valido", b"okok")]

# Nome vazio (so nulls)
o4 = 0x28
n4 = 1
fichas_start4 = o4 + n4 * 0x160
fichas4 = b"abc"
gam4 = make_gam(o4, n4, [
    make_rec(1, fichas_start4, 3, b""),
], fichas4)
assert equipe(gam4) == [("", b"abc")]

# Limite: tam=1 (menor nao-zero)
o5 = 0x28
n5 = 1
fichas_start5 = o5 + n5 * 0x160
fichas5 = b"x"
gam5 = make_gam(o5, n5, [
    make_rec(42, fichas_start5, 1, b"Um"),
], fichas5)
assert equipe(gam5) == [("Um", b"x")]

# Ordem inversa: deve ordenar por ordem (o primeiro elemento da tupla interna)
o6 = 0x28
n6 = 3
fichas_start6 = o6 + n6 * 0x160
fichas6 = b"ccaabb"
gam6 = make_gam(o6, n6, [
    make_rec(30, fichas_start6, 2, b"C"),
    make_rec(10, fichas_start6 + 2, 2, b"A"),
    make_rec(20, fichas_start6 + 4, 2, b"B"),
], fichas6)
assert equipe(gam6) == [("A", b"aa"), ("B", b"bb"), ("C", b"cc")]

# Varios com tam=0 no meio
o7 = 0x28
n7 = 4
fichas_start7 = o7 + n7 * 0x160
fichas7 = b"aacc"
gam7 = make_gam(o7, n7, [
    make_rec(1, fichas_start7, 2, b"Um"),
    make_rec(2, fichas_start7 + 2, 0, b"Pula"),
    make_rec(3, fichas_start7 + 2, 2, b"Tres"),
    make_rec(4, fichas_start7 + 4, 0, b"Pula2"),
], fichas7)
assert equipe(gam7) == [("Um", b"aa"), ("Tres", b"cc")]

# Nome truncado em 32 bytes (0xC0..0xDF = 32 bytes, sem null cabe tudo)
nome_longo = b"Nome muito longo que passa de trinta e dois caracteres"
o8 = 0x28
n8 = 1
fichas_start8 = o8 + n8 * 0x160
fichas8 = b"z"
gam8 = make_gam(o8, n8, [
    make_rec(99, fichas_start8, 1, nome_longo),
], fichas8)
# A funcao le 32 bytes em 0xC0:0xE0, para no primeiro null; sem null, pega os 32 bytes
esperado_nome = nome_longo[:32].decode("latin1")
assert equipe(gam8) == [(esperado_nome, b"z")]

print("CERTO")

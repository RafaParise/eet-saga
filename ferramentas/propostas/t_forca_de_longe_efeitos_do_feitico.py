from funcao import efeitos_do_feitico

# Caso comum: q=1, dados validos
d1 = bytearray(0x9A + 48)
d1[0x68:0x6A] = b"\x01\x00"  # offset 0x68 = 1
d1[0x90:0x92] = b"\x01\x00"  # offset 0x90 = q=1
# Bloco em 0x9A
d1[0x9A + 2] = 2
d1[0x9A + 0x12] = 100
d1[0x9A:0x9A+2] = b"\x10\x00"      # uint16 = 16
d1[0x9A+4:0x9A+8] = b"\x20\x00\x00\x00"  # int32 = 32
d1[0x9A+8:0x9A+12] = b"\x30\x00\x00\x00" # int32 = 48
d1[0x9A+12] = 5
d1[0x9A+14:0x9A+18] = b"\x40\x00\x00\x00" # uint32 = 64
d1[0x9A+20:0x9A+28] = b"teste\0\0\0"
assert efeitos_do_feitico(bytes(d1)) == [(16, 32, 48, 5, 64, "teste")]

# q=2, dois blocos validos
d2 = bytearray(0x9A + 48 * 2)
d2[0x68:0x6A] = b"\x01\x00"
d2[0x90:0x92] = b"\x02\x00"
# Bloco 1
d2[0x9A + 2] = 2
d2[0x9A + 0x12] = 100
d2[0x9A:0x9A+2] = b"\x11\x00"
d2[0x9A+4:0x9A+8] = b"\x22\x00\x00\x00"
d2[0x9A+8:0x9A+12] = b"\x33\x00\x00\x00"
d2[0x9A+12] = 6
d2[0x9A+14:0x9A+18] = b"\x44\x00\x00\x00"
d2[0x9A+20:0x9A+28] = b"um\0\0\0\0\0\0"
# Bloco 2
d2[0x9A+48 + 2] = 2
d2[0x9A+48 + 0x12] = 100
d2[0x9A+48:0x9A+48+2] = b"\x55\x00"
d2[0x9A+48+4:0x9A+48+8] = b"\x66\x00\x00\x00"
d2[0x9A+48+8:0x9A+48+12] = b"\x77\x00\x00\x00"
d2[0x9A+48+12] = 7
d2[0x9A+48+14:0x9A+48+18] = b"\x88\x00\x00\x00"
d2[0x9A+48+20:0x9A+48+28] = b"dois\0\0\0\0"
assert efeitos_do_feitico(bytes(d2)) == [(17, 34, 51, 6, 68, "um"), (85, 102, 119, 7, 136, "dois")]

# Limite: len == 0x9A (q=0) -> lista vazia (funcao retorna [] quando q=0 passa nas validacoes)
d3 = bytearray(0x9A)
d3[0x68:0x6A] = b"\x01\x00"
d3[0x90:0x92] = b"\x00\x00"
assert efeitos_do_feitico(bytes(d3)) == []

# Limite: len == 0x9A - 1 -> None
d4 = bytearray(0x9A - 1)
d4[0x68:0x6A] = b"\x01\x00"
assert efeitos_do_feitico(bytes(d4)) is None

# Limite: valor em 0x68 == 0 -> None
d5 = bytearray(0x9A + 48)
d5[0x68:0x6A] = b"\x00\x00"
d5[0x90:0x92] = b"\x01\x00"
d5[0x9A + 2] = 2
d5[0x9A + 0x12] = 100
assert efeitos_do_feitico(bytes(d5)) is None

# Limite: valor em 0x68 == 2 -> None
d6 = bytearray(0x9A + 48)
d6[0x68:0x6A] = b"\x02\x00"
d6[0x90:0x92] = b"\x01\x00"
d6[0x9A + 2] = 2
d6[0x9A + 0x12] = 100
assert efeitos_do_feitico(bytes(d6)) is None

# Bloco invalido: p+2 != 2
d7 = bytearray(0x9A + 48)
d7[0x68:0x6A] = b"\x01\x00"
d7[0x90:0x92] = b"\x01\x00"
d7[0x9A + 2] = 3  # devia ser 2
d7[0x9A + 0x12] = 100
assert efeitos_do_feitico(bytes(d7)) is None

# Bloco invalido: p+0x12 != 100
d8 = bytearray(0x9A + 48)
d8[0x68:0x6A] = b"\x01\x00"
d8[0x90:0x92] = b"\x01\x00"
d8[0x9A + 2] = 2
d8[0x9A + 0x12] = 99  # devia ser 100
assert efeitos_do_feitico(bytes(d8)) is None

# Comprimento errado: len != 0x9A + 48*q
d9 = bytearray(0x9A + 48 + 10)  # 10 bytes a mais
d9[0x68:0x6A] = b"\x01\x00"
d9[0x90:0x92] = b"\x01\x00"
d9[0x9A + 2] = 2
d9[0x9A + 0x12] = 100
assert efeitos_do_feitico(bytes(d9)) is None

# String com null no meio
d10 = bytearray(0x9A + 48)
d10[0x68:0x6A] = b"\x01\x00"
d10[0x90:0x92] = b"\x01\x00"
d10[0x9A + 2] = 2
d10[0x9A + 0x12] = 100
d10[0x9A:0x9A+2] = b"\x99\x00"
d10[0x9A+4:0x9A+8] = b"\x00\x00\x00\x00"
d10[0x9A+8:0x9A+12] = b"\x00\x00\x00\x00"
d10[0x9A+12] = 0
d10[0x9A+14:0x9A+18] = b"\x00\x00\x00\x00"
d10[0x9A+20:0x9A+28] = b"ab\0cd\0\0\0"
assert efeitos_do_feitico(bytes(d10)) == [(153, 0, 0, 0, 0, "ab")]

# Valores negativos nos int32
d11 = bytearray(0x9A + 48)
d11[0x68:0x6A] = b"\x01\x00"
d11[0x90:0x92] = b"\x01\x00"
d11[0x9A + 2] = 2
d11[0x9A + 0x12] = 100
d11[0x9A:0x9A+2] = b"\x00\x00"
d11[0x9A+4:0x9A+8] = b"\xFF\xFF\xFF\xFF"  # -1
d11[0x9A+8:0x9A+12] = b"\xFE\xFF\xFF\xFF"  # -2
d11[0x9A+12] = 255
d11[0x9A+14:0x9A+18] = b"\xFF\xFF\xFF\xFF"  # 4294967295
d11[0x9A+20:0x9A+28] = b"neg\0\0\0\0\0"
assert efeitos_do_feitico(bytes(d11)) == [(0, -1, -2, 255, 4294967295, "neg")]

# q=3, tres blocos
d12 = bytearray(0x9A + 48 * 3)
d12[0x68:0x6A] = b"\x01\x00"
d12[0x90:0x92] = b"\x03\x00"
for i in range(3):
    base = 0x9A + 48 * i
    d12[base + 2] = 2
    d12[base + 0x12] = 100
    d12[base:base+2] = (100 + i).to_bytes(2, "little")
    d12[base+4:base+8] = (200 + i).to_bytes(4, "little", signed=True)
    d12[base+8:base+12] = (300 + i).to_bytes(4, "little", signed=True)
    d12[base+12] = 10 + i
    d12[base+14:base+18] = (400 + i).to_bytes(4, "little")
    d12[base+20:base+28] = f"b{i}\0\0\0\0\0\0".encode()
assert efeitos_do_feitico(bytes(d12)) == [
    (100, 200, 300, 10, 400, "b0"),
    (101, 201, 301, 11, 401, "b1"),
    (102, 202, 302, 12, 402, "b2"),
]

# Entrada vazia
assert efeitos_do_feitico(b"") is None

# Entrada None nao e testado (TypeError), funcao espera bytes

print("CERTO")

from funcao import efeitos_dos_golpes

# Caso comum: n=2, duas iterações com q e k variados
d = bytearray(1000)
# p=0x100 (256), n=2 em 0x64 (little-endian: 00 01 00 00 02 00)
d[0x64:0x6A] = b"\x00\x01\x00\x00\x02\x00"
# e=0x200 (512) em 0x6A (little-endian: 00 02 00 00)
d[0x6A:0x6E] = b"\x00\x02\x00\x00"
# i=0: q=1, k=0 em p + 56*0 + 0x1E = 0x11E (286) (little-endian: 01 00 00 00)
d[0x11E:0x122] = b"\x01\x00\x00\x00"
# i=1: q=2, k=1 em p + 56*1 + 0x1E = 0x156 (342) (little-endian: 02 00 01 00)
d[0x156:0x15A] = b"\x02\x00\x01\x00"
# Dados dos slices: 48 bytes cada em e + 48*z
# z=0: bytes 0x200..0x22F
d[0x200:0x230] = b"A" * 48
# z=1: bytes 0x230..0x25F
d[0x230:0x260] = b"B" * 48
# z=2: bytes 0x260..0x28F
d[0x260:0x290] = b"C" * 48
# z=3: bytes 0x290..0x2BF (para k+q=3 no i=1)
d[0x290:0x2C0] = b"D" * 48

resultado = efeitos_dos_golpes(bytes(d))
assert len(resultado) == 2
assert len(resultado[0]) == 1
assert resultado[0][0] == b"A" * 48
assert len(resultado[1]) == 2
assert resultado[1][0] == b"B" * 48
assert resultado[1][1] == b"C" * 48

# Lista vazia: n=0
d2 = bytearray(1000)
d2[0x64:0x6A] = b"\x00\x01\x00\x00\x00\x00"
d2[0x6A:0x6E] = b"\x00\x02\x00\x00"
assert efeitos_dos_golpes(bytes(d2)) == []

# Limite: n=1 (valor exato do loop executar uma vez)
d3 = bytearray(1000)
d3[0x64:0x6A] = b"\x00\x01\x00\x00\x01\x00"
d3[0x6A:0x6E] = b"\x00\x02\x00\x00"
d3[0x11E:0x122] = b"\x01\x00\x00\x00"
d3[0x200:0x230] = b"X" * 48
assert efeitos_dos_golpes(bytes(d3)) == [[b"X" * 48]]

# Limite: q=0 (slice vazio, range(k, k+0) vazio)
d4 = bytearray(1000)
d4[0x64:0x6A] = b"\x00\x01\x00\x00\x01\x00"
d4[0x6A:0x6E] = b"\x00\x02\x00\x00"
d4[0x11E:0x122] = b"\x00\x00\x05\x00"
assert efeitos_dos_golpes(bytes(d4)) == [[]]

# Limite: k=0, q=1 (primeiro slice)
d5 = bytearray(1000)
d5[0x64:0x6A] = b"\x00\x01\x00\x00\x01\x00"
d5[0x6A:0x6E] = b"\x00\x02\x00\x00"
d5[0x11E:0x122] = b"\x01\x00\x00\x00"
d5[0x200:0x230] = b"Y" * 48
assert efeitos_dos_golpes(bytes(d5)) == [[b"Y" * 48]]

# Limite: k=1, q=1 (segundo slice)
d6 = bytearray(1000)
d6[0x64:0x6A] = b"\x00\x01\x00\x00\x01\x00"
d6[0x6A:0x6E] = b"\x00\x02\x00\x00"
d6[0x11E:0x122] = b"\x01\x00\x01\x00"
d6[0x230:0x260] = b"Z" * 48
assert efeitos_dos_golpes(bytes(d6)) == [[b"Z" * 48]]

print("CERTO")

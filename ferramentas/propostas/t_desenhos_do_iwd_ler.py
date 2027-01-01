from funcao import ler

# Caso comum: .spl com 1 habilidade, 1 efeito inicial, 1 efeito na habilidade
d = bytearray(300)
# struct.unpack_from("<IHIHH", d, 0x64) -> o, n, f, i0, q0
# o=0x72 (114), n=1, f=0x9A (154), i0=0, q0=1
d[0x64:0x64+14] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x9A).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (1).to_bytes(2, 'little')
# Habilidade em o=0x72, tamanho 40: em 0x1E (30) dentro dela -> dois H (q=1, i=0) [a funcao inverte]
d[0x72+0x1E:0x72+0x1E+4] = (1).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
# Efeito inicial em f=0x9A, 48 bytes
d[0x9A:0x9A+48] = b'E' * 48
# Efeito da habilidade em f+48*0=0x9A, 48 bytes (mesmo do inicial neste caso)
cabeca, hs, ini, por_h = ler(bytes(d), 40)
assert cabeca == d[:0x72]
assert len(hs) == 1 and hs[0] == d[0x72:0x72+40]
assert ini == [d[0x9A:0x9A+48]]
assert por_h == [[d[0x9A:0x9A+48]]]

# Lista vazia de habilidades (n=0)
d2 = bytearray(200)
d2[0x64:0x64+14] = (0x72).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (0x9A).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
cabeca2, hs2, ini2, por_h2 = ler(bytes(d2), 40)
assert cabeca2 == d2[:0x72]
assert hs2 == []
assert ini2 == []
assert por_h2 == []

# Efeitos iniciais vazios (q0=0)
d3 = bytearray(200)
d3[0x64:0x64+14] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x9A).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d3[0x72+0x1E:0x72+0x1E+4] = (1).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d3[0x9A:0x9A+48] = b'F' * 48
cabeca3, hs3, ini3, por_h3 = ler(bytes(d3), 40)
assert ini3 == []
assert por_h3 == [[bytes(d3[0x9A:0x9A+48])]]

# Habilidade com efeitos vazios (q=0 na habilidade)
d4 = bytearray(200)
d4[0x64:0x64+14] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x9A).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (1).to_bytes(2, 'little')
d4[0x72+0x1E:0x72+0x1E+4] = (0).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d4[0x9A:0x9A+48] = b'G' * 48
cabeca4, hs4, ini4, por_h4 = ler(bytes(d4), 40)
assert ini4 == [d4[0x9A:0x9A+48]]
assert por_h4 == [[]]

# Limite: n=1 (um a mais que vazio), hab=40
d5 = bytearray(200)
d5[0x64:0x64+14] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x9A).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d5[0x72+0x1E:0x72+0x1E+4] = (0).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
cabeca5, hs5, ini5, por_h5 = ler(bytes(d5), 40)
assert len(hs5) == 1

# Limite: hab=56 (.itm), mesma estrutura
d6 = bytearray(300)
d6[0x64:0x64+14] = (0x72).to_bytes(4, 'little') + (1).to_bytes(2, 'little') + (0x9A).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (1).to_bytes(2, 'little')
d6[0x72+0x1E:0x72+0x1E+4] = (1).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
d6[0x9A:0x9A+48] = b'H' * 48
cabeca6, hs6, ini6, por_h6 = ler(bytes(d6), 56)
assert len(hs6) == 1 and len(hs6[0]) == 56
assert ini6 == [bytes(d6[0x9A:0x9A+48])]
assert por_h6 == [[bytes(d6[0x9A:0x9A+48])]]

# Múltiplas habilidades (n=2) - f longe das habilidades para nao sobrepor
d7 = bytearray(600)
# o=0x72, n=2, f=0x200 (512), i0=0, q0=1
d7[0x64:0x64+14] = (0x72).to_bytes(4, 'little') + (2).to_bytes(2, 'little') + (0x200).to_bytes(4, 'little') + (0).to_bytes(2, 'little') + (1).to_bytes(2, 'little')
# Habilidade 0: q=1, i=0
d7[0x72+0x1E:0x72+0x1E+4] = (1).to_bytes(2, 'little') + (0).to_bytes(2, 'little')
# Habilidade 1: q=1, i=1
d7[0x72+40+0x1E:0x72+40+0x1E+4] = (1).to_bytes(2, 'little') + (1).to_bytes(2, 'little')
# Efeitos em f=0x200
d7[0x200:0x200+48] = b'I' * 48
d7[0x200+48:0x200+96] = b'J' * 48
cabeca7, hs7, ini7, por_h7 = ler(bytes(d7), 40)
assert len(hs7) == 2
assert ini7 == [bytes(d7[0x200:0x200+48])]
assert por_h7 == [[bytes(d7[0x200:0x200+48])], [bytes(d7[0x200+48:0x200+96])]]

print("CERTO")

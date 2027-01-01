from funcao import equipar

# Caso comum: uvencbc tem classe (acolyte) e está em ARMAS? Não, uvencbc não está em ARMAS
# Testa: escreve BOLSO no offset 0x1C
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
r = equipar("uvencbc", d)
assert r[0x1C:0x20] == (7).to_bytes(4, "little"), "uvencbc: BOLSO escrito"

# uvencbm tem classe (presapp) E está em ARMAS com arma BLUN04 -> deve trocar por DAGG01
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
# offset 0x2BC = 700: o=740, q=1
d[0x2BC:0x2C4] = (740).to_bytes(4, "little") + (1).to_bytes(4, "little")
# item em 740: nome BLUN04
d[740:748] = b"BLUN04\0\0"
r = equipar("uvencbm", d)
assert r[0x1C:0x20] == (7).to_bytes(4, "little"), "uvencbm: BOLSO escrito"
assert r[740:748] == b"DAGG01\0\0", "uvencbm: arma trocada"

# uvencem tem classe (None) -> NÃO escreve BOLSO; não está em ARMAS
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
r = equipar("uvencem", d)
assert r[0x1C:0x20] == b"\x00\x00\x00\x00", "uvencem: sem classe, BOLSO não escrito"

# uvencks tem classe (None) -> NÃO escreve BOLSO; não está em ARMAS
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
r = equipar("uvencks", d)
assert r[0x1C:0x20] == b"\x00\x00\x00\x00", "uvencks: sem classe, BOLSO não escrito"

# uvencbm: arma NÃO encontrada na lista (nome diferente) -> não troca
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
d[0x2BC:0x2C4] = (740).to_bytes(4, "little") + (1).to_bytes(4, "little")
d[740:748] = b"OUTRA\0\0\0"
r = equipar("uvencbm", d)
assert r[740:748] == b"OUTRA\0\0\0", "uvencbm: arma não achada, não troca"

# uvencbm: q=0 (lista vazia) -> loop não roda
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
d[0x2BC:0x2C4] = (740).to_bytes(4, "little") + (0).to_bytes(4, "little")
r = equipar("uvencbm", d)
assert r[0x1C:0x20] == (7).to_bytes(4, "little"), "uvencbm q=0: BOLSO escrito"

# Limite: q=1, item exatamente no limite (o + 20*q - 20)
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
d[0x2BC:0x2C4] = (740).to_bytes(4, "little") + (1).to_bytes(4, "little")
d[740:748] = b"BLUN04\0\0"
r = equipar("uvencbm", d)
assert r[740:748] == b"DAGG01\0\0", "limite q=1: troca no único item"

# Limite: q=2, segundo item é o alvo
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
d[0x2BC:0x2C4] = (740).to_bytes(4, "little") + (2).to_bytes(4, "little")
d[740:748] = b"OUTRO\0\0\0"
d[760:768] = b"BLUN04\0\0"
r = equipar("uvencbm", d)
assert r[760:768] == b"DAGG01\0\0", "limite q=2: troca no segundo item"

# Nome em minúsculas no arquivo -> upper() faz match
d = bytearray(800)
d[0x1C:0x20] = b"\x00\x00\x00\x00"
d[0x2BC:0x2C4] = (740).to_bytes(4, "little") + (1).to_bytes(4, "little")
d[740:748] = b"blun04\0\0"
r = equipar("uvencbm", d)
assert r[740:748] == b"DAGG01\0\0", "case-insensitive: minúsculas match"

# Dados menores que 0x2BC -> struct.unpack_from lê lixo, mas não deve crashar (comportamento atual)
# Não testamos erro aqui; a função assume dados válidos

print("CERTO")

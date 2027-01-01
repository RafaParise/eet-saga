from funcao import magia

# Caso vazio - tamanho fixo 154
assert len(magia([])) == 154

# Caso com um efeito - tamanho 202 (154 + 48)
res = magia([(1, 10, 20, 0, 100, 1)])
assert len(res) == 202

# Cabeçalho fixo
assert magia([])[:8] == b"SPL V1  "
assert magia([])[8:16] == b"\xff\xff\xff\xff\xff\xff\xff\xff"
assert magia([])[28] == 4  # level 4 at 0x1C
assert magia([])[52] == 9  # level 9 at 0x34
assert magia([])[80:96] == b"\xff\xff\xff\xff\x00\x00\x00\x00\xff\xff\xff\xff\x00\x00\x00\x00"
assert magia([])[100:114] == b"r\x00\x00\x00\x01\x00\x9a\x00\x00\x00\x00\x00\x00\x00"
assert magia([])[114:118] == b"\x01\x00\x04\x00"
assert magia([])[126:132] == b"\x01\x00\x1e\x00\x01\x00"
assert int.from_bytes(magia([])[144:146], "little") == 0  # effect count
assert magia([])[152] == 1

# Um efeito: testa bytes do efeito (inicia em 154)
um = magia([(1, 10, 20, 0, 100, 1)])
assert int.from_bytes(um[144:146], "little") == 1  # effect count = 1
# op=1 (H little-endian)
assert um[154:156] == b"\x01\x00"
# hardcoded 2, 9
assert um[156] == 2
assert um[157] == 9
# p1=10 (i little-endian)
assert um[158:162] == b"\x0a\x00\x00\x00"
# p2=20 (I little-endian)
assert um[162:166] == b"\x14\x00\x00\x00"
# modo=0
assert um[166] == 0
# resiste=1
assert um[167] == 1
# prazo=100 (I little-endian)
assert um[168:172] == b"\x64\x00\x00\x00"
# hardcoded 100, 0
assert um[172] == 100
assert um[173] == 0
# resource vazio = 8 bytes zeros
assert um[174:182] == b"\x00" * 8
# trailing zeros
assert um[182:202] == b"\x00" * 20

# Limites de op (H: 0 a 65535)
assert magia([(0, 0, 0, 0, 0, 0)])[154:156] == b"\x00\x00"
assert magia([(65535, 0, 0, 0, 0, 0)])[154:156] == b"\xff\xff"
assert magia([(0, 0, 0, 0, 0, 0)]) != magia([(1, 0, 0, 0, 0, 0)])
assert magia([(65535, 0, 0, 0, 0, 0)]) != magia([(65534, 0, 0, 0, 0, 0)])

# Limites de p1 (i: -2147483648 a 2147483647)
assert magia([(1, -2147483648, 0, 0, 0, 0)])[158:162] == b"\x00\x00\x00\x80"
assert magia([(1, 2147483647, 0, 0, 0, 0)])[158:162] == b"\xff\xff\xff\x7f"
assert magia([(1, -2147483648, 0, 0, 0, 0)]) != magia([(1, -2147483647, 0, 0, 0, 0)])
assert magia([(1, 2147483647, 0, 0, 0, 0)]) != magia([(1, 2147483646, 0, 0, 0, 0)])

# Limites de p2 (I: 0 a 4294967295)
assert magia([(1, 0, 0, 0, 0, 0)])[162:166] == b"\x00\x00\x00\x00"
assert magia([(1, 0, 4294967295, 0, 0, 0)])[162:166] == b"\xff\xff\xff\xff"
assert magia([(1, 0, 0, 0, 0, 0)]) != magia([(1, 0, 1, 0, 0, 0)])
assert magia([(1, 0, 4294967295, 0, 0, 0)]) != magia([(1, 0, 4294967294, 0, 0, 0)])

# Limites de modo (B: 0 a 255)
assert magia([(1, 0, 0, 0, 0, 0)])[166] == 0
assert magia([(1, 0, 0, 255, 0, 0)])[166] == 255
assert magia([(1, 0, 0, 0, 0, 0)]) != magia([(1, 0, 0, 1, 0, 0)])
assert magia([(1, 0, 0, 255, 0, 0)]) != magia([(1, 0, 0, 254, 0, 0)])

# Limites de resiste (B: 0 a 255)
assert magia([(1, 0, 0, 0, 0, 0)])[167] == 0
assert magia([(1, 0, 0, 0, 0, 255)])[167] == 255
assert magia([(1, 0, 0, 0, 0, 0)]) != magia([(1, 0, 0, 0, 0, 1)])
assert magia([(1, 0, 0, 0, 0, 255)]) != magia([(1, 0, 0, 0, 0, 254)])

# Limites de prazo (I: 0 a 4294967295, mas struct usa I = 4 bytes)
assert magia([(1, 0, 0, 0, 0, 0)])[168:172] == b"\x00\x00\x00\x00"
assert magia([(1, 0, 0, 0, 4294967295, 0)])[168:172] == b"\xff\xff\xff\xff"
assert magia([(1, 0, 0, 0, 0, 0)]) != magia([(1, 0, 0, 0, 1, 0)])
assert magia([(1, 0, 0, 0, 4294967295, 0)]) != magia([(1, 0, 0, 0, 4294967294, 0)])

# Com recurso (rec non-empty): resource name preenchido
com_rec = magia([(1, 0, 0, 0, 0, 0, "ABC")])
assert com_rec[174:177] == b"ABC"
assert com_rec[177:182] == b"\x00" * 5

# Sem recurso (rec vazio ou ausente): resource name zeros
sem_rec = magia([(1, 0, 0, 0, 0, 0)])
assert sem_rec[174:182] == b"\x00" * 8
sem_rec2 = magia([(1, 0, 0, 0, 0, 0, "")])
assert sem_rec2[174:182] == b"\x00" * 8

# Múltiplos efeitos
dois = magia([(1, 1, 1, 0, 1, 0), (2, 2, 2, 1, 2, 1)])
assert len(dois) == 250
assert int.from_bytes(dois[144:146], "little") == 2
# Primeiro efeito em 154
assert dois[154:156] == b"\x01\x00"
# Segundo efeito em 154+48=202
assert dois[202:204] == b"\x02\x00"

# Igualdade
assert magia([(1, 5, 5, 0, 50, 0)]) == magia([(1, 5, 5, 0, 50, 0)])
assert magia([(1, 1, 1, 0, 1, 0), (1, 1, 1, 0, 1, 0)]) == magia([(1, 1, 1, 0, 1, 0), (1, 1, 1, 0, 1, 0)])

# Diferença
assert magia([(1, 1, 1, 0, 1, 0)]) != magia([(1, 1, 1, 0, 1, 0), (1, 1, 1, 0, 1, 0)])

print("CERTO")

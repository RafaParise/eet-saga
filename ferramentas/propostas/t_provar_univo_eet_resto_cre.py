from funcao import resto_cre

# Caso comum: efeito tamanho 48 (d[0x33]=0), 1 efeito opcode 100 (nao 233), 1 magia conhecida, 1 slot, 1 magia memorizada
d = bytearray(2000)
# 12 uint32 em 0x2A0: ko, kq, mo, mq, zo, zq, _so, _io, _iq, eo, eq
d[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (1).to_bytes(4, "little")
d[0x33] = 0  # efeito 48 bytes
# Magia conhecida em ko (12 bytes)
d[0x300:0x30C] = b"SPELL01     "
# Slot em mo (16 bytes: 4H2I) - level=1, index=0, count=1
d[0x400:0x410] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
# Magia memorizada em zo (12 bytes)
d[0x500:0x50C] = b"SPELL01     "
# Efeito em eo (48 bytes), opcode=100 no offset 0
d[0x600:0x602] = (100).to_bytes(2, "little")
# Cabecalho ate 0x2A0 e 0x2CC:0x2D4
d[0x2CC:0x2D4] = b"HEADER12"
cab, hdr, conhecidas, espacos, efeitos = resto_cre(bytes(d))
assert cab == d[:0x2A0]
assert hdr == d[0x2CC:0x2D4]
assert conhecidas == b"SPELL01     "
# funcao devolve (e[0],e[1],e[2],e[3], e[5], lista guardadas[e[4]:e[4]+e[5]])
assert espacos == [(1, 0, 0, 0, 1, [b"SPELL01     "])]
assert len(efeitos) == 1
assert efeitos[0][:2] == b"\x64\x00"  # opcode 100 little-endian

# Caso comum: efeito tamanho 264 (d[0x33]=1), opcode em offset 8
d2 = bytearray(3000)
d2[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (1).to_bytes(4, "little")
d2[0x33] = 1  # efeito 264 bytes
d2[0x300:0x30C] = b"SPELL02     "
d2[0x400:0x410] = (2).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
d2[0x500:0x50C] = b"SPELL02     "
d2[0x608:0x60C] = (200).to_bytes(4, "little")  # opcode em offset 8
d2[0x2CC:0x2D4] = b"HEADER12"
cab2, hdr2, con2, esp2, efe2 = resto_cre(bytes(d2))
assert cab2 == d2[:0x2A0]
assert hdr2 == d2[0x2CC:0x2D4]
assert con2 == b"SPELL02     "
assert esp2 == [(2, 0, 0, 0, 1, [b"SPELL02     "])]
assert len(efe2) == 1
assert efe2[0][8:12] == b"\xc8\x00\x00\x00"  # opcode 200

# Limite: d[0x33] = 0 (48) vs 1 (264) - ja coberto acima

# Lista vazia: eq=0 (sem efeitos)
d3 = bytearray(2000)
d3[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (0).to_bytes(4, "little")
d3[0x33] = 0
d3[0x300:0x30C] = b"SPELL03     "
d3[0x400:0x410] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
d3[0x500:0x50C] = b"SPELL03     "
d3[0x2CC:0x2D4] = b"HEADER12"
cab3, hdr3, con3, esp3, efe3 = resto_cre(bytes(d3))
assert efe3 == []

# Lista vazia: kq=0 (sem magias conhecidas)
d4 = bytearray(2000)
d4[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (1).to_bytes(4, "little")
d4[0x33] = 0
d4[0x400:0x410] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
d4[0x500:0x50C] = b"SPELL04     "
d4[0x600:0x602] = (100).to_bytes(2, "little")
d4[0x2CC:0x2D4] = b"HEADER12"
cab4, hdr4, con4, esp4, efe4 = resto_cre(bytes(d4))
assert con4 == b""

# Lista vazia: mq=0 (sem slots)
d5 = bytearray(2000)
d5[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (1).to_bytes(4, "little")
d5[0x33] = 0
d5[0x300:0x30C] = b"SPELL05     "
d5[0x500:0x50C] = b"SPELL05     "
d5[0x600:0x602] = (100).to_bytes(2, "little")
d5[0x2CC:0x2D4] = b"HEADER12"
cab5, hdr5, con5, esp5, efe5 = resto_cre(bytes(d5))
assert esp5 == []

# Lista vazia: zq=0 (sem magias memorizadas)
d6 = bytearray(2000)
d6[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (1).to_bytes(4, "little")
d6[0x33] = 0
d6[0x300:0x30C] = b"SPELL06     "
d6[0x400:0x410] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
d6[0x600:0x602] = (100).to_bytes(2, "little")
d6[0x2CC:0x2D4] = b"HEADER12"
cab6, hdr6, con6, esp6, efe6 = resto_cre(bytes(d6))
assert esp6 == [(1, 0, 0, 0, 1, [])]

# Filtro: efeito com opcode 233 (proficiencia) deve ser removido
d7 = bytearray(2000)
d7[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (2).to_bytes(4, "little")
d7[0x33] = 0
d7[0x300:0x30C] = b"SPELL07     "
d7[0x400:0x410] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
d7[0x500:0x50C] = b"SPELL07     "
d7[0x600:0x602] = (233).to_bytes(2, "little")  # opcode 233 - deve ser filtrado
d7[0x630:0x632] = (100).to_bytes(2, "little")  # segundo efeito opcode 100 - fica
d7[0x2CC:0x2D4] = b"HEADER12"
cab7, hdr7, con7, esp7, efe7 = resto_cre(bytes(d7))
assert len(efe7) == 1
assert efe7[0][:2] == b"\x64\x00"

# Filtro: efeito tamanho 264 com opcode 233 em offset 8
d8 = bytearray(3000)
d8[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (2).to_bytes(4, "little")
d8[0x33] = 1
d8[0x300:0x30C] = b"SPELL08     "
d8[0x400:0x410] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
d8[0x500:0x50C] = b"SPELL08     "
d8[0x608:0x60C] = (233).to_bytes(4, "little")  # filtrado
d8[0x608 + 264:0x60C + 264] = (150).to_bytes(4, "little")  # fica
d8[0x2CC:0x2D4] = b"HEADER12"
cab8, hdr8, con8, esp8, efe8 = resto_cre(bytes(d8))
assert len(efe8) == 1
assert efe8[0][8:12] == b"\x96\x00\x00\x00"

# Uppercase: magias conhecidas e memorizadas viram uppercase
d9 = bytearray(2000)
d9[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (1).to_bytes(4, "little")
d9[0x33] = 0
d9[0x300:0x30C] = b"spell09     "  # minusculo
d9[0x400:0x410] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
d9[0x500:0x50C] = b"spell09     "  # minusculo
d9[0x600:0x602] = (100).to_bytes(2, "little")
d9[0x2CC:0x2D4] = b"HEADER12"
cab9, hdr9, con9, esp9, efe9 = resto_cre(bytes(d9))
assert con9 == b"SPELL09     "
assert esp9[0][5][0] == b"SPELL09     "

# Multiplos slots (mq=2) e multiplas magias memorizadas (zq=2)
d10 = bytearray(3000)
d10[0x2A0:0x2D0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0x400).to_bytes(4, "little") + (2).to_bytes(4, "little") + (0x500).to_bytes(4, "little") + (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0x600).to_bytes(4, "little") + (1).to_bytes(4, "little")
d10[0x33] = 0
d10[0x300:0x30C] = b"SPELL10     "
d10[0x400:0x410] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little")  # slot 1
d10[0x410:0x420] = (2).to_bytes(2, "little") + (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little") + (1).to_bytes(4, "little") + (1).to_bytes(4, "little")  # slot 2
d10[0x500:0x50C] = b"SPELL10A    "
d10[0x50C:0x518] = b"SPELL10B    "
d10[0x600:0x602] = (100).to_bytes(2, "little")
d10[0x2CC:0x2D4] = b"HEADER12"
cab10, hdr10, con10, esp10, efe10 = resto_cre(bytes(d10))
assert len(esp10) == 2
assert esp10[0][5] == [b"SPELL10A    "]
assert esp10[1][5] == [b"SPELL10B    "]

print("CERTO")

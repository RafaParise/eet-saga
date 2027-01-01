from funcao import prontas

# Caso comum: 4 magias, 2 vagas cada, todas dentro do limite
# mo=0x200 (nomes), o=0x300 (entradas), n=2
c = bytearray(0x300 + 32)
c[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (2).to_bytes(4, "little")
nomes = [b"FIREBALL\0\0\0\0", b"LIGHTNIN\0\0\0\0", b"HEAL\0\0\0\0\0", b"CURE\0\0\0\0\0"]
for i, n in enumerate(nomes):
    c[0x200 + 12*i:0x200 + 12*i + 8] = n[:8]
# entrada 0: nivel=1, base=0, vagas=2, tipo=0, ini=0, q=2
c[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (2).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (2).to_bytes(4,"little")
# entrada 1: nivel=1, base=0, vagas=2, tipo=1, ini=2, q=2
c[0x310:0x320] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (2).to_bytes(2,"little") + (1).to_bytes(2,"little") + (2).to_bytes(4,"little") + (2).to_bytes(4,"little")
assert prontas(c, 0x200, 4) == {"FIREBALL": 1, "LIGHTNIN": 1, "HEAL": 1, "CURE": 1}

# Lista vazia (mn=0)
c2 = bytearray(0x2A8 + 8)
c2[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert prontas(c2, 0x200, 0) == {}

# Texto vazio nos nomes (mn>0 mas nomes vazios) - filtro final remove string vazia
c3 = bytearray(0x300 + 16)
c3[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little")
c3[0x200:0x208] = b"\0\0\0\0\0\0\0\0"
c3[0x20C:0x214] = b"\0\0\0\0\0\0\0\0"
c3[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (2).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (2).to_bytes(4,"little")
assert prontas(c3, 0x200, 2) == {}

# Limite exato: vagas=1, q=1 (dentro)
c4 = bytearray(0x300 + 16)
c4[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little")
c4[0x200:0x208] = b"SPELL\0\0\0"
c4[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (1).to_bytes(4,"little")
assert prontas(c4, 0x200, 1) == {"SPELL": 1}

# Um a menos: vagas=2, q=1 (dentro)
c5 = bytearray(0x300 + 16)
c5[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little")
c5[0x200:0x208] = b"SPELL\0\0\0"
c5[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (2).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (1).to_bytes(4,"little")
assert prontas(c5, 0x200, 1) == {"SPELL": 1}

# Um a mais: vagas=1, q=2, mn=2 - apenas o excedente vira None, o primeiro fica
c6 = bytearray(0x300 + 16)
c6[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little")
c6[0x200:0x208] = b"SPELL\0\0\0"
c6[0x20C:0x214] = b"SPELL\0\0\0"
c6[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (2).to_bytes(4,"little")
assert prontas(c6, 0x200, 2) == {"SPELL": 1}

# tipo fora de (0,1) -> ignorado
c7 = bytearray(0x300 + 16)
c7[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little")
c7[0x200:0x208] = b"SPELL\0\0\0"
c7[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (5).to_bytes(2,"little") + (2).to_bytes(2,"little") + (0).to_bytes(4,"little") + (1).to_bytes(4,"little")
assert prontas(c7, 0x200, 1) == {"SPELL": 1}

# vagas=0 -> ignorado
c8 = bytearray(0x300 + 16)
c8[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little")
c8[0x200:0x208] = b"SPELL\0\0\0"
c8[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (1).to_bytes(4,"little")
assert prontas(c8, 0x200, 1) == {"SPELL": 1}

# ini+q > mn -> min corta no mn
c9 = bytearray(0x300 + 16)
c9[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (1).to_bytes(4, "little")
c9[0x200:0x208] = b"SPELL\0\0\0"
c9[0x20C:0x214] = b"OTHER\0\0\0"
c9[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (2).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (5).to_bytes(4,"little")
assert prontas(c9, 0x200, 2) == {"SPELL": 1, "OTHER": 1}

# Múltiplas entradas contam junto (acumula) - duas entradas tipo 0, mesma magia, vagas=1 cada -> total 2 > 1 -> segundo vira None
c10 = bytearray(0x300 + 32)
c10[0x2A8:0x2B0] = (0x300).to_bytes(4, "little") + (2).to_bytes(4, "little")
c10[0x200:0x208] = b"SPELL\0\0\0"
c10[0x300:0x310] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (1).to_bytes(4,"little")
c10[0x310:0x320] = (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (1).to_bytes(2,"little") + (0).to_bytes(2,"little") + (0).to_bytes(4,"little") + (1).to_bytes(4,"little")
assert prontas(c10, 0x200, 1) == {"SPELL": 1}

print("CERTO")

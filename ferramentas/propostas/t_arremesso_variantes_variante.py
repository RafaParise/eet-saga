from funcao import variante

# Caso comum: adaga (0x10) com elemento ácido via op=12
# o=0x72 (entrada em p=0x72), oe=0xB2 (efeito em e=0xB2) - não se sobrepõem
d = bytearray(0xE2)  # 0xB2 + 0x30
d[:4] = b"ITM "
d[0x1C:0x1E] = (0x10).to_bytes(2, "little")  # cat = adaga
d[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
# entrada em p=0x72: d[p]=2, q=1, k=0
d[0x72] = 2
d[0x90:0x94] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")  # q=1, k=0 em p+0x1E
# efeito em e=0xB2: op=12, tipo>>16=1 (ácido)
d[0xB2:0xB4] = (12).to_bytes(2, "little")
d[0xBA:0xBE] = (1 << 16).to_bytes(4, "little")
assert variante(bytes(d)) == ("adaga", 0, ("acido",))

# Lista vazia: bytes vazios
assert variante(b"") is None

# Texto curto: header errado
assert variante(b"XXXX") is None

# Tamanho insuficiente (< 0x72)
curto = bytearray(0x71)
curto[:4] = b"ITM "
curto[0x1C:0x1E] = (0x10).to_bytes(2, "little")
assert variante(bytes(curto)) is None

# Cat não está em TIPOS
d2 = bytearray(0x72)
d2[:4] = b"ITM "
d2[0x1C:0x1E] = (0x99).to_bytes(2, "little")
assert variante(bytes(d2)) is None

# Cat em TIPOS mas não em ARREMESSO (bala = 0x0E) -> retorna tupla
d3 = bytearray(0x72)
d3[:4] = b"ITM "
d3[0x1C:0x1E] = (0x0E).to_bytes(2, "little")
d3[0x60:0x6E] = (5).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little")
assert variante(bytes(d3)) == ("bala", 5, ())

# Cat em ARREMESSO, n=0 -> dist=False -> None
d4 = bytearray(0x72)
d4[:4] = b"ITM "
d4[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d4[0x60:0x6E] = (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little")
assert variante(bytes(d4)) is None

# Cat em ARREMESSO, n=1 mas d[p]!=2 -> continua, dist=False -> None
# precisa len(d) >= o + 0x38 = 0x72 + 0x38 = 0xAA
d5 = bytearray(0xAA)
d5[:4] = b"ITM "
d5[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d5[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d5[0x72] = 1  # não é 2
assert variante(bytes(d5)) is None

# Cat em ARREMESSO, d[p]=2, q=0 -> dist=True, sem elementos -> tupla vazia
# precisa len(d) >= o + 0x38 = 0x72 + 0x38 = 0xAA
d6 = bytearray(0xAA)
d6[:4] = b"ITM "
d6[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d6[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d6[0x72] = 2
d6[0x90:0x94] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")  # q=0
assert variante(bytes(d6)) == ("adaga", 0, ())

# Limite: p + 0x38 == len(d) (entrada exatamente no fim)
# o=0x72, n=1 -> p=0x72, precisa len(d) >= 0x72 + 0x38 = 0xAA
d7 = bytearray(0xAA)
d7[:4] = b"ITM "
d7[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d7[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d7[0x72] = 2
d7[0x90:0x94] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
# efeito em e=0xB2 (precisa len >= 0xB2 + 0x30 = 0xE2)
d7b = bytearray(0xE2)
d7b[:4] = b"ITM "
d7b[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d7b[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d7b[0x72] = 2
d7b[0x90:0x94] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d7b[0xB2:0xB4] = (12).to_bytes(2, "little")
d7b[0xBA:0xBE] = (2 << 16).to_bytes(4, "little")  # frio
assert variante(bytes(d7b)) == ("adaga", 0, ("frio",))

# Limite: e + 0x30 == len(d) (efeito exatamente no fim)
# o=0x72, oe=0xB2 (separados), efeito em e=0xB2, precisa len >= 0xB2+0x30=0xE2
d8 = bytearray(0xE2)
d8[:4] = b"ITM "
d8[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d8[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d8[0x72] = 2
d8[0x90:0x94] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
# efeito em e=0xB2: op=12, tipo>>16=4 (eletricidade)
d8[0xB2:0xB4] = (12).to_bytes(2, "little")
d8[0xBA:0xBE] = (4 << 16).to_bytes(4, "little")
assert variante(bytes(d8)) == ("adaga", 0, ("eletricidade",))

# Elemento via op=25 (veneno)
# o=0x72, oe=0xB2, efeito em e=0xB2
d9 = bytearray(0xE2)
d9[:4] = b"ITM "
d9[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d9[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d9[0x72] = 2
d9[0x90:0x94] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d9[0xB2:0xB4] = (25).to_bytes(2, "little")
assert variante(bytes(d9)) == ("adaga", 0, ("veneno",))

# Múltiplos elementos (ácido, frio, veneno)
# o=0x72, oe=0xB2, q=3, k=0 -> efeitos em e=0xB2, 0xE2, 0x112
d10 = bytearray(0x142)
d10[:4] = b"ITM "
d10[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d10[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (3).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d10[0x72] = 2
d10[0x90:0x94] = (3).to_bytes(2, "little") + (0).to_bytes(2, "little")  # q=3, k=0
# efeito 0: ácido em e=0xB2
d10[0xB2:0xB4] = (12).to_bytes(2, "little")
d10[0xBA:0xBE] = (1 << 16).to_bytes(4, "little")
# efeito 1: frio em e=0xE2
d10[0xE2:0xE4] = (12).to_bytes(2, "little")
d10[0xEA:0xEE] = (2 << 16).to_bytes(4, "little")
# efeito 2: veneno via op=25 em e=0x112
d10[0x112:0x114] = (25).to_bytes(2, "little")
assert variante(bytes(d10)) == ("adaga", 0, ("acido", "frio", "veneno"))

# Limite cat: primeiro em TIPOS (0x05 flecha) e último (0x1B besta) - ambos em ARREMESSO? 0x05 não, 0x1B sim
# 0x05 flecha NÃO está em ARREMESSO -> retorna tupla
d11 = bytearray(0x72)
d11[:4] = b"ITM "
d11[0x1C:0x1E] = (0x05).to_bytes(2, "little")
d11[0x60:0x6E] = (7).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little")
assert variante(bytes(d11)) == ("flecha", 7, ())

# 0x19 machado ESTÁ em ARREMESSO, n=0 -> None
d12 = bytearray(0x72)
d12[:4] = b"ITM "
d12[0x1C:0x1E] = (0x19).to_bytes(2, "little")
d12[0x60:0x6E] = (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(4, "little")
assert variante(bytes(d12)) is None

# Limite tipo>>16: primeiro em ELEMENTOS (1) e último (0x40)
# o=0x72, oe=0xB2, efeito em e=0xB2
d13 = bytearray(0xE2)
d13[:4] = b"ITM "
d13[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d13[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d13[0x72] = 2
d13[0x90:0x94] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d13[0xB2:0xB4] = (12).to_bytes(2, "little")
d13[0xBA:0xBE] = (0x40 << 16).to_bytes(4, "little")  # magia
assert variante(bytes(d13)) == ("adaga", 0, ("magia",))

# Tipo>>16 não está em ELEMENTOS -> não adiciona
d14 = bytearray(0xE2)
d14[:4] = b"ITM "
d14[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d14[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d14[0x72] = 2
d14[0x90:0x94] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d14[0xB2:0xB4] = (12).to_bytes(2, "little")
d14[0xBA:0xBE] = (99 << 16).to_bytes(4, "little")  # não existe
assert variante(bytes(d14)) == ("adaga", 0, ())

# Op não é 12 nem 25 -> não adiciona
d15 = bytearray(0xE2)
d15[:4] = b"ITM "
d15[0x1C:0x1E] = (0x10).to_bytes(2, "little")
d15[0x60:0x6E] = (0).to_bytes(4, "little") + (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0xB2).to_bytes(4, "little")
d15[0x72] = 2
d15[0x90:0x94] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d15[0xB2:0xB4] = (99).to_bytes(2, "little")  # op inválido
d15[0xBA:0xBE] = (1 << 16).to_bytes(4, "little")
assert variante(bytes(d15)) == ("adaga", 0, ())

print("CERTO")

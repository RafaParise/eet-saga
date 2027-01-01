from funcao import arma

# Caso comum: arma válida com um golpe corpo (modo 1)
d = bytearray(500)
d[:4] = b"ITM "
d[0x31] = 90  # longa (PERICIAS)
# flags=0, cat=0 em 0x18
d[0x18:0x1E] = (0).to_bytes(4, "little") + (0).to_bytes(2, "little")
# peso em 0x4C
d[0x4C:0x50] = (10).to_bytes(4, "little")
# enc=0, o=0x72, n=1, oe=0x100, ini=0, q=0 em 0x60
# 0x60: enc(4), 0x64: o(4), 0x68: n(2), 0x6A: oe(4), 0x6E: ini(2), 0x70: q(2)
d[0x60:0x64] = (0).to_bytes(4, "little")      # enc
d[0x64:0x68] = (0x72).to_bytes(4, "little")   # o
d[0x68:0x6A] = (1).to_bytes(2, "little")      # n
d[0x6A:0x6E] = (0x100).to_bytes(4, "little")  # oe
d[0x6E:0x70] = (0).to_bytes(2, "little")      # ini
d[0x70:0x72] = (0).to_bytes(2, "little")      # q
# Golpe em 0x72: modo=1 (corpo), alcance=1, velocidade=4, thac0=0, lados=6, dados=1, bonus=0, tipo=3 (corte), nf=0, k=0, forca bit 0=0
d[0x72] = 1
d[0x72+0x0E:0x72+0x10] = (1).to_bytes(2, "little")  # alcance
d[0x72+0x12] = 4  # vel
d[0x72+0x14:0x72+0x16] = (0).to_bytes(2, "little", signed=True)  # thac0
d[0x72+0x16] = 6  # lados (em p+0x16, parte do <hB)
d[0x72+0x18] = 1  # dados
d[0x72+0x1A:0x72+0x1C] = (0).to_bytes(2, "little", signed=True)  # bonus
d[0x72+0x1C:0x72+0x1E] = (3).to_bytes(2, "little")  # tipo
d[0x72+0x1E:0x72+0x20] = (0).to_bytes(2, "little")  # nf
d[0x72+0x20:0x72+0x22] = (0).to_bytes(2, "little")  # k
d[0x72+0x26:0x72+0x2A] = (0).to_bytes(4, "little")  # forca
r = arma(bytes(d))
assert r is not None
assert r["pericia"] == 90
assert r["golpes"][0]["modo"] == "corpo"
assert r["golpes"][0]["dado"] == "1d6+0"
assert r["golpes"][0]["tipo"] == "corte"
assert round(r["golpes"][0]["dano"], 1) == 3.5

# Limite: pericia mínima válida (89 = bastarda)
d[0x31] = 89
assert arma(bytes(d))["pericia"] == 89

# Limite: pericia máxima válida (115 = clava)
d[0x31] = 115
assert arma(bytes(d))["pericia"] == 115

# Um a menos: pericia 88 (inválido) -> None
d[0x31] = 88
assert arma(bytes(d)) is None

# Um a mais: pericia 116 (inválido) -> None
d[0x31] = 116
assert arma(bytes(d)) is None

# Cabeçalho errado -> None
d[0x31] = 90
d[:4] = b"XXX "
assert arma(bytes(d)) is None

# Tamanho curto (< 0x72) -> None
curto = bytearray(0x71)
curto[:4] = b"ITM "
curto[0x31] = 90
assert arma(bytes(curto)) is None

# n = 0 (sem golpes) -> None (n está em 0x68)
d[:4] = b"ITM "
d[0x31] = 90
d[0x68:0x6A] = (0).to_bytes(2, "little")  # n = 0
assert arma(bytes(d)) is None

# Modo inválido (d[p] = 3) -> pula, golpes vazio -> None
d[0x68:0x6A] = (1).to_bytes(2, "little")  # n = 1
d[0x72] = 3  # modo inválido
assert arma(bytes(d)) is None

# Modo arremesso (2)
d[0x72] = 2
r = arma(bytes(d))
assert r is not None
assert r["golpes"][0]["modo"] == "arremesso"

# Modo lançador (4)
d[0x72] = 4
r = arma(bytes(d))
assert r is not None
assert r["golpes"][0]["modo"] == "lancador"

# Duas mãos (flags & 2) e larga (flags & 4)
d[0x18:0x1C] = (6).to_bytes(4, "little")  # flags = 2|4
r = arma(bytes(d))
assert r["duas"] is True
assert r["larga"] is True

# ===== NOVOS CASOS PARA COBRIR MUTAÇÕES =====

# 1. Múltiplos golpes (n=2) - testa o loop o + 0x38*i
d[:4] = b"ITM "
d[0x31] = 90
d[0x18:0x1C] = (0).to_bytes(4, "little")
d[0x64:0x68] = (0x72).to_bytes(4, "little")   # o
d[0x68:0x6A] = (2).to_bytes(2, "little")      # n = 2
d[0x6A:0x6E] = (0x100).to_bytes(4, "little")  # oe
# Golpe 1 em 0x72
d[0x72] = 1
d[0x72+0x0E:0x72+0x10] = (1).to_bytes(2, "little")
d[0x72+0x12] = 4
d[0x72+0x14:0x72+0x16] = (0).to_bytes(2, "little", signed=True)
d[0x72+0x16] = 6
d[0x72+0x18] = 1
d[0x72+0x1A:0x72+0x1C] = (0).to_bytes(2, "little", signed=True)
d[0x72+0x1C:0x72+0x1E] = (3).to_bytes(2, "little")
d[0x72+0x1E:0x72+0x20] = (2).to_bytes(2, "little")  # nf=2
d[0x72+0x20:0x72+0x22] = (0).to_bytes(2, "little")  # k=0
d[0x72+0x26:0x72+0x2A] = (0).to_bytes(4, "little")
# Golpe 2 em 0x72+0x38 = 0xAA
p2 = 0x72 + 0x38
d[p2] = 1
d[p2+0x0E:p2+0x10] = (2).to_bytes(2, "little")
d[p2+0x12] = 5
d[p2+0x14:p2+0x16] = (1).to_bytes(2, "little", signed=True)
d[p2+0x16] = 8
d[p2+0x18] = 2
d[p2+0x1A:p2+0x1C] = (2).to_bytes(2, "little", signed=True)
d[p2+0x1C:p2+0x1E] = (1).to_bytes(2, "little")
d[p2+0x1E:p2+0x20] = (0).to_bytes(2, "little")
d[p2+0x20:p2+0x22] = (0).to_bytes(2, "little")
d[p2+0x26:p2+0x2A] = (1).to_bytes(4, "little")  # forca bit 0 = 1
# Efeito 1 em 0x100 (oe): op=12, p1=2, a=1, b=1, c=5, e=1, d[p+0x13]=0
d[0x100:0x102] = (12).to_bytes(2, "little")
d[0x104:0x108] = (2).to_bytes(4, "little", signed=True)
d[0x11C:0x120] = (1).to_bytes(4, "little") + (1).to_bytes(4, "little")
d[0x10C] = 5
d[0x112] = 1
# Efeito 2 em 0x130: op=12, p1=3, a=2, b=0, c=10, e=2, d[p+0x13]=0
d[0x130:0x132] = (12).to_bytes(2, "little")
d[0x134:0x138] = (3).to_bytes(4, "little", signed=True)
d[0x14C:0x150] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little")
d[0x13C] = 10
d[0x142] = 2
r = arma(bytes(d))
assert r is not None
assert len(r["golpes"]) == 2
assert r["golpes"][0]["dado"] == "1d6+0"
assert r["golpes"][1]["dado"] == "2d8+2"
assert r["golpes"][1]["forca"] == 1
# extra1 = (2 + 1*(1+1)/2) * min(100, max(0, 1-0+1)) / 100 = 3 * 2/100 = 0.06
# extra2 = (3 + 2*(0+1)/2) * min(100, max(0, 2-0+1)) / 100 = 4 * 3/100 = 0.12
# total extra = 0.18
# dano1 = 3.5 + 0.18 = 3.68 -> 3.7
# dano2 = 2*(8+1)/2 + 2 + 0 = 11.0 (golpe 2 tem nf=0)
assert round(r["golpes"][0]["dano"], 1) == 3.7
assert round(r["golpes"][1]["dano"], 1) == 11.0

# 2. Limite min(100, max(0, c-e+1)) = 100 (c-e+1 = 100)
# c=100, e=1 -> c-e+1 = 100, mas o unpack pega e=d[p+0x13]=0, c=d[p+0x12]=100
# extra = (5+1) * min(100, max(0, 100-0+1)) / 100 = 6 * 100/100 = 6 (clamp)
d[0x72+0x1E:0x72+0x20] = (1).to_bytes(2, "little")  # nf=1
d[0x100:0x102] = (12).to_bytes(2, "little")
d[0x104:0x108] = (5).to_bytes(4, "little", signed=True)
d[0x11C:0x120] = (1).to_bytes(4, "little") + (1).to_bytes(4, "little")
d[0x10C] = 100  # c (d[p+0x0C])
d[0x112] = 1    # e (d[p+0x12])
d[0x113] = 0    # d[p+0x13]
r = arma(bytes(d))
# extra = (5+1) * min(100, max(0, 1-0+1)) / 100 = 6 * 2/100 = 0.12
# dano = 3.5 + 0.12 = 3.62 -> 3.6
assert round(r["golpes"][0]["dano"], 1) == 3.6

# 3. c-e+1 > 100 -> clamp para 100
# c=101, e=1 -> c-e+1 = 101, mas unpack pega c=1, e=0
d[0x10C] = 101
d[0x112] = 1
d[0x113] = 0
r = arma(bytes(d))
# extra = (5+1) * min(100, max(0, 1-0+1)) / 100 = 0.12 (mesmo)
assert round(r["golpes"][0]["dano"], 1) == 3.6

# 4. c-e+1 negativo -> max(0, ...) = 0
# c=0, e=5 -> c-e+1 = -4, mas unpack pega c=5, e=0
d[0x10C] = 0
d[0x112] = 5
d[0x113] = 0
r = arma(bytes(d))
# extra = (5+1) * min(100, max(0, 5-0+1)) / 100 = 6 * 6/100 = 0.36
# dano = 3.5 + 0.36 = 3.86 -> 3.9
assert round(r["golpes"][0]["dano"], 1) == 3.9

# 5. Força bit 1 (p+0x26) - testa extração de força
d[0x72+0x26:0x72+0x2A] = (2).to_bytes(4, "little")  # forca bit 1 = 1
r = arma(bytes(d))
assert r["golpes"][0]["forca"] == 0  # bit 0 é 0

d[0x72+0x26:0x72+0x2A] = (3).to_bytes(4, "little")  # forca bits 0 e 1 = 1
r = arma(bytes(d))
assert r["golpes"][0]["forca"] == 1  # bit 0 é 1

# 6. lados no limite (lados+1 no dano base)
# lados=1 -> dano base = dados * (1+1)/2 = dados
d[0x72+0x16] = 1  # lados = 1
d[0x72+0x18] = 2  # dados = 2
d[0x72+0x1A:0x72+0x1C] = (0).to_bytes(2, "little", signed=True)
d[0x72+0x26:0x72+0x2A] = (0).to_bytes(4, "little")
d[0x72+0x1E:0x72+0x20] = (0).to_bytes(2, "little")
r = arma(bytes(d))
# dano = 2 * (1+1)/2 + 0 = 2.0
assert r["golpes"][0]["dano"] == 2.0

# 7. lados=255 (máximo byte) -> lados+1 = 256
d[0x72+0x16] = 255
d[0x72+0x18] = 1
r = arma(bytes(d))
# dano = 1 * (255+1)/2 = 128.0
assert r["golpes"][0]["dano"] == 128.0

# bytes vazio -> None
assert arma(b"") is None

print("CERTO")

from funcao import tintas

# Caso comum: dois efeitos op=7 em lugares diferentes, último de cada lugar vale
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (2).to_bytes(4, "little")  # eo=0x100, en=2
# Efeito 0: op=7, cor=0x11223344, lugar=1 (p=0x100, op@0x108, cor/lugar@0x114)
cre[0x108:0x10C] = (7).to_bytes(4, "little")
cre[0x114:0x11C] = (0x11223344).to_bytes(4, "little") + (1).to_bytes(4, "little")
# Efeito 1: op=7, cor=0x55667788, lugar=2 (p=0x208, op@0x210, cor/lugar@0x21C)
cre[0x210:0x214] = (7).to_bytes(4, "little")
cre[0x21C:0x224] = (0x55667788).to_bytes(4, "little") + (2).to_bytes(4, "little")
assert tintas(cre) == {1: [0x11223344], 2: [0x55667788]}

# Mesmo lugar, dois efeitos op=7: o último vale (append + sorted dict mantém ordem de inserção do último)
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (2).to_bytes(4, "little")
cre[0x108:0x10C] = (7).to_bytes(4, "little")
cre[0x114:0x11C] = (0x11111111).to_bytes(4, "little") + (5).to_bytes(4, "little")
cre[0x210:0x214] = (7).to_bytes(4, "little")
cre[0x21C:0x224] = (0x22222222).to_bytes(4, "little") + (5).to_bytes(4, "little")
assert tintas(cre) == {5: [0x11111111, 0x22222222]}

# en = 0 (lista vazia de efeitos)
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert tintas(cre) == {}

# op != 7: efeito ignorado
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (1).to_bytes(4, "little")
cre[0x108:0x10C] = (6).to_bytes(4, "little")  # op=6, não 7
cre[0x114:0x11C] = (0xABCDEF00).to_bytes(4, "little") + (3).to_bytes(4, "little")
assert tintas(cre) == {}

# Limite op: 6 (um a menos que 7) -> ignorado
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (1).to_bytes(4, "little")
cre[0x108:0x10C] = (6).to_bytes(4, "little")
cre[0x114:0x11C] = (0x11111111).to_bytes(4, "little") + (1).to_bytes(4, "little")
assert tintas(cre) == {}

# Limite op: 7 (exato) -> incluído
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (1).to_bytes(4, "little")
cre[0x108:0x10C] = (7).to_bytes(4, "little")
cre[0x114:0x11C] = (0x22222222).to_bytes(4, "little") + (1).to_bytes(4, "little")
assert tintas(cre) == {1: [0x22222222]}

# Limite op: 8 (um a mais que 7) -> ignorado
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (1).to_bytes(4, "little")
cre[0x108:0x10C] = (8).to_bytes(4, "little")
cre[0x114:0x11C] = (0x33333333).to_bytes(4, "little") + (1).to_bytes(4, "little")
assert tintas(cre) == {}

# Múltiplos efeitos, misto op=7 e op!=7
cre = bytearray(0x400)  # buffer maior para caber 3 efeitos
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (3).to_bytes(4, "little")
# i=0: p=0x100, op@0x108, cor/lugar@0x114
cre[0x108:0x10C] = (7).to_bytes(4, "little")
cre[0x114:0x11C] = (0xAAAAAAAA).to_bytes(4, "little") + (10).to_bytes(4, "little")
# i=1: p=0x208, op@0x210, cor/lugar@0x21C
cre[0x210:0x214] = (5).to_bytes(4, "little")  # op=5 ignorado
cre[0x21C:0x224] = (0xBBBBBBBB).to_bytes(4, "little") + (20).to_bytes(4, "little")
# i=2: p=0x310, op@0x318, cor/lugar@0x324
cre[0x318:0x31C] = (7).to_bytes(4, "little")
cre[0x324:0x32C] = (0xCCCCCCCC).to_bytes(4, "little") + (10).to_bytes(4, "little")
assert tintas(cre) == {10: [0xAAAAAAAA, 0xCCCCCCCC]}

# lugar = 0 (valor válido, limite inferior)
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (1).to_bytes(4, "little")
cre[0x108:0x10C] = (7).to_bytes(4, "little")
cre[0x114:0x11C] = (0xDEADBEEF).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert tintas(cre) == {0: [0xDEADBEEF]}

# lugar grande (4294967295 = 0xFFFFFFFF, limite superior uint32)
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (1).to_bytes(4, "little")
cre[0x108:0x10C] = (7).to_bytes(4, "little")
cre[0x114:0x11C] = (0xFEEDFACE).to_bytes(4, "little") + (0xFFFFFFFF).to_bytes(4, "little")
assert tintas(cre) == {0xFFFFFFFF: [0xFEEDFACE]}

# cor = 0 (limite inferior)
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (1).to_bytes(4, "little")
cre[0x108:0x10C] = (7).to_bytes(4, "little")
cre[0x114:0x11C] = (0).to_bytes(4, "little") + (1).to_bytes(4, "little")
assert tintas(cre) == {1: [0]}

# cor = 0xFFFFFFFF (limite superior)
cre = bytearray(0x2C4 + 8)
cre[0x2C4:0x2CC] = (0x100).to_bytes(4, "little") + (1).to_bytes(4, "little")
cre[0x108:0x10C] = (7).to_bytes(4, "little")
cre[0x114:0x11C] = (0xFFFFFFFF).to_bytes(4, "little") + (1).to_bytes(4, "little")
assert tintas(cre) == {1: [0xFFFFFFFF]}

print("CERTO")

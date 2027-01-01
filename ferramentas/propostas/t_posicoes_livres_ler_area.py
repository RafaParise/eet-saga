from funcao import ler_area, struct

# Caso comum: todas as secoes com dados validos (offsets nao se sobrepoem)
d = bytearray(3000)
# gente: p=200, n=2 em 0x54
d[0x54:0x58] = (200).to_bytes(4, "little")
d[0x58:0x5A] = (2).to_bytes(2, "little")
# gente[0] em 200+0x20=232: (10, 20)
d[232:234] = (10).to_bytes(2, "little")
d[234:236] = (20).to_bytes(2, "little")
# gente[1] em 200+272+0x20=504: (30, 40)
d[504:506] = (30).to_bytes(2, "little")
d[506:508] = (40).to_bytes(2, "little")
# caixas: n=2, p=1000 em 0x5A
d[0x5A:0x5C] = (2).to_bytes(2, "little")
d[0x5C:0x60] = (1000).to_bytes(4, "little")
# caixa[0] filtro em 1000+0x20=1032: valor=2 (nao 1, entra)
d[1032:1034] = (2).to_bytes(2, "little")
# caixa[0] dados em 1000+0x22=1034: (100, 200, 300, 400)
d[1034:1036] = (100).to_bytes(2, "little")
d[1036:1038] = (200).to_bytes(2, "little")
d[1038:1040] = (300).to_bytes(2, "little")
d[1040:1042] = (400).to_bytes(2, "little")
# caixa[1] filtro em 1000+196+0x20=1228: valor=3 (nao 1, entra)
d[1228:1230] = (3).to_bytes(2, "little")
# caixa[1] dados em 1000+196+0x22=1230: (500, 600, 700, 800)
d[1230:1232] = (500).to_bytes(2, "little")
d[1232:1234] = (600).to_bytes(2, "little")
d[1234:1236] = (700).to_bytes(2, "little")
d[1236:1238] = (800).to_bytes(2, "little")
# entradas: p=2000, n=2 em 0x68
d[0x68:0x6C] = (2000).to_bytes(4, "little")
d[0x6C:0x70] = (2).to_bytes(4, "little")
# entrada[0] em 2000+32=2032: (1000, 2000)
d[2032:2034] = (1000).to_bytes(2, "little")
d[2034:2036] = (2000).to_bytes(2, "little")
# entrada[1] em 2000+104+32=2136: (3000, 4000)
d[2136:2138] = (3000).to_bytes(2, "little")
d[2138:2140] = (4000).to_bytes(2, "little")
# baus: p=2500, n=2 em 0x70
d[0x70:0x74] = (2500).to_bytes(4, "little")
d[0x74:0x76] = (2).to_bytes(2, "little")
# bau[0] em 2500+32=2532: (10000, 20000)
d[2532:2534] = (10000).to_bytes(2, "little")
d[2534:2536] = (20000).to_bytes(2, "little")
# bau[1] em 2500+192+32=2724: (30000, 40000)
d[2724:2726] = (30000).to_bytes(2, "little")
d[2726:2728] = (40000).to_bytes(2, "little")

r = ler_area(bytes(d))
assert r["gente"] == [(10, 20), (30, 40)]
assert r["caixas"] == [(100, 200, 300, 400), (500, 600, 700, 800)]
assert r["entradas"] == [(1000, 2000), (3000, 4000)]
assert r["baus"] == [(10000, 20000), (30000, 40000)]

# Lista vazia: n=0 para todas as secoes
d2 = bytearray(200)
d2[0x54:0x58] = (100).to_bytes(4, "little")
d2[0x58:0x5A] = (0).to_bytes(2, "little")
d2[0x5A:0x5C] = (0).to_bytes(2, "little")
d2[0x5C:0x60] = (200).to_bytes(4, "little")
d2[0x68:0x6C] = (300).to_bytes(4, "little")
d2[0x6C:0x70] = (0).to_bytes(4, "little")
d2[0x70:0x74] = (400).to_bytes(4, "little")
d2[0x74:0x76] = (0).to_bytes(2, "little")
r2 = ler_area(bytes(d2))
assert r2["gente"] == []
assert r2["caixas"] == []
assert r2["entradas"] == []
assert r2["baus"] == []

# Limite do filtro de caixas: valor exato 1 (deve ser filtrado)
d3 = bytearray(700)
d3[0x54:0x58] = (100).to_bytes(4, "little")
d3[0x58:0x5A] = (0).to_bytes(2, "little")
d3[0x5A:0x5C] = (1).to_bytes(2, "little")
d3[0x5C:0x60] = (400).to_bytes(4, "little")
# filtro em 400+0x20=432: valor=1 (deve pular)
d3[432:434] = (1).to_bytes(2, "little")
# dados em 434 (nao devem ser lidos)
d3[434:442] = b"\x00" * 8
d3[0x68:0x6C] = (500).to_bytes(4, "little")
d3[0x6C:0x70] = (0).to_bytes(4, "little")
d3[0x70:0x74] = (600).to_bytes(4, "little")
d3[0x74:0x76] = (0).to_bytes(2, "little")
r3 = ler_area(bytes(d3))
assert r3["caixas"] == []

# Limite do filtro de caixas: valor 0 (entra, pois != 1)
d4 = bytearray(700)
d4[0x54:0x58] = (100).to_bytes(4, "little")
d4[0x58:0x5A] = (0).to_bytes(2, "little")
d4[0x5A:0x5C] = (1).to_bytes(2, "little")
d4[0x5C:0x60] = (400).to_bytes(4, "little")
d4[432:434] = (0).to_bytes(2, "little")
d4[434:436] = (111).to_bytes(2, "little")
d4[436:438] = (222).to_bytes(2, "little")
d4[438:440] = (333).to_bytes(2, "little")
d4[440:442] = (444).to_bytes(2, "little")
d4[0x68:0x6C] = (500).to_bytes(4, "little")
d4[0x6C:0x70] = (0).to_bytes(4, "little")
d4[0x70:0x74] = (600).to_bytes(4, "little")
d4[0x74:0x76] = (0).to_bytes(2, "little")
r4 = ler_area(bytes(d4))
assert r4["caixas"] == [(111, 222, 333, 444)]

# Limite do filtro de caixas: valor 2 (entra, pois != 1)
d5 = bytearray(700)
d5[0x54:0x58] = (100).to_bytes(4, "little")
d5[0x58:0x5A] = (0).to_bytes(2, "little")
d5[0x5A:0x5C] = (1).to_bytes(2, "little")
d5[0x5C:0x60] = (400).to_bytes(4, "little")
d5[432:434] = (2).to_bytes(2, "little")
d5[434:436] = (555).to_bytes(2, "little")
d5[436:438] = (666).to_bytes(2, "little")
d5[438:440] = (777).to_bytes(2, "little")
d5[440:442] = (888).to_bytes(2, "little")
d5[0x68:0x6C] = (500).to_bytes(4, "little")
d5[0x6C:0x70] = (0).to_bytes(4, "little")
d5[0x70:0x74] = (600).to_bytes(4, "little")
d5[0x74:0x76] = (0).to_bytes(2, "little")
r5 = ler_area(bytes(d5))
assert r5["caixas"] == [(555, 666, 777, 888)]

# n=1 para cada secao (limite inferior de loop)
d6 = bytearray(1100)
d6[0x54:0x58] = (200).to_bytes(4, "little")
d6[0x58:0x5A] = (1).to_bytes(2, "little")
d6[232:234] = (1).to_bytes(2, "little")
d6[234:236] = (2).to_bytes(2, "little")
d6[0x5A:0x5C] = (1).to_bytes(2, "little")
d6[0x5C:0x60] = (400).to_bytes(4, "little")
d6[432:434] = (2).to_bytes(2, "little")
d6[434:436] = (10).to_bytes(2, "little")
d6[436:438] = (20).to_bytes(2, "little")
d6[438:440] = (30).to_bytes(2, "little")
d6[440:442] = (40).to_bytes(2, "little")
d6[0x68:0x6C] = (600).to_bytes(4, "little")
d6[0x6C:0x70] = (1).to_bytes(4, "little")
d6[632:634] = (100).to_bytes(2, "little")
d6[634:636] = (200).to_bytes(2, "little")
d6[0x70:0x74] = (800).to_bytes(4, "little")
d6[0x74:0x76] = (1).to_bytes(2, "little")
d6[832:834] = (1000).to_bytes(2, "little")
d6[834:836] = (2000).to_bytes(2, "little")
r6 = ler_area(bytes(d6))
assert r6["gente"] == [(1, 2)]
assert r6["caixas"] == [(10, 20, 30, 40)]
assert r6["entradas"] == [(100, 200)]
assert r6["baus"] == [(1000, 2000)]

# Teste de erro: dados muito curtos (struct.unpack_from lanca struct.error)
try:
    ler_area(b"curto")
    assert False, "deveria ter lancado struct.error"
except struct.error:
    pass

print("CERTO")

from funcao import efeitos

# Caso comum: arquivo ITM com 1 habilidade e 1 efeito global
b = bytearray(400)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x72+0x1E:0x72+0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
# global: oe + 48*(ig+0) = 0x100 + 48*1 = 0x130
b[0x130:0x132] = (101).to_bytes(2, "little")
b[0x130+0x1C:0x130+0x1C+12] = (10).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little", signed=True) + (30).to_bytes(4, "little")
# ability: oe + 48*(i+0) = 0x100 + 48*0 = 0x100
b[0x100:0x102] = (102).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (15).to_bytes(4, "little", signed=True) + (25).to_bytes(4, "little", signed=True) + (35).to_bytes(4, "little")
assert efeitos(bytes(b), "itm") == [(101, 10, 20, 30), (102, 15, 25, 35)]

# Caso comum: arquivo não-ITM (SPL) com 1 habilidade e 1 efeito global
b = bytearray(400)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x72+0x1E:0x72+0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x130:0x132] = (201).to_bytes(2, "little")
b[0x130+0x1C:0x130+0x1C+12] = (100).to_bytes(4, "little", signed=True) + (200).to_bytes(4, "little", signed=True) + (300).to_bytes(4, "little")
b[0x100:0x102] = (202).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (150).to_bytes(4, "little", signed=True) + (250).to_bytes(4, "little", signed=True) + (350).to_bytes(4, "little")
assert efeitos(bytes(b), "spl") == [(201, 100, 200, 300), (202, 150, 250, 350)]

# Lista vazia: bytes menor que 0x72
assert efeitos(b"", "itm") == []
assert efeitos(bytes(0x71), "itm") == []

# Limite exato: len(b) == 0x72 (cabeçalho mínimo, sem efeitos válidos)
b = bytearray(0x72)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert efeitos(bytes(b), "itm") == []

# Limite: oa + tam * (a + 1) == len(b) (habilidade no limite exato)
b = bytearray(0x72 + 0x28)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x72+0x1E:0x72+0x22] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert efeitos(bytes(b), "itm") == []

# Limite: oa + tam * (a + 1) > len(b) (habilidade passa do fim - não entra no loop)
b = bytearray(0x72 + 0x27)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert efeitos(bytes(b), "itm") == []

# Limite: o + 48 == len(b) (efeito no limite exato do filtro final)
b = bytearray(0x100 + 48)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x100:0x102] = (301).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (1).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little")
assert efeitos(bytes(b), "itm") == [(301, 1, 2, 3)]

# Limite: o + 48 > len(b) (efeito passa do fim - filtrado)
# Build full then slice to exact length
b = bytearray(400)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x100:0x102] = (401).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (1).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little")
b = b[:0x100 + 47]  # slice to exact length where o+48 > len
assert efeitos(bytes(b), "itm") == []

# ng = 0 (sem efeitos globais)
b = bytearray(400)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x72+0x1E:0x72+0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x100:0x102] = (501).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (5).to_bytes(4, "little", signed=True) + (10).to_bytes(4, "little", signed=True) + (15).to_bytes(4, "little")
assert efeitos(bytes(b), "itm") == [(501, 5, 10, 15)]

# na = 0 (sem habilidades)
b = bytearray(400)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x100:0x102] = (601).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (6).to_bytes(4, "little", signed=True) + (12).to_bytes(4, "little", signed=True) + (18).to_bytes(4, "little")
assert efeitos(bytes(b), "itm") == [(601, 6, 12, 18)]

# q = 0 (habilidade sem efeitos)
b = bytearray(400)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x72+0x1E:0x72+0x22] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x100:0x102] = (701).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (7).to_bytes(4, "little", signed=True) + (14).to_bytes(4, "little", signed=True) + (21).to_bytes(4, "little")
assert efeitos(bytes(b), "itm") == [(701, 7, 14, 21)]

# Múltiplos efeitos globais (ng > 1)
b = bytearray(400)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
b[0x100:0x102] = (801).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (8).to_bytes(4, "little", signed=True) + (16).to_bytes(4, "little", signed=True) + (24).to_bytes(4, "little")
b[0x130:0x132] = (802).to_bytes(2, "little")
b[0x130+0x1C:0x130+0x1C+12] = (9).to_bytes(4, "little", signed=True) + (18).to_bytes(4, "little", signed=True) + (27).to_bytes(4, "little")
assert efeitos(bytes(b), "itm") == [(801, 8, 16, 24), (802, 9, 18, 27)]

# Múltiplas habilidades com efeitos (ig=1 para evitar colisão global/habilidade)
b = bytearray(500)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x72+0x1E:0x72+0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x72+0x38+0x1E:0x72+0x38+0x22] = (1).to_bytes(2, "little") + (2).to_bytes(2, "little")
# global: oe + 48*(ig+0) = 0x100 + 48*1 = 0x130
b[0x130:0x132] = (901).to_bytes(2, "little")
b[0x130+0x1C:0x130+0x1C+12] = (10).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little", signed=True) + (30).to_bytes(4, "little")
# ability 0: oe + 48*(i+0) = 0x100 + 48*0 = 0x100
b[0x100:0x102] = (902).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (11).to_bytes(4, "little", signed=True) + (22).to_bytes(4, "little", signed=True) + (33).to_bytes(4, "little")
# ability 1: oe + 48*(i+1) = 0x100 + 48*2 = 0x160
b[0x160:0x162] = (903).to_bytes(2, "little")
b[0x160+0x1C:0x160+0x1C+12] = (12).to_bytes(4, "little", signed=True) + (24).to_bytes(4, "little", signed=True) + (36).to_bytes(4, "little")
assert efeitos(bytes(b), "itm") == [(901, 10, 20, 30), (902, 11, 22, 33), (903, 12, 24, 36)]

# Ordem: globais primeiro, depois habilidades (ig=1, i=0)
b = bytearray(400)
b[0x64:0x6C] = (0x72).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x72+0x1E:0x72+0x22] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
# global: oe + 48*(ig+0) = 0x100 + 48*1 = 0x130
b[0x130:0x132] = (1001).to_bytes(2, "little")
b[0x130+0x1C:0x130+0x1C+12] = (1).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little")
# ability: oe + 48*(i+0) = 0x100 + 48*0 = 0x100
b[0x100:0x102] = (1002).to_bytes(2, "little")
b[0x100+0x1C:0x100+0x1C+12] = (4).to_bytes(4, "little", signed=True) + (5).to_bytes(4, "little", signed=True) + (6).to_bytes(4, "little")
assert efeitos(bytes(b), "itm") == [(1001, 1, 2, 3), (1002, 4, 5, 6)]

print("CERTO")

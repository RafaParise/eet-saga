from funcao import textos_do_item

# Caso comum: 4 offsets fixos com strrefs > 0
d = bytearray(0x70)
d[0x08:0x0C] = (100).to_bytes(4, "little", signed=True)
d[0x0C:0x10] = (200).to_bytes(4, "little", signed=True)
d[0x50:0x54] = (300).to_bytes(4, "little", signed=True)
d[0x54:0x58] = (400).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0x70).to_bytes(4, "little")  # fx = 0x70 (fora dos dados, sem efeitos)
assert textos_do_item(d) == [(0x08, 100), (0x0C, 200), (0x50, 300), (0x54, 400)]

# Todos strrefs <= 0 nos fixos -> lista vazia
d = bytearray(0x70)
d[0x08:0x0C] = (0).to_bytes(4, "little", signed=True)
d[0x0C:0x10] = (-1).to_bytes(4, "little", signed=True)
d[0x50:0x54] = (0).to_bytes(4, "little", signed=True)
d[0x54:0x58] = (-5).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0x70).to_bytes(4, "little")
assert textos_do_item(d) == []

# Limite: strref = 0 (excluido), 1 (incluido), -1 (excluido)
d = bytearray(0x70)
d[0x08:0x0C] = (0).to_bytes(4, "little", signed=True)
d[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
d[0x50:0x54] = (-1).to_bytes(4, "little", signed=True)
d[0x54:0x58] = (999).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0x70).to_bytes(4, "little")
assert textos_do_item(d) == [(0x0C, 1), (0x54, 999)]

# Efeito opcode 139 com strref > 0
d = bytearray(0xA0)
d[0x08:0x0C] = (10).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0x70).to_bytes(4, "little")  # fx = 0x70
# Efeito em 0x70: opcode 139 em p=0x70, strref em p+4=0x74
d[0x70:0x72] = (139).to_bytes(2, "little")
d[0x74:0x78] = (555).to_bytes(4, "little", signed=True)
assert textos_do_item(d) == [(0x08, 10), (0x74, 555)]

# Efeito opcode 319 com strref > 0
d = bytearray(0xA0)
d[0x08:0x0C] = (20).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0x70).to_bytes(4, "little")
# Efeito em 0x70: opcode 319 em p=0x70, strref em p+44=0x9C
d[0x70:0x72] = (319).to_bytes(2, "little")
d[0x9C:0xA0] = (777).to_bytes(4, "little", signed=True)
assert textos_do_item(d) == [(0x08, 20), (0x9C, 777)]

# Efeito opcode 139 com strref = 0 (excluido pelo filtro final)
d = bytearray(0xA0)
d[0x08:0x0C] = (30).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0x70).to_bytes(4, "little")
d[0x70:0x72] = (139).to_bytes(2, "little")
d[0x74:0x78] = (0).to_bytes(4, "little", signed=True)
assert textos_do_item(d) == [(0x08, 30)]

# Efeito com opcode diferente (ex: 1) -> ignorado
d = bytearray(0xA0)
d[0x08:0x0C] = (40).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0x70).to_bytes(4, "little")
d[0x70:0x72] = (1).to_bytes(2, "little")
d[0x74:0x78] = (888).to_bytes(4, "little", signed=True)
assert textos_do_item(d) == [(0x08, 40)]

# Multiplos efeitos: 139 e 319 validos, um invalido
d = bytearray(0xE0)
d[0x08:0x0C] = (50).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0x70).to_bytes(4, "little")
# Efeito 1 em 0x70: opcode 139, strref=111
d[0x70:0x72] = (139).to_bytes(2, "little")
d[0x74:0x78] = (111).to_bytes(4, "little", signed=True)
# Efeito 2 em 0xA0 (0x70+48): opcode 319, strref=222
d[0xA0:0xA2] = (319).to_bytes(2, "little")
d[0xCC:0xD0] = (222).to_bytes(4, "little", signed=True)  # 0xA0+44=0xCC
# Efeito 3 em 0xD0: opcode 999, strref=333 (ignorado)
d[0xD0:0xD2] = (999).to_bytes(2, "little")
d[0xD4:0xD8] = (333).to_bytes(4, "little", signed=True)
assert textos_do_item(d) == [(0x08, 50), (0x74, 111), (0xCC, 222)]



# fx aponta para alem do fim dos dados -> loop nao roda, so fixos
d = bytearray(0x70)
d[0x08:0x0C] = (60).to_bytes(4, "little", signed=True)
d[0x6A:0x6E] = (0xFFFFFFFF).to_bytes(4, "little")  # fx enorme
assert textos_do_item(d) == [(0x08, 60)]

print("CERTO")

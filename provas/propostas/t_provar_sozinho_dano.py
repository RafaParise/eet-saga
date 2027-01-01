from funcao import dano, struct

# Caso comum: n=1, d[o]=1, carga=0, valores típicos
# o=0x70 (112), n=1, d[112]=1, d[112+0x22]=d[146]=0
# d[112+0x18]=d[136]=10, d[112+0x16]=d[134]=4 -> 10*(4+1)/2 = 25
# d[112+0x1A]=d[138]=5 (signed short), 2*struct.unpack("<I", d, 0x60)[0] = 2*3 = 6
# Total: 25 + 5 + 6 = 36
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 36

# n = 0 -> retorna 0
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (0).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 0

# d[o] != 1 (d[o] = 0) -> retorna 0
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 0
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 0

# d[o] != 1 (d[o] = 2) -> retorna 0
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 2
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 0

# Carga != 0 (struct.unpack("<H", d, o+0x22)[0] = 1) -> retorna 0
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (1).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 0

# Limite: d[o+0x18] = 0 (byte mínimo) -> 0*(4+1)/2 = 0
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 0
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 11  # 0 + 5 + 6

# Limite: d[o+0x18] = 255 (byte máximo)
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 255
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 648.5  # 255*5/2 + 5 + 6 = 637.5 + 11

# Limite: d[o+0x16] = 0 -> (0+1)/2 = 0.5
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 0
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 16  # 10*0.5 + 5 + 6 = 5 + 11

# Limite: d[o+0x16] = 255 -> (255+1)/2 = 128
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 255
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 1291  # 10*128 + 5 + 6 = 1280 + 11

# Signed short negativo em o+0x1A
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (-10).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 21  # 25 + (-10) + 6 = 21

# Signed short máximo (32767)
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (32767).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (3).to_bytes(4, "little")
assert dano(bytes(d)) == 32798  # 25 + 32767 + 6

# Valor em 0x60 = 0
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (0).to_bytes(4, "little")
assert dano(bytes(d)) == 30  # 25 + 5 + 0

# Valor em 0x60 = 4294967295 (máximo uint32)
d = bytearray(200)
d[0x64:0x68] = (0x70).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
d[0x70] = 1
d[0x70 + 0x22:0x70 + 0x24] = (0).to_bytes(2, "little")
d[0x70 + 0x18] = 10
d[0x70 + 0x16] = 4
d[0x70 + 0x1A:0x70 + 0x1C] = (5).to_bytes(2, "little", signed=True)
d[0x60:0x64] = (4294967295).to_bytes(4, "little")
assert dano(bytes(d)) == 8589934620  # 25 + 5 + 2*4294967295

# Dados muito curtos (menos de 0x64+6 = 106 bytes) -> erro do struct.unpack_from
d = bytes(50)
try:
    dano(d)
    assert False, "Deveria ter levantado erro"
except struct.error:
    pass

# o aponta fora dos limites (o=1000, dados só têm 200 bytes) -> IndexError
d = bytearray(200)
d[0x64:0x68] = (1000).to_bytes(4, "little")
d[0x68:0x6A] = (1).to_bytes(2, "little")
try:
    dano(bytes(d))
    assert False, "Deveria ter levantado erro"
except IndexError:
    pass

print("CERTO")

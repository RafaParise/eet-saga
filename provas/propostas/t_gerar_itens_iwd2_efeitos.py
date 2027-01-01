from funcao import efeitos, struct

# Caso comum .spl (passo=0x28): uma faixa, um efeito
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
b[0x11e:0x122] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x200:0x206] = (1).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True)
b[0x224:0x228] = (0).to_bytes(4, "little")
b[0x214:0x21c] = b"spell1\x00\x00"
b[0x212] = 50
b[0x213] = 0
assert efeitos(bytes(b), 0x28) == [(1, 100, 0, "spell1", 50)]

# Caso comum .itm (passo=0x38): faixa em 0x6e + uma faixa em ao
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
b[0x6e:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x11e:0x122] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x200:0x206] = (2).to_bytes(2, "little") + b"\x00\x00" + (200).to_bytes(4, "little", signed=True)
b[0x224:0x228] = (1).to_bytes(4, "little")
b[0x214:0x21c] = b"spell2\x00\x00"
b[0x212] = 75
b[0x213] = 25
assert efeitos(bytes(b), 0x38) == [(2, 200, 1, "spell2", 50), (2, 200, 1, "spell2", 50)]

# Lista vazia (an=0, sem faixa em 0x6e)
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
assert efeitos(bytes(b), 0x28) == []

# Múltiplos efeitos na mesma faixa (n=2)
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
b[0x11e:0x122] = (2).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x200:0x206] = (1).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True)
b[0x224:0x228] = (0).to_bytes(4, "little")
b[0x214:0x21c] = b"spell1\x00\x00"
b[0x212] = 50
b[0x213] = 0
b[0x230:0x236] = (2).to_bytes(2, "little") + b"\x00\x00" + (200).to_bytes(4, "little", signed=True)
b[0x254:0x258] = (1).to_bytes(4, "little")
b[0x244:0x24c] = b"spell2\x00\x00"
b[0x242] = 75
b[0x243] = 25
assert efeitos(bytes(b), 0x28) == [(1, 100, 0, "spell1", 50), (2, 200, 1, "spell2", 50)]

# Múltiplas faixas (an=2)
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
b[0x11e:0x122] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x146:0x14a] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200:0x206] = (1).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True)
b[0x224:0x228] = (0).to_bytes(4, "little")
b[0x214:0x21c] = b"spell1\x00\x00"
b[0x212] = 50
b[0x213] = 0
b[0x230:0x236] = (2).to_bytes(2, "little") + b"\x00\x00" + (200).to_bytes(4, "little", signed=True)
b[0x254:0x258] = (1).to_bytes(4, "little")
b[0x244:0x24c] = b"spell2\x00\x00"
b[0x242] = 75
b[0x243] = 25
assert efeitos(bytes(b), 0x28) == [(1, 100, 0, "spell1", 50), (2, 200, 1, "spell2", 50)]

# Nome de magia vazio (bytes nulos)
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
b[0x11e:0x122] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x200:0x206] = (1).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True)
b[0x224:0x228] = (0).to_bytes(4, "little")
b[0x214:0x21c] = b"\x00" * 8
b[0x212] = 50
b[0x213] = 0
assert efeitos(bytes(b), 0x28) == [(1, 100, 0, "", 50)]

# Chance máxima (255 - 0 = 255)
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
b[0x11e:0x122] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x200:0x206] = (1).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True)
b[0x224:0x228] = (0).to_bytes(4, "little")
b[0x214:0x21c] = b"spell1\x00\x00"
b[0x212] = 255
b[0x213] = 0
assert efeitos(bytes(b), 0x28) == [(1, 100, 0, "spell1", 255)]

# Chance mínima (0 - 255 = -255)
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
b[0x11e:0x122] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
b[0x200:0x206] = (1).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True)
b[0x224:0x228] = (0).to_bytes(4, "little")
b[0x214:0x21c] = b"spell1\x00\x00"
b[0x212] = 0
b[0x213] = 255
assert efeitos(bytes(b), 0x28) == [(1, 100, 0, "spell1", -255)]

# .itm com an=0 (apenas faixa em 0x6e)
b = bytearray(1000)
b[0x64:0x6c] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(2, "little")
b[0x6e:0x72] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200:0x206] = (1).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True)
b[0x224:0x228] = (0).to_bytes(4, "little")
b[0x214:0x21c] = b"spell1\x00\x00"
b[0x212] = 50
b[0x213] = 0
assert efeitos(bytes(b), 0x38) == [(1, 100, 0, "spell1", 50)]

# Erro: bytes curtos (struct.error)
try:
    efeitos(b"short", 0x28)
    assert False, "esperava struct.error"
except struct.error:
    pass

# Erro: bytes vazios (struct.error)
try:
    efeitos(b"", 0x28)
    assert False, "esperava struct.error"
except struct.error:
    pass

print("CERTO")

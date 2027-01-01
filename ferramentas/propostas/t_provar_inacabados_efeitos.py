from funcao import efeitos

# Caso comum: item encontrado com efeitos
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")  # o = 0x300
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")       # n = 1
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"  # nome do item (8 bytes)
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(10, 5, 20)}

# Limite: n = 0 (lista vazia)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (0).to_bytes(4, "little")
assert efeitos(bytes(ficha), "qualquer") == set()

# Limite: item não encontrado (n=1 mas nome diferente)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"OUTRO\0\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == set()

# Limite: comparação case-insensitive (item em maiúsculas na ficha, minúsculas na busca)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(10, 5, 20)}

# Limite: múltiplos efeitos do mesmo item (set remove duplicados)
ficha = bytearray(0x300 + 264 * 2)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (2).to_bytes(4, "little")
bloco1 = bytearray(264)
bloco1[0x8C:0x94] = b"ESPADA\0\0"
bloco1[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
bloco2 = bytearray(264)
bloco2[0x8C:0x94] = b"ESPADA\0\0"
bloco2[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco1
ficha[0x300+264:0x300+528] = bloco2
assert efeitos(bytes(ficha), "espada") == {(10, 5, 20)}

# Limite: p1 negativo (signed int)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (-5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(10, -5, 20)}

# Limite: p2 no máximo uint32
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (0xFFFFFFFF).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(10, 5, 0xFFFFFFFF)}

# Limite: op no máximo uint32
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (0xFFFFFFFF).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(0xFFFFFFFF, 5, 20)}

# busca vazia casa com efeito sem item (quem chama sempre passa um item)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"\0\0\0\0\0\0\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "") == {(10, 5, 20)}

# Dois itens diferentes, só um casa
ficha = bytearray(0x300 + 264 * 2)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (2).to_bytes(4, "little")
bloco1 = bytearray(264)
bloco1[0x8C:0x94] = b"ESPADA\0\0"
bloco1[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
bloco2 = bytearray(264)
bloco2[0x8C:0x94] = b"ESCUDO\0\0"
bloco2[8:28] = (99).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco1
ficha[0x300+264:0x300+528] = bloco2
assert efeitos(bytes(ficha), "espada") == {(10, 5, 20)}

# Limite: n=2, só o segundo item casa (testa range e índice)
ficha = bytearray(0x300 + 264 * 2)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (2).to_bytes(4, "little")
bloco1 = bytearray(264)
bloco1[0x8C:0x94] = b"OUTRO\0\0\0"
bloco1[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
bloco2 = bytearray(264)
bloco2[0x8C:0x94] = b"ESPADA\0\0"
bloco2[8:28] = (99).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (1).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco1
ficha[0x300+264:0x300+528] = bloco2
assert efeitos(bytes(ficha), "espada") == {(99, 1, 2)}

# Limite: n=2, ambos casam com efeitos diferentes (testa set com múltiplos elementos)
ficha = bytearray(0x300 + 264 * 2)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (2).to_bytes(4, "little")
bloco1 = bytearray(264)
bloco1[0x8C:0x94] = b"ESPADA\0\0"
bloco1[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
bloco2 = bytearray(264)
bloco2[0x8C:0x94] = b"ESPADA\0\0"
bloco2[8:28] = (11).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (6).to_bytes(4, "little", signed=True) + (21).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco1
ficha[0x300+264:0x300+528] = bloco2
assert efeitos(bytes(ficha), "espada") == {(10, 5, 20), (11, 6, 21)}

# Limite: p1 = 0 (zero signed int)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(10, 0, 20)}

# Limite: p1 = -2147483648 (min int32)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (-2147483648).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(10, -2147483648, 20)}

# Limite: p1 = 2147483647 (max int32)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (2147483647).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(10, 2147483647, 20)}

# Limite: op = 0
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(0, 5, 20)}

# Limite: item com prefixo igual não casa (testa comparação exata após split)
ficha = bytearray(0x300 + 264)
ficha[0x2C4:0x2C8] = (0x300).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x300:0x300+264] = bloco
assert efeitos(bytes(ficha), "esp") == set()

# Limite: offset o diferente de 0x300 (testa unpack_from no offset correto)
ficha = bytearray(0x400 + 264)
ficha[0x2C4:0x2C8] = (0x400).to_bytes(4, "little")
ficha[0x2C8:0x2CC] = (1).to_bytes(4, "little")
bloco = bytearray(264)
bloco[0x8C:0x94] = b"ESPADA\0\0"
bloco[8:28] = (10).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little")
ficha[0x400:0x400+264] = bloco
assert efeitos(bytes(ficha), "espada") == {(10, 5, 20)}

print("CERTO")

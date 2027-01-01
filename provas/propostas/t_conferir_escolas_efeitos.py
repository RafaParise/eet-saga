from funcao import efeitos, struct

# Caso comum: SPL com dois efeitos CHAMA
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (2).to_bytes(2, "little")
b[0x100 + 0x28 * 0 + 0x1E:0x100 + 0x28 * 0 + 0x1E+4] = (20).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 10:0x200 + 48 * 10+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 10 + 0x14:0x200 + 48 * 10 + 0x1C] = b"fire\0\0\0\0"
b[0x200 + 48 * 11:0x200 + 48 * 11+2] = (147).to_bytes(2, "little")
b[0x200 + 48 * 11 + 0x14:0x200 + 48 * 11 + 0x1C] = b"ice\0\0\0\0"
assert efeitos(bytes(b)) == ["fire", "ice"]

# ITM (nao SPL) usa tam=0x38
b = bytearray(3000)
b[:3] = b"ITM"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (5).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 5:0x200 + 48 * 5+2] = (148).to_bytes(2, "little")
b[0x200 + 48 * 5 + 0x14:0x200 + 48 * 5 + 0x1C] = b"heal\0\0\0"
assert efeitos(bytes(b)) == ["heal"]

# Limite inferior: tipo 145 (um a menos que 146) nao entra
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 10:0x200 + 48 * 10+2] = (145).to_bytes(2, "little")
b[0x200 + 48 * 10 + 0x14:0x200 + 48 * 10 + 0x1C] = b"nope\0\0\0"
assert efeitos(bytes(b)) == []

# Limite exato: tipo 146 entra
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 10:0x200 + 48 * 10+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 10 + 0x14:0x200 + 48 * 10 + 0x1C] = b"yes\0\0\0\0"
assert efeitos(bytes(b)) == ["yes"]

# Limite superior: tipo 326 entra, 327 nao
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 10:0x200 + 48 * 10+2] = (326).to_bytes(2, "little")
b[0x200 + 48 * 10 + 0x14:0x200 + 48 * 10 + 0x1C] = b"top\0\0\0\0"
assert efeitos(bytes(b)) == ["top"]
b[0x200 + 48 * 10:0x200 + 48 * 10+2] = (327).to_bytes(2, "little")
assert efeitos(bytes(b)) == []

# Faixa vazia (de=0, q=0) e n=0
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
assert efeitos(bytes(b)) == []

# Multiplas faixas, indices fora de ordem, duplicados removidos
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (2).to_bytes(2, "little")
b[0x100 + 0x28 * 0 + 0x1E:0x100 + 0x28 * 0 + 0x1E+4] = (15).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x100 + 0x28 * 1 + 0x1E:0x100 + 0x28 * 1 + 0x1E+4] = (10).to_bytes(2, "little") + (2).to_bytes(2, "little")
b[0x200 + 48 * 10:0x200 + 48 * 10+2] = (171).to_bytes(2, "little")
b[0x200 + 48 * 10 + 0x14:0x200 + 48 * 10 + 0x1C] = b"a\0\0\0\0\0"
b[0x200 + 48 * 11:0x200 + 48 * 11+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 11 + 0x14:0x200 + 48 * 11 + 0x1C] = b"b\0\0\0\0\0"
b[0x200 + 48 * 12:0x200 + 48 * 12+2] = (147).to_bytes(2, "little")
b[0x200 + 48 * 12 + 0x14:0x200 + 48 * 12 + 0x1C] = b"c\0\0\0\0\0"
b[0x200 + 48 * 13:0x200 + 48 * 13+2] = (148).to_bytes(2, "little")
b[0x200 + 48 * 13 + 0x14:0x200 + 48 * 13 + 0x1C] = b"d\0\0\0\0\0"
b[0x200 + 48 * 15:0x200 + 48 * 15+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 15 + 0x14:0x200 + 48 * 15 + 0x1C] = b"e\0\0\0\0\0"
assert efeitos(bytes(b)) == ["a", "b", "c", "d", "e"]

# Nome com null no meio: so ate o primeiro null
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 10:0x200 + 48 * 10+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 10 + 0x14:0x200 + 48 * 10 + 0x1C] = b"ab\0cd\0\0"
assert efeitos(bytes(b)) == ["ab"]

# SPL com n>0: tam=0x28 importa (diferenca entre 0x28 e 0x38 muda o offset das faixas extras)
# indices 12 e 13 (diferenca de 1 faixa)
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (1).to_bytes(2, "little")
# faixa 0 (i=0): offset 0x11E -> ini=12, qt=1
b[0x11E:0x11E+4] = (12).to_bytes(2, "little") + (1).to_bytes(2, "little")
# faixa 1 (i=1): offset SPL=0x100+0x28+0x1E=0x146, ITM=0x100+0x38+0x1E=0x156
b[0x146:0x146+4] = (13).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 12:0x200 + 48 * 12+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 12 + 0x14:0x200 + 48 * 12 + 0x1C] = b"idx12\0\0"
b[0x200 + 48 * 13:0x200 + 48 * 13+2] = (147).to_bytes(2, "little")
b[0x200 + 48 * 13 + 0x14:0x200 + 48 * 13 + 0x1C] = b"idx13\0\0"
assert efeitos(bytes(b)) == ["idx12", "idx13"]

# ITM com n>0: tam=0x38 importa
b = bytearray(3000)
b[:3] = b"ITM"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (1).to_bytes(2, "little")
# faixa 0 (i=0): offset 0x11E
b[0x11E:0x11E+4] = (12).to_bytes(2, "little") + (1).to_bytes(2, "little")
# faixa 1 (i=1): offset ITM=0x100+0x38+0x1E=0x156
b[0x156:0x156+4] = (13).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 12:0x200 + 48 * 12+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 12 + 0x14:0x200 + 48 * 12 + 0x1C] = b"idx12\0\0"
b[0x200 + 48 * 13:0x200 + 48 * 13+2] = (147).to_bytes(2, "little")
b[0x200 + 48 * 13 + 0x14:0x200 + 48 * 13 + 0x1C] = b"idx13\0\0"
assert efeitos(bytes(b)) == ["idx12", "idx13"]

# Offset das faixas: cab + tam*i + 0x1E (sinal +, nao -)
# Se fosse -, com i=1 o offset seria menor e leriamos lixo
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x11E:0x11E+4] = (12).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x146:0x146+4] = (13).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 12:0x200 + 48 * 12+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 12 + 0x14:0x200 + 48 * 12 + 0x1C] = b"idx12\0\0"
b[0x200 + 48 * 13:0x200 + 48 * 13+2] = (147).to_bytes(2, "little")
b[0x200 + 48 * 13 + 0x14:0x200 + 48 * 13 + 0x1C] = b"idx13\0\0"
assert efeitos(bytes(b)) == ["idx12", "idx13"]

# Fatia do nome: base + 48*k + 0x14 ate base + 48*k + 0x1C (exclusivo, 8 bytes)
# Se fim fosse 0x1D (29), incluiria um byte extra
b = bytearray(3000)
b[:3] = b"SPL"
b[0x64:0x64+12] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x200).to_bytes(4, "little") + (10).to_bytes(2, "little") + (1).to_bytes(2, "little")
b[0x200 + 48 * 10:0x200 + 48 * 10+2] = (146).to_bytes(2, "little")
b[0x200 + 48 * 10 + 0x14:0x200 + 48 * 10 + 0x1C] = b"abcdefgh"
b[0x200 + 48 * 10 + 0x1C] = ord("X")
assert efeitos(bytes(b)) == ["abcdefgh"]

# Bytes vazios: struct.unpack_from levanta erro (comportamento atual)
b = b""
try:
    efeitos(b)
    assert False, "esperava erro"
except (ValueError, struct.error):
    pass

print("CERTO")

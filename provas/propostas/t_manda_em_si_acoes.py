from funcao import acoes

# Caso comum: duas acoes validas
dlg = bytearray(0x60)
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")  # o
dlg[0x2C:0x30] = (2).to_bytes(4, "little")      # n
dlg[0x30:0x34] = (0x40).to_bytes(4, "little")   # a0
dlg[0x34:0x38] = (5).to_bytes(4, "little")      # t0
dlg[0x38:0x3C] = (0x50).to_bytes(4, "little")   # a1
dlg[0x3C:0x40] = (7).to_bytes(4, "little")      # t1
dlg[0x40:0x45] = b"acao1"
dlg[0x50:0x57] = b"acao2\nl"
assert acoes(bytes(dlg)) == [["acao1"], ["acao2", "l"]]

# n = 0: lista vazia
dlg = bytearray(0x30)
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (0).to_bytes(4, "little")
assert acoes(bytes(dlg)) == []

# o alem do buffer: max(0, len-o)//8 = 0
dlg = bytearray(0x30)
dlg[0x28:0x2C] = (100).to_bytes(4, "little")
dlg[0x2C:0x30] = (5).to_bytes(4, "little")
assert acoes(bytes(dlg)) == []

# limite exato: len(dlg) - o == 8 (cabe 1 entrada)
dlg = bytearray(0x40)
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (1).to_bytes(4, "little")
dlg[0x30:0x34] = (0x38).to_bytes(4, "little")
dlg[0x34:0x38] = (3).to_bytes(4, "little")
dlg[0x38:0x3B] = b"abc"
assert acoes(bytes(dlg)) == [["abc"]]

# um a menos: len(dlg) - o == 7 (nao cabe nenhuma) - nao escreve a entrada para nao estender o buffer
dlg = bytearray(0x37)  # 55 bytes = 0x30 + 7
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (1).to_bytes(4, "little")
# nao escreve a entrada em 0x30:0x38 para manter len=55
assert acoes(bytes(dlg)) == []

# um a mais: len(dlg) - o == 16 (cabe 2, mas n=1 limita)
dlg = bytearray(0x48)
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (1).to_bytes(4, "little")
dlg[0x30:0x34] = (0x40).to_bytes(4, "little")
dlg[0x34:0x38] = (3).to_bytes(4, "little")
dlg[0x40:0x43] = b"abc"
assert acoes(bytes(dlg)) == [["abc"]]

# t = 0: acao vazia vira lista vazia
dlg = bytearray(0x40)
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (1).to_bytes(4, "little")
dlg[0x30:0x34] = (0x38).to_bytes(4, "little")
dlg[0x34:0x38] = (0).to_bytes(4, "little")
assert acoes(bytes(dlg)) == [[]]

# texto so com espacos/quebras: filtro remove
# buffer exato: header 0x30 + entry 8 + string 6 = 0x3E = 62 bytes
dlg = bytearray(0x3E)
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (1).to_bytes(4, "little")
dlg[0x30:0x34] = (0x38).to_bytes(4, "little")
dlg[0x34:0x38] = (6).to_bytes(4, "little")
dlg[0x38:0x3E] = b"  \n\t "
assert acoes(bytes(dlg)) == [[]]

# a + t alem do buffer: decode lixo, mas nao quebra
dlg = bytearray(0x40)
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (1).to_bytes(4, "little")
dlg[0x30:0x34] = (200).to_bytes(4, "little")
dlg[0x34:0x38] = (10).to_bytes(4, "little")
assert acoes(bytes(dlg)) == [[]]

# n maior que o espaco: min limita pelo espaco (len-o=8 -> max 1 entrada)
dlg = bytearray(0x38)  # 56 bytes = 0x30 + 8
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (10).to_bytes(4, "little")
dlg[0x30:0x34] = (0x38).to_bytes(4, "little")
dlg[0x34:0x38] = (3).to_bytes(4, "little")
# string at 0x38 would extend buffer, so put it at 0x38 (end of buffer)
# Actually need buffer of 0x3B to hold string, but then len-o=11 -> max 1
# Use buffer 0x3B = 59 bytes
dlg = bytearray(0x3B)
dlg[0x28:0x2C] = (0x30).to_bytes(4, "little")
dlg[0x2C:0x30] = (10).to_bytes(4, "little")
dlg[0x30:0x34] = (0x38).to_bytes(4, "little")
dlg[0x34:0x38] = (3).to_bytes(4, "little")
dlg[0x38:0x3B] = b"abc"
assert acoes(bytes(dlg)) == [["abc"]]

print("CERTO")

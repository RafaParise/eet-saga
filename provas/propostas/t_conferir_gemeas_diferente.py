from funcao import diferente

# 1. Tamanhos diferentes
assert diferente(b"abc", b"abcd") == ["tamanho"]

# 2. Iguais, sem diferenças (buffer >= 110 bytes para unpack em 0x6A)
a = bytes([0] * 200)
assert diferente(a, a) == []

# 3. Diferença em posição livre 0x54 (84) - deve ser ignorada
a = bytes([0] * 200)
b = bytearray(a)
b[0x54] = 1
assert diferente(a, bytes(b)) == []

# 4. Diferença em posição livre 0x57 (87) - limite superior do primeiro range
a = bytes([0] * 200)
b = bytearray(a)
b[0x57] = 1
assert diferente(a, bytes(b)) == []

# 5. Diferença em 0x53 (83) - logo antes da zona livre, NÃO livre
a = bytes([0] * 200)
b = bytearray(a)
b[0x53] = 1
assert diferente(a, bytes(b)) == ["0x53"]

# 6. Diferença em 0x58 (88) - logo depois da zona livre, NÃO livre
a = bytes([0] * 200)
b = bytearray(a)
b[0x58] = 1
assert diferente(a, bytes(b)) == ["0x58"]

# 7. fx lido em 0x6A; diferença em posição livre pelo segundo critério (fx + 0x14)
# fx = 0x100 (256), então posições livres: 256+20=276 até 256+27=283, e a cada 48
a = bytearray([0] * 400)
a[0x6A:0x6E] = (0x100).to_bytes(4, "little")  # fx = 256 em 0x6A
a = bytes(a)
b = bytearray(a)
b[276] = 1  # fx + 0x14 = 256 + 20 = 276 (livre)
assert diferente(a, bytes(b)) == []

# 8. Diferença em fx + 0x1B (283) - limite superior do range livre
a = bytearray([0] * 400)
a[0x6A:0x6E] = (0x100).to_bytes(4, "little")
a = bytes(a)
b = bytearray(a)
b[283] = 1  # fx + 0x1B = 256 + 27 = 283 (livre)
assert diferente(a, bytes(b)) == []

# 9. Diferença em fx + 0x13 (275) - logo antes do range livre, NÃO livre
a = bytearray([0] * 400)
a[0x6A:0x6E] = (0x100).to_bytes(4, "little")
a = bytes(a)
b = bytearray(a)
b[275] = 1  # fx + 0x13 = 256 + 19 = 275 (NÃO livre)
assert diferente(a, bytes(b)) == ["0x113"]

# 10. Diferença em fx + 0x1C (284) - logo depois do range livre, NÃO livre
a = bytearray([0] * 400)
a[0x6A:0x6E] = (0x100).to_bytes(4, "little")
a = bytes(a)
b = bytearray(a)
b[284] = 1  # fx + 0x1C = 256 + 28 = 284 (NÃO livre)
assert diferente(a, bytes(b)) == ["0x11c"]

# 11. Diferença no próximo bloco livre: fx + 48 + 0x14 = 324
a = bytearray([0] * 400)
a[0x6A:0x6E] = (0x100).to_bytes(4, "little")
a = bytes(a)
b = bytearray(a)
b[324] = 1  # 256 + 48 + 20 = 324 (livre)
assert diferente(a, bytes(b)) == []

# 12. Diferença em posição não livre qualquer (ex: 100)
a = bytes([0] * 200)
b = bytearray(a)
b[100] = 1
assert diferente(a, bytes(b)) == ["0x64"]

# 13. Múltiplas diferenças: uma livre, uma não
a = bytearray([0] * 400)
a[0x6A:0x6E] = (0x100).to_bytes(4, "little")
a = bytes(a)
b = bytearray(a)
b[0x54] = 1   # livre (ignorado)
b[100] = 2    # não livre
assert diferente(a, bytes(b)) == ["0x64"]

# 14. Diferença em fx = 0 (offset 0x6A = 0), range livre começa em 0x14=20
a = bytearray([0] * 200)
a[0x6A:0x6E] = (0).to_bytes(4, "little")  # fx = 0
a = bytes(a)
b = bytearray(a)
b[20] = 1  # fx + 0x14 = 20 (livre)
assert diferente(a, bytes(b)) == []

# 15. Diferença em fx = 0, limite superior fx + 0x1B = 27
a = bytearray([0] * 200)
a[0x6A:0x6E] = (0).to_bytes(4, "little")
a = bytes(a)
b = bytearray(a)
b[27] = 1  # fx + 0x1B = 27 (livre)
assert diferente(a, bytes(b)) == []

print("CERTO")

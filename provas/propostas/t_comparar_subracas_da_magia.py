from funcao import da_magia, struct

def pack_entry(op, valor, modo):
    # <Hxxii: unsigned short (2), 2 pad, signed int (4), signed int (4)
    return op.to_bytes(2, "little") + b"\x00\x00" + valor.to_bytes(4, "little", signed=True) + modo.to_bytes(4, "little", signed=True)

# Caso comum: uma entrada valida para cada opcode, modo=0
# offset aponta para 200, entradas em 200, 248, 296...
d = bytearray(500)
d[0x6A:0x6E] = (200).to_bytes(4, "little")
d[200:248] = pack_entry(44, 10, 0) + b"\x00" * 36
d[248:296] = pack_entry(15, 20, 0) + b"\x00" * 36
assert da_magia(bytes(d)) == [10, 20, 0, 0, 0, 0]

# Lista vazia: offset aponta alem do fim (loop nao roda)
d2 = bytearray(200)
d2[0x6A:0x6E] = (200).to_bytes(4, "little")
assert da_magia(bytes(d2)) == [0, 0, 0, 0, 0, 0]

# Opcode nao esta no OPCODE (deve ser ignorado)
d3 = bytearray(500)
d3[0x6A:0x6E] = (200).to_bytes(4, "little")
d3[200:248] = pack_entry(99, 999, 0) + b"\x00" * 36
assert da_magia(bytes(d3)) == [0, 0, 0, 0, 0, 0]

# Modo != 0 (deve ser ignorado)
d4 = bytearray(500)
d4[0x6A:0x6E] = (200).to_bytes(4, "little")
d4[200:248] = pack_entry(44, 5, 1) + b"\x00" * 36
assert da_magia(bytes(d4)) == [0, 0, 0, 0, 0, 0]

# Limite: valor 0 (nao muda soma)
d5 = bytearray(500)
d5[0x6A:0x6E] = (200).to_bytes(4, "little")
d5[200:248] = pack_entry(44, 0, 0) + b"\x00" * 36
assert da_magia(bytes(d5)) == [0, 0, 0, 0, 0, 0]

# Limite: valor negativo
d6 = bytearray(500)
d6[0x6A:0x6E] = (200).to_bytes(4, "little")
d6[200:248] = pack_entry(44, -5, 0) + b"\x00" * 36
assert da_magia(bytes(d6)) == [-5, 0, 0, 0, 0, 0]

# Limite: valor grande (2**31-1)
d7 = bytearray(500)
d7[0x6A:0x6E] = (200).to_bytes(4, "little")
d7[200:248] = pack_entry(44, 2147483647, 0) + b"\x00" * 36
assert da_magia(bytes(d7)) == [2147483647, 0, 0, 0, 0, 0]

# Multiplas entradas somam no mesmo indice
d8 = bytearray(500)
d8[0x6A:0x6E] = (200).to_bytes(4, "little")
d8[200:248] = pack_entry(44, 3, 0) + b"\x00" * 36
d8[248:296] = pack_entry(44, 7, 0) + b"\x00" * 36
assert da_magia(bytes(d8)) == [10, 0, 0, 0, 0, 0]

# Todos os opcodes validos
d9 = bytearray(800)
d9[0x6A:0x6E] = (200).to_bytes(4, "little")
vals = [1, 2, 3, 4, 5, 6]
for i, op in enumerate([44, 15, 10, 19, 49, 6]):
    pos = 200 + i * 48
    d9[pos:pos+48] = pack_entry(op, vals[i], 0) + b"\x00" * 36
assert da_magia(bytes(d9)) == [1, 2, 3, 4, 5, 6]

# Offset no limite exato: len(d) - 47 (loop nao executa)
d10 = bytearray(200)
d10[0x6A:0x6E] = (153).to_bytes(4, "little")  # 200 - 47 = 153
assert da_magia(bytes(d10)) == [0, 0, 0, 0, 0, 0]

# Offset um a menos: len(d) - 48 (loop executa uma vez)
d11 = bytearray(200)
d11[0x6A:0x6E] = (152).to_bytes(4, "little")
d11[152:200] = pack_entry(44, 42, 0) + b"\x00" * 36
assert da_magia(bytes(d11)) == [42, 0, 0, 0, 0, 0]

# Offset um a mais: len(d) - 46 (loop nao executa)
d12 = bytearray(200)
d12[0x6A:0x6E] = (154).to_bytes(4, "little")
assert da_magia(bytes(d12)) == [0, 0, 0, 0, 0, 0]

# Dados curtos demais para o unpack inicial: struct.error
try:
    da_magia(b"curto")
    assert False, "deveria ter levantado struct.error"
except struct.error:
    pass

print("CERTO")

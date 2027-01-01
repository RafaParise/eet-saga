from funcao import ilusao

def p16(v, o, buf):
    buf[o:o+2] = v.to_bytes(2, "little")
def p32(v, o, buf):
    buf[o:o+4] = v.to_bytes(4, "little")

# Caso comum: SPWI101 válida, escola ilusão (5), efeito com opcode 24 (pânico)
b = bytearray(200)
b[:4] = b"SPL "
p16(1, 0x1C, b)
b[0x25] = 5
p32(0x80, 0x6A, b)
p16(24, 0x80, b)
assert ilusao({"SPWI101": bytes(b)}) == ("SPWI101", "panico")

# Lista vazia
assert ilusao({}) is None

# Nome não casa com SPWI1\d\d
assert ilusao({"SPWI201": bytes(b)}) is None

# Primeiros 4 bytes diferentes de "SPL "
b2 = bytearray(b)
b2[:4] = b"XXXX"
assert ilusao({"SPWI102": bytes(b2)}) is None

# Offset 0x1C = 0 (limite inferior)
b3 = bytearray(b)
p16(0, 0x1C, b3)
assert ilusao({"SPWI103": bytes(b3)}) is None

# Offset 0x1C = 2 (limite superior)
b4 = bytearray(b)
p16(2, 0x1C, b4)
assert ilusao({"SPWI104": bytes(b4)}) is None

# Offset 0x25 = 4 (limite inferior da escola)
b5 = bytearray(b)
b5[0x25] = 4
assert ilusao({"SPWI105": bytes(b5)}) is None

# Offset 0x25 = 6 (limite superior da escola)
b6 = bytearray(b)
b6[0x25] = 6
assert ilusao({"SPWI106": bytes(b6)}) is None

# Efeito com opcode não está em STATES
b7 = bytearray(b)
p16(999, 0x80, b7)
assert ilusao({"SPWI107": bytes(b7)}) is None

# Múltiplos efeitos: pega o primeiro que está em STATES
b8 = bytearray(300)
b8[:4] = b"SPL "
p16(1, 0x1C, b8)
b8[0x25] = 5
p32(0x80, 0x6A, b8)
p16(999, 0x80, b8)
p16(39, 0x80 + 48, b8)
assert ilusao({"SPWI108": bytes(b8)}) == ("SPWI108", "sono")

# Opcode 74 (cegueira) - limite inferior do dicionário
b9 = bytearray(b)
p16(74, 0x80, b9)
assert ilusao({"SPWI109": bytes(b9)}) == ("SPWI109", "cegueira")

# Opcode 128 (confusão) - limite superior do dicionário
b10 = bytearray(b)
p16(128, 0x80, b10)
assert ilusao({"SPWI110": bytes(b10)}) == ("SPWI110", "confusao")

# Nome em minúsculas vira maiúsculo no retorno
b11 = bytearray(b)
assert ilusao({"spwi111": bytes(b11)}) == ("SPWI111", "panico")

# Efeitos offset aponta para fora do buffer (range vazio)
b12 = bytearray(b)
p32(10000, 0x6A, b12)
assert ilusao({"SPWI112": bytes(b12)}) is None

print("CERTO")

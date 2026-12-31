from funcao import estados_postos

def _u32(x): return bytes([x & 255, (x >> 8) & 255, (x >> 16) & 255, (x >> 24) & 255])
def _u16(x): return bytes([x & 255, (x >> 8) & 255])
def _i32(x): return _u32(x & 0xFFFFFFFF)

def make_spl(o, effects):
    b = b"SPL " + b"\x00" * 102 + _u32(o)
    current = 4 + 102 + 4
    if o > current:
        b += b"\x00" * (o - current)
    for opcode, value in effects:
        b += _u16(opcode) + b"\x00" * 6 + _i32(value) + b"\x00" * 36
    return b

def make_itm(o, effects):
    b = b"ITM " + b"\x00" * 102 + _u32(o)
    current = 4 + 102 + 4
    if o > current:
        b += b"\x00" * (o - current)
    for opcode, value in effects:
        b += _u16(opcode) + b"\x00" * 6 + _i32(value) + b"\x00" * 36
    return b

# Caso comum: SPL válido com um efeito 328
b = make_spl(0x72, [(328, 42)])
assert estados_postos(b) == [42]

# Caso comum: ITM válido com dois efeitos 328
b = make_itm(0x72, [(328, 1), (328, 2)])
assert estados_postos(b) == [1, 2]

# Lista vazia: bytes vazio
assert estados_postos(b"") == []

# Lista vazia: tamanho menor que 0x72 (114)
assert estados_postos(b"SPL " + b"\x00" * 100) == []

# Limite: tamanho exatamente 0x72 (114 bytes)
b = b"SPL " + b"\x00" * 102 + _u32(0x72)
assert estados_postos(b) == []

# Limite: tamanho 0x73 (um a mais)
b = b"SPL " + b"\x00" * 103 + _u32(0x72)
assert estados_postos(b) == []

# Prefixo inválido: nem SPL nem ITM
assert estados_postos(b"XXX " + b"\x00" * 110) == []

# Prefixo SPL com um byte errado
assert estados_postos(b"SPLX" + b"\x00" * 110) == []

# Prefixo ITM com um byte errado
assert estados_postos(b"ITMX" + b"\x00" * 110) == []

# Offset o aponta para fora do range do loop (o >= len(b) - 47)
b = b"SPL " + b"\x00" * 102 + _u32(0x1000) + b"\x00" * 100
assert estados_postos(b) == []

# Offset o no limite inferior do loop (o == len(b) - 47)
b = b"SPL " + b"\x00" * 102 + _u32(0x72) + b"\x00" * 100
assert estados_postos(b) == []

# Opcode diferente de 328 (327)
b = make_spl(0x72, [(327, 99)])
assert estados_postos(b) == []

# Opcode diferente de 328 (329)
b = make_spl(0x72, [(329, 99)])
assert estados_postos(b) == []

# Vários efeitos, só alguns com opcode 328
b = make_spl(0x72, [(100, 1), (328, 2), (200, 3)])
assert estados_postos(b) == [2]

# Valor negativo no estado
b = make_spl(0x72, [(328, -5)])
assert estados_postos(b) == [-5]

print("CERTO")

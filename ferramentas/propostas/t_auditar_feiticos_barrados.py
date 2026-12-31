from funcao import barrados

def make_effect(op, alvo, poder, p1, byte_c=0, byte_12=100, byte_13=0):
    """Cria efeito binário: <HBB (op, alvo, poder) + <i (p1) + padding até 0x14"""
    # struct.pack("<HBBi", op, alvo, poder, p1) -> 2+1+1+4 = 8 bytes
    # little-endian: op (u16), alvo (u8), poder (u8), p1 (i32)
    op_bytes = op.to_bytes(2, 'little')
    alvo_bytes = alvo.to_bytes(1, 'little')
    poder_bytes = poder.to_bytes(1, 'little')
    p1_bytes = p1.to_bytes(4, 'little', signed=True)
    base = op_bytes + alvo_bytes + poder_bytes + p1_bytes
    arr = bytearray(base.ljust(0x14, b'\x00'))
    if len(arr) > 0xC:
        arr[0xC] = byte_c
    if len(arr) > 0x12:
        arr[0x12] = byte_12
    if len(arr) > 0x13:
        arr[0x13] = byte_13
    return bytes(arr)

# 1. Lista vazia
assert barrados([]) == []

# 2. Caso comum: 102 válido seguido de efeito com mesmo (alvo, poder)
e102 = make_effect(102, 1, 3, 5, byte_c=0, byte_12=100, byte_13=0)
e200 = make_effect(200, 1, 5, 0)
assert barrados([e102, e200]) == [200]

# 3. 102 com p1=0 (falsy) NÃO adiciona a niveis
e102_p1_zero = make_effect(102, 1, 3, 0, byte_c=0, byte_12=100, byte_13=0)
e200_b = make_effect(200, 1, 0, 0)
assert barrados([e102_p1_zero, e200_b]) == []

# 4. Limites de byte_c (0xC): válidos 0,1,2,9,10
for bc in (0, 1, 2, 9, 10):
    e = make_effect(102, 2, 4, 7, byte_c=bc, byte_12=100, byte_13=0)
    e_match = make_effect(300, 2, 7, 0)
    assert barrados([e, e_match]) == [300], f"byte_c={bc} deveria passar"

# 5. byte_c fora da lista (ex: 3, 8, 11) NÃO adiciona a niveis
for bc in (3, 8, 11, 255):
    e = make_effect(102, 3, 4, 7, byte_c=bc, byte_12=100, byte_13=0)
    e_match = make_effect(300, 3, 7, 0)
    assert barrados([e, e_match]) == [], f"byte_c={bc} deveria falhar"

# 6. Limites de (byte_13, byte_12) == (0, 100)
e_exato = make_effect(102, 4, 5, 9, byte_c=0, byte_12=100, byte_13=0)
assert barrados([e_exato, make_effect(400, 4, 9, 0)]) == [400]

e_12_99 = make_effect(102, 5, 5, 9, byte_c=0, byte_12=99, byte_13=0)
assert barrados([e_12_99, make_effect(400, 5, 9, 0)]) == []

e_12_101 = make_effect(102, 6, 5, 9, byte_c=0, byte_12=101, byte_13=0)
assert barrados([e_12_101, make_effect(400, 6, 9, 0)]) == []

e_13_1 = make_effect(102, 7, 5, 9, byte_c=0, byte_12=100, byte_13=1)
assert barrados([e_13_1, make_effect(400, 7, 9, 0)]) == []

e_13_255 = make_effect(102, 8, 5, 9, byte_c=0, byte_12=100, byte_13=255)
assert barrados([e_13_255, make_effect(400, 8, 9, 0)]) == []

# 7. Efeito 102 NÃO é barrado por si mesmo (niveis checado antes de adicionar)
e102_self = make_effect(102, 9, 2, 4, byte_c=0, byte_12=100, byte_13=0)
assert barrados([e102_self]) == []

# 8. Dois 102 válidos com mesmo (alvo, p1) -> segundo 102 é barrado (op=102 entra na saída)
e102_a = make_effect(102, 10, 1, 3, byte_c=0, byte_12=100, byte_13=0)
e102_b = make_effect(102, 10, 3, 0)
assert barrados([e102_a, e102_b]) == [102]

# 9. Múltiplos efeitos barrados, saída deduplicada mantendo ordem
e102_multi = make_effect(102, 11, 6, 8, byte_c=0, byte_12=100, byte_13=0)
e_a = make_effect(500, 11, 8, 0)
e_b = make_effect(600, 11, 8, 0)
e_c = make_effect(500, 11, 8, 0)
assert barrados([e102_multi, e_a, e_b, e_c]) == [500, 600]

# 10. Efeito com op!=102 não adiciona a niveis, mas pode ser barrado se houver 102 anterior
e102_prev = make_effect(102, 12, 7, 2, byte_c=0, byte_12=100, byte_13=0)
e_other = make_effect(999, 12, 2, 0)
assert barrados([e102_prev, e_other]) == [999]

# 11. Ordem importa: efeito antes do 102 não é barrado
e_before = make_effect(777, 13, 4, 0)
e102_after = make_effect(102, 13, 5, 4, byte_c=0, byte_12=100, byte_13=0)
assert barrados([e_before, e102_after]) == []

print("CERTO")
